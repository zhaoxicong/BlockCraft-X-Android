#!/usr/bin/env python3
"""BlockCraft X design system.

Runs after every other UI patch and is the single source of truth for type
scale, corner radius, surface hierarchy, stroke usage and colour weight.

Why this exists: the earlier patches each invented their own card, their own
stroke and their own font size. The result read as decorated rather than
designed -- every surface had a gradient, a hairline and a shadow at once, and
nothing had priority over anything else.

The rules this patch enforces, and nothing else:

  type    : 20 / 16 / 15 / 14 / 12. No 9sp, no 10sp, no negative tracking on CJK.
  radius  : 12dp for surfaces, 100dp for pills. Nothing in between.
  surface : flat white on a neutral grey page, separated by 1dp hairlines.
  stroke  : only on inputs and the floating chrome. Cards have none.
  colour  : one accent, everything else neutral grey. No tinted label chips.
  glass   : only the floating chrome -- dock, account bar, progress bar.

Nothing structural changes: ids, classes, constraints and click targets stay.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
if not RES.is_dir():
    raise SystemExit("Android resource directory not found")


def put(relative, source):
    path = RES / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")
    ET.parse(path)


def patch_text(relative, pairs, optional=False):
    path = RES / relative
    if not path.exists():
        if optional:
            return
        raise SystemExit("Expected file missing: %s" % path)
    source = path.read_text(encoding="utf-8")
    for before, after in pairs:
        if after in source:
            continue
        if before not in source:
            if optional:
                continue
            raise SystemExit("Pattern not found in %s: %s" % (relative, before))
        source = source.replace(before, after)
    path.write_text(source, encoding="utf-8")
    ET.parse(path)


# ------------------------------------------------------------------ colour ---
# Neutral grey page, one accent. The old palette sat entirely in one light
# blue band, which is what made every screen look washed out and flat.
put("values/colors.xml", """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <color name="control_button_color">#33FFFFFF</color>
    <color name="control_button_pressed_color">#59FFFFFF</color>

    <color name="minebutton_color">#2F7D8A</color>
    <color name="background_app">#F4F5F7</color>
    <color name="divider">#E7E9EC</color>
    <color name="background_overlay">#FFFFFF</color>
    <color name="background_status_bar">#F4F5F7</color>
    <color name="background_bottom_bar">#FFFFFF</color>

    <color name="primary_text">#1A1D21</color>
    <color name="secondary_text">#6E757D</color>
    <color name="bcx_accent">#2F7D8A</color>
    <color name="bcx_text_primary">#1A1D21</color>
    <color name="bcx_text_secondary">#6E757D</color>
    <color name="bcx_text_muted">#9CA2A9</color>
    <color name="bcx_hairline">#E7E9EC</color>
    <color name="bcx_icon">#4B5259</color>
</resources>""")

put("values/bcx_colors.xml", """<?xml version="1.0" encoding="utf-8"?>
<resources>
 <color name="bcx_scrollbar_thumb">#C7CBD1</color>
</resources>""")


# ----------------------------------------------------------------- surface ---
# Page: a flat neutral grey. The three-stop gradient was doing the job that
# whitespace should do.
put("drawable/bcx_bg.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="@color/background_app"/>
</shape>""")

# The one card shape. White, 12dp, no stroke, no gradient.
SURFACE = """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#FFFFFF"/>
 <corners android:radius="12dp"/>
</shape>"""

put("drawable/bcx_surface.xml", SURFACE)

put("drawable/bcx_card.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#142F7D8A">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#FFFFFF"/>
   <corners android:radius="12dp"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_card_static.xml", SURFACE)

put("drawable/bcx_panel.xml", SURFACE)

put("drawable/bcx_hero.xml", SURFACE)

put("drawable/bcx_tile.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#142F7D8A">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#FFFFFF"/>
   <corners android:radius="12dp"/>
  </shape>
 </item>
</ripple>""")

# Floating chrome. This is the only place glass survives: the bar sits on top
# of scrolling content, so a translucent fill actually communicates something.
put("drawable/bcx_dock.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#F2FFFFFF"/>
 <stroke android:width="1dp" android:color="#E1E4E8"/>
 <corners android:radius="16dp"/>
</shape>""")

# Inputs keep a hairline: a field without an edge does not read as a field.
put("drawable/bcx_input.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#FFFFFF"/>
 <stroke android:width="1dp" android:color="#E1E4E8"/>
 <corners android:radius="12dp"/>
</shape>""")

put("drawable/bcx_icon_tile.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#1A2F7D8A">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#EFF1F4"/>
   <corners android:radius="10dp"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_chip.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#EFF1F4"/>
 <corners android:radius="100dp"/>
</shape>""")

# Primary action: solid accent, one radius, no gradient, no outer glow.
put("drawable/bcx_play.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#33FFFFFF">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="@color/minebutton_color"/>
   <corners android:radius="12dp"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_button.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#33FFFFFF">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="@color/minebutton_color"/>
   <corners android:radius="12dp"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_ghost.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#142F7D8A">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#00FFFFFF"/>
   <stroke android:width="1dp" android:color="#DDE1E5"/>
   <corners android:radius="12dp"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_logo.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="@color/minebutton_color"/>
 <corners android:radius="10dp"/>
</shape>""")


# -------------------------------------------------- upstream names, reskinned ---
# Every screen keeps its layout file; these names are the seam.
for name in ("background_card", "background_overlay", "background_control_editor"):
    put("drawable/%s.xml" % name, SURFACE)

put("drawable/menu_background.xml", SURFACE)

put("drawable/background_line_unselected.xml", """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#FFFFFF"/>
   <stroke android:width="1dp" android:color="#E1E4E8"/>
   <corners android:radius="12dp"/>
  </shape>
 </item>
 <item android:drawable="?attr/selectableItemBackground"/>
 <item>
  <shape android:shape="rectangle">
   <padding
    android:bottom="@dimen/padding_input_bottom"
    android:top="@dimen/padding_input_top" />
  </shape>
 </item>
</layer-list>""")

put("drawable/background_line_selected.xml", """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#F7FAFB"/>
   <stroke android:width="1dp" android:color="@color/minebutton_color"/>
   <corners android:radius="12dp"/>
  </shape>
 </item>
</layer-list>""")

put("drawable/background_icon_edit.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#EFF1F4"/>
 <corners android:radius="100dp"/>
</shape>""")

put("drawable/mine_button_background.xml", """<?xml version="1.0" encoding="utf-8"?>
<selector xmlns:android="http://schemas.android.com/apk/res/android">
 <item android:drawable="@drawable/bcx_button" />
</selector>""")

put("drawable/bcx_dialog.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#FFFFFF"/>
 <corners android:radius="16dp"/>
</shape>""")

put("drawable/bcx_popup.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#FFFFFF"/>
 <stroke android:width="1dp" android:color="#E1E4E8"/>
 <corners android:radius="12dp"/>
 <padding
  android:bottom="6dp"
  android:left="4dp"
  android:right="4dp"
  android:top="6dp" />
</shape>""")

put("drawable/bcx_console.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#FFFFFF"/>
</shape>""")

put("drawable/bcx_console_bar.xml", """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#FFFFFF"/>
  </shape>
 </item>
 <item android:gravity="bottom">
  <shape android:shape="rectangle">
   <size android:height="1dp"/>
   <solid android:color="@color/divider"/>
  </shape>
 </item>
</layer-list>""")

put("drawable/view_text_progressbar.xml", """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
 <item android:id="@android:id/background">
  <shape android:shape="rectangle">
   <solid android:color="#E7E9EC"/>
   <corners android:radius="100dp"/>
  </shape>
 </item>
 <item android:id="@android:id/progress">
  <clip>
   <shape android:shape="rectangle">
    <solid android:color="@color/minebutton_color"/>
    <corners android:radius="100dp"/>
   </shape>
  </clip>
 </item>
</layer-list>""")

put("drawable/blockcraft_panel.xml", SURFACE)

put("drawable/blockcraft_menu_button.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#142F7D8A">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#FFFFFF"/>
   <corners android:radius="12dp"/>
  </shape>
 </item>
</ripple>""")

# Preference rows: no card, no rounded corner, no gutter. Rows stack into one
# continuous white list separated by hairlines -- that is what makes settings
# read as a list instead of a deck of cards.
PREF_ROW = """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#142F7D8A">
 <item>
  <layer-list>
   <item>
    <shape android:shape="rectangle">
     <solid android:color="#FFFFFF"/>
    </shape>
   </item>
   <item android:gravity="bottom">
    <shape android:shape="rectangle">
     <size android:height="1dp"/>
     <solid android:color="@color/divider"/>
    </shape>
   </item>
  </layer-list>
 </item>
</ripple>"""

PREF_ROW_STATIC = """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#FFFFFF"/>
  </shape>
 </item>
 <item android:gravity="bottom">
  <shape android:shape="rectangle">
   <size android:height="1dp"/>
   <solid android:color="@color/divider"/>
  </shape>
 </item>
</layer-list>"""

put("drawable/bcx_pref_row.xml", PREF_ROW)
put("drawable/bcx_pref_row_static.xml", PREF_ROW_STATIC)

put("drawable/bcx_pref_back.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#142F7D8A">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#00FFFFFF"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_pref_category.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#00FFFFFF"/>
</shape>""")


# ------------------------------------------------------------------ icons ----
# One neutral tint. Five different accent-coloured glyphs on one screen was
# itself a large part of the "generated" look.
for path in sorted((RES / "drawable").glob("bcx_ic_*.xml")):
    source = path.read_text(encoding="utf-8")
    updated = re.sub(r'android:tint="#[0-9A-Fa-f]{6,8}"',
                     'android:tint="@color/bcx_icon"', source)
    if updated != source:
        path.write_text(updated, encoding="utf-8")

# Upstream ships these glyphs pure white, because its theme was dark. On a
# light surface they were invisible: a blank settings button, a blank filter
# button, a blank delete button.
WHITE_GLYPHS = (
    "ic_menu_settings", "ic_menu_home", "ic_filter", "ic_menu_delete_forever",
    "ic_add", "ic_arrow_back_white",
)
for name in WHITE_GLYPHS:
    path = RES / "drawable" / (name + ".xml")
    if not path.exists():
        continue
    source = path.read_text(encoding="utf-8")
    updated = re.sub(
        r'android:(fillColor|tint)="(#FFF|#fff|#ffffff|#FFFFFF|#3E8F9B)"',
        r'android:\1="@color/bcx_icon"', source)
    if updated != source:
        path.write_text(updated, encoding="utf-8")
    ET.parse(path)

# The spinner arrow is a white PNG; tint it on the views that draw it.
ARROW = re.compile(r"<ImageView\b[^>]*?/>", re.S)


def tint_arrow(match):
    tag = match.group(0)
    if "spinner_arrow" not in tag or "tint" in tag:
        return tag
    for attr in ('android:src="@drawable/spinner_arrow"',
                 'app:srcCompat="@drawable/spinner_arrow"'):
        if attr in tag:
            return tag.replace(attr, attr + '\n            android:tint="@color/bcx_icon"')
    return tag


for directory in ("layout", "layout-land"):
    for path in sorted((RES / directory).glob("*.xml")):
        source = path.read_text(encoding="utf-8")
        updated = ARROW.sub(tint_arrow, source)
        if updated != source:
            path.write_text(updated, encoding="utf-8")
        ET.parse(path)

patch_text("layout/dialog_control_button_setting.xml", [
    ('android:drawableEnd="@drawable/spinner_arrow_right"',
     'android:drawableEnd="@drawable/spinner_arrow_right"\n        android:drawableTint="@color/bcx_icon"'),
], optional=True)


# ------------------------------------------------------------------ styles ---
put("values/styles.xml", """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <!-- Light only: the app has one palette, one surface, one accent. -->
    <style name="AppTheme" parent="@style/Theme.AppCompat.Light.NoActionBar">
        <item name="windowNoTitle">true</item>
        <item name="windowActionBar">false</item>
        <item name="android:windowContentOverlay">@null</item>
        <item name="android:statusBarColor">@color/background_status_bar</item>
        <item name="android:navigationBarColor">@color/background_app</item>
        <item name="preferenceTheme">@style/BlockCraftPreferenceTheme</item>

        <item name="android:textSize">14sp</item>
        <item name="android:windowLightStatusBar">true</item>
        <item name="android:windowLightNavigationBar">true</item>
        <item name="android:windowActionModeOverlay">true</item>
        <item name="android:windowBackground">@drawable/bcx_bg</item>
        <item name="android:textColorPrimary">@color/primary_text</item>
        <item name="android:textColorSecondary">@color/secondary_text</item>
        <item name="android:textColorHint">@color/bcx_text_muted</item>
        <item name="colorAccent">@color/minebutton_color</item>
        <item name="colorControlNormal">@color/secondary_text</item>
        <item name="alertDialogTheme">@style/BlockCraftDialogTheme</item>
    </style>

    <style name="LauncherFragment_Divider">
        <item name="android:layout_width">@dimen/padding_tiny</item>
        <item name="android:layout_height">0dp</item>
        <item name="android:background">@color/divider</item>
    </style>

    <!-- The one list row used by the home screen. Full-width, no card, no
         corner: an entry point is a row, not a tile. -->
    <style name="LauncherMenuButton" parent="Widget.AppCompat.Button">
        <item name="android:background">?attr/selectableItemBackground</item>
        <item name="android:textColor">@color/primary_text</item>
        <item name="android:textAllCaps">false</item>
        <item name="android:textSize">15sp</item>
        <item name="android:gravity">center_vertical|start</item>
        <item name="android:paddingStart">14dp</item>
        <item name="android:paddingEnd">14dp</item>
        <item name="android:drawablePadding">14dp</item>
        <item name="android:stateListAnimator">@null</item>
        <item name="android:minHeight">0dp</item>
        <item name="android:minWidth">0dp</item>
    </style>

    <style name="LauncherMenuButton.Universal" parent="LauncherMenuButton">
        <item name="android:layout_height">56dp</item>
    </style>

    <style name="LauncherRowDivider">
        <item name="android:layout_width">match_parent</item>
        <item name="android:layout_height">1dp</item>
        <item name="android:layout_marginStart">52dp</item>
        <item name="android:background">@color/divider</item>
    </style>

    <style name="ThickDivider">
        <item name="android:layout_width">match_parent</item>
        <item name="android:layout_height">@dimen/_1sdp</item>
        <item name="android:background">?android:attr/listDivider</item>
    </style>

    <item name="dimension_tracker" type="id" />
    <style name="DimensionTracker">
        <item name="android:id">@id/dimension_tracker</item>
        <item name="android:layout_width">match_parent</item>
        <item name="android:layout_height">match_parent</item>
    </style>

    <style name="BlockCraftPreferenceTheme" parent="@style/PreferenceThemeOverlay.v14.Material">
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
    </style>

    <style name="BlockCraftDialogTheme" parent="@style/Theme.AppCompat.Light.Dialog.Alert">
        <item name="android:windowBackground">@drawable/bcx_dialog</item>
        <item name="android:textColorPrimary">@color/primary_text</item>
        <item name="android:textColorSecondary">@color/secondary_text</item>
        <item name="colorAccent">@color/minebutton_color</item>
        <item name="colorControlNormal">@color/secondary_text</item>
    </style>

    <style name="BlockCraftDialogActivity" parent="@style/Theme.AppCompat.Light.Dialog">
        <item name="android:windowBackground">@drawable/bcx_dialog</item>
        <item name="android:textColorPrimary">@color/primary_text</item>
        <item name="android:textColorSecondary">@color/secondary_text</item>
        <item name="colorAccent">@color/minebutton_color</item>
        <item name="alertDialogTheme">@style/BlockCraftDialogTheme</item>
    </style>
</resources>""")

put("values-land/styles.xml", """<?xml version="1.0" encoding="utf-8"?>
<resources>
    <!-- Landscape keeps the same rules, only the type scale shifts one step. -->
    <style name="AppTheme" parent="@style/Theme.AppCompat.Light.NoActionBar">
        <item name="windowNoTitle">true</item>
        <item name="windowActionBar">false</item>
        <item name="android:windowContentOverlay">@null</item>
        <item name="android:statusBarColor">@color/background_status_bar</item>
        <item name="android:navigationBarColor">@color/background_app</item>
        <item name="preferenceTheme">@style/BlockCraftPreferenceTheme</item>

        <item name="android:textSize">14sp</item>
        <item name="android:windowLightStatusBar">true</item>
        <item name="android:windowLightNavigationBar">true</item>
        <item name="android:windowActionModeOverlay">true</item>
        <item name="android:windowBackground">@drawable/bcx_bg</item>
        <item name="android:textColorPrimary">@color/primary_text</item>
        <item name="android:textColorSecondary">@color/secondary_text</item>
        <item name="android:textColorHint">@color/bcx_text_muted</item>
        <item name="colorAccent">@color/minebutton_color</item>
        <item name="colorControlNormal">@color/secondary_text</item>
    </style>

    <style name="LauncherMenuButton.Universal" parent="LauncherMenuButton">
        <item name="android:layout_height">52dp</item>
    </style>
</resources>""")


# --------------------------------------------------------------- home page ---
# Rebuilt as: current instance -> one list of entries -> fixed primary action.
# Everything removed here was decoration or explanation, not information:
# two section labels, the runtime explainer paragraph, its three bullet lines,
# three self-describing chips and the developer credit line.
HOME = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 xmlns:app="http://schemas.android.com/apk/res-auto"
 android:id="@+id/fragment_menu_main"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@color/background_app">

  <ScrollView android:layout_width="match_parent" android:layout_height="0dp"
   android:layout_weight="1" android:fillViewport="false" android:clipToPadding="false"
   android:scrollbarStyle="outsideOverlay">
   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:orientation="vertical"
    android:paddingStart="16dp" android:paddingEnd="16dp"
    android:paddingTop="10dp" android:paddingBottom="10dp">

    <!-- Current instance: the thing you touch every day, so it goes first. -->
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
     android:orientation="horizontal" android:gravity="center_vertical"
     android:paddingStart="8dp" android:paddingEnd="6dp"
     android:background="@drawable/bcx_surface">
     <com.kdt.mcgui.mcVersionSpinner android:id="@+id/mc_version_spinner"
      android:layout_width="0dp" android:layout_height="54dp" android:layout_weight="1"
      android:background="@android:color/transparent"
      android:drawableEnd="@drawable/bcx_ic_chevron_gray"
      app:drawableEndSize="16dp" app:drawableStartIntegerScaling="true"
      app:drawableStartSize="32dp" app:drawableEndPadding="2dp"/>
     <ImageButton android:id="@+id/edit_profile_button"
      android:layout_width="40dp" android:layout_height="40dp"
      android:background="@drawable/bcx_icon_tile" android:src="@drawable/bcx_ic_edit"
      android:tint="@color/bcx_icon" android:padding="10dp"
      android:contentDescription="编辑游戏配置"/>
    </LinearLayout>

    <!-- One list, five rows, hairlines between. -->
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="12dp" android:orientation="vertical"
     android:background="@drawable/bcx_surface">
     <com.kdt.mcgui.LauncherMenuButton android:id="@+id/install_jar_button"
      style="@style/LauncherMenuButton.Universal" android:layout_width="match_parent"
      android:drawableStart="@drawable/bcx_ic_mods" android:text="安装模组 / 整合包"/>
     <View style="@style/LauncherRowDivider"/>
     <com.kdt.mcgui.LauncherMenuButton android:id="@+id/open_files_button"
      style="@style/LauncherMenuButton.Universal" android:layout_width="match_parent"
      android:drawableStart="@drawable/bcx_ic_files" android:text="游戏文件"/>
     <View style="@style/LauncherRowDivider"/>
     <com.kdt.mcgui.LauncherMenuButton android:id="@+id/custom_control_button"
      style="@style/LauncherMenuButton.Universal" android:layout_width="match_parent"
      android:drawableStart="@drawable/bcx_ic_controls" android:text="按键与触控"/>
     <View style="@style/LauncherRowDivider"/>
     <com.kdt.mcgui.LauncherMenuButton android:id="@+id/share_logs_button"
      style="@style/LauncherMenuButton.Universal" android:layout_width="match_parent"
      android:drawableStart="@drawable/bcx_ic_logs" android:text="导出运行日志"/>
     <View style="@style/LauncherRowDivider"/>
     <com.kdt.mcgui.LauncherMenuButton android:id="@+id/news_button"
      style="@style/LauncherMenuButton.Universal" android:layout_width="match_parent"
      android:drawableStart="@drawable/bcx_ic_news" android:text="项目资讯"/>
    </LinearLayout>

    <!-- Live data only: the latest release title loaded from GitHub. -->
    <TextView android:id="@+id/project_news_summary"
     android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="10dp" android:paddingHorizontal="2dp"
     android:text="@string/bcx_news_summary_loading" android:textColor="@color/bcx_text_muted"
     android:textSize="12sp"/>

    <TextView android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="18dp" android:paddingHorizontal="2dp"
     android:text="BlockCraft X 0.1 Beta"
     android:textColor="@color/bcx_text_muted" android:textSize="12sp"/>
   </LinearLayout>
  </ScrollView>

  <Button android:id="@+id/play_button"
   android:layout_width="match_parent" android:layout_height="52dp"
   android:layout_marginStart="16dp" android:layout_marginEnd="16dp" android:layout_marginBottom="14dp"
   android:background="@drawable/bcx_play" android:text="启动游戏" android:textAllCaps="false"
   android:textColor="#FFFFFF" android:textSize="16sp" android:textStyle="bold"/>

  <View android:id="@+id/_background_display_view" android:layout_width="0dp"
   android:layout_height="0dp" android:visibility="gone"/>
</LinearLayout>"""

put("layout/fragment_launcher.xml", HOME)
put("layout-land/fragment_launcher.xml", HOME.replace('"16dp"', '"18dp"').replace('"54dp"', '"50dp"'))


# ------------------------------------------------------- type and colour ------
# Anything still smaller than 12sp gets raised; every hand-picked hex colour
# on a layout becomes a token. The old nine-colour vocabulary is what made the
# screens feel uniformly tinted.
COLOURS = (
    ("#32485C", "@color/primary_text"),
    ("#17293A", "@color/primary_text"),
    ("#28394A", "@color/primary_text"),
    ("#1E2F3E", "@color/primary_text"),
    ("#52697A", "@color/secondary_text"),
    ("#6A7D8D", "@color/secondary_text"),
    ("#8A9BA8", "@color/bcx_text_muted"),
    ("#93A3B0", "@color/bcx_text_muted"),
    ("#367F8B", "@color/bcx_accent"),
    ("#3E8F9B", "@color/bcx_accent"),
)
TYPE = (
    ('android:textSize="9sp"', 'android:textSize="12sp"'),
    ('android:textSize="10sp"', 'android:textSize="12sp"'),
    ('android:textSize="@dimen/_10ssp"', 'android:textSize="12sp"'),
    ('android:textSize="11sp"', 'android:textSize="12sp"'),
    # CJK text does not need tracking; it only reads as a web section label.
    ('android:letterSpacing="0.02"', ''),
    ('android:letterSpacing="0.08"', ''),
    ('android:letterSpacing="0.14"', ''),
)

for directory in ("layout", "layout-land"):
    for path in sorted((RES / directory).glob("*.xml")):
        source = path.read_text(encoding="utf-8")
        updated = source
        for before, after in COLOURS + TYPE:
            updated = updated.replace(before, after)
        # Preference rows: drop the 4dp gutter that turned every row into its
        # own floating card, and align the label with the list below it.
        if "bcx_pref_row" in updated:
            updated = updated.replace('    android:layout_marginTop="4dp"\n', '')
            updated = updated.replace('    android:layout_marginBottom="4dp"\n', '')
            updated = updated.replace('android:paddingStart="14dp"',
                                      'android:paddingStart="16dp"')
        # Dropping an attribute leaves the indentation behind.
        updated = re.sub(r"\n[ \t]+\n", "\n", updated)
        if updated != source:
            path.write_text(updated, encoding="utf-8")
        ET.parse(path)

# Category labels are captions, not accent-coloured eyebrows.
patch_text("layout/bcx_preference_category.xml", [
    ('android:paddingStart="10dp"', 'android:paddingStart="16dp"'),
    ('android:paddingEnd="10dp"', 'android:paddingEnd="16dp"'),
    ('android:paddingTop="16dp"', 'android:paddingTop="20dp"'),
    ('android:textColor="@color/bcx_accent"', 'android:textColor="@color/secondary_text"'),
])

# ------------------------------------------------------- instance editor -----
# The portrait editor was still upstream's: eleven fields scattered down one
# scrolling column, each label floating 32dp above its field, no grouping. It
# is now three labelled groups and a fixed action pair.
EDITOR = """<?xml version="1.0" encoding="utf-8"?>
<LinearLayout xmlns:android="http://schemas.android.com/apk/res/android"
 android:layout_width="match_parent" android:layout_height="match_parent"
 android:orientation="vertical" android:background="@color/background_app">

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:orientation="horizontal" android:gravity="center_vertical"
  android:paddingStart="16dp" android:paddingEnd="16dp" android:paddingTop="14dp">

  <FrameLayout android:layout_width="52dp" android:layout_height="52dp">
   <ImageView android:id="@+id/vprof_editor_profile_icon"
    android:layout_width="52dp" android:layout_height="52dp"
    android:padding="4dp" android:scaleType="fitCenter"
    android:contentDescription="配置图标"/>
   <ImageView android:layout_width="16dp" android:layout_height="16dp"
    android:layout_gravity="bottom|end" android:background="@drawable/background_icon_edit"
    android:padding="3dp" android:src="@drawable/ic_edit_profile"
    android:importantForAccessibility="no"/>
  </FrameLayout>

  <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content"
   android:layout_weight="1" android:layout_marginStart="14dp" android:orientation="vertical">
   <TextView android:id="@+id/vprof_editor_profile_name_sub"
    android:layout_width="wrap_content" android:layout_height="wrap_content"
    android:text="@string/profiles_profile_name"
    android:textColor="@color/secondary_text" android:textSize="12sp"/>
   <EditText android:id="@+id/vprof_editor_profile_name"
    android:layout_width="match_parent" android:layout_height="44dp"
    android:layout_marginTop="4dp" android:background="@drawable/bcx_input"
    android:paddingHorizontal="12dp" android:ems="10" android:hint="@string/unnamed"
    android:importantForAutofill="no" android:inputType="textPersonName"
    android:maxLines="1" android:textColor="@color/primary_text"
    android:textColorHint="@color/bcx_text_muted" android:textSize="14sp"/>
  </LinearLayout>
 </LinearLayout>

 <ScrollView android:layout_width="match_parent" android:layout_height="0dp"
  android:layout_weight="1" android:clipToPadding="false" android:fadeScrollbars="true"
  android:scrollbarThumbVertical="@color/bcx_scrollbar_thumb">
  <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
   android:orientation="vertical"
   android:paddingStart="16dp" android:paddingEnd="16dp" android:paddingBottom="4dp">

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:orientation="vertical" android:padding="16dp"
    android:background="@drawable/bcx_surface">
    <TextView android:id="@+id/textView4" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:text="@string/profiles_profile_version"
     android:textColor="@color/secondary_text" android:textSize="12sp"/>
    <LinearLayout android:layout_width="match_parent" android:layout_height="44dp"
     android:layout_marginTop="6dp" android:gravity="center_vertical"
     android:orientation="horizontal">
     <TextView android:id="@+id/vprof_editor_version_spinner"
      android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
      android:background="@drawable/bcx_input" android:ellipsize="end"
      android:gravity="center_vertical" android:hint="@string/version_select_hint"
      android:maxLines="1" android:paddingHorizontal="12dp"
      android:textColor="@color/primary_text" android:textSize="14sp"/>
     <Button android:id="@+id/vprof_editor_version_button"
      android:layout_width="wrap_content" android:layout_height="match_parent"
      android:layout_marginStart="8dp" android:background="@drawable/bcx_tile"
      android:minHeight="0dp" android:minWidth="0dp" android:paddingHorizontal="18dp"
      android:text="@string/global_select" android:textAllCaps="false"
      android:textColor="@color/bcx_accent" android:textSize="14sp"/>
    </LinearLayout>

    <TextView android:id="@+id/textView7" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:layout_marginTop="16dp"
     android:text="@string/default_control" android:textColor="@color/secondary_text"
     android:textSize="12sp"/>
    <LinearLayout android:layout_width="match_parent" android:layout_height="44dp"
     android:layout_marginTop="6dp" android:gravity="center_vertical"
     android:orientation="horizontal">
     <TextView android:id="@+id/vprof_editor_ctrl_spinner"
      android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
      android:background="@drawable/bcx_input" android:ellipsize="end"
      android:gravity="center_vertical" android:hint="@string/use_global_default"
      android:maxLines="1" android:paddingHorizontal="12dp"
      android:textColor="@color/primary_text" android:textSize="14sp"/>
     <Button android:id="@+id/vprof_editor_ctrl_button"
      android:layout_width="wrap_content" android:layout_height="match_parent"
      android:layout_marginStart="8dp" android:background="@drawable/bcx_tile"
      android:minHeight="0dp" android:minWidth="0dp" android:paddingHorizontal="18dp"
      android:text="@string/global_select" android:textAllCaps="false"
      android:textColor="@color/bcx_accent" android:textSize="14sp"/>
    </LinearLayout>
   </LinearLayout>

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_marginTop="12dp" android:orientation="vertical" android:padding="16dp"
    android:background="@drawable/bcx_surface">
    <TextView android:id="@+id/textView2" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:text="@string/pedit_java_runtime"
     android:textColor="@color/secondary_text" android:textSize="12sp"/>
    <Spinner android:id="@+id/vprof_editor_spinner_runtime"
     android:layout_width="match_parent" android:layout_height="44dp"
     android:layout_marginTop="6dp" android:background="@drawable/bcx_input"
     android:paddingHorizontal="12dp"
     android:popupBackground="@drawable/bcx_popup"/>

    <TextView android:id="@+id/textView3" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:layout_marginTop="16dp"
     android:text="@string/pedit_renderer" android:textColor="@color/secondary_text"
     android:textSize="12sp"/>
    <Spinner android:id="@+id/vprof_editor_profile_renderer"
     android:layout_width="match_parent" android:layout_height="44dp"
     android:layout_marginTop="6dp" android:background="@drawable/bcx_input"
     android:paddingHorizontal="12dp"
     android:popupBackground="@drawable/bcx_popup"/>

    <CheckBox android:id="@+id/vprof_editor_profile_angle"
     android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="12dp" android:minHeight="0dp"
     android:text="@string/use_angle_checkbox" android:textColor="@color/primary_text"
     android:textSize="14sp"/>
   </LinearLayout>

   <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
    android:layout_marginTop="12dp" android:orientation="vertical" android:padding="16dp"
    android:background="@drawable/bcx_surface">
    <TextView android:id="@+id/textView6" android:layout_width="match_parent"
     android:layout_height="wrap_content" android:text="@string/pvc_jvmArgs"
     android:textColor="@color/secondary_text" android:textSize="12sp"/>
    <EditText android:id="@+id/vprof_editor_jre_args"
     android:layout_width="match_parent" android:layout_height="44dp"
     android:layout_marginTop="6dp" android:background="@drawable/bcx_input"
     android:ems="10" android:hint="@string/use_global_default"
     android:importantForAutofill="no" android:inputType="text" android:maxLines="1"
     android:paddingHorizontal="12dp" android:textColor="@color/primary_text"
     android:textColorHint="@color/bcx_text_muted" android:textSize="14sp"/>

    <TextView android:id="@+id/vprof_editor_beginPathView"
     android:layout_width="match_parent" android:layout_height="wrap_content"
     android:layout_marginTop="16dp" android:text="自定义游戏目录"
     android:textColor="@color/secondary_text" android:textSize="12sp"/>
    <LinearLayout android:layout_width="match_parent" android:layout_height="44dp"
     android:layout_marginTop="6dp" android:gravity="center_vertical"
     android:orientation="horizontal">
     <TextView android:id="@+id/vprof_editor_path"
      android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1"
      android:background="@drawable/bcx_input" android:ellipsize="end"
      android:gravity="center_vertical" android:hint=".minecraft" android:maxLines="1"
      android:paddingHorizontal="12dp" android:textColor="@color/primary_text"
      android:textSize="14sp"/>
     <Button android:id="@+id/vprof_editor_path_button"
      android:layout_width="wrap_content" android:layout_height="match_parent"
      android:layout_marginStart="8dp" android:background="@drawable/bcx_tile"
      android:minHeight="0dp" android:minWidth="0dp" android:paddingHorizontal="18dp"
      android:text="@string/global_select" android:textAllCaps="false"
      android:textColor="@color/bcx_accent" android:textSize="14sp"/>
    </LinearLayout>
   </LinearLayout>
  </LinearLayout>
 </ScrollView>

 <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content"
  android:orientation="horizontal"
  android:paddingStart="16dp" android:paddingEnd="16dp"
  android:paddingTop="10dp" android:paddingBottom="14dp">
  <Button android:id="@+id/vprof_editor_save_button"
   android:layout_width="0dp" android:layout_height="52dp" android:layout_weight="1"
   android:background="@drawable/bcx_play" android:text="@string/global_save"
   android:textAllCaps="false" android:textColor="#FFFFFF" android:textSize="15sp"
   android:textStyle="bold"/>
  <Button android:id="@+id/vprof_editor_delete_button"
   android:layout_width="0dp" android:layout_height="52dp" android:layout_weight="1"
   android:layout_marginStart="12dp" android:background="@drawable/bcx_ghost"
   android:text="@string/global_delete" android:textAllCaps="false"
   android:textColor="#B4685F" android:textSize="15sp"/>
 </LinearLayout>
</LinearLayout>"""

put("layout/fragment_profile_editor.xml", EDITOR)

# Landscape keeps its two-column shape; it only loses the "PROFILE" eyebrow
# chip, which is the same web-section-label habit as the old home page.
land_editor = RES / "layout-land/fragment_profile_editor.xml"
land_source = land_editor.read_text(encoding="utf-8")
if 'android:text="PROFILE"' in land_source:
    land_source = re.sub(r'\s*<TextView[^>]*android:text="PROFILE"[^>]*/>', '',
                         land_source, flags=re.S)
    land_editor.write_text(land_source, encoding="utf-8")
ET.parse(land_editor)

print("Applied the BlockCraft X design system.")
