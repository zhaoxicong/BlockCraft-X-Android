#!/usr/bin/env python3
"""Second-generation BlockCraft X landscape UI patch."""
from pathlib import Path
import xml.etree.ElementTree as ET

res = Path("app_pojavlauncher/src/main/res")
if not res.is_dir():
    raise SystemExit("Android resources not found")

def put(relative, source):
    target = res / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(source.strip() + "\n", encoding="utf-8")
    ET.parse(target)

put("drawable/bcx_surface.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#3358D8E8">
 <item><shape android:shape="rectangle"><solid android:color="#E91B2638"/>
 <stroke android:width="1dp" android:color="#35465D"/><corners android:radius="20dp"/></shape></item>
</ripple>""")
put("drawable/bcx_hero.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="0" android:startColor="#173B50" android:endColor="#152B42"/>
 <stroke android:width="1dp" android:color="#38677B"/><corners android:radius="22dp"/>
</shape>""")
put("drawable/bcx_input.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#111B2B"/><stroke android:width="1dp" android:color="#34465D"/>
 <corners android:radius="12dp"/>
</shape>""")
put("drawable/bcx_play.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#66FFFFFF">
 <item><shape android:shape="rectangle"><gradient android:angle="0" android:startColor="#75E6D0" android:endColor="#4BBBD0"/>
 <corners android:radius="16dp"/></shape></item>
</ripple>""")

home = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android" xmlns:app="http://schemas.android.com/apk/res-auto"
 android:id="@+id/fragment_menu_main" android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:padding="12dp" android:background="#0B1220">
 <LinearLayout android:layout_width="match_parent" android:layout_height="46dp" android:gravity="center_vertical"
  android:orientation="horizontal" android:paddingHorizontal="14dp" android:background="@drawable/bcx_surface">
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="BLOCKCRAFT"
   android:textColor="#F1F6FC" android:textStyle="bold" android:textSize="15sp" android:letterSpacing="0.12"/>
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text=" X"
   android:textColor="#70E3D0" android:textStyle="bold" android:textSize="15sp"/>
  <View android:layout_width="1dp" android:layout_height="20dp" android:layout_marginHorizontal="14dp" android:background="#3A4B60"/>
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="JAVA EDITION  /  ANDROID"
   android:textColor="#8799AF" android:textSize="10sp" android:letterSpacing="0.12"/>
  <View android:layout_width="0dp" android:layout_height="1dp" android:layout_weight="1"/>
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="YOUR WORLD. YOUR RULES."
   android:textColor="#7E91A9" android:textSize="9sp" android:letterSpacing="0.10"/>
 </LinearLayout>
 <LinearLayout android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"
  android:layout_marginTop="10dp" android:orientation="horizontal">
  <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="0.82"
   android:orientation="vertical" android:padding="12dp" android:background="@drawable/bcx_surface">
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="LIBRARY"
    android:textColor="#70E3D0" android:textSize="10sp" android:textStyle="bold" android:letterSpacing="0.16"/>
   <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="5dp"
    android:text="游戏工作台" android:textColor="#F1F6FC" android:textSize="18sp" android:textStyle="bold"/>
   <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginBottom="10dp"
    android:text="管理你的 Java 世界" android:textColor="#8799AF" android:textSize="10sp"/>
   <View android:layout_width="match_parent" android:layout_height="1dp" android:background="#344257"/>
   <com.kdt.mcgui.LauncherMenuButton android:id="@+id/install_jar_button" style="@style/LauncherMenuButton.Universal"
    android:layout_width="match_parent" android:layout_height="48dp" android:drawableStart="@drawable/ic_menu_install_jar" android:text="模组与游戏核心"/>
   <com.kdt.mcgui.LauncherMenuButton android:id="@+id/open_files_button" style="@style/LauncherMenuButton.Universal"
    android:layout_width="match_parent" android:layout_height="48dp" android:drawableStart="@drawable/ic_folder" android:text="文件与存档"/>
   <com.kdt.mcgui.LauncherMenuButton android:id="@+id/custom_control_button" style="@style/LauncherMenuButton.Universal"
    android:layout_width="match_parent" android:layout_height="48dp" android:drawableStart="@drawable/ic_menu_custom_controls" android:text="按键与操控布局"/>
   <View android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"/>
   <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:text="COMMUNITY"
    android:textColor="#70E3D0" android:textSize="9sp" android:textStyle="bold" android:letterSpacing="0.14"/>
   <LinearLayout android:layout_width="match_parent" android:layout_height="42dp" android:orientation="horizontal">
    <com.kdt.mcgui.LauncherMenuButton android:id="@+id/news_button" style="@style/LauncherMenuButton.Universal"
     android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1" android:drawableStart="@drawable/ic_menu_news" android:text="资讯"/>
    <com.kdt.mcgui.LauncherMenuButton android:id="@+id/discord_button" style="@style/LauncherMenuButton.Universal"
     android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1" android:drawableStart="@drawable/ic_discord" android:text="社区"/>
   </LinearLayout>
   <com.kdt.mcgui.LauncherMenuButton android:id="@+id/share_logs_button" style="@style/LauncherMenuButton.Universal"
    android:layout_width="match_parent" android:layout_height="40dp" android:drawableStart="@android:drawable/ic_menu_share" android:text="导出运行日志"/>
  </LinearLayout>
  <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1.62"
   android:layout_marginHorizontal="10dp" android:orientation="vertical" android:padding="18dp" android:background="@drawable/bcx_hero">
   <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="READY WHEN YOU ARE"
    android:textColor="#70E3D0" android:textSize="10sp" android:textStyle="bold" android:letterSpacing="0.16"/>
   <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="8dp"
    android:text="下一场冒险，&#10;现在开始。" android:textColor="#F4F8FC" android:textSize="27sp" android:textStyle="bold"/>
   <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="7dp"
    android:text="选择版本与配置，启动你的 Minecraft Java 世界。" android:textColor="#A6B6C9" android:textSize="12sp"/>
   <View android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"/>
   <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:text="ACTIVE PROFILE"
    android:textColor="#70E3D0" android:textSize="10sp" android:textStyle="bold" android:letterSpacing="0.14"/>
   <LinearLayout android:layout_width="match_parent" android:layout_height="56dp" android:layout_marginTop="7dp"
    android:orientation="horizontal" android:gravity="center_vertical" android:paddingHorizontal="10dp" android:background="@drawable/bcx_input">
    <com.kdt.mcgui.mcVersionSpinner android:id="@+id/mc_version_spinner" android:layout_width="0dp"
     android:layout_height="match_parent" android:layout_weight="1" android:background="@android:color/transparent"
     android:drawableEnd="@drawable/spinner_arrow" app:drawableEndSize="@dimen/_12sdp"
     app:drawableStartIntegerScaling="true" app:drawableStartSize="@dimen/_36sdp" app:drawableEndPadding="@dimen/_1sdp"/>
    <ImageButton android:id="@+id/edit_profile_button" android:layout_width="42dp" android:layout_height="42dp"
     android:background="@drawable/bcx_surface" android:src="@drawable/ic_edit_profile" android:contentDescription="编辑配置" android:padding="8dp"/>
   </LinearLayout>
   <com.kdt.mcgui.MineButton android:id="@+id/play_button" android:layout_width="match_parent" android:layout_height="56dp"
    android:layout_marginTop="9dp" android:background="@drawable/bcx_play" android:text="启动 Minecraft"
    android:textAllCaps="false" android:textColor="#071923"/>
  </LinearLayout>
  <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="0.90" android:orientation="vertical">
   <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:text="CONTENT HUB"
    android:textColor="#70E3D0" android:textSize="10sp" android:textStyle="bold" android:letterSpacing="0.15" android:padding="4dp"/>
   <LinearLayout android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"
    android:layout_marginTop="5dp" android:orientation="vertical" android:padding="13dp" android:background="@drawable/bcx_surface">
    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="01 / MOD LOADER" android:textColor="#70E3D0" android:textSize="9sp"/>
    <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="8dp"
     android:text="Forge · Fabric&#10;NeoForge" android:textColor="#F1F6FC" android:textSize="17sp" android:textStyle="bold"/>
    <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="5dp"
     android:text="扩展你的游戏方式" android:textColor="#8799AF" android:textSize="10sp"/>
   </LinearLayout>
   <LinearLayout android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"
    android:layout_marginTop="9dp" android:orientation="vertical" android:padding="13dp" android:background="@drawable/bcx_surface">
    <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="02 / WORLD ASSETS" android:textColor="#70E3D0" android:textSize="9sp"/>
    <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="8dp"
     android:text="材质 · 光影&#10;世界 · 存档" android:textColor="#F1F6FC" android:textSize="17sp" android:textStyle="bold"/>
    <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="5dp"
     android:text="让每个世界独一无二" android:textColor="#8799AF" android:textSize="10sp"/>
   </LinearLayout>
  </LinearLayout>
 </LinearLayout>
 <View android:id="@+id/_background_display_view" android:layout_width="0dp" android:layout_height="0dp" android:visibility="gone"/>
</LinearLayout>"""

# The landscape launcher must remain usable on short phone displays.  Keep the
# three-column composition, but let the complete dashboard scroll vertically
# instead of clipping the profile selector and the real play button.
def make_home_scrollable(source):
    replacements = [
        (' <LinearLayout android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"\n  android:layout_marginTop="10dp" android:orientation="horizontal">',
         '<ScrollView android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"\n  android:layout_marginTop="10dp" android:fillViewport="false" android:clipToPadding="false"\n  android:scrollbars="vertical">\n <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="horizontal">'),
        ('android:layout_weight="0.82"\n   android:orientation="vertical"', 'android:layout_weight="0.82"\n   android:layout_height="wrap_content" android:orientation="vertical"'),
        ('android:layout_weight="1.62"\n   android:layout_marginHorizontal="10dp" android:orientation="vertical"', 'android:layout_weight="1.62"\n   android:layout_height="wrap_content" android:layout_marginHorizontal="10dp" android:orientation="vertical"'),
        ('android:layout_weight="0.90" android:orientation="vertical"', 'android:layout_weight="0.90" android:layout_height="wrap_content" android:orientation="vertical"'),
        ('   <View android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"/>\n', ''),
        ('   <View android:layout_width="0dp" android:layout_height="0dp" android:layout_weight="1"/>\n', ''),
        ('android:layout_height="0dp" android:layout_weight="1"\n    android:layout_marginTop="5dp"', 'android:layout_height="wrap_content" android:minHeight="126dp"\n    android:layout_marginTop="5dp"'),
        ('android:layout_height="0dp" android:layout_weight="1"\n    android:layout_marginTop="9dp"', 'android:layout_height="wrap_content" android:minHeight="126dp"\n    android:layout_marginTop="9dp"'),
        (' </LinearLayout>\n <View android:id="@+id/_background_display_view"', ' </LinearLayout>\n </ScrollView>\n <View android:id="@+id/_background_display_view"'),
    ]
    for old, new in replacements:
        count = source.count(old)
        # Both the navigation and hero columns contain a weighted spacer.
        if old.startswith('   <View android:layout_width="match_parent"') and count == 2:
            source = source.replace(old, new)
            continue
        if count != 1:
            raise SystemExit("Expected one responsive launcher layout anchor, found " + str(count) + ": " + old[:90])
        source = source.replace(old, new, 1)
    return source

home = make_home_scrollable(home)

put("layout-land/fragment_launcher.xml", home)

activity = """<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout xmlns:android="http://schemas.android.com/apk/res/android" xmlns:app="http://schemas.android.com/apk/res-auto"
 android:layout_width="match_parent" android:layout_height="match_parent" android:background="#0B1220">
 <com.kdt.mcgui.mcAccountSpinner android:id="@+id/account_spinner" android:layout_width="0dp" android:layout_height="42dp"
  android:layout_marginStart="12dp" android:layout_marginEnd="8dp" android:background="@drawable/bcx_surface"
  android:dropDownWidth="wrap_content" android:dropDownVerticalOffset="42dp"
  app:layout_constraintStart_toStartOf="parent" app:layout_constraintEnd_toStartOf="@id/setting_button" app:layout_constraintTop_toTopOf="parent"/>
 <ImageButton android:id="@+id/setting_button" android:layout_width="42dp" android:layout_height="42dp"
  android:layout_marginEnd="12dp" android:background="@drawable/bcx_surface" android:src="@drawable/ic_menu_settings"
  android:padding="8dp" android:contentDescription="设置" app:layout_constraintEnd_toEndOf="parent" app:layout_constraintTop_toTopOf="parent"/>
 <androidx.fragment.app.FragmentContainerView android:id="@+id/container_fragment" android:layout_width="match_parent"
  android:layout_height="0dp" android:layout_marginTop="7dp" app:layout_constraintTop_toBottomOf="@id/account_spinner"
  app:layout_constraintBottom_toTopOf="@id/progress_layout"/>
 <com.kdt.mcgui.ProgressLayout android:id="@+id/progress_layout" android:layout_width="match_parent"
  android:layout_height="wrap_content" app:layout_constraintBottom_toBottomOf="parent"/>
</androidx.constraintlayout.widget.ConstraintLayout>"""
put("layout-land/activity_pojav_launcher.xml", activity)

# Keep account/profile editing aligned with the new shell and preserve every Java-consumed view ID.
profile = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android" android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:padding="12dp" android:background="#0B1220">
 <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:text="PROFILE CONFIGURATION  /  游戏配置"
  android:textColor="#70E3D0" android:textStyle="bold" android:textSize="11sp" android:letterSpacing="0.13" android:paddingBottom="8dp"/>
 <ScrollView android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1" android:fillViewport="true">
  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="horizontal">
   <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:orientation="vertical"
    android:padding="14dp" android:background="@drawable/bcx_surface">
    <ImageView android:id="@+id/vprof_editor_profile_icon" android:layout_width="48dp" android:layout_height="48dp"
     android:layout_gravity="center_horizontal" android:contentDescription="配置图标"/>
    <TextView android:id="@+id/vprof_editor_profile_name_sub" android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="10dp" android:text="@string/profiles_profile_name" android:textColor="#9AADC2" android:textSize="11sp"/>
    <EditText android:id="@+id/vprof_editor_profile_name" android:layout_width="match_parent" android:layout_height="46dp"
     android:background="@drawable/bcx_input" android:textColor="#F1F6FC" android:textColorHint="#74879E" android:paddingHorizontal="12dp" android:inputType="textPersonName"/>
    <TextView android:id="@+id/textView4" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="10dp"
     android:text="@string/profiles_profile_version" android:textColor="#9AADC2" android:textSize="11sp"/>
    <LinearLayout android:layout_width="match_parent" android:layout_height="46dp" android:orientation="horizontal">
     <TextView android:id="@+id/vprof_editor_version_spinner" android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
      android:gravity="center_vertical" android:paddingHorizontal="12dp" android:background="@drawable/bcx_input" android:textColor="#F1F6FC"/>
     <Button android:id="@+id/vprof_editor_version_button" android:layout_width="wrap_content" android:layout_height="match_parent" android:text="@string/global_select"/>
    </LinearLayout>
    <TextView android:id="@+id/textView7" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="10dp"
     android:text="@string/default_control" android:textColor="#9AADC2" android:textSize="11sp"/>
    <LinearLayout android:layout_width="match_parent" android:layout_height="46dp" android:orientation="horizontal">
     <TextView android:id="@+id/vprof_editor_ctrl_spinner" android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
      android:gravity="center_vertical" android:paddingHorizontal="12dp" android:background="@drawable/bcx_input" android:textColor="#F1F6FC"/>
     <Button android:id="@+id/vprof_editor_ctrl_button" android:layout_width="wrap_content" android:layout_height="match_parent" android:text="@string/global_select"/>
    </LinearLayout>
   </LinearLayout>
   <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:layout_marginStart="10dp"
    android:orientation="vertical" android:padding="14dp" android:background="@drawable/bcx_surface">
    <TextView android:id="@+id/textView6" android:layout_width="match_parent" android:layout_height="wrap_content"
     android:text="@string/pvc_jvmArgs" android:textColor="#9AADC2" android:textSize="11sp"/>
    <EditText android:id="@+id/vprof_editor_jre_args" android:layout_width="match_parent" android:layout_height="46dp"
     android:background="@drawable/bcx_input" android:textColor="#F1F6FC" android:textColorHint="#74879E" android:paddingHorizontal="12dp" android:inputType="text"/>
    <TextView android:id="@+id/vprof_editor_beginPathView" android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="10dp" android:text="Custom path" android:textColor="#9AADC2" android:textSize="11sp"/>
    <LinearLayout android:layout_width="match_parent" android:layout_height="46dp" android:orientation="horizontal">
     <TextView android:id="@+id/vprof_editor_path" android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
      android:gravity="center_vertical" android:paddingHorizontal="12dp" android:background="@drawable/bcx_input" android:textColor="#F1F6FC" android:maxLines="1" android:ellipsize="end"/>
     <Button android:id="@+id/vprof_editor_path_button" android:layout_width="wrap_content" android:layout_height="match_parent" android:text="@string/global_select"/>
    </LinearLayout>
    <TextView android:id="@+id/textView2" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="10dp"
     android:text="@string/pedit_java_runtime" android:textColor="#9AADC2" android:textSize="11sp"/>
    <Spinner android:id="@+id/vprof_editor_spinner_runtime" android:layout_width="match_parent" android:layout_height="46dp" android:background="@drawable/bcx_input"/>
    <TextView android:id="@+id/textView3" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="10dp"
     android:text="@string/pedit_renderer" android:textColor="#9AADC2" android:textSize="11sp"/>
    <Spinner android:id="@+id/vprof_editor_profile_renderer" android:layout_width="match_parent" android:layout_height="46dp" android:background="@drawable/bcx_input"/>
    <CheckBox android:id="@+id/vprof_editor_profile_angle" android:layout_width="match_parent" android:layout_height="wrap_content"
     android:text="@string/use_angle_checkbox" android:textColor="#C3D0DE"/>
   </LinearLayout>
  </LinearLayout>
 </ScrollView>
 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="horizontal" android:layout_marginTop="8dp">
  <com.kdt.mcgui.MineButton android:id="@+id/vprof_editor_save_button" android:layout_width="0dp" android:layout_height="50dp"
   android:layout_weight="1" android:layout_marginEnd="6dp" android:background="@drawable/bcx_play" android:text="@string/global_save" android:textColor="#071923"/>
  <com.kdt.mcgui.MineButton android:id="@+id/vprof_editor_delete_button" android:layout_width="0dp" android:layout_height="50dp"
   android:layout_weight="1" android:layout_marginStart="6dp" android:background="@drawable/bcx_surface" android:text="@string/global_delete" android:textColor="#F0A2A8"/>
 </LinearLayout>
</LinearLayout>"""
put("layout-land/fragment_profile_editor.xml", profile)
print("Applied BlockCraft X UI v2 layouts and validated generated XML.")
