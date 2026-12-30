#!/usr/bin/env python3
"""BlockCraft X engine settings on the performance page.

The mobile GL stack is the usual frame-time bottleneck, so this patch exposes
the engine levers on the same page as the memory presets:

* renderer, chosen from the renderers Tools.getCompatibleRenderers() reports
  for this device and written to the *current instance* (upstream keeps the
  renderer per instance and copies it into Tools.LOCAL_RENDERER at launch);
* V-Sync, big-core affinity, sustained performance and the alternate
  SurfaceView - four global preferences the launcher already reads at start
  up, so nothing new is invented here;
* the resolution scale slider.

Every one of them is read when the game starts, so the page says so. No JVM
argument, GPU driver or game file is modified.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
ROOT = Path("app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
if not RES.is_dir() or not ROOT.is_dir():
    raise SystemExit("Android source tree not found")


def put(relative, source):
    path = RES / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")
    ET.parse(path)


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


def upsert_string(relative, name, value):
    """Replace the string when it already exists, otherwise append it."""
    path = RES / relative
    src = path.read_text(encoding="utf-8")
    pattern = r'(<string\s+name="%s"[^>]*>)[^<]*(</string>)' % name
    if re.search(pattern, src):
        src = re.sub(pattern, lambda m: m.group(1) + value + m.group(2), src, count=1)
    else:
        src = src.replace(
            "</resources>",
            '    <string name="%s">%s</string>\n</resources>' % (name, value),
            1,
        )
    path.write_text(src, encoding="utf-8")
    ET.parse(path)


# ----------------------------------------------------------------- icons ----
ENGINE_ICONS = {
    "bcx_ic_vsync": "M12,4V1L8,5l4,4V6c3.31,0 6,2.69 6,6 0,1.01 -0.25,1.97 -0.7,2.8l1.46,1.46C19.54,15.03 20,13.57 20,12c0,-4.42 -3.58,-8 -8,-8zM12,18c-3.31,0 -6,-2.69 -6,-6 0,-1.01 0.25,-1.97 0.7,-2.8L5.24,7.74C4.46,8.97 4,10.43 4,12c0,4.42 3.58,8 8,8v3l4,-4 -4,-4v3z",
    "bcx_ic_layers": "M11.99,18.54l-7.37,-5.73L3,14.07l9,7 9,-7 -1.63,-1.27 -7.38,5.74zM12,16l7.36,-5.73L21,9l-9,-7 -9,7 1.63,1.27L12,16z",
}
for name, path in ENGINE_ICONS.items():
    put("drawable/%s.xml" % name, """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
 android:width="24dp" android:height="24dp"
 android:viewportWidth="24" android:viewportHeight="24"
 android:tint="#3E8F9B">
 <path android:fillColor="#FFFFFF" android:pathData="%s"/>
</vector>""" % path)

# --------------------------------------------------------------- strings ----
add_strings("values/strings.xml", {
    "bcx_engine_category": "Engine",
    "bcx_engine_renderer_title": "Renderer",
    "bcx_engine_renderer_summary": "%1$s - %2$s",
    "bcx_engine_renderer_summary_default": "%1$s - upstream default",
    "bcx_engine_renderer_default": "Follow upstream default (%1$s)",
    "bcx_engine_renderer_item": "%1$s - %2$s",
    "bcx_engine_renderer_missing": "Not bundled in this build: %1$s.",
    "bcx_engine_renderer_gl_hint": "Mods that lean on modern GL features (Create-family rendering, Flywheel) are better served by Kopper Zink, which reports GL 4.6 through Mesa.",
    "bcx_engine_renderer_applied": "Renderer saved. Re-enter the game to use it.",
    "bcx_engine_renderer_failed": "Could not save the renderer on this instance.",
    "bcx_engine_backend_translation": "GL translated to Vulkan",
    "bcx_engine_backend_vulkan": "Vulkan",
    "bcx_engine_backend_threaded": "threaded GLES",
    "bcx_engine_backend_gl4es": "GL4ES",
    "bcx_engine_turnip_title": "Bundled Turnip driver",
    "bcx_engine_turnip_summary": "Adreno only: off loads the bundled Turnip Vulkan driver, on uses the system one",
    "bcx_engine_angle_title": "Force ANGLE",
    "bcx_engine_angle_summary_on": "On for this instance - applied from the next launch",
    "bcx_engine_angle_summary_off": "Off for this instance - tap to force ANGLE",
    "bcx_engine_vsync_title": "V-Sync",
    "bcx_engine_vsync_summary": "Lock the frame rate to the screen refresh; off removes the cap",
    "bcx_engine_bigcore_title": "Big-core affinity",
    "bcx_engine_bigcore_summary": "Pin the game thread to the fastest core",
    "bcx_engine_sustained_title": "Sustained performance",
    "bcx_engine_sustained_summary": "Ask Android for a steady clock instead of peak bursts",
    "bcx_engine_surface_title": "Alternate surface",
    "bcx_engine_surface_summary": "Draw through SurfaceView and skip a composition layer",
    "bcx_engine_resolution_title": "Resolution scale",
    "bcx_engine_resolution_summary": "Render fewer pixels and let the screen upscale",
})
add_strings("values-zh-rCN/strings.xml", {
    "bcx_engine_category": "引擎",
    "bcx_engine_renderer_title": "渲染器",
    "bcx_engine_renderer_summary": "%1$s · %2$s",
    "bcx_engine_renderer_summary_default": "%1$s · 跟随上游默认",
    "bcx_engine_renderer_default": "跟随上游默认（%1$s）",
    "bcx_engine_renderer_item": "%1$s · %2$s",
    "bcx_engine_renderer_missing": "本构建未内置：%1$s。",
    "bcx_engine_renderer_gl_hint": "依赖较新 GL 特性的模组（机械动力系列渲染、Flywheel）优先试 Kopper Zink，Mesa 会给它报 GL 4.6。",
    "bcx_engine_renderer_applied": "渲染器已保存，重新进入游戏后生效。",
    "bcx_engine_renderer_failed": "无法写入当前实例的渲染器。",
    "bcx_engine_backend_translation": "GL 转译到 Vulkan",
    "bcx_engine_backend_vulkan": "Vulkan",
    "bcx_engine_backend_threaded": "线程化 GLES",
    "bcx_engine_backend_gl4es": "GL4ES",
    "bcx_engine_turnip_title": "内置 Turnip 驱动",
    "bcx_engine_turnip_summary": "仅 Adreno：关闭时加载内置 Turnip Vulkan 驱动，开启时改用系统驱动",
    "bcx_engine_angle_title": "强制 ANGLE",
    "bcx_engine_angle_summary_on": "当前实例已开启 · 下次启动生效",
    "bcx_engine_angle_summary_off": "当前实例未开启 · 点按可强制 ANGLE",
    "bcx_engine_vsync_title": "垂直同步",
    "bcx_engine_vsync_summary": "帧率跟随屏幕刷新；关闭即解除上限",
    "bcx_engine_bigcore_title": "大核绑定",
    "bcx_engine_bigcore_summary": "把游戏线程固定到最高频核心",
    "bcx_engine_sustained_title": "持续性能",
    "bcx_engine_sustained_summary": "向系统申请稳定频率，换取长时间不掉帧",
    "bcx_engine_surface_title": "交替 Surface",
    "bcx_engine_surface_summary": "改用 SurfaceView 绘制，少一层合成",
    "bcx_engine_resolution_title": "分辨率缩放",
    "bcx_engine_resolution_summary": "少渲染像素，再由屏幕放大",
})

# The page is no longer only about memory presets.
upsert_string("values/strings.xml", "bcx_perf_title", "Performance")
upsert_string("values/strings.xml", "bcx_perf_summary",
              "Renderer, resolution, memory and the engine switches that cost frames")
upsert_string("values-zh-rCN/strings.xml", "bcx_perf_title", "性能")
upsert_string("values-zh-rCN/strings.xml", "bcx_perf_summary",
              "渲染器、分辨率、内存，以及真正影响帧率的引擎开关")
upsert_string("values/strings.xml", "bcx_perf_note_summary",
              "Every switch here is read when the game starts, so it applies from the next launch. "
              "The renderer is stored on the current instance. No JVM argument, GPU driver or game file is touched.")
upsert_string("values-zh-rCN/strings.xml", "bcx_perf_note_summary",
              "这里的开关都在游戏启动时读取，因此下次启动才生效；渲染器保存在当前实例上。"
              "不会改动任何 JVM 参数、GPU 驱动或游戏文件。")
upsert_string("values/strings.xml", "bcx_perf_note_title", "When it takes effect")
upsert_string("values-zh-rCN/strings.xml", "bcx_perf_note_title", "什么时候生效")

# ---------------------------------------------------------------- screen ----
pref_path = RES / "xml/pref_performance.xml"
pref_src = pref_path.read_text(encoding="utf-8")
if "bcx_engine_category" not in pref_src:
    if 'xmlns:android="http://schemas.android.com/apk/res/android">' not in pref_src:
        raise SystemExit("pref_performance root anchor not found")
    pref_src = pref_src.replace(
        '<PreferenceScreen xmlns:android="http://schemas.android.com/apk/res/android">',
        '<PreferenceScreen xmlns:android="http://schemas.android.com/apk/res/android"\n'
        '    xmlns:app2="http://schemas.android.com/apk/res-auto">',
        1,
    )
    note_anchor = """    <Preference
        android:key="bcx_profile_note\""""
    if note_anchor not in pref_src:
        raise SystemExit("pref_performance note anchor not found")
    engine_block = """    <PreferenceCategory android:title="@string/bcx_engine_category">
        <Preference
            android:key="bcx_engine_renderer"
            android:title="@string/bcx_engine_renderer_title"
            android:icon="@drawable/ic_setting_engine"/>
        <SwitchPreference
            android:key="zinkPreferSystemDriver"
            android:title="@string/bcx_engine_turnip_title"
            android:summary="@string/bcx_engine_turnip_summary"
            android:defaultValue="false"
            android:icon="@drawable/bcx_ic_layers"/>
        <Preference
            android:key="bcx_engine_angle"
            android:title="@string/bcx_engine_angle_title"
            android:icon="@drawable/bcx_ic_tune"/>
        <SwitchPreference
            android:key="force_vsync"
            android:title="@string/bcx_engine_vsync_title"
            android:summary="@string/bcx_engine_vsync_summary"
            android:defaultValue="false"
            android:icon="@drawable/bcx_ic_vsync"/>
        <SwitchPreference
            android:key="bigCoreAffinity"
            android:title="@string/bcx_engine_bigcore_title"
            android:summary="@string/bcx_engine_bigcore_summary"
            android:defaultValue="false"
            android:icon="@drawable/bcx_ic_tune"/>
        <SwitchPreference
            android:key="sustainedPerformance"
            android:title="@string/bcx_engine_sustained_title"
            android:summary="@string/bcx_engine_sustained_summary"
            android:defaultValue="false"
            android:icon="@drawable/bcx_ic_gauge"/>
        <SwitchPreference
            android:key="alternate_surface"
            android:title="@string/bcx_engine_surface_title"
            android:summary="@string/bcx_engine_surface_summary"
            android:defaultValue="false"
            android:icon="@drawable/bcx_ic_layers"/>
        <net.kdt.pojavlaunch.prefs.CustomSeekBarPreference
            android:key="resolutionRatio"
            android:title="@string/bcx_engine_resolution_title"
            android:summary="@string/bcx_engine_resolution_summary"
            android:icon="@drawable/ic_setting_screen_resolution"
            app2:showSeekBarValue="true"
            app2:selectable="false"
            app2:min="@integer/resolution_seekbar_min"
            app2:seekBarIncrement="@integer/resolution_seekbar_increment"/>
    </PreferenceCategory>

"""
    pref_src = pref_src.replace(note_anchor, engine_block + note_anchor, 1)
    pref_path.write_text(pref_src, encoding="utf-8")
ET.parse(pref_path)

# ------------------------------------------------------------- java model ----
renderer_java = r'''package net.kdt.pojavlaunch.blockcraft;

import android.content.Context;
import android.util.Log;

import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.value.launcherprofiles.LauncherProfiles;
import net.kdt.pojavlaunch.value.launcherprofiles.MinecraftProfile;

import java.util.List;

/**
 * Renderer selection for the current instance.
 *
 * Upstream stores the renderer on the instance and copies it into
 * {@code Tools.LOCAL_RENDERER} on every launch, so a change here only affects
 * the instance the launcher is currently pointing at and takes effect the next
 * time the game starts.
 *
 * Only the renderers {@code Tools.getCompatibleRenderers()} reports are
 * offered - the same device filter the upstream profile editor uses, so an
 * entry that cannot run (no Vulkan, no LTW binary) is never listed.
 */
public final class BlockCraftRenderer {
    /** What upstream falls back to when an instance has no renderer stored. */
    public static final String DEFAULT_ID = "opengles_mobileglues";

    private static final String TAG = "BCXRenderer";

    private BlockCraftRenderer() {}

    public static List<String> compatibleIds(Context context) {
        return Tools.getCompatibleRenderers(context).rendererIds;
    }

    public static String[] compatibleNames(Context context) {
        return Tools.getCompatibleRenderers(context).rendererDisplayNames;
    }

    /** The renderer stored on the current instance, null when it follows the default. */
    public static String currentId(Context context) {
        try {
            LauncherProfiles.load();
            MinecraftProfile profile = LauncherProfiles.getCurrentProfile();
            return profile.pojavRendererName;
        } catch (RuntimeException error) {
            Log.w(TAG, "Could not read the renderer of the current instance", error);
            return null;
        }
    }

    /** Writes the renderer to the current instance; null restores the upstream default. */
    public static boolean setCurrent(Context context, String rendererId) {
        try {
            LauncherProfiles.load();
            MinecraftProfile profile = LauncherProfiles.getCurrentProfile();
            profile.pojavRendererName = rendererId;
            LauncherProfiles.write();
            return true;
        } catch (RuntimeException error) {
            Log.e(TAG, "Could not write the renderer of the current instance", error);
            return false;
        }
    }

    /** Human readable name of a renderer id, as listed by the profile editor. */
    public static String displayName(Context context, String rendererId) {
        if (rendererId == null) return "";
        String[] ids = context.getResources().getStringArray(R.array.renderer_values);
        String[] names = context.getResources().getStringArray(R.array.renderer);
        for (int i = 0; i < ids.length && i < names.length; i++) {
            if (ids[i].equals(rendererId)) return names[i];
        }
        return rendererId;
    }

    /** Short description of the graphics backend behind a renderer id. */
    public static String backendLabel(Context context, String rendererId) {
        int label = R.string.bcx_engine_backend_gl4es;
        if (rendererId != null) {
            if (rendererId.contains("mobileglues")) {
                label = R.string.bcx_engine_backend_translation;
            } else if (rendererId.contains("vulkan") || rendererId.contains("zink")) {
                label = R.string.bcx_engine_backend_vulkan;
            } else if (rendererId.contains("ltw")) {
                label = R.string.bcx_engine_backend_threaded;
            }
        }
        return context.getString(label);
    }

    /** True when the current instance asks upstream to force ANGLE. */
    public static boolean isAngleForced(Context context) {
        try {
            LauncherProfiles.load();
            return LauncherProfiles.getCurrentProfile().useANGLE;
        } catch (RuntimeException error) {
            Log.w(TAG, "Could not read the ANGLE flag of the current instance", error);
            return false;
        }
    }

    /** Writes the per-instance ANGLE flag; upstream reads it on the next launch. */
    public static boolean setAngleForced(Context context, boolean forced) {
        try {
            LauncherProfiles.load();
            MinecraftProfile profile = LauncherProfiles.getCurrentProfile();
            profile.useANGLE = forced;
            LauncherProfiles.write();
            return true;
        } catch (RuntimeException error) {
            Log.e(TAG, "Could not write the ANGLE flag of the current instance", error);
            return false;
        }
    }

    /**
     * Display names of the renderers listed by upstream but not shipped in this
     * APK. The compatible list is built from the native libraries found on the
     * device, so this is exactly "what is in the arrays but missing here".
     */
    public static String unavailableNames(Context context) {
        List<String> compatible = compatibleIds(context);
        String[] ids = context.getResources().getStringArray(R.array.renderer_values);
        String[] names = context.getResources().getStringArray(R.array.renderer);
        StringBuilder missing = new StringBuilder();
        for (int i = 0; i < ids.length && i < names.length; i++) {
            if (compatible.contains(ids[i])) continue;
            if (missing.length() > 0) missing.append(", ");
            missing.append(names[i]);
        }
        return missing.toString();
    }
}
'''
renderer_path = ROOT / "blockcraft/BlockCraftRenderer.java"
renderer_path.parent.mkdir(parents=True, exist_ok=True)
renderer_path.write_text(renderer_java, encoding="utf-8")
for marker in ("BlockCraftRenderer", "DEFAULT_ID", "setCurrent", "backendLabel"):
    if marker not in renderer_java:
        raise SystemExit("renderer source missing marker: %s" % marker)

# ------------------------------------------------------------- java screen ----
screen = ROOT / "prefs/screens/LauncherPreferencePerformanceFragment.java"
screen_src = screen.read_text(encoding="utf-8")

if "BlockCraftRenderer" not in screen_src:
    imports = [
        ("import android.content.Context;\n", "import android.content.SharedPreferences;\n"),
        ("import net.kdt.pojavlaunch.blockcraft.BlockCraftPerformanceProfile;\n",
         "import net.kdt.pojavlaunch.blockcraft.BlockCraftRenderer;\n"
         "import net.kdt.pojavlaunch.prefs.CustomSeekBarPreference;\n"
         "import net.kdt.pojavlaunch.prefs.LauncherPreferences;\n"
         "\n"
         "import java.util.List;\n"),
    ]
    for anchor, addition in imports:
        if anchor not in screen_src:
            raise SystemExit("performance screen import anchor not found: %s" % anchor.strip())
        screen_src = screen_src.replace(anchor, anchor + addition, 1)

    resource_anchor = "        addPreferencesFromResource(R.xml.pref_performance);\n"
    if resource_anchor not in screen_src:
        raise SystemExit("performance screen resource anchor not found")
    screen_src = screen_src.replace(
        resource_anchor,
        resource_anchor + "        seedEngineDefaults();\n",
        1,
    )

    bind_anchor = """        refreshState();
    }

    private void bindTier("""
    if bind_anchor not in screen_src:
        raise SystemExit("performance screen bind anchor not found")
    screen_src = screen_src.replace(
        bind_anchor,
        """        bindEngine();
        refreshState();
    }

    private void bindTier(""",
        1,
    )

    state_anchor = """    private void refreshState() {
        Preference device = findPreference("bcx_device_card");
"""
    if state_anchor not in screen_src:
        raise SystemExit("performance screen refresh anchor not found")
    screen_src = screen_src.replace(
        state_anchor,
        """    private void refreshState() {
        if (!isAdded()) return;
        Preference device = findPreference("bcx_device_card");
""",
        1,
    )

    device_anchor = """            device.setSummary(BlockCraftPerformanceProfile.describeDevice(requireContext())
                    + "\\n" + BlockCraftPerformanceProfile.describeState(requireContext()));
"""
    if device_anchor not in screen_src:
        raise SystemExit("performance screen device summary anchor not found")

    engine_methods = """
    /**
     * The four engine switches are plain global preferences that the launcher
     * reads on start up. Their upstream defaults depend on the device, so seed
     * a missing key with the value that is actually in effect: otherwise the
     * switch would show "off" while the game runs with it on.
     */
    private void seedEngineDefaults() {
        SharedPreferences prefs = getPreferenceManager().getSharedPreferences();
        if (prefs == null) return;
        SharedPreferences.Editor editor = prefs.edit();
        boolean changed = false;
        if (!prefs.contains("force_vsync")) {
            editor.putBoolean("force_vsync", LauncherPreferences.PREF_FORCE_VSYNC);
            changed = true;
        }
        if (!prefs.contains("bigCoreAffinity")) {
            editor.putBoolean("bigCoreAffinity", LauncherPreferences.PREF_BIG_CORE_AFFINITY);
            changed = true;
        }
        if (!prefs.contains("sustainedPerformance")) {
            editor.putBoolean("sustainedPerformance", LauncherPreferences.PREF_SUSTAINED_PERFORMANCE);
            changed = true;
        }
        if (!prefs.contains("alternate_surface")) {
            editor.putBoolean("alternate_surface", LauncherPreferences.PREF_USE_ALTERNATE_SURFACE);
            changed = true;
        }
        if (!prefs.contains("zinkPreferSystemDriver")) {
            editor.putBoolean("zinkPreferSystemDriver", LauncherPreferences.PREF_ZINK_PREFER_SYSTEM_DRIVER);
            changed = true;
        }
        if (changed) editor.apply();
    }

    private void bindEngine() {
        Preference renderer = findPreference("bcx_engine_renderer");
        if (renderer != null) {
            renderer.setOnPreferenceClickListener(clicked -> {
                showRendererDialog();
                return true;
            });
        }
        Preference angle = findPreference("bcx_engine_angle");
        if (angle != null) {
            angle.setOnPreferenceClickListener(clicked -> {
                Context context = requireContext();
                boolean forced = !BlockCraftRenderer.isAngleForced(context);
                boolean saved = BlockCraftRenderer.setAngleForced(context, forced);
                Toast.makeText(context,
                        saved ? R.string.bcx_engine_renderer_applied
                                : R.string.bcx_engine_renderer_failed,
                        Toast.LENGTH_LONG).show();
                refreshAngle();
                return true;
            });
        }
        Preference resolution = findPreference("resolutionRatio");
        if (resolution instanceof CustomSeekBarPreference) {
            CustomSeekBarPreference seekBar = (CustomSeekBarPreference) resolution;
            seekBar.setMaxKeepIncrement(100);
            seekBar.setSuffix("%");
        }
        refreshRenderer();
        refreshAngle();
    }

    /** The ANGLE flag lives on the instance too, so it follows the renderer row. */
    private void refreshAngle() {
        Preference angle = findPreference("bcx_engine_angle");
        if (angle == null) return;
        angle.setSummary(BlockCraftRenderer.isAngleForced(requireContext())
                ? R.string.bcx_engine_angle_summary_on
                : R.string.bcx_engine_angle_summary_off);
    }

    /**
     * Reading the renderer means reading the instance file, so it runs when the
     * page opens and after a change - not on every preference update, which
     * would re-read the file while the resolution slider is dragged.
     */
    private void refreshRenderer() {
        Preference renderer = findPreference("bcx_engine_renderer");
        if (renderer == null) return;
        Context context = requireContext();
        String rendererId = BlockCraftRenderer.currentId(context);
        renderer.setSummary(rendererId == null
                ? getString(R.string.bcx_engine_renderer_summary_default,
                        BlockCraftRenderer.displayName(context, BlockCraftRenderer.DEFAULT_ID))
                : getString(R.string.bcx_engine_renderer_summary,
                        BlockCraftRenderer.displayName(context, rendererId),
                        BlockCraftRenderer.backendLabel(context, rendererId)));
    }

    @Override
    public void onSharedPreferenceChanged(SharedPreferences prefs, String key) {
        super.onSharedPreferenceChanged(prefs, key);
        refreshState();
    }

    /**
     * Explains what this build does not ship and which renderer to try for
     * mods that want modern GL: the compatible list only contains renderers
     * whose native library is present, so two entries deserve an explanation.
     */
    private String rendererDialogMessage(Context context) {
        String hint = getString(R.string.bcx_engine_renderer_gl_hint);
        String missing = BlockCraftRenderer.unavailableNames(context);
        if (missing.isEmpty()) return hint;
        return getString(R.string.bcx_engine_renderer_missing, missing) + "\\n\\n" + hint;
    }

    /**
     * Lists only the renderers this device can actually run, plus one entry
     * that drops the instance value and follows the upstream default.
     */
    private void showRendererDialog() {
        Context context = requireContext();
        List<String> ids = BlockCraftRenderer.compatibleIds(context);
        String[] labels = new String[ids.size() + 1];
        labels[0] = getString(R.string.bcx_engine_renderer_default,
                BlockCraftRenderer.displayName(context, BlockCraftRenderer.DEFAULT_ID));
        String current = BlockCraftRenderer.currentId(context);
        int checked = 0;
        for (int i = 0; i < ids.size(); i++) {
            String id = ids.get(i);
            labels[i + 1] = getString(R.string.bcx_engine_renderer_item,
                    BlockCraftRenderer.displayName(context, id),
                    BlockCraftRenderer.backendLabel(context, id));
            if (id.equals(current)) checked = i + 1;
        }
        new AlertDialog.Builder(context)
                .setTitle(R.string.bcx_engine_renderer_title)
                .setMessage(rendererDialogMessage(context))
                .setSingleChoiceItems(labels, checked, (dialog, which) -> {
                    String chosen = which == 0 ? null : ids.get(which - 1);
                    boolean saved = BlockCraftRenderer.setCurrent(context, chosen);
                    Toast.makeText(context,
                            saved ? R.string.bcx_engine_renderer_applied
                                    : R.string.bcx_engine_renderer_failed,
                            Toast.LENGTH_LONG).show();
                    refreshRenderer();
                    dialog.dismiss();
                })
                .setNegativeButton(android.R.string.cancel, null)
                .show();
    }

"""
    method_anchor = "    private void showCustomAllocationDialog() {\n"
    if method_anchor not in screen_src:
        raise SystemExit("performance screen dialog anchor not found")
    screen_src = screen_src.replace(method_anchor, engine_methods + method_anchor, 1)

for marker in ("showRendererDialog()", "seedEngineDefaults()", "bindEngine()", "refreshRenderer()"):
    if marker not in screen_src:
        raise SystemExit("performance screen missing marker after patch: %s" % marker)
screen.write_text(screen_src, encoding="utf-8")

print("Applied BlockCraft X engine settings (renderer, V-Sync, big cores, sustained, surface, resolution).")
