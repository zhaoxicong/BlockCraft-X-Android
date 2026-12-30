#!/usr/bin/env python3
"""BlockCraft X - remaining screens rebuilt in the design-system language.

Three screens were still upstream's: a floating panel with two lonely buttons,
a file picker whose path label floated above nothing, and an installer form
with 32dp gaps and a system divider. They now follow the same rules as the home
page and the instance editor: flat page, one white surface, hairline
separators, 12dp radius, 14/15sp text, labels above fields.

Every view id the fragments look up is preserved.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
if not RES.is_dir():
    raise SystemExit("Android resource directory not found")


def put(relative, source):
    path = RES / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")
    ET.parse(path)


# ------------------------------------------------------- create modpack ------
# Was: a 200dp panel centred in an empty page, with two full-width accent
# buttons and no explanation of what either does.
put("layout/fragment_create_modpack_profile.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@color/background_app"
 android:paddingStart="20dp" android:paddingEnd="20dp" android:paddingTop="28dp">

 <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
  android:text="新建整合包实例" android:textColor="@color/primary_text"
  android:textSize="20sp" android:textStyle="bold"/>

 <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="6dp" android:lineSpacingExtra="3dp"
  android:text="从模组平台挑一个整合包，或者导入本地的 .zip / .mrpack 文件。"
  android:textColor="@color/secondary_text" android:textSize="12sp"/>

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="20dp" android:orientation="vertical"
  android:background="@drawable/bcx_surface">

  <Button android:id="@+id/button_browse_modpacks"
   android:layout_width="match_parent" android:layout_height="56dp"
   android:background="?attr/selectableItemBackground"
   android:drawableEnd="@drawable/bcx_ic_chevron_right"
   android:gravity="center_vertical|start" android:minHeight="0dp" android:minWidth="0dp"
   android:paddingStart="16dp" android:paddingEnd="16dp"
   android:stateListAnimator="@null" android:text="浏览模组平台"
   android:textAllCaps="false" android:textColor="@color/primary_text"
   android:textSize="15sp"/>

  <View android:layout_width="match_parent" android:layout_height="1dp"
   android:layout_marginStart="16dp" android:background="@color/divider"/>

  <Button android:id="@+id/button_import_modpack"
   android:layout_width="match_parent" android:layout_height="56dp"
   android:background="?attr/selectableItemBackground"
   android:drawableEnd="@drawable/bcx_ic_chevron_right"
   android:gravity="center_vertical|start" android:minHeight="0dp" android:minWidth="0dp"
   android:paddingStart="16dp" android:paddingEnd="16dp"
   android:stateListAnimator="@null" android:text="导入本地文件"
   android:textAllCaps="false" android:textColor="@color/primary_text"
   android:textSize="15sp"/>
 </LinearLayout>
</LinearLayout>""")


# ---------------------------------------------------------- file selector ----
# Was: a bare path label overlapping the list, two accent buttons pinned to the
# bottom corners. Path is now a caption above the list, actions sit in one row.
put("layout/fragment_file_selector.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@color/background_app">

 <TextView android:id="@+id/file_selector_current_path"
  android:layout_width="match_parent" android:layout_height="wrap_content"
  android:ellipsize="middle" android:maxLines="1"
  android:paddingStart="20dp" android:paddingEnd="20dp"
  android:paddingTop="14dp" android:paddingBottom="10dp"
  android:text="." android:textColor="@color/secondary_text" android:textSize="12sp"/>

 <com.kdt.pickafile.FileListView android:id="@+id/file_selector"
  android:layout_width="match_parent" android:layout_height="0dp"
  android:layout_weight="1"
  android:clipToPadding="false" android:paddingStart="8dp" android:paddingEnd="8dp"/>

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:orientation="horizontal"
  android:paddingStart="16dp" android:paddingEnd="16dp"
  android:paddingTop="8dp" android:paddingBottom="14dp">

  <com.kdt.mcgui.MineButton android:id="@+id/file_selector_create_folder"
   android:layout_width="0dp" android:layout_height="48dp" android:layout_weight="1"
   android:text="@string/folder_fragment_create"/>

  <com.kdt.mcgui.MineButton android:id="@+id/file_selector_select_folder"
   android:layout_width="0dp" android:layout_height="48dp" android:layout_weight="1"
   android:layout_marginStart="12dp"
   android:text="@string/folder_fragment_select"/>
 </LinearLayout>
</LinearLayout>""")


# ----------------------------------------------------------- fabric install --
# Was: a system divider under the title, 32dp gaps between every field, labels
# detached from their spinners. Now one card, labels attached, fixed action.
put("layout/fragment_fabric_install.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@color/background_app">

 <TextView android:id="@+id/title_textview"
  android:layout_width="match_parent" android:layout_height="wrap_content"
  android:paddingStart="20dp" android:paddingEnd="20dp" android:paddingTop="24dp"
  android:text="@string/fabric_dl_loader_title" android:textColor="@color/primary_text"
  android:textSize="20sp" android:textStyle="bold"/>

 <View android:id="@+id/view" android:layout_width="match_parent"
  android:layout_height="0dp" android:visibility="gone"/>

 <ScrollView android:layout_width="match_parent" android:layout_height="0dp"
  android:layout_weight="1" android:clipToPadding="false">
  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="vertical"
   android:paddingStart="20dp" android:paddingEnd="20dp" android:paddingTop="16dp">

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:orientation="vertical" android:padding="16dp"
    android:background="@drawable/bcx_surface">

    <TextView android:id="@+id/fabric_installer_label_game_ver"
     android:layout_width="match_parent" android:layout_height="wrap_content"
     android:text="@string/fabric_dl_game_version" android:textColor="@color/secondary_text"
     android:textSize="12sp"/>
    <Spinner android:id="@+id/fabric_installer_game_ver_spinner"
     android:layout_width="match_parent" android:layout_height="44dp"
     android:layout_marginTop="6dp" android:background="@drawable/bcx_input"
     android:paddingStart="12dp" android:paddingEnd="12dp"
     android:popupBackground="@drawable/bcx_popup"/>

    <TextView android:id="@+id/fabric_installer_label_loader_ver"
     android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="16dp" android:text="@string/fabric_dl_loader_version"
     android:textColor="@color/secondary_text" android:textSize="12sp"/>
    <Spinner android:id="@+id/fabric_installer_loader_ver_spinner"
     android:layout_width="match_parent" android:layout_height="44dp"
     android:layout_marginTop="6dp" android:background="@drawable/bcx_input"
     android:paddingStart="12dp" android:paddingEnd="12dp"
     android:popupBackground="@drawable/bcx_popup"/>

    <TextView android:id="@+id/fabric_installer_label_options"
     android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="16dp" android:text="@string/mcl_options"
     android:textColor="@color/secondary_text" android:textSize="12sp"/>
    <CheckBox android:id="@+id/fabric_installer_only_stable_checkbox"
     android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="4dp" android:checked="true" android:minHeight="0dp"
     android:text="@string/fabric_dl_only_stable" android:textColor="@color/primary_text"
     android:textSize="14sp"/>
   </LinearLayout>

   <LinearLayout android:id="@+id/fabric_installer_retry_layout"
    android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_marginTop="12dp" android:gravity="center_vertical"
    android:orientation="horizontal" android:padding="12dp"
    android:visibility="gone" android:background="@drawable/bcx_surface">

    <TextView android:layout_width="0dp" android:layout_height="wrap_content"
     android:layout_marginStart="4dp" android:layout_weight="1"
     android:text="@string/modloader_dl_failed_to_load_list"
     android:textColor="#B4685F" android:textSize="13sp" android:textStyle="bold"/>

    <Button android:id="@+id/fabric_installer_retry_button"
     android:layout_width="wrap_content" android:layout_height="40dp"
     android:background="@drawable/bcx_tile" android:minHeight="0dp" android:minWidth="0dp"
     android:paddingHorizontal="16dp" android:stateListAnimator="@null"
     android:text="@string/global_retry" android:textAllCaps="false"
     android:textColor="@color/bcx_accent" android:textSize="14sp"/>
   </LinearLayout>

   <ProgressBar android:id="@+id/fabric_installer_progress_bar"
    style="?android:attr/progressBarStyleHorizontal"
    android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_marginTop="12dp" android:indeterminate="true"/>
  </LinearLayout>
 </ScrollView>

 <com.kdt.mcgui.MineButton android:id="@+id/fabric_installer_start_button"
  android:layout_width="match_parent" android:layout_height="52dp"
  android:layout_marginStart="20dp" android:layout_marginEnd="20dp"
  android:layout_marginBottom="14dp" android:enabled="false"
  android:text="@string/fabric_dl_install"/>
</LinearLayout>""")

print("Applied BlockCraft X page layouts.")
