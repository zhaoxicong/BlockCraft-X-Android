#!/usr/bin/env python3
"""Build the BlockCraft X compact, FCL-inspired launcher home.

This is an original layout, not a copy of FCL. Existing view IDs and custom
launcher widgets are retained so upstream Java click handlers remain connected.
The profile selector and play action live in a fixed bottom dock; only the
secondary dashboard content scrolls.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
if not RES.is_dir():
    raise SystemExit("Android resource directory not found")

home = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:app="http://schemas.android.com/apk/res-auto"
 android:id="@+id/fragment_menu_main"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:padding="10dp" android:background="#F2F5F8">

 <LinearLayout android:layout_width="match_parent" android:layout_height="42dp"
  android:orientation="horizontal" android:gravity="center_vertical"
  android:paddingHorizontal="12dp" android:background="@drawable/bcx_surface">
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
   android:text="BLOCKCRAFT" android:textColor="#253447" android:textStyle="bold"
   android:textSize="15sp" android:letterSpacing="0.10"/>
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
   android:text=" X" android:textColor="#5C9EAD" android:textStyle="bold" android:textSize="15sp"/>
  <View android:layout_width="1dp" android:layout_height="20dp"
   android:layout_marginHorizontal="10dp" android:background="#DCE4EA"/>
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
   android:text="JAVA EDITION" android:textColor="#718397" android:textSize="10sp"
   android:letterSpacing="0.10"/>
  <View android:layout_width="0dp" android:layout_height="1dp" android:layout_weight="1"/>
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
   android:text="启动器工作台" android:textColor="#718397" android:textSize="10sp"/>
 </LinearLayout>

 <LinearLayout android:layout_width="match_parent" android:layout_height="0dp"
  android:layout_weight="1" android:layout_marginTop="8dp" android:orientation="horizontal">

  <LinearLayout android:layout_width="116dp" android:layout_height="match_parent"
   android:orientation="vertical" android:padding="8dp" android:background="@drawable/bcx_surface">
   <TextView android:layout_width="match_parent" android:layout_height="30dp"
    android:gravity="center_vertical" android:text="工作台导航"
    android:textColor="#718397" android:textStyle="bold" android:textSize="10sp"/>
   <com.kdt.mcgui.LauncherMenuButton android:id="@+id/install_jar_button"
    style="@style/LauncherMenuButton.Universal" android:layout_width="match_parent"
    android:layout_height="44dp" android:drawableStart="@drawable/ic_menu_install_jar"
    android:text="版本与模组" android:textSize="11sp"/>
   <com.kdt.mcgui.LauncherMenuButton android:id="@+id/open_files_button"
    style="@style/LauncherMenuButton.Universal" android:layout_width="match_parent"
    android:layout_height="44dp" android:drawableStart="@drawable/ic_folder"
    android:text="文件与存档" android:textSize="11sp"/>
   <com.kdt.mcgui.LauncherMenuButton android:id="@+id/custom_control_button"
    style="@style/LauncherMenuButton.Universal" android:layout_width="match_parent"
    android:layout_height="44dp" android:drawableStart="@drawable/ic_menu_custom_controls"
    android:text="操控布局" android:textSize="11sp"/>
   <View android:layout_width="match_parent" android:layout_height="1dp"
    android:layout_marginVertical="7dp" android:background="#DCE4EA"/>
   <com.kdt.mcgui.LauncherMenuButton android:id="@+id/share_logs_button"
    style="@style/LauncherMenuButton.Universal" android:layout_width="match_parent"
    android:layout_height="40dp" android:drawableStart="@android:drawable/ic_menu_share"
    android:text="导出日志" android:textSize="10sp"/>
   <View android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"/>
   <com.kdt.mcgui.LauncherMenuButton android:id="@+id/news_button"
    style="@style/LauncherMenuButton.Universal" android:layout_width="match_parent"
    android:layout_height="38dp" android:drawableStart="@drawable/ic_menu_news"
    android:text="资讯" android:textSize="10sp"/>
   <com.kdt.mcgui.LauncherMenuButton android:id="@+id/discord_button"
    style="@style/LauncherMenuButton.Universal" android:layout_width="match_parent"
    android:layout_height="38dp" android:drawableStart="@drawable/ic_discord"
    android:text="社区" android:textSize="10sp"/>
  </LinearLayout>

  <LinearLayout android:layout_width="0dp" android:layout_height="match_parent"
   android:layout_weight="1" android:layout_marginStart="8dp" android:orientation="vertical">

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:orientation="vertical" android:paddingHorizontal="14dp" android:paddingTop="10dp"
    android:paddingBottom="8dp" android:background="@drawable/bcx_hero">
    <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
     android:text="MINECRAFT JAVA · ANDROID" android:textColor="#5C9EAD"
     android:textStyle="bold" android:textSize="9sp" android:letterSpacing="0.12"/>
    <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="3dp" android:text="准备好开始下一场冒险了吗？"
     android:textColor="#253447" android:textSize="19sp" android:textStyle="bold"/>
    <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="2dp" android:text="选择游戏配置，管理内容，然后启动 Minecraft。"
     android:textColor="#718397" android:textSize="10sp"/>
   </LinearLayout>

   <ScrollView android:layout_width="match_parent" android:layout_height="0dp"
    android:layout_weight="1" android:layout_marginTop="7dp"
    android:fillViewport="false" android:clipToPadding="false"
    android:scrollbars="vertical">
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
     android:orientation="vertical">
     <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
      android:paddingHorizontal="3dp" android:paddingVertical="4dp"
      android:text="内容与管理" android:textColor="#52677B" android:textStyle="bold" android:textSize="11sp"/>
     <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
      android:orientation="horizontal">
      <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
       android:layout_weight="1" android:layout_marginEnd="4dp" android:padding="9dp"
       android:background="@drawable/bcx_surface" android:orientation="vertical">
       <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
        android:text="MOD LOADER" android:textColor="#5C9EAD" android:textSize="8sp" android:textStyle="bold"/>
       <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
        android:layout_marginTop="4dp" android:text="Forge · Fabric" android:textColor="#253447"
        android:textSize="13sp" android:textStyle="bold"/>
       <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
        android:text="模组与游戏核心" android:textColor="#718397" android:textSize="9sp"/>
      </LinearLayout>
      <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
       android:layout_weight="1" android:layout_marginStart="4dp" android:padding="9dp"
       android:background="@drawable/bcx_surface" android:orientation="vertical">
       <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
        android:text="WORLD ASSETS" android:textColor="#5C9EAD" android:textSize="8sp" android:textStyle="bold"/>
       <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
        android:layout_marginTop="4dp" android:text="材质 · 光影" android:textColor="#253447"
        android:textSize="13sp" android:textStyle="bold"/>
       <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
        android:text="世界与存档" android:textColor="#718397" android:textSize="9sp"/>
      </LinearLayout>
     </LinearLayout>
     <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
      android:layout_marginTop="8dp" android:paddingHorizontal="3dp"
      android:text="BlockCraft X 基于 Minecraft Java Edition 运行环境"
      android:textColor="#8999A8" android:textSize="9sp"/>
    </LinearLayout>
   </ScrollView>

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:orientation="vertical" android:padding="8dp" android:layout_marginTop="7dp"
    android:background="@drawable/bcx_surface">
    <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
     android:text="当前游戏配置" android:textColor="#718397" android:textSize="9sp"
     android:textStyle="bold"/>
    <LinearLayout android:layout_width="match_parent" android:layout_height="46dp"
     android:layout_marginTop="4dp" android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingHorizontal="7dp" android:background="@drawable/bcx_input">
     <com.kdt.mcgui.mcVersionSpinner android:id="@+id/mc_version_spinner"
      android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
      android:background="@android:color/transparent" android:drawableEnd="@drawable/spinner_arrow"
      app:drawableEndSize="@dimen/_12sdp" app:drawableStartIntegerScaling="true"
      app:drawableStartSize="@dimen/_36sdp" app:drawableEndPadding="@dimen/_1sdp"/>
     <ImageButton android:id="@+id/edit_profile_button" android:layout_width="40dp"
      android:layout_height="40dp" android:background="@drawable/bcx_surface"
      android:src="@drawable/ic_edit_profile" android:contentDescription="编辑游戏配置" android:padding="8dp"/>
    </LinearLayout>
    <com.kdt.mcgui.MineButton android:id="@+id/play_button"
     android:layout_width="match_parent" android:layout_height="50dp"
     android:layout_marginTop="6dp" android:background="@drawable/bcx_play"
     android:text="启动 Minecraft" android:textAllCaps="false"
     android:textStyle="bold" android:textColor="#203746"/>
   </LinearLayout>
  </LinearLayout>
 </LinearLayout>

 <View android:id="@+id/_background_display_view" android:layout_width="0dp"
  android:layout_height="0dp" android:visibility="gone"/>
</LinearLayout>"""

target = RES / "layout-land/fragment_launcher.xml"
target.parent.mkdir(parents=True, exist_ok=True)
target.write_text(home.strip() + "\n", encoding="utf-8")
ET.parse(target)
print("Applied compact FCL-inspired launcher home; retained upstream interaction IDs.")
