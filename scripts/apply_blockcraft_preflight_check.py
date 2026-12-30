#!/usr/bin/env python3
"""BlockCraft X pre-flight checks for the play button.

A launch that dies after the JVM starts costs the user a full game start and
produces a log they cannot read. This patch runs three cheap checks when the
play button is pressed and, only if something is off, shows one dialog that
lists the findings and offers a shortcut to the matching fix:

* storage access (all-files access on 11+, the legacy runtime grant below it);
* at least one Java runtime installed;
* free device memory against the configured heap.

Nothing here is expensive: no EGL context is created, no game file is walked,
and the launch is never blocked - dismissing or choosing "launch anyway" runs
the exact upstream code path. The dialog and strings are translated in English
and Simplified Chinese.
"""
from pathlib import Path
import re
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
    "bcx_preflight_title": "Before you launch",
    "bcx_preflight_storage": "Storage access is off. Allow all-files access so the game can use the shared folder.",
    "bcx_preflight_runtime": "No Java runtime is installed, so the game cannot start.",
    "bcx_preflight_memory": "Only %1$d MB of RAM is free, but %2$d MB is reserved for the game heap.",
    "bcx_preflight_fix": "Fix it",
    "bcx_preflight_launch_anyway": "Launch anyway",
})
add_strings("values-zh-rCN/strings.xml", {
    "bcx_preflight_title": "启动前检查",
    "bcx_preflight_storage": "存储权限未开启：需要「所有文件访问」才能读写共享游戏目录。",
    "bcx_preflight_runtime": "尚未安装 Java 运行库，游戏无法启动。",
    "bcx_preflight_memory": "当前仅剩 %1$d MB 运行内存，但为游戏预留了 %2$d MB。",
    "bcx_preflight_fix": "去修复",
    "bcx_preflight_launch_anyway": "仍然启动",
})

# ------------------------------------------------------------- java model ----
preflight_java = r'''package net.kdt.pojavlaunch.blockcraft;

import android.Manifest;
import android.app.Activity;
import android.content.Context;
import android.content.Intent;
import android.content.pm.PackageManager;
import android.net.Uri;
import android.os.Build;
import android.os.Environment;
import android.provider.Settings;
import android.util.Log;

import androidx.appcompat.app.AlertDialog;
import androidx.core.app.ActivityCompat;
import androidx.core.content.ContextCompat;
import androidx.fragment.app.Fragment;
import androidx.fragment.app.FragmentActivity;

import net.kdt.pojavlaunch.LauncherActivity;
import net.kdt.pojavlaunch.R;
import net.kdt.pojavlaunch.Tools;
import net.kdt.pojavlaunch.multirt.MultiRTUtils;
import net.kdt.pojavlaunch.prefs.LauncherPreferences;
import net.kdt.pojavlaunch.prefs.screens.LauncherPreferenceJavaFragment;
import net.kdt.pojavlaunch.prefs.screens.LauncherPreferencePerformanceFragment;

/**
 * Cheap checks that run when the play button is pressed.
 *
 * They look for the three failures that cost the user a full game start:
 * missing storage access, no installed Java runtime and less free RAM than the
 * configured heap. No GL probing happens here on purpose - {@code GLInfoUtils}
 * would create an EGL context - and no game file is scanned.
 *
 * A finding never blocks the launch: the dialog lists it and the negative
 * button runs the untouched upstream launch path.
 */
public final class BlockCraftPreflight {
    public static final int STORAGE = 1;
    public static final int RUNTIME = 2;
    public static final int MEMORY = 4;

    private static final String TAG = "BCXPreflight";
    private static final int REQUEST_STORAGE = 4711;
    /**
     * Android's availMem leaves out reclaimable cache, so a modest shortfall is
     * normal and the launcher's own dialog right before the JVM starts already
     * covers it. Only report a heap the system clearly cannot honour, so the
     * check stays quiet on healthy launches.
     */
    private static final int MEMORY_SHORTFALL_PERCENT = 60;

    private BlockCraftPreflight() {}

    /** Returns the {@code STORAGE/RUNTIME/MEMORY} bitmask, 0 when all is well. */
    public static int scan(Context context) {
        int issues = 0;
        if (!hasStorageAccess(context)) issues |= STORAGE;
        if (!hasJavaRuntime()) issues |= RUNTIME;
        if (isMemoryTight(context)) issues |= MEMORY;
        return issues;
    }

    /** Runs {@code proceed} directly, or after a dialog that explains what is off. */
    public static void confirm(Fragment fragment, Runnable proceed) {
        Context context = fragment.getContext();
        if (context == null) {
            proceed.run();
            return;
        }
        int issues = scan(context);
        if (issues == 0) {
            proceed.run();
            return;
        }
        new AlertDialog.Builder(context)
                .setTitle(R.string.bcx_preflight_title)
                .setMessage(describe(context, issues))
                .setPositiveButton(R.string.bcx_preflight_fix,
                        (dialog, which) -> openFix(fragment, issues))
                .setNegativeButton(R.string.bcx_preflight_launch_anyway,
                        (dialog, which) -> proceed.run())
                .show();
    }

    private static boolean hasStorageAccess(Context context) {
        if (Build.VERSION.SDK_INT >= 30) return Environment.isExternalStorageManager();
        // WRITE_EXTERNAL_STORAGE is capped at API 28 in the manifest; API 29
        // runs scoped but still reaches the shared folder, so it needs no check.
        if (Build.VERSION.SDK_INT >= 23 && Build.VERSION.SDK_INT < 29) {
            return ContextCompat.checkSelfPermission(context,
                    Manifest.permission.WRITE_EXTERNAL_STORAGE) == PackageManager.PERMISSION_GRANTED;
        }
        return true;
    }

    private static boolean hasJavaRuntime() {
        try {
            return !MultiRTUtils.getInstalledRuntimes().isEmpty();
        } catch (Exception error) {
            Log.w(TAG, "Could not list installed Java runtimes", error);
            return false;
        }
    }

    private static boolean isMemoryTight(Context context) {
        int allocation = LauncherPreferences.PREF_RAM_ALLOCATION;
        if (allocation <= 0) return false;
        int free = Tools.getFreeDeviceMemory(context);
        return free * 100 < allocation * MEMORY_SHORTFALL_PERCENT;
    }

    private static String describe(Context context, int issues) {
        StringBuilder message = new StringBuilder();
        if ((issues & STORAGE) != 0) {
            appendLine(message, context.getString(R.string.bcx_preflight_storage));
        }
        if ((issues & RUNTIME) != 0) {
            appendLine(message, context.getString(R.string.bcx_preflight_runtime));
        }
        if ((issues & MEMORY) != 0) {
            appendLine(message, context.getString(R.string.bcx_preflight_memory,
                    Tools.getFreeDeviceMemory(context), LauncherPreferences.PREF_RAM_ALLOCATION));
        }
        return message.toString();
    }

    private static void appendLine(StringBuilder message, String line) {
        if (message.length() > 0) message.append("\n\n");
        message.append("\u2022 ").append(line);
    }

    /** Sends the user to the single screen that can fix the most urgent finding. */
    private static void openFix(Fragment fragment, int issues) {
        Activity activity = fragment.getActivity();
        if (activity == null) return;
        if ((issues & STORAGE) != 0) {
            openStorageFix(activity);
            return;
        }
        if (!(activity instanceof FragmentActivity)) {
            openAppSettings(activity);
            return;
        }
        Class<? extends Fragment> screen = (issues & RUNTIME) != 0
                ? LauncherPreferenceJavaFragment.class
                : LauncherPreferencePerformanceFragment.class;
        Tools.swapFragment((FragmentActivity) activity, screen,
                LauncherActivity.SETTING_FRAGMENT_TAG, null);
    }

    private static void openStorageFix(Activity activity) {
        if (Build.VERSION.SDK_INT >= 30) {
            try {
                activity.startActivity(new Intent(Settings.ACTION_MANAGE_APP_ALL_FILES_ACCESS_PERMISSION,
                        Uri.parse("package:" + activity.getPackageName())));
                return;
            } catch (Exception first) {
                Log.w(TAG, "No per-app all-files page", first);
            }
            try {
                activity.startActivity(new Intent(Settings.ACTION_MANAGE_ALL_FILES_ACCESS_PERMISSION));
                return;
            } catch (Exception second) {
                Log.w(TAG, "No all-files page", second);
            }
        } else if (Build.VERSION.SDK_INT >= 23) {
            ActivityCompat.requestPermissions(activity, new String[]{
                    Manifest.permission.WRITE_EXTERNAL_STORAGE,
                    Manifest.permission.READ_EXTERNAL_STORAGE}, REQUEST_STORAGE);
            return;
        }
        openAppSettings(activity);
    }

    private static void openAppSettings(Activity activity) {
        try {
            activity.startActivity(new Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS,
                    Uri.parse("package:" + activity.getPackageName())));
        } catch (Exception error) {
            Log.w(TAG, "No app settings page", error);
        }
    }
}
'''
preflight_path = ROOT / "blockcraft/BlockCraftPreflight.java"
preflight_path.parent.mkdir(parents=True, exist_ok=True)
preflight_path.write_text(preflight_java, encoding="utf-8")
for marker in ("BlockCraftPreflight", "public static int scan(", "MEMORY_SHORTFALL_PERCENT",
               "LauncherPreferencePerformanceFragment", "openStorageFix"):
    if marker not in preflight_java:
        raise SystemExit("pre-flight source missing marker: %s" % marker)

# ------------------------------------------------------------ play button ----
main_menu = ROOT / "fragments/MainMenuFragment.java"
menu_src = main_menu.read_text(encoding="utf-8")

IMPORT_ANCHOR = "import net.kdt.pojavlaunch.Tools;\n"
if "BlockCraftPreflight" not in menu_src:
    if IMPORT_ANCHOR not in menu_src:
        raise SystemExit("MainMenuFragment import anchor not found")
    menu_src = menu_src.replace(
        IMPORT_ANCHOR,
        IMPORT_ANCHOR + "import net.kdt.pojavlaunch.blockcraft.BlockCraftPreflight;\n",
        1,
    )

PLAY_ANCHOR = """        mPlayButton.setOnClickListener(v -> {
            if (Tools.hasMods("sodium") && !(LauncherPreferences.DEFAULT_PREF.getBoolean("sodium_override", false))) {
                AlertDialog sodiumWarningDialog = new AlertDialog.Builder(requireContext())
                        .setTitle(R.string.sodium_warning_title)
                        .setMessage(R.string.sodium_warning_message)
                        .setNeutralButton(R.string.delete_sodium, (d,w)-> {
                            Tools.deleteSodiumMods();
                            ExtraCore.setValue(ExtraConstants.LAUNCH_GAME, true);
                        })
                        .create();
                sodiumWarningDialog.show();
            } else ExtraCore.setValue(ExtraConstants.LAUNCH_GAME, true);
        });
"""
PLAY_REPLACEMENT = """        mPlayButton.setOnClickListener(v -> {
            if (Tools.hasMods("sodium") && !(LauncherPreferences.DEFAULT_PREF.getBoolean("sodium_override", false))) {
                AlertDialog sodiumWarningDialog = new AlertDialog.Builder(requireContext())
                        .setTitle(R.string.sodium_warning_title)
                        .setMessage(R.string.sodium_warning_message)
                        .setNeutralButton(R.string.delete_sodium, (d,w)-> {
                            Tools.deleteSodiumMods();
                            launchWithPreflight();
                        })
                        .create();
                sodiumWarningDialog.show();
            } else launchWithPreflight();
        });
"""
if "launchWithPreflight" not in menu_src:
    if PLAY_ANCHOR not in menu_src:
        raise SystemExit("MainMenuFragment play button anchor not found")
    menu_src = menu_src.replace(PLAY_ANCHOR, PLAY_REPLACEMENT, 1)

HELPER_ANCHOR = "    private File getCurrentProfileDirectory() {\n"
HELPER = """    /**
     * Play button funnel: the pre-flight checks run first, but they never hold
     * the launch back - they only turn a silent failure into a dialog with a
     * shortcut to the screen that fixes it.
     */
    private void launchWithPreflight() {
        BlockCraftPreflight.confirm(this, () -> ExtraCore.setValue(ExtraConstants.LAUNCH_GAME, true));
    }

"""
if "BlockCraftPreflight.confirm(this" not in menu_src:
    if HELPER_ANCHOR not in menu_src:
        raise SystemExit("MainMenuFragment profile directory anchor not found")
    menu_src = menu_src.replace(HELPER_ANCHOR, HELPER + HELPER_ANCHOR, 1)

for marker in ("launchWithPreflight()", "BlockCraftPreflight.confirm(this"):
    if marker not in menu_src:
        raise SystemExit("MainMenuFragment missing marker after patch: %s" % marker)
if "ExtraCore.setValue(ExtraConstants.LAUNCH_GAME, true);" in menu_src.split("mPlayButton.setOnClickListener")[1].split("mShareLogsButton")[0]:
    raise SystemExit("MainMenuFragment still launches the game without the pre-flight checks")
main_menu.write_text(menu_src, encoding="utf-8")

print("Applied BlockCraft X pre-flight checks (storage, Java runtime, free RAM) to the play button.")
