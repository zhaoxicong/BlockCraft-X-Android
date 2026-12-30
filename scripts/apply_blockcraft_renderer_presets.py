#!/usr/bin/env python3
"""BlockCraft X renderer presets.

This APK ships four native pieces: MobileGlues, the Mesa/Kopper Zink stack,
ANGLE and Turnip. Three renderers upstream lists (GL4ES, LTW, OSMesa Zink) are
not built here, so their binaries simply do not exist and cannot be offered.

What can be offered are named combinations of what *is* shipped, which is what
a new player actually needs: one tap instead of understanding renderer ids,
EGL backends and Vulkan drivers. Every preset only writes values the launcher
already reads at start up:

* the instance renderer (and its ANGLE flag);
* the bundled-vs-system Turnip choice;
* V-Sync.

Memory, resolution and the other engine switches are left untouched.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
ROOT = Path("app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
if not RES.is_dir() or not ROOT.is_dir():
    raise SystemExit("Android source tree not found")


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
    "bcx_preset_category": "Renderer presets",
    "bcx_preset_compat_title": "Compatibility first",
    "bcx_preset_compat_summary": "MobileGlues (GL on Vulkan) with V-Sync on",
    "bcx_preset_fps_title": "Frame rate first",
    "bcx_preset_fps_summary": "MobileGlues with V-Sync off, no frame cap",
    "bcx_preset_legacy_title": "Older versions - NG-GL4ES",
    "bcx_preset_legacy_summary": "Desktop GL translated to GLES, safest for 1.7.10 and 1.12 modpacks",
    "bcx_preset_modern_title": "Modern GL - heavy mods",
    "bcx_preset_modern_summary": "Kopper Zink with the bundled Turnip driver",
    "bcx_preset_driver_title": "Modern GL - system driver",
    "bcx_preset_driver_summary": "Kopper Zink on the phone\\'s own Vulkan driver",
    "bcx_preset_applied": "Renderer preset applied. Re-enter the game to use it.",
    "bcx_preset_unsupported": "This preset needs a renderer this device cannot run.",
    "bcx_preset_unavailable": "Not available on this device",
    "bcx_preset_current": "In use - %1$s",
})
add_strings("values-zh-rCN/strings.xml", {
    "bcx_preset_category": "渲染方案",
    "bcx_preset_compat_title": "兼容优先",
    "bcx_preset_compat_summary": "MobileGlues（GL 转译到 Vulkan）· 垂直同步开启",
    "bcx_preset_fps_title": "帧率优先",
    "bcx_preset_fps_summary": "MobileGlues · 关闭垂直同步、解除帧率上限",
    "bcx_preset_legacy_title": "老版本 · NG-GL4ES",
    "bcx_preset_legacy_summary": "桌面 GL 转译到 GLES，1.7.10 / 1.12 整合包最稳",
    "bcx_preset_modern_title": "现代 GL · 重型模组",
    "bcx_preset_modern_summary": "Kopper Zink · 使用内置 Turnip 驱动",
    "bcx_preset_driver_title": "现代 GL · 系统驱动",
    "bcx_preset_driver_summary": "Kopper Zink · 使用手机自带的 Vulkan 驱动",
    "bcx_preset_applied": "渲染方案已应用，重新进入游戏后生效。",
    "bcx_preset_unsupported": "这套方案需要的渲染器在本机不可用。",
    "bcx_preset_unavailable": "本机不可用",
    "bcx_preset_current": "当前使用 · %1$s",
})

# ---------------------------------------------------------------- screen ----
pref_path = RES / "xml/pref_performance.xml"
pref_src = pref_path.read_text(encoding="utf-8")
if "bcx_preset_category" not in pref_src:
    anchor = '    <PreferenceCategory android:title="@string/bcx_perf_category">'
    if anchor not in pref_src:
        raise SystemExit("pref_performance tier category anchor not found")
    block = """    <PreferenceCategory android:title="@string/bcx_preset_category">
        <Preference
            android:key="bcx_preset_compat"
            android:title="@string/bcx_preset_compat_title"
            android:summary="@string/bcx_preset_compat_summary"
            android:icon="@drawable/bcx_ic_gauge"/>
        <Preference
            android:key="bcx_preset_fps"
            android:title="@string/bcx_preset_fps_title"
            android:summary="@string/bcx_preset_fps_summary"
            android:icon="@drawable/bcx_ic_gauge"/>
        <Preference
            android:key="bcx_preset_legacy"
            android:title="@string/bcx_preset_legacy_title"
            android:summary="@string/bcx_preset_legacy_summary"
            android:icon="@drawable/bcx_ic_tune"/>
        <Preference
            android:key="bcx_preset_modern"
            android:title="@string/bcx_preset_modern_title"
            android:summary="@string/bcx_preset_modern_summary"
            android:icon="@drawable/bcx_ic_layers"/>
        <Preference
            android:key="bcx_preset_driver"
            android:title="@string/bcx_preset_driver_title"
            android:summary="@string/bcx_preset_driver_summary"
            android:icon="@drawable/bcx_ic_tune"/>
    </PreferenceCategory>

"""
    pref_src = pref_src.replace(anchor, block + anchor, 1)
    pref_path.write_text(pref_src, encoding="utf-8")
ET.parse(pref_path)

# ------------------------------------------------------------- java model ----
preset_java = r'''package net.kdt.pojavlaunch.blockcraft;

import android.content.Context;
import android.content.SharedPreferences;

import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.prefs.LauncherPreferences;

import java.util.List;

/**
 * Named combinations of the renderers this APK actually ships.
 *
 * Upstream lists GL4ES, LTW and OSMesa Zink too, but their native libraries are
 * not built into this app, so offering them would only produce a broken entry.
 * What is left - MobileGlues, the Kopper Zink stack and the Turnip driver - is
 * combined here so a new player can pick an outcome instead of a renderer id.
 *
 * A preset only writes values the launcher reads on start up: the instance
 * renderer, its ANGLE flag, the Turnip choice and V-Sync. Memory, resolution
 * and the remaining engine switches are left alone.
 */
public final class BlockCraftRendererPreset {
    public static final int NONE = -1;
    public static final int COMPAT = 0;
    public static final int FPS = 1;
    public static final int MODERN = 2;
    public static final int DRIVER = 3;
    public static final int LEGACY = 4;

    private static final String RENDERER_GLUES = BlockCraftRenderer.DEFAULT_ID;
    private static final String RENDERER_KOPPER = "opengles3_desktopgl_zink_kopper";
    private static final String RENDERER_GL4ES = "opengles2";

    private BlockCraftRendererPreset() {}

    public static int summaryRes(int preset) {
        switch (preset) {
            case COMPAT: return R.string.bcx_preset_compat_summary;
            case FPS: return R.string.bcx_preset_fps_summary;
            case MODERN: return R.string.bcx_preset_modern_summary;
            case DRIVER: return R.string.bcx_preset_driver_summary;
            case LEGACY: return R.string.bcx_preset_legacy_summary;
            default: return 0;
        }
    }

    /** False when the renderer the preset needs is not usable on this device. */
    public static boolean isSupported(Context context, int preset) {
        List<String> renderers = BlockCraftRenderer.compatibleIds(context);
        if (preset == MODERN || preset == DRIVER) return renderers.contains(RENDERER_KOPPER);
        if (preset == LEGACY) return renderers.contains(RENDERER_GL4ES);
        if (preset == COMPAT || preset == FPS) return renderers.contains(RENDERER_GLUES);
        return false;
    }

    /** Applies a preset; returns false when it cannot be honoured on this device. */
    public static boolean apply(Context context, int preset) {
        if (!isSupported(context, preset)) return false;
        SharedPreferences prefs = LauncherPreferences.DEFAULT_PREF;
        if (prefs == null) return false;

        String renderer;
        boolean systemDriver;
        boolean vsync;
        switch (preset) {
            case FPS:
                renderer = RENDERER_GLUES;
                systemDriver = false;
                vsync = false;
                break;
            case MODERN:
                renderer = RENDERER_KOPPER;
                systemDriver = false;
                vsync = true;
                break;
            case DRIVER:
                renderer = RENDERER_KOPPER;
                systemDriver = true;
                vsync = true;
                break;
            case LEGACY:
                renderer = RENDERER_GL4ES;
                systemDriver = false;
                vsync = true;
                break;
            default:
                renderer = RENDERER_GLUES;
                systemDriver = false;
                vsync = true;
                break;
        }

        boolean saved = BlockCraftRenderer.setCurrent(context, renderer)
                & BlockCraftRenderer.setAngleForced(context, false);
        prefs.edit()
                .putBoolean("zinkPreferSystemDriver", systemDriver)
                .putBoolean("force_vsync", vsync)
                .apply();
        LauncherPreferences.loadPreferences(context);
        return saved;
    }

    /** Which preset the current values match, or NONE when they match none. */
    public static int current(Context context) {
        String stored = BlockCraftRenderer.currentId(context);
        String renderer = stored == null ? RENDERER_GLUES : stored;
        if (BlockCraftRenderer.isAngleForced(context)) return NONE;
        boolean systemDriver = LauncherPreferences.PREF_ZINK_PREFER_SYSTEM_DRIVER;
        boolean vsync = LauncherPreferences.PREF_FORCE_VSYNC;
        if (renderer.equals(RENDERER_KOPPER)) {
            return systemDriver ? DRIVER : MODERN;
        }
        if (renderer.equals(RENDERER_GL4ES)) return LEGACY;
        if (renderer.equals(RENDERER_GLUES)) return vsync ? COMPAT : FPS;
        return NONE;
    }
}
'''
preset_path = ROOT / "blockcraft/BlockCraftRendererPreset.java"
preset_path.parent.mkdir(parents=True, exist_ok=True)
preset_path.write_text(preset_java, encoding="utf-8")
for marker in ("BlockCraftRendererPreset", "isSupported", "public static boolean apply",
               "public static int current"):
    if marker not in preset_java:
        raise SystemExit("renderer preset source missing marker: %s" % marker)

# ------------------------------------------------------------- java screen ----
screen = ROOT / "prefs/screens/LauncherPreferencePerformanceFragment.java"
screen_src = screen.read_text(encoding="utf-8")

if "bindPresets" not in screen_src:
    if "import net.kdt.pojavlaunch.blockcraft.BlockCraftRenderer;\n" not in screen_src:
        raise SystemExit("performance screen renderer import not found")
    screen_src = screen_src.replace(
        "import net.kdt.pojavlaunch.blockcraft.BlockCraftRenderer;\n",
        "import net.kdt.pojavlaunch.blockcraft.BlockCraftRenderer;\n"
        "import net.kdt.pojavlaunch.blockcraft.BlockCraftRendererPreset;\n",
        1,
    )

    bind_anchor = "        bindEngine();\n"
    if bind_anchor not in screen_src:
        raise SystemExit("performance screen bindEngine call not found")
    screen_src = screen_src.replace(bind_anchor, "        bindPresets();\n" + bind_anchor, 1)

    state_anchor = "        if (!isAdded()) return;\n"
    if state_anchor not in screen_src:
        raise SystemExit("performance screen refresh guard not found")
    screen_src = screen_src.replace(
        state_anchor,
        state_anchor
        + "        int activePreset = BlockCraftRendererPreset.current(requireContext());\n"
        + "        markPreset(\"bcx_preset_compat\", BlockCraftRendererPreset.COMPAT, activePreset);\n"
        + "        markPreset(\"bcx_preset_fps\", BlockCraftRendererPreset.FPS, activePreset);\n"
        + "        markPreset(\"bcx_preset_legacy\", BlockCraftRendererPreset.LEGACY, activePreset);\n"
        + "        markPreset(\"bcx_preset_modern\", BlockCraftRendererPreset.MODERN, activePreset);\n"
        + "        markPreset(\"bcx_preset_driver\", BlockCraftRendererPreset.DRIVER, activePreset);\n",
        1,
    )

    methods = """
    private void bindPresets() {
        bindPreset("bcx_preset_compat", BlockCraftRendererPreset.COMPAT);
        bindPreset("bcx_preset_fps", BlockCraftRendererPreset.FPS);
        bindPreset("bcx_preset_legacy", BlockCraftRendererPreset.LEGACY);
        bindPreset("bcx_preset_modern", BlockCraftRendererPreset.MODERN);
        bindPreset("bcx_preset_driver", BlockCraftRendererPreset.DRIVER);
    }

    private void bindPreset(String key, int preset) {
        Preference preference = findPreference(key);
        if (preference == null) return;
        preference.setOnPreferenceClickListener(clicked -> {
            Context context = requireContext();
            boolean applied = BlockCraftRendererPreset.apply(context, preset);
            Toast.makeText(context,
                    applied ? R.string.bcx_preset_applied : R.string.bcx_preset_unsupported,
                    Toast.LENGTH_LONG).show();
            refreshState();
            refreshRenderer();
            refreshAngle();
            return true;
        });
    }

    /** Keeps the preset rows honest: unsupported, matching, or just a description. */
    private void markPreset(String key, int preset, int activePreset) {
        Preference preference = findPreference(key);
        if (preference == null) return;
        Context context = requireContext();
        if (!BlockCraftRendererPreset.isSupported(context, preset)) {
            preference.setSummary(R.string.bcx_preset_unavailable);
            return;
        }
        CharSequence summary = getString(BlockCraftRendererPreset.summaryRes(preset));
        if (activePreset == preset) {
            summary = getString(R.string.bcx_preset_current, summary);
        }
        preference.setSummary(summary);
    }

"""
    method_anchor = "    private void bindTier("
    if method_anchor not in screen_src:
        raise SystemExit("performance screen bindTier anchor not found")
    screen_src = screen_src.replace(method_anchor, methods + method_anchor, 1)

for marker in ("bindPresets()", "markPreset(\"bcx_preset_compat\"",
               "markPreset(\"bcx_preset_legacy\"", "bcx_preset_legacy",
               "BlockCraftRendererPreset.apply"):
    if marker not in screen_src:
        raise SystemExit("performance screen missing marker after patch: %s" % marker)
screen.write_text(screen_src, encoding="utf-8")

print("Applied BlockCraft X renderer presets (compat, frame rate, modern GL, system driver).")
