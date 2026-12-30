#!/usr/bin/env python3
"""Landscape Liquid Glass layouts for real file browsing and mod discovery."""
from pathlib import Path
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")

def put(relative, source):
    path = RES / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")
    ET.parse(path)

file_selector = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:app="http://schemas.android.com/apk/res-auto"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:padding="12dp" android:background="#F2F5F8">
 <LinearLayout android:layout_width="match_parent" android:layout_height="42dp"
  android:gravity="center_vertical" android:orientation="horizontal" android:paddingHorizontal="14dp"
  android:background="@drawable/bcx_surface">
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
   android:text="FILE BROWSER  /  文件管理" android:textColor="#5C9EAD"
   android:textStyle="bold" android:textSize="10sp" android:letterSpacing="0.12"/>
  <View android:layout_width="0dp" android:layout_height="1dp" android:layout_weight="1"/>
  <TextView android:id="@+id/file_selector_current_path" android:layout_width="0dp"
   android:layout_height="wrap_content" android:layout_weight="2" android:gravity="end"
   android:maxLines="1" android:ellipsize="middle" android:text="."
   android:textColor="#52677B" android:textSize="11sp"/>
 </LinearLayout>
 <com.kdt.pickafile.FileListView android:id="@+id/file_selector"
  android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"
  android:layout_marginTop="9dp" android:background="@drawable/bcx_surface"
  android:padding="8dp"/>
 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:orientation="horizontal" android:layout_marginTop="9dp">
  <com.kdt.mcgui.MineButton android:id="@+id/file_selector_create_folder"
   android:layout_width="0dp" android:layout_height="48dp" android:layout_weight="1"
   android:layout_marginEnd="5dp" android:background="@drawable/bcx_surface"
   android:text="@string/folder_fragment_create" android:textColor="#52677B"/>
  <com.kdt.mcgui.MineButton android:id="@+id/file_selector_select_folder"
   android:layout_width="0dp" android:layout_height="48dp" android:layout_weight="1"
   android:layout_marginStart="5dp" android:background="@drawable/bcx_play"
   android:text="@string/folder_fragment_select" android:textColor="#203746"/>
 </LinearLayout>
</LinearLayout>"""

mod_search = """<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout
 xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:app="http://schemas.android.com/apk/res-auto"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:padding="12dp" android:background="#F2F5F8">
 <LinearLayout android:id="@+id/search_mod_overlay" android:layout_width="match_parent"
  android:layout_height="wrap_content" android:orientation="vertical"
  android:padding="9dp" android:background="@drawable/bcx_surface"
  app:layout_constraintTop_toTopOf="parent">
  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="horizontal" android:gravity="center_vertical">
   <EditText android:id="@+id/search_mod_edittext" android:layout_width="0dp"
    android:layout_height="44dp" android:layout_weight="1" android:singleLine="true"
    android:hint="@string/hint_search_modpack" android:inputType="textPersonName"
    android:paddingHorizontal="12dp" android:background="@drawable/bcx_input"
    android:textColor="#253447" android:textColorHint="#8999A8"/>
   <ImageButton android:id="@+id/search_mod_filter" android:layout_width="44dp"
    android:layout_height="44dp" android:layout_marginStart="8dp"
    android:background="@drawable/bcx_surface" android:src="@drawable/ic_filter"
    android:contentDescription="筛选" android:padding="9dp"/>
  </LinearLayout>
  <ProgressBar android:id="@+id/search_mod_progressbar"
   style="?android:attr/progressBarStyleHorizontal" android:layout_width="match_parent"
   android:layout_height="3dp" android:visibility="gone"/>
 </LinearLayout>
 <androidx.recyclerview.widget.RecyclerView android:id="@+id/search_mod_list"
  android:layout_width="match_parent" android:layout_height="0dp"
  android:layout_marginTop="9dp" android:clipToPadding="false"
  android:padding="5dp" android:background="@drawable/bcx_surface"
  app:layout_constraintTop_toBottomOf="@id/search_mod_overlay"
  app:layout_constraintBottom_toBottomOf="parent"/>
 <TextView android:id="@+id/search_mod_status_text" android:layout_width="wrap_content"
  android:layout_height="wrap_content" android:text=" "
  android:textColor="#718397" android:visibility="gone"
  app:layout_constraintTop_toTopOf="@id/search_mod_list"
  app:layout_constraintBottom_toBottomOf="@id/search_mod_list"
  app:layout_constraintStart_toStartOf="@id/search_mod_list"
  app:layout_constraintEnd_toEndOf="@id/search_mod_list"/>
</androidx.constraintlayout.widget.ConstraintLayout>"""

put("layout-land/fragment_file_selector.xml", file_selector)
put("layout-land/fragment_mod_search.xml", mod_search)

mod_versions = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:padding="12dp" android:background="#F2F5F8">
 <LinearLayout android:layout_width="match_parent" android:layout_height="48dp"
  android:orientation="horizontal" android:gravity="center_vertical" android:paddingHorizontal="14dp"
  android:background="@drawable/bcx_surface">
  <TextView android:id="@+id/title_textview" android:layout_width="0dp"
   android:layout_height="wrap_content" android:layout_weight="1"
   android:text="@string/forge_dl_select_version" android:textColor="#253447"
   android:textSize="17sp" android:textStyle="bold"/>
  <TextView android:layout_width="wrap_content" android:layout_height="wrap_content"
   android:text="MOD LOADER  /  VERSION CATALOG" android:textColor="#5C9EAD"
   android:textSize="9sp" android:letterSpacing="0.10"/>
 </LinearLayout>
 <View android:id="@+id/view" android:layout_width="match_parent"
  android:layout_height="1dp" android:layout_marginTop="8dp" android:background="#DCE6ED"/>
 <ExpandableListView android:id="@+id/mod_dl_expandable_version_list"
  android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1"
  android:layout_marginTop="8dp" android:padding="6dp" android:background="@drawable/bcx_surface"
  android:scrollbarThumbVertical="@color/bcx_scrollbar_thumb"/>
 <LinearLayout android:id="@+id/mod_dl_retry_layout" android:layout_width="match_parent"
  android:layout_height="wrap_content" android:orientation="horizontal" android:gravity="center_vertical"
  android:padding="10dp" android:layout_marginTop="8dp" android:background="@drawable/bcx_surface"
  android:visibility="gone">
  <TextView android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1"
   android:layout_marginStart="8dp" android:text="@string/modloader_dl_failed_to_load_list"
   android:textColor="#B96D78" android:textStyle="bold"/>
  <Button android:id="@+id/forge_installer_retry_button" android:layout_width="wrap_content"
   android:layout_height="wrap_content" android:text="@string/global_retry"/>
 </LinearLayout>
 <ProgressBar android:id="@+id/mod_dl_list_progress"
  style="@style/Widget.AppCompat.ProgressBar.Horizontal" android:layout_width="match_parent"
  android:layout_height="3dp" android:layout_marginTop="6dp" android:indeterminate="true"/>
</LinearLayout>"""
put("layout-land/fragment_mod_version_list.xml", mod_versions)

put("values/bcx_colors.xml", """<?xml version="1.0" encoding="utf-8"?>
<resources>
 <color name="bcx_scrollbar_thumb">#8FBFC8</color>
</resources>""")

print("Applied landscape Liquid Glass file, mod search and mod loader version layouts.")
