#!/usr/bin/env python3
"""BlockCraft X external renderer plugins.

The FCL ecosystem ships renderers as separate APKs: a plugin declares
`fclPlugin=true` plus three meta-data entries and carries its native libraries
in `lib/<abi>/`. This script makes those plugins first class citizens of the
launcher:

* every installed plugin whose APK contains a build for this device's ABI is
  added to the renderer list, next to the bundled ones;
* the plugin's libraries are unpacked into app storage on launch, because the
  launcher can only dlopen files it owns;
* the instance renderer id `opengles_plugin_<package>` selects it, and the
  launch path loads that library instead of the bundled MobileGlues, applies
  the plugin's `pojavEnv` switches and points EGL at the plugin.

Nothing here imports plugin code: the contract is metadata plus native
libraries, exactly what FCL documents.

Anchors name the exact lines they expect, so a changed upstream fails loudly
instead of silently producing a launcher that lists plugins it cannot load.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

JAVA = Path("app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
RES = Path("app_pojavlauncher/src/main/res")
MANIFEST = Path("app_pojavlauncher/src/main/AndroidManifest.xml")
if not JAVA.is_dir() or not RES.is_dir() or not MANIFEST.is_file():
    raise SystemExit("Android source tree not found")


def replace_once(path, old, new, label):
    src = path.read_text(encoding="utf-8")
    if old not in src:
        raise SystemExit("%s anchor not found" % label)
    path.write_text(src.replace(old, new, 1), encoding="utf-8")


def add_strings(relative, entries):
    path = RES / relative
    src = path.read_text(encoding="utf-8")
    for name, value in entries.items():
        if 'name="%s"' % name in src:
            continue
        src = src.replace(
            "</resources>",
            '    <string name="%s">%s</string>\n</resources>' % (name, value),
            1,
        )
    path.write_text(src, encoding="utf-8")
    ET.parse(path)


# --------------------------------------------------------------- strings ----
add_strings("values/strings.xml", {
    "bcx_engine_backend_plugin": "Installed plugin",
    "bcx_engine_renderer_plugins": "%1$d renderer plugin(s) detected and listed below.",
    "bcx_engine_renderer_plugins_none": "No renderer plugin detected - installing an FCL renderer APK adds it here.",
})
add_strings("values-zh-rCN/strings.xml", {
    "bcx_engine_backend_plugin": "已安装插件",
    "bcx_engine_renderer_plugins": "检测到 %1$d 个渲染器插件，已列入下方。",
    "bcx_engine_renderer_plugins_none": "未检测到渲染器插件 · 安装 FCL 渲染器 APK 后会自动出现在这里。",
})

# -------------------------------------------------------- plugin scanner ----
plugins_java = r'''package net.kdt.pojavlaunch.blockcraft;

import android.content.Context;
import android.content.pm.ApplicationInfo;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.util.Log;

import net.kdt.pojavlaunch.Architecture;
import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.Tools;

import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Collections;
import java.util.Enumeration;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.zip.ZipEntry;
import java.util.zip.ZipFile;

/**
 * Renderers installed as separate APKs instead of being built into this one.
 *
 * The FCL ecosystem ships renderers this way: a plugin APK declares
 * {@code fclPlugin=true} and describes itself with three meta-data entries -
 * {@code des} (the name to show), {@code renderer} ("name:GL library:EGL
 * library") and {@code pojavEnv} ("K=V:K=V" switches for the wrapper). Nothing
 * here calls into plugin code: the libraries are unpacked into app storage, the
 * metadata becomes environment variables, and the launcher loads the library
 * the same way it loads its own.
 *
 * A plugin without a library for this device's ABI is not listed at all, so
 * every entry in the renderer list can actually be launched.
 */
public final class BlockCraftRendererPlugins {
    /** Prefix that marks a renderer id as belonging to an installed plugin. */
    public static final String ID_PREFIX = "opengles_plugin_";

    private static final String TAG = "BCXRendererPlugin";
    private static final String META_PLUGIN = "fclPlugin";
    private static final String META_DESCRIPTION = "des";
    private static final String META_RENDERER = "renderer";
    private static final String META_ENVIRONMENT = "pojavEnv";
    /** Entries a plugin must not be able to override for the launcher to work. */
    private static final String[] RESERVED_ENVIRONMENT = {
            "LD_LIBRARY_PATH", "PATH", "JAVA_HOME", "AMETHYST_RENDERER",
            "DALVIK_JAVAVM", "DALVIK_APPLICATION"
    };

    private static List<Plugin> sPlugins;

    private BlockCraftRendererPlugins() {}

    /** True when an id was produced by {@link #ID_PREFIX} rather than by the renderer arrays. */
    public static boolean isPluginId(String rendererId) {
        return rendererId != null && rendererId.startsWith(ID_PREFIX);
    }

    /** Every usable plugin, scanned once per process. */
    public static synchronized List<Plugin> all(Context context) {
        if (sPlugins != null) return sPlugins;
        if (context == null) return Collections.emptyList();
        sPlugins = scan(context);
        return sPlugins;
    }

    /** Drops the scan so the next call sees packages installed since then. */
    public static synchronized void invalidate() {
        sPlugins = null;
    }

    /** Resolves an id to a plugin and unpacks its libraries; null when unusable. */
    public static Plugin resolve(Context context, String rendererId) {
        Plugin plugin = find(context, rendererId);
        if (plugin == null) return null;
        if (context != null && !plugin.prepare()) return null;
        return plugin;
    }

    private static Plugin find(Context context, String rendererId) {
        if (!isPluginId(rendererId)) return null;
        String packageName = rendererId.substring(ID_PREFIX.length());
        for (Plugin plugin : all(context)) {
            if (plugin.packageName.equals(packageName)) return plugin;
        }
        return null;
    }

    /** Appends the installed plugins to the two renderer lists of Tools. */
    public static void appendTo(Context context, List<String> rendererIds, List<String> rendererNames) {
        for (Plugin plugin : all(context)) {
            if (rendererIds.contains(plugin.rendererId)) continue;
            rendererIds.add(plugin.rendererId);
            rendererNames.add(plugin.displayName);
        }
    }

    /** Name to show for a plugin id, or null when the id is not a plugin. */
    public static String displayNameOf(Context context, String rendererId) {
        Plugin plugin = find(context, rendererId);
        return plugin == null ? null : plugin.displayName;
    }

    /** One line for the renderer dialog: how many plugins are installed. */
    public static String describe(Context context) {
        int count = all(context).size();
        return count == 0
                ? context.getString(R.string.bcx_engine_renderer_plugins_none)
                : context.getString(R.string.bcx_engine_renderer_plugins, count);
    }

    private static List<Plugin> scan(Context context) {
        PackageManager packageManager = context.getPackageManager();
        List<PackageInfo> installed = packageManager.getInstalledPackages(PackageManager.GET_META_DATA);
        List<Plugin> plugins = new ArrayList<>();
        String abi = Architecture.archAsStringAndroid(Tools.DEVICE_ARCHITECTURE);
        for (PackageInfo info : installed) {
            if (info == null || info.applicationInfo == null) continue;
            if (context.getPackageName().equals(info.packageName)) continue;
            ApplicationInfo application = info.applicationInfo;
            if (application.metaData == null) continue;
            if (!truthy(application.metaData.get(META_PLUGIN))) continue;
            Object description = application.metaData.get(META_RENDERER);
            if (!(description instanceof String)) {
                Log.w(TAG, "Renderer plugin " + info.packageName + " declares no renderer");
                continue;
            }
            String[] parts = ((String) description).split(":", 3);
            if (parts.length < 2 || parts[1].trim().isEmpty()) {
                Log.w(TAG, "Renderer plugin " + info.packageName + " declares no library");
                continue;
            }
            String libraryName = parts[1].trim();
            if (!containsLibrary(application.sourceDir, abi, libraryName)) {
                Log.w(TAG, "Renderer plugin " + info.packageName + " has no " + abi + " build");
                continue;
            }
            String eglName = parts.length > 2 ? parts[2].trim() : "";
            plugins.add(new Plugin(info.packageName, labelOf(context, application),
                    libraryName, eglName, application.sourceDir,
                    parseEnvironment(application.metaData.get(META_ENVIRONMENT))));
        }
        Log.i(TAG, "Found " + plugins.size() + " renderer plugin(s) for " + abi);
        return plugins;
    }

    private static String labelOf(Context context, ApplicationInfo application) {
        Object description = application.metaData.get(META_DESCRIPTION);
        if (description instanceof String && !((String) description).trim().isEmpty()) {
            return ((String) description).trim();
        }
        CharSequence label = application.loadLabel(context.getPackageManager());
        return label == null ? application.packageName : label.toString();
    }

    private static boolean truthy(Object value) {
        if (value == null) return false;
        if (value instanceof Boolean) return (Boolean) value;
        return "true".equalsIgnoreCase(String.valueOf(value).trim());
    }

    private static boolean containsLibrary(String apkPath, String abi, String libraryName) {
        if (apkPath == null) return false;
        try (ZipFile zip = new ZipFile(apkPath)) {
            return zip.getEntry("lib/" + abi + "/" + libraryName) != null;
        } catch (IOException error) {
            Log.w(TAG, "Could not read " + apkPath, error);
            return false;
        }
    }

    private static Map<String, String> parseEnvironment(Object raw) {
        Map<String, String> environment = new LinkedHashMap<>();
        if (!(raw instanceof String)) return environment;
        for (String pair : ((String) raw).split(":")) {
            int separator = pair.indexOf('=');
            if (separator <= 0 || separator == pair.length() - 1) continue;
            String key = pair.substring(0, separator).trim();
            if (key.isEmpty() || isReserved(key)) continue;
            environment.put(key, pair.substring(separator + 1).trim());
        }
        return environment;
    }

    private static boolean isReserved(String key) {
        for (String reserved : RESERVED_ENVIRONMENT) {
            if (reserved.equals(key)) return true;
        }
        return false;
    }

    private static boolean copy(ZipFile zip, ZipEntry entry, File destination) {
        try (InputStream input = zip.getInputStream(entry);
             FileOutputStream output = new FileOutputStream(destination)) {
            byte[] buffer = new byte[8192];
            int read;
            while ((read = input.read(buffer)) != -1) output.write(buffer, 0, read);
            return true;
        } catch (IOException error) {
            Log.w(TAG, "Could not extract " + entry.getName(), error);
            return false;
        }
    }

    /** A renderer APK whose metadata and libraries passed the scan. */
    public static final class Plugin {
        public final String packageName;
        public final String rendererId;
        public final String displayName;
        public final String libraryName;
        public final String eglName;
        private final String sourceDir;
        private final Map<String, String> environment;
        private File directory;

        Plugin(String packageName, String displayName, String libraryName, String eglName,
               String sourceDir, Map<String, String> environment) {
            this.packageName = packageName;
            this.rendererId = ID_PREFIX + packageName;
            this.displayName = displayName;
            this.libraryName = libraryName;
            this.eglName = eglName;
            this.sourceDir = sourceDir;
            this.environment = environment;
        }

        /** Switches the wrapper asks for, minus the ones that would break the launcher. */
        public Map<String, String> environment() {
            return environment;
        }

        /** GLES level the wrapper expects; FCL plugins report it in pojavEnv. */
        public int glEsVersion() {
            String reported = environment.get("POJAV_RENDERER");
            if (reported == null) reported = environment.get("LIBGL_ES");
            if (reported != null) {
                if (reported.contains("2")) return 2;
                if (reported.contains("3")) return 3;
            }
            return 3;
        }

        /** Absolute path of the renderer library, null until it has been unpacked. */
        public String libraryPath() {
            if (directory == null) return null;
            return new File(directory, libraryName).getAbsolutePath();
        }

        /** Absolute path of the plugin's EGL library, or the bare name it ships none. */
        public String eglPath() {
            if (eglName.isEmpty()) return "";
            if (directory == null) return eglName;
            File local = new File(directory, eglName);
            return local.isFile() ? local.getAbsolutePath() : eglName;
        }

        /** Directory added to LD_LIBRARY_PATH, so the library finds its own files. */
        public String directoryPath() {
            return directory == null ? "" : directory.getAbsolutePath();
        }

        /**
         * Unpacks every native library of the plugin for this ABI into app
         * storage. Plugins may keep their libraries inside the APK, so the APK
         * is the source of truth; files of the right size are left alone, which
         * makes this cheap on the second launch.
         */
        private boolean prepare() {
            if (Tools.DIR_DATA == null) return false;
            File target = new File(new File(Tools.DIR_DATA, "renderer_plugins"), packageName);
            if (!target.isDirectory() && !target.mkdirs()) {
                Log.w(TAG, "Could not create " + target.getAbsolutePath());
                return false;
            }
            String abi = Architecture.archAsStringAndroid(Tools.DEVICE_ARCHITECTURE);
            try (ZipFile zip = new ZipFile(sourceDir)) {
                Enumeration<? extends ZipEntry> entries = zip.entries();
                while (entries.hasMoreElements()) {
                    ZipEntry entry = entries.nextElement();
                    if (entry.isDirectory()) continue;
                    String name = entry.getName();
                    if (!name.startsWith("lib/" + abi + "/") || !name.endsWith(".so")) continue;
                    File destination = new File(target, new File(name).getName());
                    if (destination.isFile() && destination.length() == entry.getSize()) continue;
                    if (!copy(zip, entry, destination)) return false;
                }
            } catch (IOException error) {
                Log.w(TAG, "Could not read the APK of " + packageName, error);
                return false;
            }
            if (!new File(target, libraryName).isFile()) {
                Log.w(TAG, "No " + abi + " build of " + libraryName + " in " + packageName);
                return false;
            }
            directory = target;
            return true;
        }
    }
}
'''
plugin_path = JAVA / "blockcraft/BlockCraftRendererPlugins.java"
plugin_path.parent.mkdir(parents=True, exist_ok=True)
plugin_path.write_text(plugins_java, encoding="utf-8")
for marker in ("public final class BlockCraftRendererPlugins", "ID_PREFIX",
               "appendTo", "resolve", "class Plugin", "prepare()"):
    if marker not in plugins_java:
        raise SystemExit("renderer plugin source missing marker: %s" % marker)

# ------------------------------------------------------- renderer listing ----
tools = JAVA / "Tools.java"
tools_src = tools.read_text(encoding="utf-8")
if "BlockCraftRendererPlugins" not in tools_src:
    replace_once(
        tools,
        "import net.kdt.pojavlaunch.lifecycle.ContextExecutor;\n",
        "import net.kdt.pojavlaunch.blockcraft.BlockCraftRendererPlugins;\n"
        "import net.kdt.pojavlaunch.lifecycle.ContextExecutor;\n",
        "Tools import block",
    )
    replace_once(
        tools,
        "        sCompatibleRenderers = new RenderersList(rendererIds,\n",
        "        // Renderers installed as separate plugin APKs are listed next to the\n"
        "        // bundled ones, as long as they ship a library for this ABI.\n"
        "        BlockCraftRendererPlugins.appendTo(context, rendererIds, rendererNames);\n"
        "        sCompatibleRenderers = new RenderersList(rendererIds,\n",
        "Tools renderer list",
    )
    replace_once(
        tools,
        "    public static void releaseRenderersCache() {\n        sCompatibleRenderers = null;\n",
        "    public static void releaseRenderersCache() {\n        sCompatibleRenderers = null;\n"
        "        BlockCraftRendererPlugins.invalidate();\n",
        "Tools renderer cache",
    )
tools_src = tools.read_text(encoding="utf-8")
for marker in ("BlockCraftRendererPlugins.appendTo(context, rendererIds, rendererNames);",
               "BlockCraftRendererPlugins.invalidate();"):
    if marker not in tools_src:
        raise SystemExit("Tools.java missing marker after patch: %s" % marker)

# ------------------------------------------------------------ launch path ----
jre = JAVA / "utils/JREUtils.java"
jre_src = jre.read_text(encoding="utf-8")
if "BlockCraftRendererPlugins" not in jre_src:
    replace_once(
        jre,
        "import net.kdt.pojavlaunch.extra.ExtraConstants;\n",
        "import net.kdt.pojavlaunch.blockcraft.BlockCraftRendererPlugins;\n"
        "import net.kdt.pojavlaunch.extra.ExtraConstants;\n",
        "JREUtils import block",
    )
    replace_once(
        jre,
        '        if(LOCAL_RENDERER != null) {\n'
        '            envMap.put("AMETHYST_RENDERER", LOCAL_RENDERER);\n',
        '        if(LOCAL_RENDERER != null) {\n'
        '            envMap.put("AMETHYST_RENDERER", LOCAL_RENDERER);\n'
        '            BlockCraftRendererPlugins.Plugin rendererPlugin =\n'
        '                    BlockCraftRendererPlugins.resolve(activity, LOCAL_RENDERER);\n'
        '            if (rendererPlugin != null) {\n'
        '                // The plugin loads its own neighbours (EGL, helpers), so its\n'
        '                // directory has to be reachable through the loader as well.\n'
        '                String pluginDirectory = rendererPlugin.directoryPath();\n'
        '                LD_LIBRARY_PATH = pluginDirectory + ":"\n'
        '                        + (LD_LIBRARY_PATH == null ? "" : LD_LIBRARY_PATH);\n'
        '                envMap.put("LD_LIBRARY_PATH", LD_LIBRARY_PATH);\n'
        '                envMap.put("LIBGL_ES", String.valueOf(rendererPlugin.glEsVersion()));\n'
        '                String pluginEgl = rendererPlugin.eglPath();\n'
        '                if (!pluginEgl.isEmpty()) envMap.put("POJAVEXEC_EGL", pluginEgl);\n'
        '                for (Map.Entry<String, String> entry : rendererPlugin.environment().entrySet()) {\n'
        '                    envMap.put(entry.getKey(), entry.getValue());\n'
        '                }\n'
        '            } else if (BlockCraftRendererPlugins.isPluginId(LOCAL_RENDERER)) {\n'
        '                // Unpacking failed. Keep a sane GLES level so the id is not\n'
        '                // parsed as if it were an "openglesNN" renderer.\n'
        '                envMap.put("LIBGL_ES", "3");\n'
        '            }\n',
        "JREUtils renderer environment",
    )
    replace_once(
        jre,
        '            if (Os.getenv("POJAVEXEC_EGL") != null && !LOCAL_RENDERER.equals("opengles_system_gles"))\n'
        '                Os.setenv("SDL_EGL_LIBRARY", NATIVE_LIB_DIR+"/"+Os.getenv("POJAVEXEC_EGL"), true);\n',
        '            if (Os.getenv("POJAVEXEC_EGL") != null && !LOCAL_RENDERER.equals("opengles_system_gles")) {\n'
        '                String eglLibrary = Os.getenv("POJAVEXEC_EGL");\n'
        '                // A renderer plugin keeps its EGL library outside NATIVE_LIB_DIR.\n'
        '                if (!new File(eglLibrary).isAbsolute())\n'
        '                    eglLibrary = NATIVE_LIB_DIR + "/" + eglLibrary;\n'
        '                Os.setenv("SDL_EGL_LIBRARY", eglLibrary, true);\n'
        '            }\n',
        "JREUtils SDL EGL library",
    )
    replace_once(
        jre,
        '    public static String loadGraphicsLibrary(){\n'
        '        if(LOCAL_RENDERER == null) return null;\n',
        '    public static String loadGraphicsLibrary(){\n'
        '        if(LOCAL_RENDERER == null) return null;\n'
        '        if (BlockCraftRendererPlugins.isPluginId(LOCAL_RENDERER)) {\n'
        '            // An external renderer is loaded from app storage by absolute path;\n'
        '            // the switch below only knows the libraries bundled with this APK.\n'
        '            BlockCraftRendererPlugins.Plugin plugin =\n'
        '                    BlockCraftRendererPlugins.resolve(null, LOCAL_RENDERER);\n'
        '            String pluginLibrary = plugin == null ? null : plugin.libraryPath();\n'
        '            if (pluginLibrary != null && dlopen(pluginLibrary)) return pluginLibrary;\n'
        '            Log.e("RENDER_LIBRARY", "Failed to load renderer plugin " + LOCAL_RENDERER\n'
        '                    + ". Falling back to MobileGlues");\n'
        '            LOCAL_RENDERER = "opengles_mobileglues";\n'
        '            try {\n'
        '                Os.setenv("MG_DIR_PATH", Tools.DIR_DATA + "/MobileGlues", true);\n'
        '                Os.setenv("POJAVEXEC_EGL", "libmobileglues.so", true);\n'
        '            } catch (ErrnoException error) {\n'
        '                Log.w("RENDER_LIBRARY", "Failed to reset the MobileGlues settings", error);\n'
        '            }\n'
        '            dlopen(NATIVE_LIB_DIR + "/libmobileglues.so");\n'
        '            return "libmobileglues.so";\n'
        '        }\n',
        "JREUtils graphics library",
    )
jre_src = jre.read_text(encoding="utf-8")
for marker in ("BlockCraftRendererPlugins.resolve(activity, LOCAL_RENDERER)",
               "if (!pluginEgl.isEmpty()) envMap.put(\"POJAVEXEC_EGL\", pluginEgl);",
               "if (!new File(eglLibrary).isAbsolute())",
               "BlockCraftRendererPlugins.resolve(null, LOCAL_RENDERER)"):
    if marker not in jre_src:
        raise SystemExit("JREUtils.java missing marker after patch: %s" % marker)

# ------------------------------------------------------- renderer labels ----
renderer = JAVA / "blockcraft/BlockCraftRenderer.java"
renderer_src = renderer.read_text(encoding="utf-8")
if "BlockCraftRendererPlugins" not in renderer_src:
    replace_once(
        renderer,
        "        for (int i = 0; i < ids.length && i < names.length; i++) {\n"
        "            if (ids[i].equals(rendererId)) return names[i];\n"
        "        }\n"
        "        return rendererId;\n",
        "        for (int i = 0; i < ids.length && i < names.length; i++) {\n"
        "            if (ids[i].equals(rendererId)) return names[i];\n"
        "        }\n"
        "        String pluginName = BlockCraftRendererPlugins.displayNameOf(context, rendererId);\n"
        "        if (pluginName != null) return pluginName;\n"
        "        return rendererId;\n",
        "renderer display name",
    )
    replace_once(
        renderer,
        "        if (rendererId != null) {\n"
        "            if (rendererId.contains(\"mobileglues\")) {\n",
        "        if (rendererId != null) {\n"
        "            if (BlockCraftRendererPlugins.isPluginId(rendererId)) {\n"
        "                label = R.string.bcx_engine_backend_plugin;\n"
        "            } else if (rendererId.contains(\"mobileglues\")) {\n",
        "renderer backend label",
    )
renderer_src = renderer.read_text(encoding="utf-8")
for marker in ("BlockCraftRendererPlugins.displayNameOf(context, rendererId)",
               "R.string.bcx_engine_backend_plugin"):
    if marker not in renderer_src:
        raise SystemExit("BlockCraftRenderer.java missing marker after patch: %s" % marker)

# ------------------------------------------------------------ settings row ----
screen = JAVA / "prefs/screens/LauncherPreferencePerformanceFragment.java"
screen_src = screen.read_text(encoding="utf-8")
if "BlockCraftRendererPlugins" not in screen_src:
    replace_once(
        screen,
        "import net.kdt.pojavlaunch.blockcraft.BlockCraftRendererPreset;\n",
        "import net.kdt.pojavlaunch.blockcraft.BlockCraftRendererPreset;\n"
        "import net.kdt.pojavlaunch.blockcraft.BlockCraftRendererPlugins;\n",
        "performance screen import",
    )
    replace_once(
        screen,
        "        String hint = getString(R.string.bcx_engine_renderer_gl_hint);\n",
        "        String hint = getString(R.string.bcx_engine_renderer_gl_hint) + \"\\n\\n\"\n"
        "                + BlockCraftRendererPlugins.describe(context);\n",
        "performance screen renderer hint",
    )
screen_src = screen.read_text(encoding="utf-8")
if "BlockCraftRendererPlugins.describe(context)" not in screen_src:
    raise SystemExit("performance screen missing plugin description after patch")

# ---------------------------------------------------------- package access ----
manifest_src = MANIFEST.read_text(encoding="utf-8")
if "QUERY_ALL_PACKAGES" not in manifest_src:
    replace_once(
        MANIFEST,
        '    <uses-permission android:name="android.permission.VIBRATE" />\n',
        '    <uses-permission android:name="android.permission.VIBRATE" />\n'
        '    <!-- Needed to list renderer plugins installed as separate APKs. -->\n'
        '    <uses-permission\n'
        '        android:name="android.permission.QUERY_ALL_PACKAGES"\n'
        '        tools:ignore="QueryAllPackagesPermission" />\n',
        "manifest package visibility",
    )
    ET.parse(MANIFEST)

print("Applied BlockCraft X external renderer plugins (scan, list, launch).")
