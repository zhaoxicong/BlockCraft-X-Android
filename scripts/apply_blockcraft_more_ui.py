#!/usr/bin/env python3
"""BlockCraft X: bring the remaining screens onto the design system.

Design tokens in force (established by apply_blockcraft_design_system.py):
  background #F4F5F7 | surface #FFFFFF r=12dp | no strokes
  primary text #1F2937 | secondary #6B7280 | hint #9CA3AF
  divider #E6E8EB | accent #2F7D8A
  type scale 20 / 16 / 15 / 14 / 12sp, no letterSpacing

Every upstream view id is preserved so Java bindings keep working.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
JAVA = Path("app_pojavlauncher/src/main/java")
if not RES.is_dir():
    raise SystemExit("Android resource directory not found")


def put(relative, source, root=RES):
    path = root / relative
    if not path.exists():
        raise SystemExit(f"Expected file missing: {path}")
    path.write_text(source.strip() + "\n", encoding="utf-8")
    if path.suffix == ".xml":
        ET.parse(path)


def replace(relative, before, after, root=RES):
    path = root / relative
    if not path.exists():
        raise SystemExit(f"Expected file missing: {path}")
    source = path.read_text(encoding="utf-8")
    if before not in source:
        return False
    path.write_text(source.replace(before, after, 1), encoding="utf-8")
    return True


# ------------------------------------------------------- text inputs ----
# MineEditText hardcoded a near-black fill and 5px padding, so every text
# field stayed dark inside an otherwise light layout. Route it through the
# shared input surface instead.
EDIT = "com/kdt/mcgui/MineEditText.java"
edit_path = JAVA / EDIT
edit_source = edit_path.read_text(encoding="utf-8")
if "androidx.core.content.res.ResourcesCompat" not in edit_source:
    edit_source = edit_source.replace(
        "import android.widget.EditText;",
        "import android.widget.EditText;\n\nimport androidx.core.content.res.ResourcesCompat;\n\nimport net.kdt.pojavlaunch.R;",
        1)
edit_source = edit_source.replace("""	public void init() {
		setBackgroundColor(Color.parseColor("#131313"));
		setPadding(5, 5, 5, 5);
	}""", """	public void init() {
		float density = getResources().getDisplayMetrics().density;
		setBackground(ResourcesCompat.getDrawable(getResources(), R.drawable.bcx_input, null));
		setTextColor(Color.parseColor("#1F2937"));
		setHintTextColor(Color.parseColor("#9CA3AF"));
		int horizontal = (int) (12 * density);
		int vertical = (int) (10 * density);
		setPadding(horizontal, vertical, horizontal, vertical);
	}""")
edit_path.write_text(edit_source, encoding="utf-8")


# ------------------------------------------------------ file selector ----
# Was: path text overlapping the list, two buttons pinned to the corners,
# legacy background colour. Now: path as a caption, the list on a white
# surface, one row of equal buttons at the bottom.
put("layout/fragment_file_selector.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@drawable/bcx_bg"
 android:paddingStart="12dp" android:paddingEnd="12dp"
 android:paddingTop="4dp" android:paddingBottom="12dp">

 <TextView android:id="@+id/file_selector_current_path"
  android:layout_width="match_parent" android:layout_height="wrap_content"
  android:ellipsize="middle" android:maxLines="1"
  android:paddingStart="4dp" android:paddingEnd="4dp"
  android:paddingTop="8dp" android:paddingBottom="8dp"
  android:text="." android:textColor="#6B7280" android:textSize="12sp"/>

 <com.kdt.pickafile.FileListView android:id="@+id/file_selector"
  android:layout_width="match_parent" android:layout_height="0dp"
  android:layout_weight="1"
  android:background="@drawable/bcx_card_static"
  android:clipToPadding="false"
  android:paddingTop="6dp" android:paddingBottom="6dp"/>

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:orientation="horizontal" android:paddingTop="10dp">

  <com.kdt.mcgui.MineButton android:id="@+id/file_selector_create_folder"
   android:layout_width="0dp" android:layout_height="46dp" android:layout_weight="1"
   android:text="@string/folder_fragment_create"/>

  <com.kdt.mcgui.MineButton android:id="@+id/file_selector_select_folder"
   android:layout_width="0dp" android:layout_height="46dp" android:layout_weight="1"
   android:layout_marginStart="10dp"
   android:text="@string/folder_fragment_select"/>
 </LinearLayout>
</LinearLayout>""")


# ------------------------------------------------------ account entries ----
# Was: a 52dp row tuned for the dark spinner popup, with a raw 16ssp label
# and a full-size delete icon. Now: 56dp row, avatar, readable name, quiet
# delete affordance.
put("layout/item_minecraft_account.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:tools="http://schemas.android.com/tools"
 xmlns:app="http://schemas.android.com/apk/res-auto"
 android:layout_width="match_parent" android:layout_height="56dp"
 android:orientation="horizontal" android:gravity="center_vertical"
 android:paddingStart="12dp" android:paddingEnd="4dp">

 <fr.spse.extended_view.ExtendedTextView
  android:id="@+id/account_item"
  android:layout_width="0dp" android:layout_height="match_parent"
  android:layout_weight="1"
  android:textSize="14sp" android:textColor="#1F2937"
  android:gravity="center_vertical"
  android:drawablePadding="12dp"
  android:paddingStart="4dp"
  app:drawableStartSize="32dp"
  tools:text="Steve"
  tools:drawableStart="@mipmap/ic_launcher"
  tools:ignore="RtlSymmetry"/>

 <!-- Must stay an ImageView: a real ImageButton breaks the spinner's
      click listener wiring on the ExtendedTextView above. -->
 <ImageView
  android:id="@+id/delete_account_button"
  android:layout_width="44dp" android:layout_height="44dp"
  android:background="?attr/selectableItemBackgroundBorderless"
  android:padding="11dp"
  android:src="@drawable/ic_menu_delete_forever"/>
</LinearLayout>""")


# ------------------------------------------------------ version entries ----
# Spinner row for installed profiles. Height and type now match the account
# rows above so both popups feel like the same control.
put("layout/item_version_profile_layout.xml", """<?xml version="1.0" encoding="utf-8"?>
<fr.spse.extended_view.ExtendedTextView
 xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:app="http://schemas.android.com/apk/res-auto"
 xmlns:tools="http://schemas.android.com/tools"
 android:background="?attr/selectableItemBackground"
 android:layout_width="match_parent" android:layout_height="52dp"
 android:paddingStart="12dp" android:paddingEnd="12dp"
 android:textSize="14sp" android:textColor="#1F2937"
 app:drawableStartSize="28dp"
 app:drawableStartIntegerScaling="true"
 android:gravity="center_vertical"
 android:drawablePadding="14dp"
 tools:drawableStart="@drawable/ic_gamepad_pointer"
 tools:text="1.20.1 - Fabric"
 tools:ignore="RtlSymmetry"/>""")


# --------------------------------------------------- quick settings panel ----
# Was: eleven controls chained by constraints with ad-hoc margins, no
# grouping, switches floating directly on the page. Now: three cards that
# name their own concern (display / gyroscope / input), one label+value row
# per slider.
put("layout/dialog_quick_setting.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:tools="http://schemas.android.com/tools"
 android:id="@+id/edit_layout"
 android:layout_width="match_parent" android:layout_height="wrap_content"
 android:orientation="vertical"
 android:padding="16dp">

 <!-- Display -->
 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:orientation="vertical"
  android:background="@drawable/bcx_card_static"
  android:padding="14dp">

  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="horizontal" android:gravity="center_vertical">
   <TextView android:id="@+id/editResolution_textView"
    android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1"
    android:text="@string/mcl_setting_title_resolution_scaler"
    android:textColor="#1F2937" android:textSize="14sp"/>
   <TextView android:id="@+id/editResolution_textView_percent"
    android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:textColor="#2F7D8A" android:textSize="14sp"
    tools:text="50%"/>
  </LinearLayout>

  <com.kdt.CustomSeekbar android:id="@+id/editResolution_seekbar"
   android:layout_width="match_parent" android:layout_height="36dp"
   android:min="@integer/resolution_seekbar_min"
   app:seekBarIncrement="@integer/resolution_seekbar_increment"
   xmlns:app="http://schemas.android.com/apk/res-auto"/>
 </LinearLayout>

 <!-- Gyroscope -->
 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="12dp"
  android:orientation="vertical"
  android:background="@drawable/bcx_card_static"
  android:padding="14dp">

  <Switch android:id="@+id/checkboxGyro"
   android:layout_width="match_parent" android:layout_height="44dp"
   android:text="@string/preference_enable_gyro_title"
   android:textColor="#1F2937" android:textSize="14sp"
   tools:ignore="UseSwitchCompatOrMaterialXml"/>

  <Switch android:id="@+id/checkboxGyroX"
   android:layout_width="match_parent" android:layout_height="44dp"
   android:text="@string/preference_gyro_invert_x_axis"
   android:textColor="#1F2937" android:textSize="14sp"
   tools:ignore="UseSwitchCompatOrMaterialXml"/>

  <Switch android:id="@+id/checkboxGyroY"
   android:layout_width="match_parent" android:layout_height="44dp"
   android:text="@string/preference_gyro_invert_y_axis"
   android:textColor="#1F2937" android:textSize="14sp"
   tools:ignore="UseSwitchCompatOrMaterialXml"/>

  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="horizontal" android:gravity="center_vertical"
   android:layout_marginTop="4dp">
   <TextView android:id="@+id/editGyro_textView"
    android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1"
    android:text="@string/preference_gyro_sensitivity_title"
    android:textColor="#1F2937" android:textSize="14sp"/>
   <TextView android:id="@+id/editGyro_textView_percent"
    android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:textColor="#2F7D8A" android:textSize="14sp"
    tools:text="100%"/>
  </LinearLayout>

  <com.kdt.CustomSeekbar android:id="@+id/editGyro_seekbar"
   android:layout_width="match_parent" android:layout_height="36dp"
   android:min="@integer/gyro_speed_seekbar_min"
   android:max="@integer/gyro_speed_seekbar_max"
   xmlns:app="http://schemas.android.com/apk/res-auto"
   app:seekBarIncrement="@integer/gyro_speed_seekbar_increment"/>
 </LinearLayout>

 <!-- Mouse and gestures -->
 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginTop="12dp"
  android:orientation="vertical"
  android:background="@drawable/bcx_card_static"
  android:padding="14dp">

  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="horizontal" android:gravity="center_vertical">
   <TextView android:id="@+id/editMouseSpeed_textView"
    android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1"
    android:text="@string/mcl_setting_title_mousespeed"
    android:textColor="#1F2937" android:textSize="14sp"/>
   <TextView android:id="@+id/editMouseSpeed_textView_percent"
    android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:textColor="#2F7D8A" android:textSize="14sp"
    tools:text="100%"/>
  </LinearLayout>

  <com.kdt.CustomSeekbar android:id="@+id/editMouseSpeed_seekbar"
   android:layout_width="match_parent" android:layout_height="36dp"
   android:min="@integer/mouse_speed_seekbar_min"
   android:max="@integer/mouse_speed_seekbar_max"
   xmlns:app="http://schemas.android.com/apk/res-auto"
   app:seekBarIncrement="@integer/mouse_speed_seekbar_increment"/>

  <Switch android:id="@+id/checkboxGesture"
   android:layout_width="match_parent" android:layout_height="44dp"
   android:text="@string/mcl_disable_gestures"
   android:textColor="#1F2937" android:textSize="14sp"
   tools:ignore="UseSwitchCompatOrMaterialXml"/>

  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="horizontal" android:gravity="center_vertical">
   <TextView android:id="@+id/editGestureDelay_textView"
    android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1"
    android:text="@string/mcl_setting_title_longpresstrigger"
    android:textColor="#1F2937" android:textSize="14sp"/>
   <TextView android:id="@+id/editGestureDelay_textView_percent"
    android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:textColor="#2F7D8A" android:textSize="14sp"
    tools:text="270 ms"/>
  </LinearLayout>

  <com.kdt.CustomSeekbar android:id="@+id/editGestureDelay_seekbar"
   android:layout_width="match_parent" android:layout_height="36dp"
   android:min="@integer/gesture_delay_seekbar_min"
   android:max="@integer/gesture_delay_seekbar_max"
   xmlns:app="http://schemas.android.com/apk/res-auto"
   app:seekBarIncrement="@integer/gesture_delay_seekbar_increment"/>

  <Switch android:id="@+id/always_grab_mouse_side_dialog"
   android:layout_width="match_parent" android:layout_height="44dp"
   android:text="@string/mcl_setting_title_grab_mouse"
   android:textColor="#1F2937" android:textSize="14sp"
   tools:ignore="UseSwitchCompatOrMaterialXml"/>

  <Switch android:id="@+id/checkboxKeyboardPanning"
   android:layout_width="match_parent" android:layout_height="44dp"
   android:text="@string/mcl_setting_title_keyboard_panning"
   android:textColor="#1F2937" android:textSize="14sp"
   tools:ignore="UseSwitchCompatOrMaterialXml"/>
 </LinearLayout>
</LinearLayout>""")


# ------------------------------------------------------- mod filters ----
# Was: label floating above a stroked box, "select" button towering to the
# box height, apply button separated by a large margin.
put("layout/dialog_mod_filters.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="wrap_content"
 android:orientation="vertical" android:padding="16dp">

 <TextView android:id="@+id/search_mod_mc_version_textview"
  android:layout_width="wrap_content" android:layout_height="wrap_content"
  android:layout_marginBottom="8dp"
  android:text="@string/profiles_profile_version"
  android:textColor="#6B7280" android:textSize="12sp"/>

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:orientation="horizontal" android:gravity="center_vertical">

  <TextView android:id="@+id/search_mod_selected_mc_version_textview"
   android:layout_width="0dp" android:layout_height="46dp" android:layout_weight="1"
   android:background="@drawable/bcx_input"
   android:gravity="center_vertical"
   android:hint="@string/version_select_hint"
   android:paddingStart="14dp" android:paddingEnd="14dp"
   android:textColor="#1F2937" android:textColorHint="#9CA3AF"
   android:textSize="14sp"/>

  <Button android:id="@+id/search_mod_mc_version_button"
   android:layout_width="wrap_content" android:layout_height="46dp"
   android:layout_marginStart="10dp"
   android:minWidth="0dp" android:paddingStart="18dp" android:paddingEnd="18dp"
   android:background="@drawable/bcx_ghost"
   android:text="@string/global_select"
   android:textColor="#2F7D8A" android:textSize="14sp"/>
 </LinearLayout>

 <com.kdt.mcgui.MineButton android:id="@+id/search_mod_apply_filters"
  android:layout_width="match_parent" android:layout_height="48dp"
  android:layout_marginTop="16dp"
  android:text="@string/generic_apply"/>
</LinearLayout>""")


# -------------------------------------------------- colour selector ----
put("layout/dialog_color_selector.xml", """<?xml version="1.0" encoding="utf-8"?>
<androidx.constraintlayout.widget.ConstraintLayout
 xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:app="http://schemas.android.com/apk/res-auto"
 android:id="@+id/color_picker_layout"
 android:layout_width="280dp" android:layout_height="match_parent"
 android:layout_gravity="center_vertical"
 android:layout_marginVertical="16dp"
 android:background="@drawable/bcx_card_static"
 android:padding="14dp">

 <net.kdt.pojavlaunch.colorselector.SVRectangleView
  android:id="@+id/color_selector_rectangle_view"
  android:layout_width="0dp" android:layout_height="150dp"
  android:layout_marginEnd="8dp"
  android:focusable="true"
  app:layout_constraintEnd_toStartOf="@+id/color_selector_alpha_view"
  app:layout_constraintStart_toStartOf="parent"
  app:layout_constraintTop_toTopOf="parent"/>

 <net.kdt.pojavlaunch.colorselector.ColorSideBySideView
  android:id="@+id/color_selector_color_view"
  android:layout_width="0dp" android:layout_height="94dp"
  android:layout_marginTop="8dp"
  app:layout_constraintEnd_toEndOf="@+id/color_selector_rectangle_view"
  app:layout_constraintStart_toStartOf="@+id/color_selector_rectangle_view"
  app:layout_constraintTop_toBottomOf="@+id/color_selector_rectangle_view"/>

 <EditText android:id="@+id/color_selector_hex_edit"
  android:layout_width="0dp" android:layout_height="46dp"
  android:layout_marginTop="10dp"
  android:background="@drawable/bcx_input"
  android:gravity="center"
  android:hint="@string/color_default_hex"
  android:importantForAutofill="no"
  android:inputType="text"
  android:paddingStart="12dp" android:paddingEnd="12dp"
  android:textColor="#1F2937" android:textColorHint="#9CA3AF"
  android:textSize="14sp"
  android:typeface="monospace"
  app:layout_constraintEnd_toEndOf="@+id/color_selector_color_view"
  app:layout_constraintStart_toStartOf="@+id/color_selector_color_view"
  app:layout_constraintTop_toBottomOf="@+id/color_selector_color_view"/>

 <net.kdt.pojavlaunch.colorselector.AlphaView
  android:id="@+id/color_selector_alpha_view"
  android:layout_width="25dp" android:layout_height="0dp"
  android:layout_marginEnd="8dp"
  app:layout_constraintBottom_toBottomOf="parent"
  app:layout_constraintEnd_toStartOf="@+id/color_selector_hue_view"
  app:layout_constraintTop_toTopOf="parent"/>

 <net.kdt.pojavlaunch.colorselector.HueView
  android:id="@+id/color_selector_hue_view"
  android:layout_width="25dp" android:layout_height="0dp"
  android:layout_marginStart="8dp"
  android:focusable="true"
  app:layout_constraintBottom_toBottomOf="parent"
  app:layout_constraintEnd_toEndOf="parent"
  app:layout_constraintTop_toTopOf="parent"/>
</androidx.constraintlayout.widget.ConstraintLayout>""")


# -------------------------------------------------------- crop dialog ----
put("layout/dialog_cropper.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="wrap_content"
 android:orientation="vertical" android:padding="16dp">

 <net.kdt.pojavlaunch.imgcropper.CropperView
  android:id="@+id/crop_dialog_view"
  android:layout_width="match_parent" android:layout_height="wrap_content"
  android:layout_marginBottom="14dp"/>

 <LinearLayout android:layout_width="match_parent" android:layout_height="46dp"
  android:orientation="horizontal">

  <ToggleButton android:id="@+id/crop_dialog_hlock"
   android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
   android:background="@drawable/bcx_ghost"
   android:textColor="#2F7D8A" android:textSize="14sp"
   android:textOn="@string/cropper_lock_horizontal"
   android:textOff="@string/cropper_lock_horizontal"/>

  <ToggleButton android:id="@+id/crop_dialog_vlock"
   android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
   android:layout_marginStart="8dp"
   android:background="@drawable/bcx_ghost"
   android:textColor="#2F7D8A" android:textSize="14sp"
   android:textOn="@string/cropper_lock_vertical"
   android:textOff="@string/cropper_lock_vertical"/>

  <Button android:id="@+id/crop_dialog_reset"
   android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
   android:layout_marginStart="8dp"
   android:background="@drawable/bcx_ghost"
   android:text="@string/cropper_reset"
   android:textColor="#2F7D8A" android:textSize="14sp"/>
 </LinearLayout>

 <ProgressBar android:id="@+id/crop_dialog_progressbar"
  android:layout_width="match_parent" android:layout_height="wrap_content"
  style="@style/Widget.AppCompat.ProgressBar.Horizontal"
  android:indeterminate="true"/>
</LinearLayout>""")


# ---------------------------------------------------- import controls ----
# Was: a full-bleed photo background with a floating card slightly below
# centre, a bare label and a 35dp-inset field.
put("layout/activity_import_control.xml", """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:gravity="center"
 android:background="@drawable/bcx_bg"
 android:paddingStart="16dp" android:paddingEnd="16dp">

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:orientation="vertical"
  android:background="@drawable/bcx_card_static"
  android:padding="18dp">

  <TextView android:id="@+id/textView_import_control_file_name"
   android:layout_width="wrap_content" android:layout_height="wrap_content"
   android:layout_marginBottom="8dp"
   android:text="File name"
   android:textColor="#6B7280" android:textSize="12sp"/>

  <com.kdt.mcgui.MineEditText
   android:id="@+id/editText_import_control_file_name"
   android:layout_width="match_parent" android:layout_height="46dp"
   android:hint="File name"
   android:imeOptions="flagForceAscii"
   android:inputType="text"/>

  <com.kdt.mcgui.MineButton android:id="@+id/mineButton_import_control"
   android:layout_width="match_parent" android:layout_height="48dp"
   android:layout_marginTop="16dp"
   android:onClick="startImport"
   android:text="@string/import_control_import_button"/>
 </LinearLayout>
</LinearLayout>""")

print("Applied BlockCraft X design system to the remaining screens.")
