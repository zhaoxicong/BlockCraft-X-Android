#!/usr/bin/env python3
"""Apply BlockCraft X product identity to the checked-out Amethyst source."""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

root = Path("app_pojavlauncher/src/main")
gradle = Path("app_pojavlauncher/build.gradle")
strings = root / "res/values/strings.xml"
if not gradle.is_file() or not strings.is_file():
    raise SystemExit("Expected Amethyst Android source files were not found")

g = gradle.read_text(encoding="utf-8")
replacements = {
    'applicationId "org.angelauramc.amethyst"': 'applicationId "com.blockcraftx.launcher"',
    'resValue "string", "app_name", "Amethyst (Debug)"': 'resValue "string", "app_name", "BlockCraft X (Debug)"',
    'resValue "string", "app_short_name", "Amethyst (Debug)"': 'resValue "string", "app_short_name", "BlockCraft X"',
    "resValue 'string', 'application_package', 'org.angelauramc.amethyst.debug'": "resValue 'string', 'application_package', 'com.blockcraftx.launcher.debug'",
    "resValue 'string', 'storageProviderAuthorities', 'org.angelauramc.amethyst.scoped.gamefolder.debug'": "resValue 'string', 'storageProviderAuthorities', 'com.blockcraftx.launcher.scoped.gamefolder.debug'",
    "resValue 'string', 'shareProviderAuthority', 'org.angelauramc.amethyst.scoped.controlfolder.debug'": "resValue 'string', 'shareProviderAuthority', 'com.blockcraftx.launcher.scoped.controlfolder.debug'",
    'resValue "string", "app_name", "Amethyst"': 'resValue "string", "app_name", "BlockCraft X"',
    'resValue "string", "app_short_name", "Amethyst"': 'resValue "string", "app_short_name", "BlockCraft X"',
    "resValue 'string', 'storageProviderAuthorities', 'org.angelauramc.amethyst.scoped.gamefolder'": "resValue 'string', 'storageProviderAuthorities', 'com.blockcraftx.launcher.scoped.gamefolder'",
    "resValue 'string', 'application_package', 'org.angelauramc.amethyst'": "resValue 'string', 'application_package', 'com.blockcraftx.launcher'",
}
for old, new in replacements.items():
    if old not in g:
        raise SystemExit(f"Branding patch anchor not found in build.gradle: {old}")
    g = g.replace(old, new, 1)
gradle.write_text(g, encoding="utf-8")

# Patch every localized app label, not only the default English resource.
for file in (root / "res").glob("values*/strings.xml"):
    data = file.read_text(encoding="utf-8")
    data = re.sub(
        r'(<string\s+name="app_name"[^>]*>)Amethyst(?: \(Debug\))?(</string>)',
        r'\1BlockCraft X\2', data
    )
    data = re.sub(
        r'(<string\s+name="app_short_name"[^>]*>)Amethyst(?: \(Debug\))?(</string>)',
        r'\1BlockCraft X\2', data
    )
    file.write_text(data, encoding="utf-8")

# Adaptive launcher icon used by Android 8+ (including Android 13).
res = root / "res"
(res / "drawable").mkdir(parents=True, exist_ok=True)
(res / "values").mkdir(parents=True, exist_ok=True)
(res / "drawable/blockcraft_icon_foreground.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#1237C8" android:pathData="M54,8 L94,31 L94,77 L54,100 L14,77 L14,31 Z"/>
    <path android:fillColor="#16D9F5" android:pathData="M54,15 L86,33 L54,51 L22,33 Z"/>
    <path android:fillColor="#1765F5" android:pathData="M22,33 L54,51 L54,88 L22,70 Z"/>
    <path android:fillColor="#7138E8" android:pathData="M86,33 L54,51 L54,88 L86,70 Z"/>
    <path android:fillColor="#70F4FF" android:pathData="M54,24 L74,35 L54,46 L34,35 Z"/>
    <path android:fillColor="#087DEB" android:pathData="M34,40 L50,49 L50,68 L34,59 Z"/>
    <path android:fillColor="#9A5BFF" android:pathData="M74,40 L58,49 L58,68 L74,59 Z"/>
    <path android:fillColor="#24C8FF" android:pathData="M50,49 L58,49 L58,78 L50,78 Z"/>
</vector>
""", encoding="utf-8")
(res / "values/blockcraft_icon_colors.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<resources><color name="blockcraft_icon_background">#071A55</color></resources>
""", encoding="utf-8")
adaptive = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/blockcraft_icon_background"/>
    <foreground android:drawable="@drawable/blockcraft_icon_foreground"/>
</adaptive-icon>
"""
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    target = res / "mipmap-anydpi-v26" / name
    if not target.is_file():
        raise SystemExit(f"Expected adaptive icon resource missing: {target}")
    target.write_text(adaptive, encoding="utf-8")


# Replace the upstream home fragment with a BlockCraft X-focused dashboard.
# Keep all IDs consumed by MainMenuFragment so existing launch/account flows survive.
portrait = """<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:id="@+id/fragment_menu_main"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#0B1020">
    <ScrollView
        android:layout_width="match_parent"
        android:layout_height="0dp"
        android:fillViewport="true"
        app:layout_constraintTop_toTopOf="parent"
        app:layout_constraintBottom_toTopOf="@id/bottom_dock">
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="vertical"
            android:paddingStart="18dp"
            android:paddingEnd="18dp"
            android:paddingTop="18dp"
            android:paddingBottom="18dp">
            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:text="BLOCKCRAFT X"
                android:textColor="#70E8FF"
                android:textStyle="bold"
                android:textSize="12sp"
                android:letterSpacing="0.18"/>
            <TextView
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="7dp"
                android:text="你的方块世界，从这里开始"
                android:textColor="#FFFFFF"
                android:textStyle="bold"
                android:textSize="25sp"/>
            <TextView
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="6dp"
                android:text="Java 版运行环境 · 模组与资源统一管理"
                android:textColor="#AAB8D2"
                android:textSize="13sp"/>
            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:orientation="vertical"
                android:layout_marginTop="20dp"
                android:padding="16dp"
                android:background="@drawable/blockcraft_panel">
                <TextView
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="快速启动"
                    android:textColor="#70E8FF"
                    android:textStyle="bold"
                    android:textSize="13sp"/>
                <TextView
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="6dp"
                    android:text="选择游戏版本，准备进入 Minecraft Java Edition。"
                    android:textColor="#E7EDFA"
                    android:textSize="14sp"/>
            </LinearLayout>
            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="22dp"
                android:text="管理中心"
                android:textColor="#FFFFFF"
                android:textStyle="bold"
                android:textSize="18sp"/>
            <com.kdt.mcgui.LauncherMenuButton
                android:id="@+id/install_jar_button"
                style="@style/LauncherMenuButton.Universal"
                android:layout_width="match_parent"
                android:layout_marginTop="8dp"
                android:drawableStart="@drawable/ic_menu_install_jar"
                android:text="安装模组 / 核心文件"/>
            <com.kdt.mcgui.LauncherMenuButton
                android:id="@+id/open_files_button"
                style="@style/LauncherMenuButton.Universal"
                android:layout_width="match_parent"
                android:drawableStart="@drawable/ic_folder"
                android:text="游戏文件与存档"/>
            <com.kdt.mcgui.LauncherMenuButton
                android:id="@+id/custom_control_button"
                style="@style/LauncherMenuButton.Universal"
                android:layout_width="match_parent"
                android:drawableStart="@drawable/ic_menu_custom_controls"
                android:text="操控布局"/>
            <TextView
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginTop="20dp"
                android:text="社区与诊断"
                android:textColor="#FFFFFF"
                android:textStyle="bold"
                android:textSize="18sp"/>
            <com.kdt.mcgui.LauncherMenuButton
                android:id="@+id/news_button"
                style="@style/LauncherMenuButton.Universal"
                android:layout_width="match_parent"
                android:drawableStart="@drawable/ic_menu_news"
                android:text="帮助与项目资讯"/>
            <com.kdt.mcgui.LauncherMenuButton
                android:id="@+id/discord_button"
                style="@style/LauncherMenuButton.Universal"
                android:layout_width="match_parent"
                android:drawableStart="@drawable/ic_discord"
                android:text="社区"/>
            <com.kdt.mcgui.LauncherMenuButton
                android:id="@+id/share_logs_button"
                style="@style/LauncherMenuButton.Universal"
                android:layout_width="match_parent"
                android:drawableStart="@android:drawable/ic_menu_share"
                android:text="分享运行日志"/>
        </LinearLayout>
    </ScrollView>
    <LinearLayout
        android:id="@+id/bottom_dock"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:orientation="vertical"
        android:paddingStart="14dp"
        android:paddingEnd="14dp"
        android:paddingTop="8dp"
        android:paddingBottom="12dp"
        android:background="#111A30"
        app:layout_constraintBottom_toBottomOf="parent">
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="horizontal"
            android:gravity="center_vertical">
            <com.kdt.mcgui.mcVersionSpinner
                android:id="@+id/mc_version_spinner"
                android:layout_width="0dp"
                android:layout_height="52dp"
                android:layout_weight="1"
                android:background="@android:color/transparent"
                android:drawableEnd="@drawable/spinner_arrow"
                app:drawableEndSize="@dimen/padding_heavy"
                app:drawableStartIntegerScaling="true"
                app:drawableStartSize="@dimen/_36sdp"
                app:drawableEndPadding="@dimen/_1sdp"/>
            <ImageButton
                android:id="@+id/edit_profile_button"
                android:layout_width="52dp"
                android:layout_height="52dp"
                android:background="?android:attr/selectableItemBackground"
                android:src="@drawable/ic_edit_profile"
                android:contentDescription="编辑游戏配置"/>
        </LinearLayout>
        <com.kdt.mcgui.MineButton
            android:id="@+id/play_button"
            android:layout_width="match_parent"
            android:layout_height="58dp"
            android:layout_marginTop="8dp"
            android:text="启动 Minecraft"
            android:textAllCaps="false"/>
    </LinearLayout>
    <View
        android:id="@+id/_background_display_view"
        android:layout_width="0dp"
        android:layout_height="0dp"
        android:visibility="gone"/>
</androidx.constraintlayout.widget.ConstraintLayout>
"""
landscape = portrait.replace('android:paddingStart="18dp"', 'android:paddingStart="28dp"').replace('android:paddingEnd="18dp"', 'android:paddingEnd="28dp"').replace('android:paddingTop="18dp"', 'android:paddingTop="10dp"').replace('android:textSize="25sp"', 'android:textSize="21sp"').replace('android:layout_marginTop="20dp"', 'android:layout_marginTop="10dp"').replace('android:layout_marginTop="22dp"', 'android:layout_marginTop="10dp"')
(res / "drawable/blockcraft_panel.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
    <solid android:color="#172541"/>
    <stroke android:width="1dp" android:color="#29466E"/>
    <corners android:radius="16dp"/>
</shape>
""", encoding="utf-8")
(res / "layout/fragment_launcher.xml").write_text(portrait, encoding="utf-8")
(res / "layout-land/fragment_launcher.xml").write_text(landscape, encoding="utf-8")



# Force the launcher shell to landscape on phones. The game activity itself is
# already sensorLandscape upstream; this covers the launcher entry and home UI.
manifest = root / "AndroidManifest.xml"
manifest_text = manifest.read_text(encoding="utf-8")
for activity_name in (".TestStorageActivity", ".LauncherActivity"):
    pattern = re.compile(r'(<activity\b(?=[^>]*android:name="' + re.escape(activity_name) + r'")[^>]*?)(/?>)', re.DOTALL)
    match = pattern.search(manifest_text)
    if not match:
        raise SystemExit(f"Could not find activity declaration for {activity_name}")
    opening_tag = match.group(1)
    if "android:screenOrientation=" not in opening_tag:
        manifest_text = manifest_text[:match.start()] + opening_tag + ' android:screenOrientation="landscape"' + match.group(2) + manifest_text[match.end():]
manifest.write_text(manifest_text, encoding="utf-8")

# Fail early if the manifest patch produced malformed XML or missed an activity.
manifest_root = ET.parse(manifest).getroot()
android_ns = "{http://schemas.android.com/apk/res/android}"
for activity_name in (".TestStorageActivity", ".LauncherActivity"):
    activity = next((node for node in manifest_root.iter("activity")
                     if node.get(android_ns + "name") == activity_name), None)
    if activity is None or activity.get(android_ns + "screenOrientation") != "landscape":
        raise SystemExit(f"Landscape manifest validation failed for {activity_name}")

# Dedicated landscape workspace: compact action rail, feature overview, and
# a persistent launch dock. IDs are intentionally kept compatible with
# MainMenuFragment so the existing actions remain functional.
landscape_home = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:id="@+id/fragment_menu_main"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:orientation="horizontal"
    android:padding="7dp"
    android:background="#080F1E">

    <ScrollView
        android:layout_width="0dp"
        android:layout_height="match_parent"
        android:layout_weight="1.28"
        android:fillViewport="true"
        android:overScrollMode="never">
        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="vertical"
            android:paddingEnd="7dp">

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="34dp"
                android:gravity="center_vertical"
                android:orientation="horizontal">
                <TextView
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:text="BLOCKCRAFT X"
                    android:textColor="#71E7FF"
                    android:textStyle="bold"
                    android:textSize="12sp"
                    android:letterSpacing="0.12"/>
                <TextView
                    android:layout_width="wrap_content"
                    android:layout_height="wrap_content"
                    android:layout_marginStart="10dp"
                    android:text="JAVA EDITION WORKSPACE"
                    android:textColor="#8193B4"
                    android:textSize="9sp"
                    android:letterSpacing="0.08"/>
            </LinearLayout>

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="62dp"
                android:orientation="vertical"
                android:gravity="center_vertical"
                android:paddingStart="12dp"
                android:paddingEnd="10dp"
                android:background="@drawable/blockcraft_panel">
                <TextView
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:text="打造你的 Java 方块世界"
                    android:textColor="#FFFFFF"
                    android:textSize="17sp"
                    android:textStyle="bold"/>
                <TextView
                    android:layout_width="match_parent"
                    android:layout_height="wrap_content"
                    android:layout_marginTop="3dp"
                    android:text="版本、模组、资源与存档，逐步汇入一个工作台。"
                    android:textColor="#AAB9D3"
                    android:textSize="10sp"/>
            </LinearLayout>

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="wrap_content"
                android:layout_marginTop="7dp"
                android:orientation="horizontal">
                <LinearLayout
                    android:layout_width="0dp"
                    android:layout_height="58dp"
                    android:layout_weight="1"
                    android:layout_marginEnd="3dp"
                    android:orientation="vertical"
                    android:gravity="center_vertical"
                    android:padding="7dp"
                    android:background="@drawable/blockcraft_panel">
                    <TextView
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:text="模组生态"
                        android:textColor="#70E7FF"
                        android:textStyle="bold"
                        android:textSize="11sp"/>
                    <TextView
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="3dp"
                        android:text="Forge · Fabric · NeoForge"
                        android:textColor="#E4EBF8"
                        android:textSize="9sp"/>
                    <TextView
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:text="按版本验证兼容性"
                        android:textColor="#8193B4"
                        android:textSize="8sp"/>
                </LinearLayout>
                <LinearLayout
                    android:layout_width="0dp"
                    android:layout_height="58dp"
                    android:layout_weight="1"
                    android:layout_marginHorizontal="2dp"
                    android:orientation="vertical"
                    android:gravity="center_vertical"
                    android:padding="7dp"
                    android:background="@drawable/blockcraft_panel">
                    <TextView
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:text="资源中心"
                        android:textColor="#B99AFF"
                        android:textStyle="bold"
                        android:textSize="11sp"/>
                    <TextView
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="3dp"
                        android:text="材质 · 光影 · 存档"
                        android:textColor="#E4EBF8"
                        android:textSize="9sp"/>
                    <TextView
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:text="管理功能开发中"
                        android:textColor="#8193B4"
                        android:textSize="8sp"/>
                </LinearLayout>
                <LinearLayout
                    android:layout_width="0dp"
                    android:layout_height="58dp"
                    android:layout_weight="1"
                    android:layout_marginStart="3dp"
                    android:orientation="vertical"
                    android:gravity="center_vertical"
                    android:padding="7dp"
                    android:background="@drawable/blockcraft_panel">
                    <TextView
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:text="渲染路线"
                        android:textColor="#79E7B4"
                        android:textStyle="bold"
                        android:textSize="11sp"/>
                    <TextView
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:layout_marginTop="3dp"
                        android:text="OpenGL / Vulkan"
                        android:textColor="#E4EBF8"
                        android:textSize="9sp"/>
                    <TextView
                        android:layout_width="match_parent"
                        android:layout_height="wrap_content"
                        android:text="性能实测优先"
                        android:textColor="#8193B4"
                        android:textSize="8sp"/>
                </LinearLayout>
            </LinearLayout>

            <TextView
                android:layout_width="match_parent"
                android:layout_height="24dp"
                android:gravity="center_vertical"
                android:text="常用工具"
                android:textColor="#FFFFFF"
                android:textStyle="bold"
                android:textSize="11sp"/>

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="42dp"
                android:orientation="horizontal">
                <com.kdt.mcgui.LauncherMenuButton
                    android:id="@+id/install_jar_button"
                    style="@style/LauncherMenuButton.Universal"
                    android:layout_width="0dp"
                    android:layout_height="match_parent"
                    android:layout_weight="1"
                    android:layout_marginEnd="3dp"
                    android:paddingHorizontal="4dp"
                    android:textSize="10sp"
                    android:drawableStart="@drawable/ic_menu_install_jar"
                    android:text="安装模组"/>
                <com.kdt.mcgui.LauncherMenuButton
                    android:id="@+id/open_files_button"
                    style="@style/LauncherMenuButton.Universal"
                    android:layout_width="0dp"
                    android:layout_height="match_parent"
                    android:layout_weight="1"
                    android:layout_marginStart="3dp"
                    android:paddingHorizontal="4dp"
                    android:textSize="10sp"
                    android:drawableStart="@drawable/ic_folder"
                    android:text="游戏目录"/>
            </LinearLayout>

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="42dp"
                android:orientation="horizontal">
                <com.kdt.mcgui.LauncherMenuButton
                    android:id="@+id/custom_control_button"
                    style="@style/LauncherMenuButton.Universal"
                    android:layout_width="0dp"
                    android:layout_height="match_parent"
                    android:layout_weight="1"
                    android:layout_marginEnd="3dp"
                    android:paddingHorizontal="4dp"
                    android:textSize="10sp"
                    android:drawableStart="@drawable/ic_menu_custom_controls"
                    android:text="操控设置"/>
                <com.kdt.mcgui.LauncherMenuButton
                    android:id="@+id/share_logs_button"
                    style="@style/LauncherMenuButton.Universal"
                    android:layout_width="0dp"
                    android:layout_height="match_parent"
                    android:layout_weight="1"
                    android:layout_marginStart="3dp"
                    android:paddingHorizontal="4dp"
                    android:textSize="10sp"
                    android:drawableStart="@android:drawable/ic_menu_share"
                    android:text="运行日志"/>
            </LinearLayout>

            <LinearLayout
                android:layout_width="match_parent"
                android:layout_height="42dp"
                android:orientation="horizontal">
                <com.kdt.mcgui.LauncherMenuButton
                    android:id="@+id/news_button"
                    style="@style/LauncherMenuButton.Universal"
                    android:layout_width="0dp"
                    android:layout_height="match_parent"
                    android:layout_weight="1"
                    android:layout_marginEnd="3dp"
                    android:paddingHorizontal="4dp"
                    android:textSize="10sp"
                    android:drawableStart="@drawable/ic_menu_news"
                    android:text="帮助资讯"/>
                <com.kdt.mcgui.LauncherMenuButton
                    android:id="@+id/discord_button"
                    style="@style/LauncherMenuButton.Universal"
                    android:layout_width="0dp"
                    android:layout_height="match_parent"
                    android:layout_weight="1"
                    android:layout_marginStart="3dp"
                    android:paddingHorizontal="4dp"
                    android:textSize="10sp"
                    android:drawableStart="@drawable/ic_discord"
                    android:text="社区"/>
            </LinearLayout>
        </LinearLayout>
    </ScrollView>

    <LinearLayout
        android:layout_width="0dp"
        android:layout_height="match_parent"
        android:layout_weight="0.92"
        android:layout_marginStart="3dp"
        android:orientation="vertical"
        android:gravity="center_vertical"
        android:padding="10dp"
        android:background="@drawable/blockcraft_panel">

        <TextView
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:text="启动面板"
            android:textColor="#FFFFFF"
            android:textStyle="bold"
            android:textSize="15sp"/>
        <TextView
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="3dp"
            android:text="选择游戏版本与配置"
            android:textColor="#91A5C6"
            android:textSize="9sp"/>

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="46dp"
            android:layout_marginTop="9dp"
            android:orientation="horizontal"
            android:gravity="center_vertical">
            <com.kdt.mcgui.mcVersionSpinner
                android:id="@+id/mc_version_spinner"
                android:layout_width="0dp"
                android:layout_height="match_parent"
                android:layout_weight="1"
                android:background="@android:color/transparent"
                android:drawableEnd="@drawable/spinner_arrow"
                app:drawableEndPadding="@dimen/_1sdp"
                app:drawableEndSize="@dimen/_12sdp"
                app:drawableStartIntegerScaling="true"
                app:drawableStartSize="@dimen/_36sdp"/>
            <ImageButton
                android:id="@+id/edit_profile_button"
                android:layout_width="38dp"
                android:layout_height="38dp"
                android:layout_marginStart="3dp"
                android:background="?android:attr/selectableItemBackground"
                android:contentDescription="编辑游戏配置"
                android:src="@drawable/ic_edit_profile"
                android:scaleType="fitCenter"
                android:padding="5dp"/>
        </LinearLayout>

        <com.kdt.mcgui.MineButton
            android:id="@+id/play_button"
            android:layout_width="match_parent"
            android:layout_height="52dp"
            android:layout_marginTop="8dp"
            android:text="启动 Minecraft"
            android:textAllCaps="false"/>

        <TextView
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="7dp"
            android:text="需要有效游戏版本与登录账户"
            android:textColor="#8193B4"
            android:textSize="8sp"/>
    </LinearLayout>

    <View
        android:id="@+id/_background_display_view"
        android:layout_width="0dp"
        android:layout_height="0dp"
        android:visibility="gone"/>
</LinearLayout>
"""

(res / "layout-land/fragment_launcher.xml").write_text(landscape_home, encoding="utf-8")

# Widescreen top bar with clear brand, account selector, and settings button.
activity_landscape = """<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout
    xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto"
    android:layout_width="match_parent"
    android:layout_height="match_parent"
    android:background="#080F1E">

    <LinearLayout
        android:id="@+id/top_bar"
        android:layout_width="match_parent"
        android:layout_height="@dimen/_42sdp"
        android:orientation="horizontal"
        android:gravity="center_vertical"
        android:paddingStart="10dp"
        android:paddingEnd="6dp"
        android:background="#101A2D"
        app:layout_constraintTop_toTopOf="parent">

        <TextView
            android:layout_width="108dp"
            android:layout_height="match_parent"
            android:gravity="center_vertical"
            android:text="BLOCKCRAFT X"
            android:textColor="#71E7FF"
            android:textStyle="bold"
            android:textSize="11sp"
            android:letterSpacing="0.08"/>

        <com.kdt.mcgui.mcAccountSpinner
            android:id="@+id/account_spinner"
            android:layout_width="0dp"
            android:layout_height="match_parent"
            android:layout_weight="1"
            android:dropDownWidth="wrap_content"
            android:dropDownVerticalOffset="@dimen/_42sdp"/>

        <ImageButton
            android:id="@+id/setting_button"
            android:layout_width="@dimen/_42sdp"
            android:layout_height="@dimen/_42sdp"
            android:background="?attr/selectableItemBackground"
            android:src="@drawable/ic_menu_settings"
            android:scaleType="fitCenter"
            android:padding="7dp"
            android:contentDescription="设置"/>
    </LinearLayout>

    <androidx.fragment.app.FragmentContainerView
        android:id="@+id/container_fragment"
        android:layout_width="match_parent"
        android:layout_height="0dp"
        app:layout_constraintTop_toBottomOf="@id/top_bar"
        app:layout_constraintBottom_toTopOf="@+id/progress_layout"/>

    <com.kdt.mcgui.ProgressLayout
        android:id="@+id/progress_layout"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        app:layout_constraintBottom_toBottomOf="parent"/>
</androidx.constraintlayout.widget.ConstraintLayout>
"""
(res / "layout-land/activity_pojav_launcher.xml").write_text(activity_landscape, encoding="utf-8")

print("Applied BlockCraft X landscape launcher workspace and forced phone landscape orientation.")

# Parse every generated layout before Gradle starts, so XML errors are caught here.
for generated_layout in (
    res / "layout/fragment_launcher.xml",
    res / "layout-land/fragment_launcher.xml",
    res / "layout-land/activity_pojav_launcher.xml",
):
    ET.parse(generated_layout)

print("Validated BlockCraft X manifest and generated launcher layout XML.")
print("Applied BlockCraft X app labels, application IDs, and adaptive launcher icons.")


# ---------------------------------------------------------------------------
# ---------------------------------------------------------------------------
# BlockCraft X Liquid Glass visual system
# ---------------------------------------------------------------------------
# Apply colors in a single regex pass. Sequential str.replace() is unsafe here:
# a replacement such as #101A2D -> #FFFFFF could be recolored again later.
glass_palette = {
    "#080F1E": "#F2F5F8",
    "#0B1020": "#F2F5F8",
    "#101A2D": "#E7EEF3",
    "#172541": "#EAF0F6",
    "#71E7FF": "#648DAB",
    "#70E8FF": "#648DAB",
    "#79E7B4": "#78A99A",
    "#B99AFF": "#9B8DB8",
    "#E4EBF8": "#42576A",
    "#E7EDFA": "#42576A",
    "#AAB9D3": "#718397",
    "#AAB8D2": "#718397",
    "#91A5C6": "#718397",
    "#8193B4": "#8293A3",
    "#29466E": "#FFFFFF",
    "#1237C8": "#DDEAF2",
    "#16D9F5": "#D7E8F0",
    "#1765F5": "#AFC8D8",
    "#7138E8": "#C9BFE0",
    "#70F4FF": "#F4FBFF",
    "#087DEB": "#B7D5E2",
    "#9A5BFF": "#D7C9E8",
    "#24C8FF": "#F4FBFF",
    "#071A55": "#DDE8F0",
}
palette_pattern = re.compile("|".join(re.escape(k) for k in sorted(glass_palette, key=len, reverse=True)))
for layout_file in (
    res / "layout/fragment_launcher.xml",
    res / "layout-land/fragment_launcher.xml",
    res / "layout-land/activity_pojav_launcher.xml",
):
    if layout_file.is_file():
        data = layout_file.read_text(encoding="utf-8")
        data = palette_pattern.sub(lambda match: glass_palette[match.group(0)], data)
        layout_file.write_text(data, encoding="utf-8")

# Reusable translucent button surface for launcher shortcuts.
(res / "drawable/blockcraft_menu_button.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android"
    android:color="#5586AFC4">
    <item>
        <shape android:shape="rectangle">
            <gradient android:angle="135" android:startColor="#F7FFFFFF" android:endColor="#DDEBF2"/>
            <corners android:radius="18dp"/>
            <stroke android:width="1dp" android:color="#EFFFFFFF"/>
        </shape>
    </item>
</ripple>
""", encoding="utf-8")

# Give the existing shortcut widgets a glass surface while preserving their
# class names, IDs, click listeners, and accessibility behavior.
styles_file = res / "values/styles.xml"
if not styles_file.is_file():
    raise SystemExit(f"Expected styles resource missing: {styles_file}")
styles = styles_file.read_text(encoding="utf-8")
# Apply a shared light palette to upstream resources. The account selector and
# status/navigation bars read these colors directly, not from launcher layouts.
colors_file = res / "values/colors.xml"
if not colors_file.is_file():
    raise SystemExit(f"Expected shared colors resource missing: {colors_file}")
colors_text = colors_file.read_text(encoding="utf-8")
glass_colors = {
    "minebutton_color": "#7B9BB0",
    "background_app": "#F2F5F8",
    "background_overlay": "#E1EAF0",
    "background_status_bar": "#F2F5F8",
    "background_bottom_bar": "#E7EEF3",
    "primary_text": "#34495E",
    "secondary_text": "#64798C",
}
for color_name, color_value in glass_colors.items():
    color_pattern = re.compile(
        r'(<color\s+name="' + re.escape(color_name) + r'"[^>]*>).*?(</color>)',
        re.DOTALL
    )
    colors_text, replaced = color_pattern.subn(
        lambda match, value=color_value: match.group(1) + value + match.group(2),
        colors_text,
        count=1
    )
    if replaced != 1:
        raise SystemExit(f"Could not update shared color resource: {color_name}")
colors_file.write_text(colors_text, encoding="utf-8")
ET.parse(colors_file)

# Both normal and landscape resource qualifiers define AppTheme. The previous
# patch only changed values/styles.xml, leaving landscape on the dark theme.
theme_values = {
    "android:statusBarColor": "@color/background_status_bar",
    "android:navigationBarColor": "@color/background_app",
    "android:windowLightStatusBar": "true",
    "android:windowLightNavigationBar": "true",
    "android:windowActionModeOverlay": "true",
    "android:windowBackground": "@color/background_app",
    "android:textColorPrimary": "@color/primary_text",
    "android:textColorSecondary": "@color/secondary_text",
    "android:textColorHint": "@color/secondary_text",
    "colorAccent": "@color/minebutton_color",
    "colorControlNormal": "@color/secondary_text",
    "preferenceTheme": "@style/BlockCraftPreferenceTheme",
}
for theme_path in (res / "values/styles.xml", res / "values-land/styles.xml"):
    if not theme_path.is_file():
        raise SystemExit(f"Expected app theme resource missing: {theme_path}")
    theme_text = theme_path.read_text(encoding="utf-8")
    theme_pattern = re.compile(
        r'<style\s+name="AppTheme"(?P<attrs>[^>]*)>(?P<body>.*?)</style>',
        re.DOTALL
    )
    match = theme_pattern.search(theme_text)
    if not match:
        raise SystemExit(f"Could not locate AppTheme in {theme_path}")
    attrs = match.group("attrs")
    attrs, parent_count = re.subn(
        r'\s+parent="[^"]+"',
        ' parent="@style/Theme.AppCompat.Light.NoActionBar"',
        attrs,
        count=1
    )
    if parent_count != 1:
        raise SystemExit(f"Could not switch AppTheme to the light parent in {theme_path}")
    body = match.group("body")
    for item_name, item_value in theme_values.items():
        item_pattern = re.compile(
            r'(<item\s+name="' + re.escape(item_name) + r'"\s*>).*?(</item>)',
            re.DOTALL
        )
        if item_pattern.search(body):
            body = item_pattern.sub(
                lambda item_match, value=item_value:
                    item_match.group(1) + value + item_match.group(2),
                body,
                count=1
            )
        else:
            body = body.rstrip() + (
                f'\n        <item name="{item_name}">{item_value}</item>\n    '
            )
    patched_theme = f'<style name="AppTheme"{attrs}>{body}</style>'
    theme_text = theme_text[:match.start()] + patched_theme + theme_text[match.end():]
    theme_path.write_text(theme_text, encoding="utf-8")

# Preferences use their own Material overlay; give it the same readable text
# and accent colors rather than relying on the old dark-theme defaults.
styles_file = res / "values/styles.xml"
styles = styles_file.read_text(encoding="utf-8")
if '<style name="BlockCraftPreferenceTheme"' not in styles:
    preference_theme = """
    <style name="BlockCraftPreferenceTheme" parent="@style/PreferenceThemeOverlay.v14.Material">
        <item name="android:textColorPrimary">@color/primary_text</item>
        <item name="android:textColorSecondary">@color/secondary_text</item>
        <item name="colorAccent">@color/minebutton_color</item>
    </style>
"""
    if "</resources>" not in styles:
        raise SystemExit("Could not find resources closing tag in values/styles.xml")
    styles = styles.replace("</resources>", preference_theme + "</resources>", 1)

# Match the light glass canvas and give launcher shortcuts a readable label.
style_anchor = '<style name="LauncherMenuButton" parent="Widget.AppCompat.Button">'
if style_anchor not in styles:
    raise SystemExit("Could not locate LauncherMenuButton style anchor")
if "blockcraft_menu_button" not in styles:
    styles = styles.replace(
        style_anchor,
        style_anchor + """
        <item name="android:background">@drawable/blockcraft_menu_button</item>
        <item name="android:textColor">#42576A</item>
        <item name="android:textAllCaps">false</item>""",
        1
    )
styles_file.write_text(styles, encoding="utf-8")

# Soft glass-like surface. This is a lightweight drawable, not a live blur,
# so it remains usable on older Android devices and low-memory phones.
(res / "drawable/blockcraft_panel.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
    <item>
        <shape android:shape="rectangle">
            <gradient android:angle="135" android:startColor="#F4FFFFFF" android:centerColor="#EAF4F8" android:endColor="#DDEAF1"/>
            <corners android:radius="22dp"/>
        </shape>
    </item>
    <item android:top="1dp" android:left="1dp" android:right="1dp" android:bottom="1dp">
        <shape android:shape="rectangle">
            <solid android:color="#BFFFFFFF"/>
            <stroke android:width="1dp" android:color="#F7FFFFFF"/>
            <corners android:radius="21dp"/>
        </shape>
    </item>
</layer-list>
""", encoding="utf-8")

# Glass prism launcher icon, with stable adaptive-icon resource names.
(res / "drawable/blockcraft_icon_foreground.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#F7FFFFFF" android:pathData="M54,9 L91,30 L91,76 L54,98 L17,76 L17,30 Z"/>
    <path android:fillColor="#D9EAF2" android:pathData="M54,17 L83,34 L54,51 L25,34 Z"/>
    <path android:fillColor="#A9C9D8" android:pathData="M25,34 L54,51 L54,86 L25,69 Z"/>
    <path android:fillColor="#C8BCE0" android:pathData="M83,34 L54,51 L54,86 L83,69 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M54,23 L73,34 L54,45 L35,34 Z"/>
    <path android:fillColor="#DDF3F5" android:pathData="M35,39 L49,47 L49,65 L35,57 Z"/>
    <path android:fillColor="#E8DDF4" android:pathData="M73,39 L59,47 L59,65 L73,57 Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M49,47 L59,47 L59,78 L49,78 Z"/>
    <path android:fillColor="#80FFFFFF" android:pathData="M21,31 L27,27 L52,42 L52,48 Z"/>
</vector>
""", encoding="utf-8")
(res / "values/blockcraft_icon_colors.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<resources><color name="blockcraft_icon_background">#E8F0F5</color></resources>
""", encoding="utf-8")

# Restyle the shared preference screen root without touching preference keys,
# listeners, defaults, or persisted values. Fail loudly if upstream changes.
settings_java = root / "java/net/kdt/pojavlaunch/prefs/screens/LauncherPreferenceFragment.java"
if not settings_java.is_file():
    raise SystemExit(f"Expected settings host was not found: {settings_java}")
java = settings_java.read_text(encoding="utf-8")
old_view_style = "view.setBackgroundColor(getResources().getColor(R.color.background_app));"
if old_view_style in java:
    java = java.replace(old_view_style, """view.setBackgroundColor(android.graphics.Color.rgb(242, 246, 249));
        view.setPadding(12, 8, 12, 12);
        // View has no clip-to-padding API; clipping is configured on the RecyclerView below.""", 1)
elif "Liquid Glass settings root" not in java:
    raise SystemExit("Could not locate settings root styling anchor")
if "Liquid Glass settings root" not in java:
    java = java.replace(
        "public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {",
        """public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        // Liquid Glass settings root: calm background and inset spacing.
        view.setBackgroundColor(android.graphics.Color.rgb(242, 246, 249));
        if (view instanceof androidx.recyclerview.widget.RecyclerView) {
            androidx.recyclerview.widget.RecyclerView list =
                    (androidx.recyclerview.widget.RecyclerView) view;
            list.setClipToPadding(false);
            list.setPadding(12, 10, 12, 24);
            list.setVerticalScrollBarEnabled(false);
            list.addItemDecoration(new androidx.recyclerview.widget.RecyclerView.ItemDecoration() {
                private final android.graphics.Paint glassPaint = new android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG);
                private final android.graphics.RectF glassRect = new android.graphics.RectF();
                @Override
                public void onDraw(android.graphics.Canvas canvas,
                                   androidx.recyclerview.widget.RecyclerView parent,
                                   androidx.recyclerview.widget.RecyclerView.State state) {
                    super.onDraw(canvas, parent, state);
                    glassPaint.setColor(android.graphics.Color.argb(224, 255, 255, 255));
                    glassPaint.setStyle(android.graphics.Paint.Style.FILL);
                    for (int i = 0; i < parent.getChildCount(); i++) {
                        android.view.View child = parent.getChildAt(i);
                        glassRect.set(child.getLeft() + 2, child.getTop() + 3,
                                child.getRight() - 2, child.getBottom() - 3);
                        canvas.drawRoundRect(glassRect, 16f, 16f, glassPaint);
                        glassPaint.setStyle(android.graphics.Paint.Style.STROKE);
                        glassPaint.setStrokeWidth(1f);
                        glassPaint.setColor(android.graphics.Color.argb(150, 255, 255, 255));
                        canvas.drawRoundRect(glassRect, 16f, 16f, glassPaint);
                        glassPaint.setStyle(android.graphics.Paint.Style.FILL);
                        glassPaint.setColor(android.graphics.Color.argb(224, 255, 255, 255));
                    }
                }
            });
        }""",
        1
    )
settings_java.write_text(java, encoding="utf-8")

# Validate every generated XML and critical resources before Gradle starts.
for xml_file in (
    res / "drawable/blockcraft_menu_button.xml",
    res / "drawable/blockcraft_panel.xml",
    res / "drawable/blockcraft_icon_foreground.xml",
    res / "values/blockcraft_icon_colors.xml",
    res / "values/styles.xml",
    res / "values-land/styles.xml",
    res / "values/colors.xml",
    res / "mipmap-anydpi-v26/ic_launcher.xml",
    res / "mipmap-anydpi-v26/ic_launcher_round.xml",
    res / "layout/fragment_launcher.xml",
    res / "layout-land/fragment_launcher.xml",
    res / "layout-land/activity_pojav_launcher.xml",
):
    if not xml_file.is_file():
        raise SystemExit(f"Required BlockCraft X resource missing: {xml_file}")
    ET.parse(xml_file)

for layout_file in (res / "layout-land/fragment_launcher.xml", res / "layout-land/activity_pojav_launcher.xml"):
    layout_text = layout_file.read_text(encoding="utf-8")
    for required_id in ("news_button", "discord_button", "custom_control_button", "install_jar_button", "share_logs_button", "open_files_button", "mc_version_spinner", "play_button", "edit_profile_button"):
        if required_id not in layout_text and layout_file.name == "fragment_launcher.xml":
            raise SystemExit(f"Landscape launcher lost required view ID: {required_id}")

settings_text = settings_java.read_text(encoding="utf-8")
if "Liquid Glass settings root" not in settings_text:
    raise SystemExit("Liquid Glass settings root patch did not apply")

expected_theme_items = {
    "android:statusBarColor": "@color/background_status_bar",
    "android:navigationBarColor": "@color/background_app",
    "android:windowLightStatusBar": "true",
    "android:windowLightNavigationBar": "true",
    "android:textColorPrimary": "@color/primary_text",
    "android:textColorSecondary": "@color/secondary_text",
    "preferenceTheme": "@style/BlockCraftPreferenceTheme",
}
for theme_path in (res / "values/styles.xml", res / "values-land/styles.xml"):
    theme_root = ET.parse(theme_path).getroot()
    app_theme = next((node for node in theme_root.findall("style")
                      if node.get("name") == "AppTheme"), None)
    if app_theme is None or app_theme.get("parent") != "@style/Theme.AppCompat.Light.NoActionBar":
        raise SystemExit(f"AppTheme is not using the light theme in {theme_path}")
    actual_items = {node.get("name"): (node.text or "").strip()
                    for node in app_theme.findall("item")}
    for item_name, item_value in expected_theme_items.items():
        if actual_items.get(item_name) != item_value:
            raise SystemExit(f"AppTheme item {item_name} is incorrect in {theme_path}")

color_root = ET.parse(res / "values/colors.xml").getroot()
actual_colors = {node.get("name"): (node.text or "").strip()
                 for node in color_root.findall("color")}
for color_name, color_value in glass_colors.items():
    if actual_colors.get(color_name) != color_value:
        raise SystemExit(f"Liquid Glass color {color_name} was not applied")

print("Applied and validated BlockCraft X Liquid Glass resources, light themes, system bars, and settings text colors.")
