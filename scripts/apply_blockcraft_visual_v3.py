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
        <item name="android:layout_height">56dp</item>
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
      android:layout_marginTop="%s" android:layout_marginBottom="8dp"
      android:text="%s" android:textColor="#32485C" android:textSize="12sp"
      android:textStyle="bold" android:letterSpacing="0.02"/>""" % (margin_top, title)


def info_row(text):
    return """     <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
      android:layout_marginTop="7dp" android:text="%s" android:textColor="#6A7D8D"
      android:textSize="11sp" android:lineSpacingExtra="3dp"/>""" % text


def home(portrait=False):
    pad = "16dp" if portrait else "18dp"
    hero_title = "19sp" if portrait else "21sp"
    hero = """     <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
      android:orientation="vertical" android:padding="20dp" android:elevation="3dp"
      android:background="@drawable/bcx_hero">
      <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
       android:text="MINECRAFT JAVA EDITION" android:textColor="#3E8F9B" android:textSize="9sp"
       android:textStyle="bold" android:letterSpacing="0.14"/>
      <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
       android:layout_marginTop="9dp" android:text="在手机上运行真正的 Java 版"
       android:textColor="#17293A" android:textSize="%s" android:textStyle="bold"
       android:lineSpacingExtra="2dp"/>
      <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
       android:layout_marginTop="7dp" android:text="选择游戏配置，管理 Forge / Fabric 模组，然后开始游戏。"
       android:textColor="#68808F" android:textSize="11sp" android:lineSpacingExtra="3dp"/>
      <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
       android:layout_marginTop="13dp" android:orientation="horizontal">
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
     </LinearLayout>""" % hero_title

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
        section("快速开始", "18dp"),
        tile_row(("install_jar_button", "bcx_ic_mods", "安装模组 / 整合包"),
                 ("open_files_button", "bcx_ic_files", "游戏文件"), None),
        tile_row(("custom_control_button", "bcx_ic_controls", "按键与触控"),
                 ("share_logs_button", "bcx_ic_logs", "导出运行日志"), "10dp"),
        tile_row(("news_button", "bcx_ic_news", "项目资讯"),
                 ("discord_button", "bcx_ic_community", "社区"), "10dp"),
    ])

    about = "\n".join([
        section("运行环境", "18dp"),
        """     <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
      android:orientation="vertical" android:padding="16dp"
      android:background="@drawable/bcx_card_static">
      <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
       android:text="BlockCraft X 使用 Java 运行环境与 LWJGL 启动原生 Minecraft Java Edition，
模组通过 Forge / Fabric 加载，与桌面版模组文件通用。"
       android:textColor="#52697A" android:textSize="11sp" android:lineSpacingExtra="4dp"/>
%s
%s
     </LinearLayout>""" % (
            info_row("· 首次使用需要先在设置中选择 Java 运行环境。"),
            info_row("· 渲染以 OpenGL 为主，Vulkan 方向通过 Zink 等转译层实验性支持，"
                     "并非 Minecraft 原生 Vulkan 渲染。"),
        ),
    ])

    footer = """     <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
      android:layout_marginTop="14dp" android:text="BlockCraft X 0.1 Beta · 基于 Amethyst-Android / PojavLauncher 技术栈"
      android:textColor="#93A3B0" android:textSize="9sp"/>"""

    spinner_row = """    <LinearLayout android:layout_width="match_parent" android:layout_height="44dp"
     android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingStart="6dp" android:paddingEnd="4dp" android:background="@drawable/bcx_input">
     <com.kdt.mcgui.mcVersionSpinner android:id="@+id/mc_version_spinner"
      android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
      android:background="@android:color/transparent" android:drawableEnd="@drawable/bcx_ic_chevron_gray"
      app:drawableEndSize="14dp" app:drawableStartIntegerScaling="true"
      app:drawableStartSize="30dp" app:drawableEndPadding="2dp"/>
     <ImageButton android:id="@+id/edit_profile_button" android:layout_width="38dp"
      android:layout_height="38dp" android:background="@drawable/bcx_icon_tile"
      android:src="@drawable/bcx_ic_edit" android:padding="9dp"
      android:contentDescription="编辑游戏配置"/>
    </LinearLayout>"""

    if portrait:
        dock = """  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:layout_marginStart="14dp" android:layout_marginEnd="14dp" android:layout_marginBottom="14dp"
   android:orientation="vertical" android:padding="12dp" android:elevation="8dp"
   android:background="@drawable/bcx_dock">
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:layout_marginStart="4dp" android:layout_marginBottom="6dp" android:text="当前游戏配置"
    android:textColor="#7E909E" android:textSize="9sp" android:letterSpacing="0.06"/>
%s
   <Button android:id="@+id/play_button"
    android:layout_width="match_parent" android:layout_height="54dp" android:layout_marginTop="10dp"
    android:background="@drawable/bcx_play" android:text="启动游戏" android:textAllCaps="false"
    android:textColor="#FFFFFF" android:textSize="15sp" android:textStyle="bold"/>
  </LinearLayout>""" % spinner_row
    else:
        dock = """  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:layout_marginStart="14dp" android:layout_marginEnd="14dp" android:layout_marginBottom="12dp"
   android:orientation="horizontal" android:gravity="center_vertical" android:padding="10dp"
   android:elevation="8dp" android:background="@drawable/bcx_dock">
   <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
    android:layout_weight="1" android:orientation="vertical">
    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
     android:layout_marginStart="4dp" android:layout_marginBottom="4dp" android:text="当前游戏配置"
     android:textColor="#7E909E" android:textSize="9sp" android:letterSpacing="0.06"/>
%s
   </LinearLayout>
   <Button android:id="@+id/play_button"
    android:layout_width="172dp" android:layout_height="54dp" android:layout_marginStart="10dp"
    android:background="@drawable/bcx_play" android:text="启动游戏" android:textAllCaps="false"
    android:textColor="#FFFFFF" android:textSize="15sp" android:textStyle="bold"/>
  </LinearLayout>""" % spinner_row

    return """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:app="http://schemas.android.com/apk/res-auto"
 android:id="@+id/fragment_menu_main"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@drawable/bcx_bg">

  <LinearLayout android:layout_width="match_parent" android:layout_height="58dp"
   android:orientation="horizontal" android:gravity="center_vertical"
   android:paddingStart="%(pad)s" android:paddingEnd="%(pad)s">
   <TextView android:layout_width="40dp" android:layout_height="40dp"
    android:background="@drawable/bcx_logo" android:gravity="center" android:text="B"
    android:textColor="#FFFFFF" android:textSize="19sp" android:textStyle="bold"/>
   <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
    android:layout_weight="1" android:layout_marginStart="12dp" android:orientation="vertical">
    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
     android:text="BlockCraft X" android:textColor="#17293A" android:textSize="16sp"
     android:textStyle="bold"/>
    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
     android:layout_marginTop="1dp" android:text="MINECRAFT JAVA EDITION"
     android:textColor="#8A9BA8" android:textSize="8sp" android:letterSpacing="0.14"/>
   </LinearLayout>
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:background="@drawable/bcx_chip" android:paddingHorizontal="11dp"
    android:paddingVertical="5dp" android:text="BETA 0.1" android:textColor="#367F8B"
    android:textSize="9sp" android:textStyle="bold" android:letterSpacing="0.08"/>
  </LinearLayout>

  <ScrollView android:layout_width="match_parent" android:layout_height="0dp"
   android:layout_weight="1" android:fillViewport="false" android:clipToPadding="false"
   android:scrollbarStyle="outsideOverlay" android:scrollbars="vertical">
   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:orientation="vertical" android:paddingStart="%(pad)s" android:paddingEnd="%(pad)s"
    android:paddingBottom="16dp">
%(hero)s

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
        "hero": hero,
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

 <LinearLayout android:layout_width="match_parent" android:layout_height="60dp"
  android:orientation="horizontal" android:gravity="center_vertical"
  android:paddingStart="16dp" android:paddingEnd="16dp">
  <com.kdt.mcgui.mcAccountSpinner android:id="@+id/account_spinner"
   android:layout_width="0dp" android:layout_height="44dp" android:layout_weight="1"
   android:background="@drawable/bcx_input" android:dropDownWidth="wrap_content"
   android:dropDownVerticalOffset="46dp"/>
  <ImageButton android:id="@+id/setting_button" android:layout_width="44dp"
   android:layout_height="44dp" android:layout_marginStart="10dp"
   android:background="@drawable/bcx_icon_tile" android:src="@drawable/bcx_ic_settings"
   android:padding="10dp" android:contentDescription="设置"/>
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


# ------------------------------------------------------------- manifest ----
manifest = Path("app_pojavlauncher/src/main/AndroidManifest.xml")
text = manifest.read_text(encoding="utf-8")
if 'android:screenOrientation="landscape"' in text:
    text = text.replace('android:screenOrientation="landscape"',
                        'android:screenOrientation="sensorLandscape"')
    manifest.write_text(text, encoding="utf-8")
ET.parse(manifest)

print("Applied BlockCraft X visual system v3 (full-page scrolling home, light glass surfaces, tinted icon set).")
