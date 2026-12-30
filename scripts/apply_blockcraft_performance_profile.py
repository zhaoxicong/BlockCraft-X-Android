#!/usr/bin/env python3
"""BlockCraft X performance profiles.

Adds a small, self-contained feature on top of the visual system:

* a read-only "this device" card (model / SoC / RAM / Android version);
* three reversible presets that only write global preferences the launcher
  already owns: RAM allocation, resolution scale, sustained performance and
  the alternate SurfaceView;
* a one-tap restore of the exact values that were present before applying.

It never touches the per-instance renderer, JVM arguments, GPU drivers or any
game file, and it does not claim a performance win: the presets are
conservative and must be benchmarked on real devices before their defaults are
treated as tuned.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
ROOT = Path("app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
if not RES.is_dir() or not ROOT.is_dir():
    raise SystemExit("Android source tree not found")

ANDROID = "http://schemas.android.com/apk/res/android"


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
PROFILE_ICONS = {
    "bcx_ic_gauge": "M20.38,8.57l-1.23,1.85a8,8 0 0,1 -0.22,7.58H5.07A8,8 0 0,1 15.58,6.85l1.85,-1.23A10,10 0 0,0 3.35,19a2,2 0 0,0 1.72,1h13.85a2,2 0 0,0 1.74,-1 10,10 0 0,0 -0.27,-10.44zM10.59,15.41a2,2 0 0,0 2.83,0l5.66,-8.49 -8.49,5.66a2,2 0 0,0 0,2.83z",
    "bcx_ic_restore": "M13,3c-4.97,0 -9,4.03 -9,9H1l3.89,3.89 0.07,0.14L9,12H6c0,-3.87 3.13,-7 7,-7s7,3.13 7,7 -3.13,7 -7,7c-1.93,0 -3.68,-0.79 -4.94,-2.06l-1.42,1.42C8.27,19.99 10.51,21 13,21c4.97,0 9,-4.03 9,-9s-4.03,-9 -9,-9zM12,8v5l4.28,2.54 0.72,-1.21 -3.5,-2.08V8H12z",
    "bcx_ic_tune": "M3,17v2h6v-2H3zM3,5v2h10V5H3zM13,21v-2h8v-2h-8v-2h-2v6H13zM7,9v2H3v2h4v2h2V9H7zM21,13v-2H11v2H21zM15,9h2V7h4V5h-4V3h-2V9z",
}
for name, path in PROFILE_ICONS.items():
    put("drawable/%s.xml" % name, """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
 android:width="24dp" android:height="24dp"
 android:viewportWidth="24" android:viewportHeight="24"
 android:tint="#3E8F9B">
 <path android:fillColor="#FFFFFF" android:pathData="%s"/>
</vector>""" % path)

put("drawable/bcx_pref_row_static.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#FFFFFFFF" android:endColor="#F5FAFC"/>
 <stroke android:width="1dp" android:color="#E2ECF3"/>
 <corners android:radius="18dp"/>
</shape>""")

# Informational row: same card as a preference row, without the chevron that
# would promise navigation the row does not offer.
put("layout/bcx_preference_row_static.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginTop="4dp"
    android:layout_marginBottom="4dp"
    android:minHeight="56dp"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:background="@drawable/bcx_pref_row_static"
    android:paddingStart="14dp"
    android:paddingEnd="14dp"
    android:paddingTop="10dp"
    android:paddingBottom="10dp">

    <ImageView
        android:id="@android:id/icon"
        android:layout_width="22dp"
        android:layout_height="22dp"
        android:layout_marginEnd="14dp"
        android:scaleType="fitCenter"
        android:importantForAccessibility="no"/>

    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="wrap_content"
        android:layout_weight="1"
        android:orientation="vertical">

        <TextView
            android:id="@android:id/title"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:textColor="#1E2F3E"
            android:textSize="14sp"/>

        <TextView
            android:id="@android:id/summary"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="3dp"
            android:textColor="#6A7D8D"
            android:textSize="11sp"/>
    </LinearLayout>
</LinearLayout>""")

# ---------------------------------------------------------------- screen ----
put("xml/pref_performance.xml", """<?xml version="1.0" encoding="utf-8"?>
<PreferenceScreen xmlns:android="http://schemas.android.com/apk/res/android">

    <net.kdt.pojavlaunch.prefs.BackButtonPreference/>

    <Preference
        android:key="bcx_device_card"
        android:title="@string/bcx_perf_device_title"
        android:icon="@drawable/bcx_ic_gauge"
        android:selectable="false"
        android:layout="@layout/bcx_preference_row_static"/>

    <PreferenceCategory android:title="@string/bcx_perf_category">
        <Preference
            android:key="bcx_profile_safe"
            android:title="@string/bcx_perf_safe_title"
            android:summary="@string/bcx_perf_safe_summary"
            android:icon="@drawable/bcx_ic_gauge"/>
        <Preference
            android:key="bcx_profile_balanced"
            android:title="@string/bcx_perf_balanced_title"
            android:summary="@string/bcx_perf_balanced_summary"
            android:icon="@drawable/bcx_ic_gauge"/>
        <Preference
            android:key="bcx_profile_performance"
            android:title="@string/bcx_perf_performance_title"
            android:summary="@string/bcx_perf_performance_summary"
            android:icon="@drawable/bcx_ic_gauge"/>
        <Preference
            android:key="bcx_profile_extreme"
            android:title="@string/bcx_perf_extreme_title"
            android:summary="@string/bcx_perf_extreme_summary"
            android:icon="@drawable/bcx_ic_gauge"/>
        <Preference
            android:key="bcx_profile_custom"
            android:title="@string/bcx_perf_custom_title"
            android:summary="@string/bcx_perf_custom_hint"
            android:icon="@drawable/bcx_ic_tune"/>
        <Preference
            android:key="bcx_profile_revert"
            android:title="@string/bcx_perf_revert_title"
            android:summary="@string/bcx_perf_revert_summary"
            android:icon="@drawable/bcx_ic_restore"/>
    </PreferenceCategory>

    <Preference
        android:key="bcx_profile_note"
        android:title="@string/bcx_perf_note_title"
        android:summary="@string/bcx_perf_note_summary"
        android:iconSpaceReserved="true"
        android:selectable="false"
        android:layout="@layout/bcx_preference_row_static"/>
</PreferenceScreen>""")

# --------------------------------------------------------------- strings ----
add_strings("values/strings.xml", {
    "bcx_perf_title": "Performance profiles",
    "bcx_perf_summary": "Match memory and resolution to this device, revert anytime",
    "bcx_perf_category": "Profiles",
    "bcx_perf_device_title": "This device",
    "bcx_perf_safe_title": "Conservative",
    "bcx_perf_balanced_title": "Balanced",
    "bcx_perf_performance_title": "Performance",
    "bcx_perf_extreme_title": "High memory",
    "bcx_perf_extreme_summary": "100% resolution - 6 GB RAM - 16 GB devices",
    "bcx_perf_custom_title": "Custom RAM",
    "bcx_perf_custom_hint": "Pick the heap size manually",
    "bcx_perf_custom_dialog_title": "Custom RAM (MB)",
    "bcx_perf_custom_range": "Allowed range: %1$d-%2$d MB",
    "bcx_perf_custom_invalid": "Enter a value between %1$d and %2$d",
    "bcx_perf_custom_applied": "Heap set to %1$d MB",
    "bcx_perf_custom_summary": "%1$d MB - range %2$d-%3$d MB",
    "bcx_perf_revert_title": "Restore original settings",
    "bcx_perf_revert_summary": "Bring back the values from before the profile",
    "bcx_perf_note_title": "What a profile changes",
    "bcx_perf_note_summary": "Only RAM allocation, resolution scale, sustained performance and the alternate surface view. Renderer, JVM arguments, drivers and game files are never touched.",
    "bcx_perf_state_custom": "No profile - custom settings",
    "bcx_perf_state_applied": "Applied %1$s: %2$s",
    "bcx_perf_values": "%1$d MB - %2$d%%",
    "bcx_perf_sustained": " - sustained on",
    "bcx_perf_row_active": "Current - %1$s",
    "bcx_perf_row_recommended": "%1$s - recommended",
    "bcx_perf_applied_toast": "Performance profile applied",
    "bcx_perf_reverted_toast": "Original settings restored",
    "bcx_perf_nothing_toast": "No saved profile to restore",
})
add_strings("values-zh-rCN/strings.xml", {
    "bcx_perf_title": "性能档案",
    "bcx_perf_summary": "按设备内存分档匹配内存与分辨率，可随时还原",
    "bcx_perf_category": "性能档位",
    "bcx_perf_device_title": "这台设备",
    "bcx_perf_safe_title": "保守",
    "bcx_perf_balanced_title": "均衡",
    "bcx_perf_performance_title": "性能",
    "bcx_perf_extreme_title": "大内存",
    "bcx_perf_extreme_summary": "100% 分辨率 · 6 GB 内存 · 面向 16 GB 机型",
    "bcx_perf_custom_title": "自定义内存",
    "bcx_perf_custom_hint": "手动指定分配给游戏的内存",
    "bcx_perf_custom_dialog_title": "自定义内存（MB）",
    "bcx_perf_custom_range": "允许范围：%1$d–%2$d MB",
    "bcx_perf_custom_invalid": "请输入 %1$d–%2$d 之间的数值",
    "bcx_perf_custom_applied": "已设置为 %1$d MB",
    "bcx_perf_custom_summary": "%1$d MB · 范围 %2$d–%3$d MB",
    "bcx_perf_revert_title": "还原原始设置",
    "bcx_perf_revert_summary": "恢复应用档案之前的数值",
    "bcx_perf_note_title": "档案会改动什么",
    "bcx_perf_note_summary": "只调整内存分配、分辨率缩放、持续性能模式与备用表层渲染；不会修改实例渲染器、JVM 参数、驱动或游戏文件。",
    "bcx_perf_state_custom": "未应用档案 · 当前为自定义设置",
    "bcx_perf_state_applied": "已应用 %1$s：%2$s",
    "bcx_perf_values": "%1$d MB · %2$d%%",
    "bcx_perf_sustained": " · 持续性能模式",
    "bcx_perf_row_active": "当前使用 · %1$s",
    "bcx_perf_row_recommended": "%1$s · 设备推荐",
    "bcx_perf_applied_toast": "已应用性能档案",
    "bcx_perf_reverted_toast": "已还原原始设置",
    "bcx_perf_nothing_toast": "没有可还原的档案记录",
})

# Tier copy follows the 8 / 12 / 16 GB device classes.
upsert_string("values/strings.xml", "bcx_perf_safe_summary",
           "75% resolution - 2 GB RAM - devices under 8 GB")
upsert_string("values/strings.xml", "bcx_perf_balanced_summary",
           "85% resolution - 3 GB RAM - 8 GB devices")
upsert_string("values/strings.xml", "bcx_perf_performance_summary",
           "100% resolution - 5 GB RAM - 12 GB devices")
upsert_string("values-zh-rCN/strings.xml", "bcx_perf_safe_summary",
           "75% 分辨率 · 2 GB 内存 · 8 GB 以下机型")
upsert_string("values-zh-rCN/strings.xml", "bcx_perf_balanced_summary",
           "85% 分辨率 · 3 GB 内存 · 面向 8 GB 机型")
upsert_string("values-zh-rCN/strings.xml", "bcx_perf_performance_summary",
           "100% 分辨率 · 5 GB 内存 · 面向 12 GB 机型")

# ------------------------------------------------------------ entry point ----
main_prefs = RES / "xml/pref_main.xml"
main_src = main_prefs.read_text(encoding="utf-8")
if 'android:key="performance_screen_setting"' not in main_src:
    anchor = """        <Preference
            android:key="video_screen_setting\""""
    if anchor not in main_src:
        raise SystemExit("pref_main video entry anchor not found")
    entry = """        <Preference
            android:key="performance_screen_setting"
            android:title="@string/bcx_perf_title"
            android:summary="@string/bcx_perf_summary"
            android:fragment="net.kdt.pojavlaunch.prefs.screens.LauncherPreferencePerformanceFragment"
            android:icon="@drawable/bcx_ic_gauge"/>
"""
    main_src = main_src.replace(anchor, entry + anchor, 1)
    main_prefs.write_text(main_src, encoding="utf-8")
ET.parse(main_prefs)

# ------------------------------------------------------------- java model ----
profile_java = r'''package net.kdt.pojavlaunch.blockcraft;

import static net.kdt.pojavlaunch.Architecture.is32BitsDevice;

import android.content.Context;
import android.content.SharedPreferences;
import android.os.Build;

import androidx.preference.PreferenceManager;

import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.prefs.LauncherPreferences;

import java.util.Locale;

/**
 * Device-aware, reversible performance presets.
 *
 * The presets only write global preferences the launcher already owns (RAM
 * allocation, resolution scale, sustained performance, alternate surface).
 * The previous values are backed up before the first write, so
 * {@link #revert(Context)} restores the exact previous state. Per-instance
 * renderer choice, JVM arguments, GPU drivers and game files are never
 * modified.
 */
public final class BlockCraftPerformanceProfile {
    public static final int NONE = 0;
    public static final int SAFE = 1;
    public static final int BALANCED = 2;
    public static final int PERFORMANCE = 3;
    public static final int EXTREME = 4;

    public static final String KEY_PROFILE = "bcx_performance_profile";

    private static final String BACKUP_PREFIX = "bcx_performance_backup_";
    private static final String KEY_BACKUP_VALID = "bcx_performance_backup_valid";
    private static final String KEY_ALLOCATION = "allocation";
    private static final String KEY_RESOLUTION = "resolutionRatio";
    private static final String KEY_SUSTAINED = "sustainedPerformance";
    private static final String KEY_ALTERNATE_SURFACE = "alternate_surface";
    private static final String[] BACKED_UP_KEYS = {
            KEY_ALLOCATION, KEY_RESOLUTION, KEY_SUSTAINED, KEY_ALTERNATE_SURFACE
    };

    private BlockCraftPerformanceProfile() {}

    private static SharedPreferences preferences(Context context) {
        SharedPreferences prefs = LauncherPreferences.DEFAULT_PREF;
        return prefs != null ? prefs : PreferenceManager.getDefaultSharedPreferences(context);
    }

    public static int current(Context context) {
        return preferences(context).getInt(KEY_PROFILE, NONE);
    }

    public static String tierTitle(Context context, int tier) {
        switch (tier) {
            case SAFE:
                return context.getString(R.string.bcx_perf_safe_title);
            case BALANCED:
                return context.getString(R.string.bcx_perf_balanced_title);
            case PERFORMANCE:
                return context.getString(R.string.bcx_perf_performance_title);
            case EXTREME:
                return context.getString(R.string.bcx_perf_extreme_title);
            default:
                return "";
        }
    }

    /**
     * Recommendation in device-RAM classes: 8 / 12 / 16 GB. Android reports
     * less than the nominal capacity, so the class thresholds sit clearly
     * below 8/12/16 (7 GB, 10 GB, 13 GB) instead of at the exact values:
     * otherwise a nominal 12 GB phone reporting 11.2 GB would drop a class.
     * 32-bit runtimes stay on the safe tier: their heap address space is the
     * real limit, not the installed RAM.
     */
    public static int recommended(Context context) {
        if (is32BitsDevice()) return SAFE;
        int ram = Tools.getTotalDeviceMemory(context);
        if (ram >= 13312) return EXTREME;
        if (ram >= 10240) return PERFORMANCE;
        if (ram >= 7000) return BALANCED;
        return SAFE;
    }

    public static String describeDevice(Context context) {
        int ram = Tools.getTotalDeviceMemory(context);
        return String.format(Locale.ROOT, "%s %s - %s - %d GB - Android %d",
                clean(Build.MANUFACTURER), clean(Build.MODEL), clean(Build.HARDWARE),
                Math.round(ram / 1024f), Build.VERSION.SDK_INT);
    }

    public static String describeState(Context context) {
        int profile = current(context);
        if (profile == NONE) {
            return context.getString(R.string.bcx_perf_state_custom);
        }
        SharedPreferences prefs = preferences(context);
        int allocation = prefs.getInt(KEY_ALLOCATION, LauncherPreferences.PREF_RAM_ALLOCATION);
        int resolution = prefs.getInt(KEY_RESOLUTION,
                Math.round(LauncherPreferences.PREF_SCALE_FACTOR * 100f));
        String values = context.getString(R.string.bcx_perf_values, allocation, resolution);
        if (prefs.getBoolean(KEY_SUSTAINED, false)) {
            values += context.getString(R.string.bcx_perf_sustained);
        }
        return context.getString(R.string.bcx_perf_state_applied,
                tierTitle(context, profile), values);
    }

    public static void apply(Context context, int tier) {
        if (tier < SAFE || tier > EXTREME) return;
        SharedPreferences prefs = preferences(context);
        SharedPreferences.Editor editor = prefs.edit();
        backupIfNeeded(prefs, editor);

        int allocation;
        int resolution;
        boolean sustained;
        boolean alternateSurface;
        switch (tier) {
            case SAFE:
                allocation = 2048;
                resolution = 75;
                sustained = false;
                alternateSurface = false;
                break;
            case BALANCED:
                allocation = 3072;
                resolution = 85;
                sustained = true;
                alternateSurface = true;
                break;
            case PERFORMANCE:
                allocation = 5120;
                resolution = 100;
                sustained = true;
                alternateSurface = true;
                break;
            default:
                allocation = 6144;
                resolution = 100;
                sustained = true;
                alternateSurface = true;
                break;
        }

        editor.putInt(KEY_ALLOCATION, clampAllocation(context, allocation));
        editor.putInt(KEY_RESOLUTION, clampResolution(context, resolution));
        editor.putBoolean(KEY_SUSTAINED, sustained);
        editor.putBoolean(KEY_ALTERNATE_SURFACE, alternateSurface);
        editor.putInt(KEY_PROFILE, tier);
        editor.apply();
        LauncherPreferences.loadPreferences(context);
    }

    /** Stores the pre-profile values once, so a single restore covers both presets and custom heaps. */
    private static void backupIfNeeded(SharedPreferences prefs, SharedPreferences.Editor editor) {
        if (prefs.getBoolean(KEY_BACKUP_VALID, false)) return;
        editor.putInt(BACKUP_PREFIX + KEY_ALLOCATION, LauncherPreferences.PREF_RAM_ALLOCATION);
        editor.putInt(BACKUP_PREFIX + KEY_RESOLUTION,
                Math.round(LauncherPreferences.PREF_SCALE_FACTOR * 100f));
        editor.putBoolean(BACKUP_PREFIX + KEY_SUSTAINED,
                LauncherPreferences.PREF_SUSTAINED_PERFORMANCE);
        editor.putBoolean(BACKUP_PREFIX + KEY_ALTERNATE_SURFACE,
                LauncherPreferences.PREF_USE_ALTERNATE_SURFACE);
        editor.putBoolean(KEY_BACKUP_VALID, true);
    }

    public static boolean revert(Context context) {
        SharedPreferences prefs = preferences(context);
        if (!prefs.getBoolean(KEY_BACKUP_VALID, false)) return false;
        SharedPreferences.Editor editor = prefs.edit();
        editor.putInt(KEY_ALLOCATION,
                prefs.getInt(BACKUP_PREFIX + KEY_ALLOCATION, LauncherPreferences.PREF_RAM_ALLOCATION));
        editor.putInt(KEY_RESOLUTION, prefs.getInt(BACKUP_PREFIX + KEY_RESOLUTION, 100));
        editor.putBoolean(KEY_SUSTAINED,
                prefs.getBoolean(BACKUP_PREFIX + KEY_SUSTAINED, false));
        editor.putBoolean(KEY_ALTERNATE_SURFACE,
                prefs.getBoolean(BACKUP_PREFIX + KEY_ALTERNATE_SURFACE, true));
        for (String key : BACKED_UP_KEYS) {
            editor.remove(BACKUP_PREFIX + key);
        }
        editor.remove(KEY_BACKUP_VALID);
        editor.putInt(KEY_PROFILE, NONE);
        editor.apply();
        LauncherPreferences.loadPreferences(context);
        return true;
    }

    /** Same headroom rule the Java runtime screen uses for its slider maximum. */
    private static int maxAllocation(Context context) {
        int deviceRam = Tools.getTotalDeviceMemory(context);
        if (is32BitsDevice() || deviceRam < 2048) return Math.min(1024, deviceRam);
        return deviceRam - (deviceRam < 3064 ? 800 : 1024);
    }

    public static int allocationMin(Context context) {
        return context.getResources().getInteger(R.integer.memory_seekbar_min);
    }

    /** Highest heap this device is allowed to expose, aligned to the slider step. */
    public static int allocationMax(Context context) {
        int min = allocationMin(context);
        int increment = context.getResources().getInteger(R.integer.memory_seekbar_increment);
        int deviceRam = Tools.getTotalDeviceMemory(context);
        // Keep the upstream headroom rule, leave Android at least half a
        // gigabyte, and hand the game at most half of the RAM once the device
        // is 8 GB class or better (a third below that).
        int share = deviceRam >= 7000 ? 2 : 3;
        int max = Math.max(min, Math.min(
                Math.min(maxAllocation(context), deviceRam - 512), deviceRam / share));
        return (max / increment) * increment;
    }

    public static int currentAllocation(Context context) {
        return preferences(context).getInt(KEY_ALLOCATION, LauncherPreferences.PREF_RAM_ALLOCATION);
    }

    /** Applies a user-typed heap size, clamped to the device range. */
    public static int setCustomAllocation(Context context, int megabytes) {
        SharedPreferences prefs = preferences(context);
        SharedPreferences.Editor editor = prefs.edit();
        backupIfNeeded(prefs, editor);
        int applied = clampAllocation(context, megabytes);
        editor.putInt(KEY_ALLOCATION, applied);
        editor.putInt(KEY_PROFILE, NONE);
        editor.apply();
        LauncherPreferences.loadPreferences(context);
        return applied;
    }

    private static int clampAllocation(Context context, int value) {
        int min = allocationMin(context);
        int increment = context.getResources().getInteger(R.integer.memory_seekbar_increment);
        int clamped = Math.max(min, Math.min(value, allocationMax(context)));
        return (clamped / increment) * increment;
    }

    private static int clampResolution(Context context, int value) {
        int min = context.getResources().getInteger(R.integer.resolution_seekbar_min);
        int increment = context.getResources().getInteger(R.integer.resolution_seekbar_increment);
        int clamped = Math.max(min, Math.min(value, 100));
        return (clamped / increment) * increment;
    }

    private static String clean(String value) {
        return value == null || value.trim().isEmpty() ? "unknown" : value.trim();
    }
}
'''
profile_path = ROOT / "blockcraft/BlockCraftPerformanceProfile.java"
profile_path.parent.mkdir(parents=True, exist_ok=True)
profile_path.write_text(profile_java, encoding="utf-8")
for marker in ("BlockCraftPerformanceProfile", "KEY_PROFILE", "is32BitsDevice", "revert("):
    if marker not in profile_java:
        raise SystemExit("performance profile source missing marker: %s" % marker)

# --------------------------------------------------------------- java screen ----
screen_java = r'''package net.kdt.pojavlaunch.prefs.screens;

import android.content.Context;
import android.os.Bundle;
import android.text.InputType;
import android.widget.EditText;
import android.widget.Toast;

import androidx.annotation.Nullable;
import androidx.appcompat.app.AlertDialog;
import androidx.preference.Preference;

import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.blockcraft.BlockCraftPerformanceProfile;

/**
 * Settings entry for the device performance profiles. Applying a profile only
 * writes the four global preferences owned by BlockCraftPerformanceProfile, and
 * the restore row puts the previous values back.
 */
public class LauncherPreferencePerformanceFragment extends LauncherPreferenceFragment {

    @Override
    public void onCreatePreferences(@Nullable Bundle savedInstanceState, String rootKey) {
        addPreferencesFromResource(R.xml.pref_performance);
        bindTier("bcx_profile_safe", BlockCraftPerformanceProfile.SAFE);
        bindTier("bcx_profile_balanced", BlockCraftPerformanceProfile.BALANCED);
        bindTier("bcx_profile_performance", BlockCraftPerformanceProfile.PERFORMANCE);
        bindTier("bcx_profile_extreme", BlockCraftPerformanceProfile.EXTREME);
        Preference custom = findPreference("bcx_profile_custom");
        if (custom != null) {
            custom.setOnPreferenceClickListener(clicked -> {
                showCustomAllocationDialog();
                return true;
            });
        }
        Preference revert = findPreference("bcx_profile_revert");
        if (revert != null) {
            revert.setOnPreferenceClickListener(clicked -> {
                boolean reverted = BlockCraftPerformanceProfile.revert(requireContext());
                Toast.makeText(requireContext(),
                        reverted ? R.string.bcx_perf_reverted_toast
                                : R.string.bcx_perf_nothing_toast,
                        Toast.LENGTH_SHORT).show();
                refreshState();
                return true;
            });
        }
        refreshState();
    }

    private void bindTier(String key, int tier) {
        Preference preference = findPreference(key);
        if (preference == null) return;
        preference.setOnPreferenceClickListener(clicked -> {
            BlockCraftPerformanceProfile.apply(requireContext(), tier);
            Toast.makeText(requireContext(), R.string.bcx_perf_applied_toast,
                    Toast.LENGTH_SHORT).show();
            refreshState();
            return true;
        });
    }

    private void refreshState() {
        Preference device = findPreference("bcx_device_card");
        if (device != null) {
            device.setSummary(BlockCraftPerformanceProfile.describeDevice(requireContext())
                    + "\n" + BlockCraftPerformanceProfile.describeState(requireContext()));
        }
        int active = BlockCraftPerformanceProfile.current(requireContext());
        int recommendedProfile = BlockCraftPerformanceProfile.recommended(requireContext());
        markTier("bcx_profile_safe", BlockCraftPerformanceProfile.SAFE,
                R.string.bcx_perf_safe_summary, active, recommendedProfile);
        markTier("bcx_profile_balanced", BlockCraftPerformanceProfile.BALANCED,
                R.string.bcx_perf_balanced_summary, active, recommendedProfile);
        markTier("bcx_profile_performance", BlockCraftPerformanceProfile.PERFORMANCE,
                R.string.bcx_perf_performance_summary, active, recommendedProfile);
        markTier("bcx_profile_extreme", BlockCraftPerformanceProfile.EXTREME,
                R.string.bcx_perf_extreme_summary, active, recommendedProfile);
        Preference custom = findPreference("bcx_profile_custom");
        if (custom != null) {
            Context context = requireContext();
            custom.setSummary(getString(R.string.bcx_perf_custom_summary,
                    BlockCraftPerformanceProfile.currentAllocation(context),
                    BlockCraftPerformanceProfile.allocationMin(context),
                    BlockCraftPerformanceProfile.allocationMax(context)));
        }
    }

    private void showCustomAllocationDialog() {
        Context context = requireContext();
        int min = BlockCraftPerformanceProfile.allocationMin(context);
        int max = BlockCraftPerformanceProfile.allocationMax(context);
        EditText input = new EditText(context);
        input.setInputType(InputType.TYPE_CLASS_NUMBER);
        input.setSingleLine(true);
        input.setText(String.valueOf(BlockCraftPerformanceProfile.currentAllocation(context)));
        input.setSelection(input.getText().length());
        new AlertDialog.Builder(context)
                .setTitle(R.string.bcx_perf_custom_dialog_title)
                .setMessage(getString(R.string.bcx_perf_custom_range, min, max))
                .setView(input)
                .setNegativeButton(android.R.string.cancel, null)
                .setPositiveButton(android.R.string.ok, (dialog, which) -> {
                    int value;
                    try {
                        value = Integer.parseInt(input.getText().toString().trim());
                    } catch (NumberFormatException error) {
                        Toast.makeText(context,
                                getString(R.string.bcx_perf_custom_invalid, min, max),
                                Toast.LENGTH_SHORT).show();
                        return;
                    }
                    if (value < min || value > max) {
                        Toast.makeText(context,
                                getString(R.string.bcx_perf_custom_invalid, min, max),
                                Toast.LENGTH_SHORT).show();
                        return;
                    }
                    int applied = BlockCraftPerformanceProfile.setCustomAllocation(context, value);
                    Toast.makeText(context,
                            getString(R.string.bcx_perf_custom_applied, applied),
                            Toast.LENGTH_SHORT).show();
                    refreshState();
                })
                .show();
    }

    private void markTier(String key, int tier, int summaryRes, int active, int recommendedProfile) {
        Preference preference = findPreference(key);
        if (preference == null) return;
        CharSequence summary = getString(summaryRes);
        if (tier == active) {
            summary = getString(R.string.bcx_perf_row_active, summary);
        } else if (tier == recommendedProfile) {
            summary = getString(R.string.bcx_perf_row_recommended, summary);
        }
        preference.setSummary(summary);
    }
}
'''
screen_path = ROOT / "prefs/screens/LauncherPreferencePerformanceFragment.java"
screen_path.write_text(screen_java, encoding="utf-8")
for marker in ("LauncherPreferencePerformanceFragment", "R.xml.pref_performance",
               "bindTier", "refreshState"):
    if marker not in screen_java:
        raise SystemExit("performance screen source missing marker: %s" % marker)

print("Applied BlockCraft X performance profiles (device card, three reversible presets, restore).")
