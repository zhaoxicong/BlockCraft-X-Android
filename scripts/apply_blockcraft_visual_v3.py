#!/usr/bin/env python3
"""BlockCraft X visual system v3.

Runs last, after every other UI patch, so it is the single source of truth for
the launcher chrome:

* the whole home page scrolls (the previous layout clipped on 360dp-tall
  landscape screens and only scrolled a tiny middle strip);
* one consistent light "liquid glass" language: soft gradient backdrop,
  translucent white cards with hairline borders, rounded corners, restrained
  shadows, one teal accent, real Chinese hierarchy;
* monochrome icons tinted to the accent colour (upstream icons are pure white,
  so they were invisible on the light background);
* no RenderEffect / blur, no animated background: static gradients and ripple
  feedback only, so the launcher stays cheap on an Adreno 8xx / 6GB device.

All view IDs consumed by upstream Java are preserved.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
if not RES.is_dir():
    raise SystemExit("Android resource directory not found")

ANDROID = "http://schemas.android.com/apk/res/android"


def put(relative, source):
    path = RES / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")
    ET.parse(path)


# ---------------------------------------------------------------- icons ----
# 24dp monochrome glyphs, tinted by the button style. Keeping them all on the
# same grid removes the yellow folder / blue discord mix from the old home.
ICONS = {
    "bcx_ic_mods": "M20,2H4C2.9,2 2,2.9 2,4v3.01C2,7.73 2.43,8.35 3,8.7V20c0,1.1 0.9,2 2,2h14c1.1,0 2,-0.9 2,-2V8.7c0.57,-0.35 1,-0.97 1,-1.69V4C22,2.9 21,2 20,2zM15,14H9v-2h6V14zM20,7H4V4h16V7z",
    "bcx_ic_files": "M10,4H4C2.9,4 2,4.9 2,6v12c0,1.1 0.9,2 2,2h16c1.1,0 2,-0.9 2,-2V8c0,-1.1 -0.9,-2 -2,-2h-8L10,4z",
    "bcx_ic_controls": "M21.58,16.09l-1.09,-7.66C20.21,6.46 18.52,5 16.53,5H7.47C5.48,5 3.79,6.46 3.51,8.43l-1.09,7.66C2.2,17.63 3.39,19 4.94,19c0.68,0 1.34,-0.27 1.83,-0.75L9,16h6l2.23,2.25c0.49,0.48 1.15,0.75 1.83,0.75C20.61,19 21.8,17.63 21.58,16.09zM11,11H9v2H8v-2H6v-1h2V8h1v2h2V11zM15.5,10c-0.83,0 -1.5,-0.67 -1.5,-1.5c0,-0.83 0.67,-1.5 1.5,-1.5s1.5,0.67 1.5,1.5C17,9.33 16.33,10 15.5,10zM18.5,12c-0.83,0 -1.5,-0.67 -1.5,-1.5c0,-0.83 0.67,-1.5 1.5,-1.5s1.5,0.67 1.5,1.5C19.5,11.33 18.83,12 18.5,12z",
    "bcx_ic_logs": "M14,2H6C4.9,2 4.01,2.9 4.01,4L4,20c0,1.1 0.89,2 1.99,2H18c1.1,0 2,-0.9 2,-2V8L14,2zM16,18H8v-2h8V18zM16,14H8v-2h8V14zM13,9V3.5L18.5,9H13z",
    "bcx_ic_news": "M12,2C6.48,2 2,6.48 2,12s4.48,10 10,10 10,-4.48 10,-10S17.52,2 12,2zM12,20c-4.41,0 -8,-3.59 -8,-8s3.59,-8 8,-8 8,3.59 8,8 -3.59,8 -8,8zM11,7h2v2h-2zM11,11h2v6h-2z",
    "bcx_ic_community": "M16,11c1.66,0 2.99,-1.34 2.99,-3S17.66,5 16,5c-1.66,0 -3,1.34 -3,3s1.34,3 3,3zM8,11c1.66,0 2.99,-1.34 2.99,-3S9.66,5 8,5C6.34,5 5,6.34 5,8s1.34,3 3,3zM8,13c-2.33,0 -7,1.17 -7,3.5V19h14v-2.5c0,-2.33 -4.67,-3.5 -7,-3.5zM16,13c-0.29,0 -0.62,0.02 -0.97,0.05 1.16,0.84 1.97,1.97 1.97,3.45V19h6v-2.5c0,-2.33 -4.67,-3.5 -7,-3.5z",
    "bcx_ic_edit": "M3,17.25V21h3.75L17.81,9.94l-3.75,-3.75L3,17.25zM20.71,7.04c0.39,-0.39 0.39,-1.02 0,-1.41l-2.34,-2.34c-0.39,-0.39 -1.02,-0.39 -1.41,0l-1.83,1.83 3.75,3.75 1.83,-1.83z",
    "bcx_ic_settings": "M19.14,12.94c0.04,-0.3 0.06,-0.61 0.06,-0.94c0,-0.32 -0.02,-0.64 -0.07,-0.94l2.03,-1.58c0.18,-0.14 0.23,-0.41 0.12,-0.61l-1.92,-3.32c-0.12,-0.22 -0.37,-0.29 -0.59,-0.22l-2.39,0.96c-0.5,-0.38 -1.03,-0.7 -1.62,-0.94L14.4,2.81c-0.04,-0.24 -0.24,-0.41 -0.48,-0.41h-3.84c-0.24,0 -0.43,0.17 -0.47,0.41L9.25,5.35C8.66,5.59 8.12,5.92 7.63,6.29L5.24,5.33c-0.22,-0.08 -0.47,0 -0.59,0.22L2.74,8.87C2.62,9.08 2.66,9.34 2.86,9.48l2.03,1.58C4.84,11.36 4.8,11.69 4.8,12s0.02,0.64 0.07,0.94l-2.03,1.58c-0.18,0.14 -0.23,0.41 -0.12,0.61l1.92,3.32c0.12,0.22 0.37,0.29 0.59,0.22l2.39,-0.96c0.5,0.38 1.03,0.7 1.62,0.94l0.36,2.54c0.05,0.24 0.24,0.41 0.48,0.41h3.84c0.24,0 0.44,-0.17 0.47,-0.41l0.36,-2.54c0.59,-0.24 1.13,-0.56 1.62,-0.94l2.39,0.96c0.22,0.08 0.47,0 0.59,-0.22l1.92,-3.32c0.12,-0.22 0.07,-0.47 -0.12,-0.61L19.14,12.94zM12,15.6c-1.98,0 -3.6,-1.62 -3.6,-3.6s1.62,-3.6 3.6,-3.6s3.6,1.62 3.6,3.6S13.98,15.6 12,15.6z",
    "bcx_ic_chevron": "M7.41,8.59L12,13.17l4.59,-4.58L18,10l-6,6 -6,-6 1.41,-1.41z",
}
for name, path in ICONS.items():
    put("drawable/%s.xml" % name, """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
 android:width="24dp" android:height="24dp"
 android:viewportWidth="24" android:viewportHeight="24"
 android:tint="#3E8F9B">
 <path android:fillColor="#FFFFFF" android:pathData="%s"/>
</vector>""" % path)

put("drawable/bcx_ic_chevron_gray.xml", """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
 android:width="16dp" android:height="16dp"
 android:viewportWidth="24" android:viewportHeight="24">
 <path android:fillColor="#8A9BA8" android:pathData="M7.41,8.59L12,13.17l4.59,-4.58L18,10l-6,6 -6,-6 1.41,-1.41z"/>
</vector>""")

# Navigation chevron for preference rows (points right, not down like the
# spinner arrow above).
put("drawable/bcx_ic_chevron_right.xml", """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
 android:width="16dp" android:height="16dp"
 android:viewportWidth="24" android:viewportHeight="24">
 <path android:fillColor="#8A9BA8" android:pathData="M8.59,16.59L13.17,12 8.59,7.41 10,6l6,6 -6,6 -1.41,-1.41z"/>
</vector>""")


# ------------------------------------------------------------- surfaces ----
put("drawable/bcx_bg.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#F9FCFE" android:centerColor="#EFF6FA" android:endColor="#E7F0F7"/>
</shape>""")

# Hero: a wide, quiet gradient panel rather than a flat rectangle.
put("drawable/bcx_hero.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="0" android:startColor="#FFFFFF" android:endColor="#E4F1F7"/>
 <stroke android:width="1dp" android:color="#D8E8F0"/>
 <corners android:radius="26dp"/>
</shape>""")

# Translucent card: the page gradient shows through, which is the "glass" part.
put("drawable/bcx_card.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#1F3E8F9B">
 <item>
  <shape android:shape="rectangle">
   <gradient android:angle="270" android:startColor="#FAFFFFFF" android:endColor="#F0F8FBFD"/>
   <stroke android:width="1dp" android:color="#E2ECF3"/>
   <corners android:radius="22dp"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_card_static.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#FAFFFFFF" android:endColor="#F0F8FBFD"/>
 <stroke android:width="1dp" android:color="#E2ECF3"/>
 <corners android:radius="22dp"/>
</shape>""")

put("drawable/bcx_tile.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#1F3E8F9B">
 <item>
  <shape android:shape="rectangle">
   <gradient android:angle="270" android:startColor="#FFFFFFFF" android:endColor="#F3F9FC"/>
   <stroke android:width="1dp" android:color="#E2ECF3"/>
   <corners android:radius="18dp"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_chip.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#E6F3F6"/>
 <stroke android:width="1dp" android:color="#D2E7EC"/>
 <corners android:radius="100dp"/>
</shape>""")

put("drawable/bcx_input.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#FFFFFFFF"/>
 <stroke android:width="1dp" android:color="#DCE8F0"/>
 <corners android:radius="14dp"/>
</shape>""")

put("drawable/bcx_icon_tile.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#263E8F9B">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#EBF5F8"/>
   <stroke android:width="1dp" android:color="#D8E9EF"/>
   <corners android:radius="13dp"/>
  </shape>
 </item>
</ripple>""")

# Primary action: deep teal gradient, white bold label. No outer glow.
put("drawable/bcx_play.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#40FFFFFF">
 <item>
  <shape android:shape="rectangle">
   <gradient android:angle="270" android:startColor="#57B0B9" android:endColor="#35838F"/>
   <corners android:radius="18dp"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_ghost.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#1F3E8F9B">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#00FFFFFF"/>
   <stroke android:width="1dp" android:color="#D5E4EC"/>
   <corners android:radius="18dp"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_dock.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#FDFEFF" android:endColor="#F1F8FB"/>
 <stroke android:width="1dp" android:color="#DEEAF2"/>
 <corners android:radius="26dp"/>
</shape>""")

put("drawable/bcx_logo.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="315" android:startColor="#6CC4CB" android:endColor="#2F7C8A"/>
 <corners android:radius="14dp"/>
</shape>""")


# --------------------------------------------------------------- colors ----
COLORS = {
    "minebutton_color": "#3E8F9B",
    "background_app": "#F0F6FA",
    "background_overlay": "#E3EDF4",
    "background_status_bar": "#F7FBFD",
    "background_bottom_bar": "#E8F1F7",
    "primary_text": "#1E2F3E",
    "secondary_text": "#6A7D8D",
}
colors_path = RES / "values/colors.xml"
colors_src = colors_path.read_text(encoding="utf-8")
for name, value in COLORS.items():
    colors_src, count = re.subn(
        r'(<color\s+name="%s"\s*>)[^<]*(</color>)' % name,
        r'\g<1>%s\g<2>' % value,
        colors_src,
    )
    if count != 1:
        raise SystemExit("colour anchor not found: %s" % name)
if "bcx_accent" not in colors_src:
    colors_src = colors_src.replace(
        "</resources>",
        '    <color name="bcx_accent">#3E8F9B</color>\n'
        '    <color name="bcx_text_primary">#1E2F3E</color>\n'
        '    <color name="bcx_text_secondary">#6A7D8D</color>\n'
        '    <color name="bcx_text_muted">#93A3B0</color>\n'
        '    <color name="bcx_hairline">#E2ECF3</color>\n'
        "</resources>",
    )
colors_path.write_text(colors_src, encoding="utf-8")
ET.parse(colors_path)


# ---------------------------------------------------------------- style ----
styles_path = RES / "values/styles.xml"
styles_src = styles_path.read_text(encoding="utf-8")
menu_button = """    <style name="LauncherMenuButton" parent="Widget.AppCompat.Button">
        <item name="android:background">@drawable/bcx_tile</item>
        <item name="android:textColor">#28394A</item>
        <item name="android:textAllCaps">false</item>
        <item name="android:textSize">13sp</item>
        <item name="android:gravity">center_vertical|start</item>
        <item name="android:paddingStart">16dp</item>
        <item name="android:paddingEnd">12dp</item>
        <item name="android:drawablePadding">10dp</item>
        <item name="android:stateListAnimator">@null</item>
        <item name="android:minHeight">0dp</item>
        <item name="android:minWidth">0dp</item>
    </style>

    <style name="LauncherMenuButton.Universal" parent="LauncherMenuButton">
        <item name="android:layout_height">52dp</item>
    </style>
"""
styles_src, count = re.subn(
    r'    <style name="LauncherMenuButton".*?</style>\s*'
    r'<style name="LauncherMenuButton\.Universal".*?</style>',
    menu_button.rstrip(),
    styles_src,
    flags=re.S,
)
if count != 1:
    raise SystemExit("LauncherMenuButton style block not found")
styles_path.write_text(styles_src, encoding="utf-8")
ET.parse(styles_path)


# ----------------------------------------------------------------- home ----
def menu_button(view_id, icon, label, extra=""):
    return """      <com.kdt.mcgui.LauncherMenuButton android:id="@+id/%s"
       style="@style/LauncherMenuButton.Universal"
       android:layout_width="0dp" android:layout_weight="1"
       android:drawableStart="@drawable/%s" android:text="%s"%s/>""" % (
        view_id, icon, label, extra)


def section(title, margin_top):
    return """     <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
      android:layout_marginTop="%s" android:layout_marginBottom="6dp"
      android:text="%s" android:textColor="#32485C" android:textSize="12sp"
      android:textStyle="bold" android:letterSpacing="0.02"/>""" % (margin_top, title)


def info_row(text):
    return """     <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
      android:layout_marginTop="7dp" android:text="%s" android:textColor="#6A7D8D"
      android:textSize="11sp" android:lineSpacingExtra="3dp"/>""" % text


def home(portrait=False):
    pad = "16dp" if portrait else "18dp"

    def tile_row(left, right, margin_top):
        top = (' android:layout_marginTop="%s"' % margin_top) if margin_top else ""
        return """     <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"%s
      android:orientation="horizontal">
%s
%s
     </LinearLayout>""" % (
            top,
            menu_button(left[0], left[1], left[2], ' android:layout_marginEnd="5dp"'),
            menu_button(right[0], right[1], right[2], ' android:layout_marginStart="5dp"'),
        )

    grid = "\n".join([
        section("快速开始", "12dp"),
        tile_row(("install_jar_button", "bcx_ic_mods", "安装模组 / 整合包"),
                 ("open_files_button", "bcx_ic_files", "游戏文件"), None),
        tile_row(("custom_control_button", "bcx_ic_controls", "按键与触控"),
                 ("share_logs_button", "bcx_ic_logs", "导出运行日志"), "8dp"),
        tile_row(("news_button", "bcx_ic_news", "项目资讯"),
                 ("discord_button", "bcx_ic_community", "社区"), "8dp"),
    ])

    about = "\n".join([
        section("运行环境", "14dp"),
        """     <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
      android:orientation="vertical" android:padding="16dp"
      android:background="@drawable/bcx_card_static">
      <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
       android:text="BlockCraft X 使用 Java 运行环境与 LWJGL 启动原生 Minecraft Java Edition，模组通过 Forge / Fabric 加载，与桌面版模组文件通用。"
       android:textColor="#52697A" android:textSize="11sp" android:lineSpacingExtra="4dp"/>
%s
%s
      <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
       android:layout_marginTop="12dp" android:orientation="horizontal">
       <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:background="@drawable/bcx_chip" android:paddingHorizontal="10dp"
        android:paddingVertical="4dp" android:text="真实 Java 版" android:textColor="#367F8B"
        android:textSize="9sp" android:textStyle="bold"/>
       <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:layout_marginStart="6dp" android:background="@drawable/bcx_chip"
        android:paddingHorizontal="10dp" android:paddingVertical="4dp"
        android:text="Forge · Fabric" android:textColor="#367F8B" android:textSize="9sp"
        android:textStyle="bold"/>
       <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
        android:layout_marginStart="6dp" android:background="@drawable/bcx_chip"
        android:paddingHorizontal="10dp" android:paddingVertical="4dp"
        android:text="性能优先" android:textColor="#367F8B" android:textSize="9sp"
        android:textStyle="bold"/>
      </LinearLayout>
     </LinearLayout>""" % (
            info_row("· 首次使用需要先在设置中选择 Java 运行环境。"),
            info_row("· 渲染以 OpenGL 为主，Vulkan 方向通过 Zink 等转译层实验性支持，"
                     "并非 Minecraft 原生 Vulkan 渲染。"),
        ),
    ])

    footer = """     <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
      android:layout_marginTop="14dp" android:text="BlockCraft X 0.1 Beta · 基于 Amethyst-Android / PojavLauncher 技术栈"
      android:textColor="#93A3B0" android:textSize="9sp"/>"""

    def spinner_row(weighted):
        outer_width = ('android:layout_width="0dp" android:layout_weight="1"'
                       if weighted else 'android:layout_width="match_parent"')
        return """   <LinearLayout %s android:layout_height="44dp"
    android:orientation="horizontal" android:gravity="center_vertical"
    android:paddingStart="6dp" android:paddingEnd="4dp" android:background="@drawable/bcx_input">
    <com.kdt.mcgui.mcVersionSpinner android:id="@+id/mc_version_spinner"
     android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
     android:background="@android:color/transparent" android:drawableEnd="@drawable/bcx_ic_chevron_gray"
     app:drawableEndSize="14dp" app:drawableStartIntegerScaling="true"
     app:drawableStartSize="30dp" app:drawableEndPadding="2dp"/>
    <ImageButton android:id="@+id/edit_profile_button" android:layout_width="36dp"
     android:layout_height="36dp" android:background="@drawable/bcx_icon_tile"
     android:src="@drawable/bcx_ic_edit" android:tint="#3E8F9B" android:padding="10dp"
     android:contentDescription="编辑游戏配置"/>
   </LinearLayout>""" % outer_width

    if portrait:
        dock = """  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:layout_marginStart="14dp" android:layout_marginEnd="14dp" android:layout_marginBottom="12dp"
   android:orientation="vertical" android:padding="12dp" android:elevation="8dp"
   android:background="@drawable/bcx_dock">
%s
   <Button android:id="@+id/play_button"
    android:layout_width="match_parent" android:layout_height="48dp" android:layout_marginTop="10dp"
    android:background="@drawable/bcx_play" android:text="启动游戏" android:textAllCaps="false"
    android:textColor="#FFFFFF" android:textSize="15sp" android:textStyle="bold"/>
  </LinearLayout>""" % spinner_row(False)
    else:
        dock = """  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:layout_marginStart="14dp" android:layout_marginEnd="14dp" android:layout_marginBottom="10dp"
   android:orientation="horizontal" android:gravity="center_vertical" android:padding="10dp"
   android:elevation="8dp" android:background="@drawable/bcx_dock">
%s
   <Button android:id="@+id/play_button"
    android:layout_width="176dp" android:layout_height="48dp" android:layout_marginStart="10dp"
    android:background="@drawable/bcx_play" android:text="启动游戏" android:textAllCaps="false"
    android:textColor="#FFFFFF" android:textSize="15sp" android:textStyle="bold"/>
  </LinearLayout>""" % spinner_row(True)

    return """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:app="http://schemas.android.com/apk/res-auto"
 android:id="@+id/fragment_menu_main"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@drawable/bcx_bg">

  <ScrollView android:layout_width="match_parent" android:layout_height="0dp"
   android:layout_weight="1" android:fillViewport="false" android:clipToPadding="false"
   android:scrollbarStyle="outsideOverlay">
   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:orientation="vertical" android:paddingStart="%(pad)s" android:paddingEnd="%(pad)s"
    android:paddingTop="4dp" android:paddingBottom="16dp">
%(grid)s

%(about)s

%(footer)s
   </LinearLayout>
  </ScrollView>

%(dock)s

  <View android:id="@+id/_background_display_view" android:layout_width="0dp"
   android:layout_height="0dp" android:visibility="gone"/>
</LinearLayout>""" % {
        "pad": pad,
        "grid": grid,
        "about": about,
        "footer": footer,
        "dock": dock,
    }


put("layout-land/fragment_launcher.xml", home(False))
put("layout/fragment_launcher.xml", home(True))


# ------------------------------------------------------------- activity ----
put("layout-land/activity_pojav_launcher.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@drawable/bcx_bg">

 <LinearLayout android:layout_width="match_parent" android:layout_height="56dp"
  android:orientation="horizontal" android:gravity="center_vertical"
  android:paddingStart="16dp" android:paddingEnd="16dp">
  <TextView android:layout_width="32dp" android:layout_height="32dp"
   android:background="@drawable/bcx_logo" android:gravity="center" android:text="B"
   android:textColor="#FFFFFF" android:textSize="16sp" android:textStyle="bold"/>
  <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
   android:layout_weight="1" android:layout_marginStart="10dp" android:orientation="vertical">
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:text="BlockCraft X" android:textColor="#17293A" android:textSize="15sp"
    android:textStyle="bold"/>
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:text="MINECRAFT JAVA EDITION" android:textColor="#8A9BA8" android:textSize="8sp"
    android:letterSpacing="0.14"/>
  </LinearLayout>
  <com.kdt.mcgui.mcAccountSpinner android:id="@+id/account_spinner"
   android:layout_width="200dp" android:layout_height="44dp"
   android:background="@drawable/bcx_input" android:dropDownWidth="wrap_content"
   android:dropDownVerticalOffset="46dp"/>
  <ImageButton android:id="@+id/setting_button" android:layout_width="40dp"
   android:layout_height="40dp" android:layout_marginStart="8dp"
   android:background="@drawable/bcx_icon_tile" android:src="@drawable/bcx_ic_settings"
   android:padding="9dp" android:contentDescription="设置"/>
 </LinearLayout>

 <androidx.fragment.app.FragmentContainerView android:id="@+id/container_fragment"
  android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"/>

 <com.kdt.mcgui.ProgressLayout android:id="@+id/progress_layout"
  android:layout_width="match_parent" android:layout_height="wrap_content"/>
</LinearLayout>""")


# -------------------------------------------------------- profile editor ----
def input_row(spinner_id, button_id):
    return """     <LinearLayout android:layout_width="match_parent" android:layout_height="44dp"
      android:layout_marginTop="6dp" android:orientation="horizontal" android:gravity="center_vertical">
      <TextView android:id="@+id/%s" android:layout_width="0dp" android:layout_height="match_parent"
       android:layout_weight="1" android:gravity="center_vertical" android:paddingHorizontal="12dp"
       android:background="@drawable/bcx_input" android:textColor="#28394A" android:textSize="12sp"
       android:maxLines="1" android:ellipsize="end"/>
      <Button android:id="@+id/%s" android:layout_width="wrap_content" android:layout_height="match_parent"
       android:layout_marginStart="8dp" android:background="@drawable/bcx_tile"
       android:minWidth="0dp" android:minHeight="0dp" android:paddingHorizontal="18dp"
       android:text="@string/global_select" android:textAllCaps="false" android:textColor="#3E8F9B"
       android:textSize="12sp"/>
     </LinearLayout>""" % (spinner_id, button_id)


profile_editor = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@drawable/bcx_bg" android:padding="16dp">

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:orientation="horizontal" android:gravity="center_vertical" android:paddingBottom="10dp">
  <ImageView android:id="@+id/vprof_editor_profile_icon" android:layout_width="44dp"
   android:layout_height="44dp" android:contentDescription="配置图标"/>
  <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
   android:layout_weight="1" android:layout_marginStart="12dp" android:orientation="vertical">
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:text="游戏配置" android:textColor="#17293A" android:textSize="17sp"
    android:textStyle="bold"/>
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:layout_marginTop="1dp" android:text="版本、运行环境与渲染方式"
    android:textColor="#8A9BA8" android:textSize="10sp"/>
  </LinearLayout>
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
   android:background="@drawable/bcx_chip" android:paddingHorizontal="11dp"
   android:paddingVertical="5dp" android:text="PROFILE" android:textColor="#367F8B"
   android:textSize="9sp" android:textStyle="bold" android:letterSpacing="0.10"/>
 </LinearLayout>

 <ScrollView android:layout_width="match_parent" android:layout_height="0dp"
  android:layout_weight="1" android:fillViewport="true" android:clipToPadding="false">
  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="horizontal">

   <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
    android:layout_weight="1" android:orientation="vertical" android:padding="16dp"
    android:background="@drawable/bcx_card_static">
    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
     android:text="基础信息" android:textColor="#17293A" android:textSize="13sp"
     android:textStyle="bold"/>
%(name_label)s
%(name_input)s
%(version)s
%(control)s
   </LinearLayout>

   <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
    android:layout_weight="1" android:layout_marginStart="12dp" android:orientation="vertical"
    android:padding="16dp" android:background="@drawable/bcx_card_static">
    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
     android:text="运行与渲染" android:textColor="#17293A" android:textSize="13sp"
     android:textStyle="bold"/>
%(jvm)s
%(path)s
%(runtime)s
%(renderer)s
    <CheckBox android:id="@+id/vprof_editor_profile_angle" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:layout_marginTop="12dp"
     android:text="@string/use_angle_checkbox" android:textColor="#52697A" android:textSize="11sp"/>
   </LinearLayout>
  </LinearLayout>
 </ScrollView>

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="12dp" android:orientation="horizontal">
  <Button android:id="@+id/vprof_editor_save_button"
   android:layout_width="0dp" android:layout_height="52dp" android:layout_weight="1"
   android:background="@drawable/bcx_play" android:text="@string/global_save"
   android:textAllCaps="false" android:textColor="#FFFFFF" android:textSize="14sp"
   android:textStyle="bold"/>
  <Button android:id="@+id/vprof_editor_delete_button"
   android:layout_width="0dp" android:layout_height="52dp" android:layout_weight="1"
   android:layout_marginStart="12dp" android:background="@drawable/bcx_ghost"
   android:text="@string/global_delete" android:textAllCaps="false" android:textColor="#B4685F"
   android:textSize="14sp"/>
 </LinearLayout>
</LinearLayout>""" % {
    "name_label": """    <TextView android:id="@+id/vprof_editor_profile_name_sub"
     android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="14dp" android:text="@string/profiles_profile_name"
     android:textColor="#6A7D8D" android:textSize="10sp"/>""",
    "name_input": """    <EditText android:id="@+id/vprof_editor_profile_name"
     android:layout_width="match_parent" android:layout_height="44dp" android:layout_marginTop="6dp"
     android:background="@drawable/bcx_input" android:paddingHorizontal="12dp"
     android:textColor="#28394A" android:textColorHint="#A6B4BF" android:textSize="12sp"
     android:inputType="textPersonName" android:importantForAutofill="no"/>""",
    "version": """    <TextView android:id="@+id/textView4" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:layout_marginTop="14dp"
     android:text="@string/profiles_profile_version" android:textColor="#6A7D8D"
     android:textSize="10sp"/>
%s""" % input_row("vprof_editor_version_spinner", "vprof_editor_version_button"),
    "control": """    <TextView android:id="@+id/textView7" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:layout_marginTop="14dp"
     android:text="@string/default_control" android:textColor="#6A7D8D" android:textSize="10sp"/>
%s""" % input_row("vprof_editor_ctrl_spinner", "vprof_editor_ctrl_button"),
    "jvm": """    <TextView android:id="@+id/textView6" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:layout_marginTop="14dp"
     android:text="@string/pvc_jvmArgs" android:textColor="#6A7D8D" android:textSize="10sp"/>
    <EditText android:id="@+id/vprof_editor_jre_args" android:layout_width="match_parent"
     android:layout_height="44dp" android:layout_marginTop="6dp" android:background="@drawable/bcx_input"
     android:paddingHorizontal="12dp" android:textColor="#28394A" android:textColorHint="#A6B4BF"
     android:textSize="12sp" android:inputType="text" android:importantForAutofill="no"/>""",
    "path": """    <TextView android:id="@+id/vprof_editor_beginPathView" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:layout_marginTop="14dp"
     android:text="自定义游戏目录" android:textColor="#6A7D8D" android:textSize="10sp"/>
%s""" % input_row("vprof_editor_path", "vprof_editor_path_button"),
    "runtime": """    <TextView android:id="@+id/textView2" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:layout_marginTop="14dp"
     android:text="@string/pedit_java_runtime" android:textColor="#6A7D8D" android:textSize="10sp"/>
    <Spinner android:id="@+id/vprof_editor_spinner_runtime" android:layout_width="match_parent"
     android:layout_height="44dp" android:layout_marginTop="6dp" android:background="@drawable/bcx_input"
     android:paddingHorizontal="12dp"/>""",
    "renderer": """    <TextView android:id="@+id/textView3" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:layout_marginTop="14dp"
     android:text="@string/pedit_renderer" android:textColor="#6A7D8D" android:textSize="10sp"/>
    <Spinner android:id="@+id/vprof_editor_profile_renderer" android:layout_width="match_parent"
     android:layout_height="44dp" android:layout_marginTop="6dp" android:background="@drawable/bcx_input"
     android:paddingHorizontal="12dp"/>""",
}
put("layout-land/fragment_profile_editor.xml", profile_editor)


# ------------------------------------------------------------ file picker ----
put("layout-land/fragment_file_selector.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@drawable/bcx_bg" android:padding="16dp">

 <LinearLayout android:layout_width="match_parent" android:layout_height="56dp"
  android:orientation="horizontal" android:gravity="center_vertical">
  <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
   android:layout_weight="1" android:orientation="vertical">
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:text="文件管理" android:textColor="#17293A" android:textSize="17sp"
    android:textStyle="bold"/>
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:layout_marginTop="1dp" android:text="WORLD · MODS · RESOURCEPACKS"
    android:textColor="#8A9BA8" android:textSize="8sp" android:letterSpacing="0.12"/>
  </LinearLayout>
  <TextView android:id="@+id/file_selector_current_path" android:layout_width="0dp"
   android:layout_height="wrap_content" android:layout_weight="1" android:gravity="end"
   android:maxLines="1" android:ellipsize="middle" android:text="." android:textColor="#52697A"
   android:textSize="10sp"/>
 </LinearLayout>

 <com.kdt.pickafile.FileListView android:id="@+id/file_selector"
  android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"
  android:layout_marginTop="10dp" android:background="@drawable/bcx_card_static"
  android:padding="6dp"/>

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="12dp" android:orientation="horizontal">
  <Button android:id="@+id/file_selector_create_folder"
   android:layout_width="0dp" android:layout_height="50dp" android:layout_weight="1"
   android:layout_marginEnd="6dp" android:background="@drawable/bcx_ghost"
   android:text="@string/folder_fragment_create" android:textAllCaps="false"
   android:textColor="#52697A" android:textSize="13sp"/>
  <Button android:id="@+id/file_selector_select_folder"
   android:layout_width="0dp" android:layout_height="50dp" android:layout_weight="1"
   android:layout_marginStart="6dp" android:background="@drawable/bcx_play"
   android:text="@string/folder_fragment_select" android:textAllCaps="false"
   android:textColor="#FFFFFF" android:textSize="13sp" android:textStyle="bold"/>
 </LinearLayout>
</LinearLayout>""")

put("layout-land/fragment_mod_search.xml", """<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout
 xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:app="http://schemas.android.com/apk/res-auto"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:background="@drawable/bcx_bg" android:padding="16dp">

 <LinearLayout android:id="@+id/search_mod_overlay" android:layout_width="match_parent"
  android:layout_height="wrap_content" android:orientation="vertical"
  app:layout_constraintTop_toTopOf="parent">
  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="horizontal" android:gravity="center_vertical">
   <EditText android:id="@+id/search_mod_edittext" android:layout_width="0dp"
    android:layout_height="48dp" android:layout_weight="1" android:singleLine="true"
    android:hint="@string/hint_search_modpack" android:inputType="textPersonName"
    android:paddingHorizontal="16dp" android:background="@drawable/bcx_input"
    android:textColor="#28394A" android:textColorHint="#A6B4BF" android:textSize="12sp"
    android:importantForAutofill="no"/>
   <ImageButton android:id="@+id/search_mod_filter" android:layout_width="48dp"
    android:layout_height="48dp" android:layout_marginStart="10dp"
    android:background="@drawable/bcx_icon_tile" android:src="@drawable/ic_filter"
    android:tint="#3E8F9B"
    android:contentDescription="筛选" android:padding="12dp"/>
  </LinearLayout>
  <ProgressBar android:id="@+id/search_mod_progressbar"
   style="?android:attr/progressBarStyleHorizontal" android:layout_width="match_parent"
   android:layout_height="2dp" android:layout_marginTop="8dp" android:visibility="gone"/>
 </LinearLayout>

 <androidx.recyclerview.widget.RecyclerView android:id="@+id/search_mod_list"
  android:layout_width="match_parent" android:layout_height="0dp" android:layout_marginTop="10dp"
  android:clipToPadding="false" android:padding="6dp"
  android:background="@drawable/bcx_card_static"
  app:layout_constraintTop_toBottomOf="@id/search_mod_overlay"
  app:layout_constraintBottom_toBottomOf="parent"/>

 <TextView android:id="@+id/search_mod_status_text" android:layout_width="wrap_content"
  android:layout_height="wrap_content" android:text=" " android:textColor="#6A7D8D"
  android:textSize="12sp" android:visibility="gone"
  app:layout_constraintTop_toTopOf="@id/search_mod_list"
  app:layout_constraintBottom_toBottomOf="@id/search_mod_list"
  app:layout_constraintStart_toStartOf="@id/search_mod_list"
  app:layout_constraintEnd_toEndOf="@id/search_mod_list"/>
</androidx.constraintlayout.widget.ConstraintLayout>""")

put("layout-land/fragment_mod_version_list.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@drawable/bcx_bg" android:padding="16dp">

 <LinearLayout android:layout_width="match_parent" android:layout_height="56dp"
  android:orientation="horizontal" android:gravity="center_vertical">
  <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
   android:layout_weight="1" android:orientation="vertical">
   <TextView android:id="@+id/title_textview" android:layout_width="wrap_content"
    android:layout_height="wrap_content" android:text="@string/forge_dl_select_version"
    android:textColor="#17293A" android:textSize="17sp" android:textStyle="bold"/>
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:layout_marginTop="1dp" android:text="MOD LOADER · VERSION CATALOG"
    android:textColor="#8A9BA8" android:textSize="8sp" android:letterSpacing="0.12"/>
  </LinearLayout>
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
   android:background="@drawable/bcx_chip" android:paddingHorizontal="11dp"
   android:paddingVertical="5dp" android:text="可下载" android:textColor="#367F8B"
   android:textSize="9sp" android:textStyle="bold"/>
 </LinearLayout>

 <View android:id="@+id/view" android:layout_width="match_parent" android:layout_height="1dp"
  android:layout_marginTop="4dp" android:background="#E2ECF3"/>

 <ExpandableListView android:id="@+id/mod_dl_expandable_version_list"
  android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"
  android:layout_marginTop="10dp" android:padding="6dp" android:divider="@null"
  android:childDivider="#00000000" android:background="@drawable/bcx_card_static"
  android:scrollbarThumbVertical="@color/bcx_scrollbar_thumb"/>

 <LinearLayout android:id="@+id/mod_dl_retry_layout" android:layout_width="match_parent"
  android:layout_height="wrap_content" android:layout_marginTop="10dp" android:orientation="horizontal"
  android:gravity="center_vertical" android:padding="12dp"
  android:background="@drawable/bcx_card_static" android:visibility="gone">
  <TextView android:layout_width="0dp" android:layout_height="wrap_content"
   android:layout_weight="1" android:text="@string/modloader_dl_failed_to_load_list"
   android:textColor="#B4685F" android:textSize="11sp" android:textStyle="bold"/>
  <Button android:id="@+id/forge_installer_retry_button" android:layout_width="wrap_content"
   android:layout_height="40dp" android:background="@drawable/bcx_tile" android:minWidth="0dp"
   android:minHeight="0dp" android:paddingHorizontal="18dp" android:text="@string/global_retry"
   android:textAllCaps="false" android:textColor="#3E8F9B" android:textSize="12sp"/>
 </LinearLayout>

 <ProgressBar android:id="@+id/mod_dl_list_progress"
  style="@style/Widget.AppCompat.ProgressBar.Horizontal" android:layout_width="match_parent"
  android:layout_height="2dp" android:layout_marginTop="8dp" android:indeterminate="true"/>
</LinearLayout>""")


# ------------------------------------------------------------ settings ----
# The preference screens were the last legacy surface: pure white icons on a
# white card, one painted overlay per row, English-only option text and no
# grouping. Style them at the theme level so every upstream preference XML
# (main / video / java / control / misc / renderer / experimental) inherits the
# same language as the home page without touching a single preference key.

SETTING_ICONS = {
    "bcx_ic_experimental": "M19.8,18.4L14,10.67V6.5l1.35,-1.69C15.61,4.48 15.38,4 14.96,4H9.04C8.62,4 8.39,4.48 8.65,4.81L10,6.5v4.17L4.2,18.4C3.71,19.06 4.18,20 5,20h14C19.82,20 20.29,19.06 19.8,18.4z",
    "bcx_ic_language": "M11.99,2C6.47,2 2,6.48 2,12s4.47,10 9.99,10C17.52,22 22,17.52 22,12S17.52,2 11.99,2zM18.92,8h-2.95c-0.32,-1.25 -0.78,-2.45 -1.38,-3.56 1.84,0.63 3.37,1.91 4.33,3.56zM12,4.04c0.83,1.2 1.48,2.53 1.91,3.96h-3.82c0.43,-1.43 1.08,-2.76 1.91,-3.96zM4.26,14C4.1,13.36 4,12.69 4,12s0.1,-1.36 0.26,-2h3.38c-0.08,0.66 -0.14,1.32 -0.14,2 0,0.68 0.06,1.34 0.14,2H4.26zM5.08,16h2.95c0.32,1.25 0.78,2.45 1.38,3.56 -1.84,-0.63 -3.37,-1.9 -4.33,-3.56zM8.03,8H5.08c0.96,-1.66 2.49,-2.93 4.33,-3.56C8.81,5.55 8.35,6.75 8.03,8zM12,19.96c-0.83,-1.2 -1.48,-2.53 -1.91,-3.96h3.82c-0.43,1.43 -1.08,2.76 -1.91,3.96zM14.34,14H9.66c-0.09,-0.66 -0.16,-1.32 -0.16,-2 0,-0.68 0.07,-1.35 0.16,-2h4.68c0.09,0.65 0.16,1.32 0.16,2 0,0.68 -0.07,1.34 -0.16,2zM14.59,19.56c0.6,-1.11 1.06,-2.31 1.38,-3.56h2.95c-0.96,1.65 -2.49,2.93 -4.33,3.56zM16.36,14c0.08,-0.66 0.14,-1.32 0.14,-2 0,-0.68 -0.06,-1.34 -0.14,-2h3.38c0.16,0.64 0.26,1.31 0.26,2s-0.1,1.36 -0.26,2h-3.38z",
    "bcx_ic_bell": "M12,22c1.1,0 2,-0.9 2,-2h-4C10,21.1 10.9,22 12,22zM18,16v-5c0,-3.07 -1.63,-5.64 -4.5,-6.32V4c0,-0.83 -0.67,-1.5 -1.5,-1.5S10.5,3.17 10.5,4v0.68C7.64,5.36 6,7.92 6,11v5l-2,2v1h16v-1L18,16z",
    "bcx_ic_mic": "M12,14c1.66,0 2.99,-1.34 2.99,-3L15,5c0,-1.66 -1.34,-3 -3,-3S9,3.34 9,5v6C9,12.66 10.34,14 12,14zM17.3,11c0,3 -2.54,5.1 -5.3,5.1S6.7,14 6.7,11H5c0,3.41 2.72,6.23 6,6.72V21h2v-3.28c3.28,-0.48 6,-3.3 6,-6.72H17.3z",
}
for name, path in SETTING_ICONS.items():
    put("drawable/%s.xml" % name, """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
 android:width="24dp" android:height="24dp"
 android:viewportWidth="24" android:viewportHeight="24"
 android:tint="#3E8F9B">
 <path android:fillColor="#FFFFFF" android:pathData="%s"/>
</vector>""" % path)

# Upstream setting icons are white/grey, so they disappear on a light card.
# Tint them at the vector root instead of duplicating 14 more drawables.
TINTED_ICONS = [
    "ic_setting_control_scale", "ic_setting_engine", "ic_setting_gesture_disable",
    "ic_setting_gesture_time", "ic_setting_hash_verification", "ic_setting_hide_notch",
    "ic_setting_java_runtime", "ic_setting_misc", "ic_setting_mouse_speed",
    "ic_setting_pointer_scale", "ic_setting_ram", "ic_setting_screen_resolution",
    "ic_setting_video", "ic_menu_custom_controls", "ic_arrow_back_white",
]
for name in TINTED_ICONS:
    icon_path = RES / ("drawable/%s.xml" % name)
    if not icon_path.is_file():
        raise SystemExit("settings icon missing: %s" % icon_path)
    icon_src = icon_path.read_text(encoding="utf-8")
    if "android:tint=" in icon_src:
        icon_src = re.sub(r'android:tint="[^"]*"', 'android:tint="#3E8F9B"', icon_src, count=1)
    else:
        opening = re.search(r"<vector\b[^>]*>", icon_src)
        if opening is None:
            raise SystemExit("settings icon is not a vector: %s" % icon_path)
        tag = opening.group(0)
        icon_src = icon_src.replace(tag, tag[:-1] + '\n    android:tint="#3E8F9B">', 1)
    icon_path.write_text(icon_src, encoding="utf-8")
    ET.parse(icon_path)

put("drawable/bcx_pref_row.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#1A3E8F9B">
 <item>
  <shape android:shape="rectangle">
   <gradient android:angle="270" android:startColor="#FFFFFFFF" android:endColor="#F5FAFC"/>
   <stroke android:width="1dp" android:color="#E2ECF3"/>
   <corners android:radius="18dp"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_pref_back.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#263E8F9B">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#EAF5F7"/>
   <stroke android:width="1dp" android:color="#D5E7EC"/>
   <corners android:radius="16dp"/>
  </shape>
 </item>
</ripple>""")

put("layout/bcx_preference_row.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginTop="4dp"
    android:layout_marginBottom="4dp"
    android:minHeight="56dp"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:background="@drawable/bcx_pref_row"
    android:paddingStart="14dp"
    android:paddingEnd="12dp"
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
            android:maxLines="1"
            android:ellipsize="end"
            android:textColor="#1E2F3E"
            android:textSize="14sp"/>

        <TextView
            android:id="@android:id/summary"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="3dp"
            android:maxLines="2"
            android:ellipsize="end"
            android:textColor="#6A7D8D"
            android:textSize="11sp"/>
    </LinearLayout>

    <ImageView
        android:layout_width="14dp"
        android:layout_height="14dp"
        android:layout_marginStart="10dp"
        android:src="@drawable/bcx_ic_chevron_right"
        android:importantForAccessibility="no"/>
</LinearLayout>""")

put("layout/bcx_preference_switch.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginTop="4dp"
    android:layout_marginBottom="4dp"
    android:minHeight="56dp"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:background="@drawable/bcx_pref_row"
    android:paddingStart="14dp"
    android:paddingEnd="12dp"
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
            android:maxLines="1"
            android:ellipsize="end"
            android:textColor="#1E2F3E"
            android:textSize="14sp"/>

        <TextView
            android:id="@android:id/summary"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="3dp"
            android:maxLines="2"
            android:ellipsize="end"
            android:textColor="#6A7D8D"
            android:textSize="11sp"/>
    </LinearLayout>

    <androidx.appcompat.widget.SwitchCompat
        android:id="@android:id/switch_widget"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:layout_marginStart="8dp"
        android:clickable="false"
        android:focusable="false"/>
</LinearLayout>""")

put("layout/bcx_preference_seekbar.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:layout_marginTop="4dp"
    android:layout_marginBottom="4dp"
    android:minHeight="56dp"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:background="@drawable/bcx_pref_row"
    android:clipChildren="false"
    android:paddingStart="14dp"
    android:paddingEnd="14dp"
    android:paddingTop="10dp"
    android:paddingBottom="8dp">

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

        <LinearLayout
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:orientation="horizontal"
            android:gravity="center_vertical">

            <TextView
                android:id="@android:id/title"
                android:layout_width="0dp"
                android:layout_height="wrap_content"
                android:layout_weight="1"
                android:maxLines="1"
                android:ellipsize="end"
                android:textColor="#1E2F3E"
                android:textSize="14sp"/>

            <TextView
                android:id="@id/seekbar_value"
                android:layout_width="wrap_content"
                android:layout_height="wrap_content"
                android:layout_marginStart="10dp"
                android:minWidth="44dp"
                android:gravity="end"
                android:maxLines="1"
                android:textColor="#3E8F9B"
                android:textSize="13sp"
                android:textStyle="bold"/>
        </LinearLayout>

        <TextView
            android:id="@android:id/summary"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="3dp"
            android:maxLines="2"
            android:ellipsize="end"
            android:textColor="#6A7D8D"
            android:textSize="11sp"/>

        <SeekBar
            android:id="@id/seekbar"
            android:layout_width="match_parent"
            android:layout_height="wrap_content"
            android:layout_marginTop="2dp"
            android:paddingStart="0dp"
            android:paddingEnd="0dp"
            android:background="@null"
            android:clickable="false"
            android:focusable="false"/>
    </LinearLayout>
</LinearLayout>""")

put("layout/bcx_preference_category.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="wrap_content"
    android:orientation="vertical"
    android:paddingStart="10dp"
    android:paddingEnd="10dp"
    android:paddingTop="16dp"
    android:paddingBottom="6dp">

    <TextView
        android:id="@android:id/title"
        android:layout_width="match_parent"
        android:layout_height="wrap_content"
        android:maxLines="1"
        android:ellipsize="end"
        android:letterSpacing="0.08"
        android:textColor="#3E8F9B"
        android:textSize="11sp"
        android:textStyle="bold"/>
</LinearLayout>""")

put("layout/bcx_preference_back.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:layout_width="match_parent"
    android:layout_height="44dp"
    android:layout_marginTop="4dp"
    android:layout_marginBottom="2dp"
    android:orientation="horizontal"
    android:gravity="center_vertical"
    android:background="@drawable/bcx_pref_back"
    android:paddingStart="14dp"
    android:paddingEnd="14dp">

    <ImageView
        android:id="@android:id/icon"
        android:layout_width="18dp"
        android:layout_height="18dp"
        android:layout_marginEnd="8dp"
        android:scaleType="fitCenter"
        android:importantForAccessibility="no"/>

    <TextView
        android:id="@android:id/title"
        android:layout_width="wrap_content"
        android:layout_height="wrap_content"
        android:textColor="#3E8F9B"
        android:textSize="13sp"
        android:textStyle="bold"/>
</LinearLayout>""")

# Theme-level wiring: every preference list, including the ones declared deep
# inside the video/java/renderer screens, now uses the three row layouts.
styles_path = RES / "values/styles.xml"
styles_src = styles_path.read_text(encoding="utf-8")
preference_theme = """    <style name="BlockCraftPreferenceTheme" parent="@style/PreferenceThemeOverlay.v14.Material">
        <item name="android:textColorPrimary">@color/primary_text</item>
        <item name="android:textColorSecondary">@color/secondary_text</item>
        <item name="colorAccent">@color/minebutton_color</item>
        <item name="preferenceStyle">@style/BlockCraftPreferenceRow</item>
        <item name="switchPreferenceStyle">@style/BlockCraftPreferenceSwitchRow</item>
        <item name="switchPreferenceCompatStyle">@style/BlockCraftPreferenceSwitchRow</item>
        <item name="seekBarPreferenceStyle">@style/BlockCraftPreferenceSeekBarRow</item>
        <item name="dialogPreferenceStyle">@style/BlockCraftPreferenceRow</item>
        <item name="editTextPreferenceStyle">@style/BlockCraftPreferenceRow</item>
        <item name="preferenceCategoryStyle">@style/BlockCraftPreferenceCategory</item>
    </style>

    <style name="BlockCraftPreferenceRow">
        <item name="android:layout">@layout/bcx_preference_row</item>
        <item name="android:iconSpaceReserved">true</item>
    </style>

    <style name="BlockCraftPreferenceSwitchRow">
        <item name="android:layout">@layout/bcx_preference_switch</item>
        <item name="android:iconSpaceReserved">true</item>
    </style>

    <style name="BlockCraftPreferenceSeekBarRow">
        <item name="android:layout">@layout/bcx_preference_seekbar</item>
        <item name="android:iconSpaceReserved">true</item>
    </style>

    <style name="BlockCraftPreferenceCategory">
        <item name="android:layout">@layout/bcx_preference_category</item>
    </style>"""
styles_src, count = re.subn(
    r'    <style name="BlockCraftPreferenceTheme".*?</style>',
    preference_theme,
    styles_src,
    flags=re.S,
)
if count != 1:
    raise SystemExit("BlockCraftPreferenceTheme style not found")
styles_path.write_text(styles_src, encoding="utf-8")
ET.parse(styles_path)

# Option text: the upstream English resource contains a crude word and the
# automatic-JRE switch is hard-coded English in Java. Keep the keys, fix the
# copy, and give both a Chinese translation next to it.
def set_string(relative, name, value):
    path = RES / relative
    src = path.read_text(encoding="utf-8")
    src, hits = re.subn(
        r'(<string\s+name="%s"[^>]*>)[^<]*(</string>)' % name,
        lambda m: m.group(1) + value + m.group(2),
        src,
    )
    if hits not in (0, 1):
        raise SystemExit("string %s is duplicated in %s" % (name, relative))
    path.write_text(src, encoding="utf-8")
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


set_string("values/strings.xml", "preference_category_experimental_settings",
           "Experimental features")
set_string("values-zh-rCN/strings.xml", "preference_category_experimental_settings",
           "实验性功能")
# The microphone row asked for notification permission in both languages.
set_string("values/strings.xml", "preference_ask_for_microphone_description",
           "Click to re-request the microphone permission, required for voice chat mods like Simple Voice Chat.")
set_string("values-zh-rCN/strings.xml", "preference_ask_for_microphone_description",
           "点击以重新请求麦克风权限，Simple Voice Chat 等语音聊天模组需要此权限。")
# The vsync row re-used the sustained-performance description.
set_string("values/strings.xml", "preference_force_vsync_description",
           "Force the game to sync with the display refresh rate to reduce tearing.")
set_string("values-zh-rCN/strings.xml", "preference_force_vsync_description",
           "强制游戏与屏幕刷新率同步，可减少画面撕裂。")
add_strings("values/strings.xml", {
    "bcx_autojre_title": "Disable automatic runtime selection",
    "bcx_autojre_summary": "BlockCraft X will not pick a Java runtime automatically. Choose the runtime you want in the runtime list.",
})
add_strings("values-zh-rCN/strings.xml", {
    "bcx_autojre_title": "禁用自动选择 Java 运行时",
    "bcx_autojre_summary": "启动时不再自动挑选 Java 运行时，请在运行时列表中手动指定。",
})

# Main settings: group the loose permission toggles into a second category and
# give the experimental entry the icon it was always missing.
put("xml/pref_main.xml", """<?xml version="1.0" encoding="utf-8"?>
<PreferenceScreen xmlns:android="http://schemas.android.com/apk/res/android">

    <net.kdt.pojavlaunch.prefs.BackButtonPreference/>

    <PreferenceCategory android:title="@string/preference_category_main_categories">
        <Preference
            android:key="video_screen_setting"
            android:title="@string/preference_video_title"
            android:summary="@string/preference_video_description"
            android:fragment="net.kdt.pojavlaunch.prefs.screens.LauncherPreferenceVideoFragment"
            android:icon="@drawable/ic_setting_video"/>
        <Preference
            android:key="control_screen_setting"
            android:title="@string/preference_control_title"
            android:summary="@string/preference_control_description"
            android:fragment="net.kdt.pojavlaunch.prefs.screens.LauncherPreferenceControlFragment"
            android:icon="@drawable/ic_menu_custom_controls"/>
        <Preference
            android:key="java_screen_setting"
            android:title="@string/preference_java_title"
            android:summary="@string/preference_java_description"
            android:fragment="net.kdt.pojavlaunch.prefs.screens.LauncherPreferenceJavaFragment"
            android:icon="@drawable/ic_setting_java_runtime"/>
        <Preference
            android:key="misc_screen_setting"
            android:title="@string/preference_misc_title"
            android:summary="@string/preference_misc_description"
            android:fragment="net.kdt.pojavlaunch.prefs.screens.LauncherPreferenceMiscellaneousFragment"
            android:icon="@drawable/ic_setting_misc"/>
        <Preference
            android:key="experimental_screen_setting"
            android:title="@string/preference_experimental_title"
            android:summary="@string/preference_experimental_description"
            android:fragment="net.kdt.pojavlaunch.prefs.screens.LauncherPreferenceExperimentalFragment"
            android:icon="@drawable/bcx_ic_experimental"/>
    </PreferenceCategory>

    <PreferenceCategory android:title="@string/preference_category_miscellaneous">
        <SwitchPreference
            android:key="force_english"
            android:title="@string/preference_force_english_title"
            android:summary="@string/preference_force_english_description"
            android:icon="@drawable/bcx_ic_language"/>
        <Preference
            android:key="notification_permission_request"
            android:title="@string/preference_ask_for_notification_title"
            android:summary="@string/preference_ask_for_notification_description"
            android:icon="@drawable/bcx_ic_bell"/>
        <Preference
            android:key="microphone_permission_request"
            android:title="@string/preference_ask_for_microphone_title"
            android:summary="@string/preference_ask_for_microphone_description"
            android:icon="@drawable/bcx_ic_mic"/>
    </PreferenceCategory>
</PreferenceScreen>""")

# Java runtime screen: same order, but icons for the runtime picker and the RAM
# slider, and a localized title for the automatic-selection switch.
put("xml/pref_java.xml", """<?xml version="1.0" encoding="utf-8"?>
<PreferenceScreen xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app2="http://schemas.android.com/apk/res-auto">

    <net.kdt.pojavlaunch.prefs.BackButtonPreference/>

    <PreferenceCategory android:title="@string/preference_category_java_tweaks">
        <Preference
            android:key="install_jre"
            android:persistent="false"
            android:icon="@drawable/ic_setting_java_runtime"
            android:title="@string/multirt_title"
            android:summary="@string/multirt_subtitle"/>
        <net.kdt.pojavlaunch.prefs.CustomSeekBarPreference
            android:key="allocation"
            android:icon="@drawable/ic_setting_ram"
            android:title="@string/mcl_memory_allocation"
            android:summary="@string/mcl_memory_allocation_subtitle"
            app2:showSeekBarValue="true"
            app2:min="@integer/memory_seekbar_min"
            app2:seekBarIncrement="@integer/memory_seekbar_increment"
            app2:selectable="false"/>
        <androidx.preference.EditTextPreference
            android:key="javaArgs"
            android:title="@string/mcl_setting_title_javaargs"
            android:summary="@string/mcl_setting_subtitle_javaargs"
            android:dialogTitle="@string/mcl_setting_title_javaargs"
            android:singleLine="true"/>
        <SwitchPreference
            android:key="disable_autojre_select"
            android:defaultValue="false"
            android:title="@string/bcx_autojre_title"
            android:summary="@string/bcx_autojre_summary"/>
    </PreferenceCategory>
</PreferenceScreen>""")

# The controls screen used app2:icon, which Preference ignores, so the entry
# silently rendered without an icon.
control_path = RES / "xml/pref_control.xml"
control_src = control_path.read_text(encoding="utf-8")
control_src, count = re.subn(r'app2:icon="@drawable/ic_menu_custom_controls"',
                             'android:icon="@drawable/ic_menu_custom_controls"',
                             control_src)
if count != 1:
    raise SystemExit("pref_control icon anchor not found")
control_path.write_text(control_src, encoding="utf-8")
ET.parse(control_path)

# Java side: drop the per-row painted cards (rows now carry their own surface),
# restore readable slider titles, and give the back row its own layout.
ROOT = Path("app_pojavlauncher/src/main/java/net/kdt/pojavlaunch")
settings_java = ROOT / "prefs/screens/LauncherPreferenceFragment.java"
settings_src = settings_java.read_text(encoding="utf-8")
settings_src, count = re.subn(
    r'\n    @Override\n    public void onViewCreated\(@NonNull View view, @Nullable Bundle savedInstanceState\) \{.*?\n    \}\n',
    '''
    @Override
    public void onViewCreated(@NonNull View view, @Nullable Bundle savedInstanceState) {
        super.onViewCreated(view, savedInstanceState);
        // Liquid Glass settings root: same gradient as the home page, inset
        // cards per row, no painted overlay and no list dividers.
        view.setBackgroundResource(R.drawable.bcx_bg);
        if (view instanceof androidx.recyclerview.widget.RecyclerView) {
            androidx.recyclerview.widget.RecyclerView list =
                    (androidx.recyclerview.widget.RecyclerView) view;
            float density = getResources().getDisplayMetrics().density;
            int side = Math.round(12 * density);
            list.setClipToPadding(false);
            list.setPadding(side, Math.round(8 * density), side, Math.round(28 * density));
            list.setVerticalScrollBarEnabled(false);
        }
    }
''',
    settings_src,
    flags=re.S,
)
if count != 1:
    raise SystemExit("settings onViewCreated anchor not found")
settings_java.write_text(settings_src, encoding="utf-8")

seekbar_java = ROOT / "prefs/CustomSeekBarPreference.java"
seekbar_src = seekbar_java.read_text(encoding="utf-8")
if "titleTextView.setTextColor(Color.WHITE);" in seekbar_src:
    seekbar_src = seekbar_src.replace(
        "titleTextView.setTextColor(Color.WHITE);",
        "titleTextView.setTextColor(Color.rgb(30, 47, 62));",
        1,
    )
elif "titleTextView.setTextColor(Color.rgb(30, 47, 62));" not in seekbar_src:
    raise SystemExit("slider title colour anchor not found")
# The value sits in its own column at the end of the row, so align it there.
seekbar_src = seekbar_src.replace(
    "mTextView.setTextAlignment(View.TEXT_ALIGNMENT_TEXT_START);",
    "mTextView.setTextAlignment(View.TEXT_ALIGNMENT_VIEW_END);",
    1,
)
seekbar_java.write_text(seekbar_src, encoding="utf-8")

back_java = ROOT / "prefs/BackButtonPreference.java"
back_src = back_java.read_text(encoding="utf-8")
if "R.layout.bcx_preference_back" not in back_src:
    anchor = "            setIcon(R.drawable.ic_arrow_back_white);"
    if anchor not in back_src:
        raise SystemExit("back preference icon anchor not found")
    back_src = back_src.replace(
        anchor,
        anchor + "\n            setLayoutResource(R.layout.bcx_preference_back);",
        1,
    )
    back_java.write_text(back_src, encoding="utf-8")

java_pref = ROOT / "prefs/screens/LauncherPreferenceJavaFragment.java"
java_pref_src = java_pref.read_text(encoding="utf-8")
java_pref_src, count = re.subn(
    r'mSwitchAutoJRE\.setSummary\("Stops automatic selection of which runtime to use in \\"".*?\);',
    "mSwitchAutoJRE.setSummary(R.string.bcx_autojre_summary);",
    java_pref_src,
    flags=re.S,
)
if count != 1:
    raise SystemExit("automatic runtime summary anchor not found")
java_pref.write_text(java_pref_src, encoding="utf-8")


# ------------------------------------------------------------- manifest ----
manifest = Path("app_pojavlauncher/src/main/AndroidManifest.xml")
text = manifest.read_text(encoding="utf-8")
if 'android:screenOrientation="landscape"' in text:
    text = text.replace('android:screenOrientation="landscape"',
                        'android:screenOrientation="sensorLandscape"')
    manifest.write_text(text, encoding="utf-8")
ET.parse(manifest)

print("Applied BlockCraft X visual system v3 (full-page scrolling home, light glass surfaces, tinted icon set).")
