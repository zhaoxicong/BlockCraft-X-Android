#!/usr/bin/env python3
"""BlockCraft X - Liquid Glass on every remaining screen.

The earlier UI patches only reskinned the home page and the settings rows. This
patch runs after them and finishes the visual system on everything upstream
still draws with flat bands: profile editor, file picker, mod browser, login
screens, control editor, drawers, log console, list rows and every AlertDialog.

Only backgrounds, theme attributes and two Java one-liners that paint solid
system colours are touched. View ids, classes, constraints, click targets and
business logic stay exactly as upstream has them.

Design language (same as the home page):
  * page backdrop  : vertical light gradient, no flat colour;
  * card / panel   : near-white translucent gradient + 1dp hairline;
  * input / chip   : #F8FBFD fill + hairline + 14dp radius;
  * primary action : deep teal gradient;
  * no RenderEffect, no blur pass, so game rendering is untouched.
"""
from pathlib import Path
import re
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
JAVA = Path("app_pojavlauncher/src/main/java")
if not RES.is_dir():
    raise SystemExit("Android resource directory not found")


def put(relative, source):
    path = RES / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")
    ET.parse(path)


def patch_text(relative, pairs, optional=False):
    """Replace exact snippets; a missing snippet is an error unless optional."""
    path = RES / relative
    if not path.exists():
        if optional:
            return
        raise SystemExit("Expected file missing: %s" % path)
    source = path.read_text(encoding="utf-8")
    for before, after in pairs:
        if after in source:
            # Already applied: 'before' may still be a substring of the
            # replacement, so the guard has to come first or a second run
            # would duplicate attributes.
            continue
        if before not in source:
            if optional:
                continue
            raise SystemExit("Pattern not found in %s: %s" % (relative, before))
        source = source.replace(before, after)
    path.write_text(source, encoding="utf-8")
    ET.parse(path)


def patch_java(relative, pairs):
    path = JAVA / relative
    source = path.read_text(encoding="utf-8")
    for before, after in pairs:
        if before in source:
            source = source.replace(before, after)
        elif after not in source:
            raise SystemExit("Java pattern not found in %s: %s" % (relative, before))
    path.write_text(source, encoding="utf-8")


# ------------------------------------------------------------- primitives ---
# Page backdrop: the one gradient every screen shares.
put("drawable/bcx_bg.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#F9FCFE" android:centerColor="#EFF6FA" android:endColor="#E7F0F7"/>
</shape>""")

# Dialog window background. Near opaque instead of fully transparent so the
# dialog stays readable above the dimmed activity on every OEM renderer.
put("drawable/bcx_dialog.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#FEFFFFFF" android:endColor="#F5F9FCFE"/>
 <stroke android:width="1dp" android:color="#E0EAF2"/>
 <corners android:radius="26dp"/>
</shape>""")

# Backdrop used by colour picker and the side sheet: these float above the
# game surface, so they need a stronger fill than a plain card.
put("drawable/bcx_panel.xml", """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
 <item>
  <shape android:shape="rectangle">
   <gradient android:angle="270" android:startColor="#FDFFFFFF" android:endColor="#F2F7FBFD"/>
   <stroke android:width="1dp" android:color="#E2ECF3"/>
   <corners android:radius="22dp"/>
  </shape>
 </item>
</layer-list>""")

# Translucent slab for the in-game log console.
put("drawable/bcx_console.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#F7FFFFFF" android:endColor="#F0F4F9FC"/>
</shape>""")

put("drawable/bcx_console_bar.xml", """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
 <item>
  <shape android:shape="rectangle">
   <gradient android:angle="0" android:startColor="#FDFEFF" android:endColor="#EDF5F9"/>
  </shape>
 </item>
 <item android:gravity="bottom">
  <shape android:shape="rectangle">
   <size android:height="1dp"/>
   <solid android:color="#DCE8F0"/>
  </shape>
 </item>
</layer-list>""")

# Spinner dropdown panel: near opaque so list rows stay readable, hairline edge
# and rounded corners so it matches the cards behind it.
put("drawable/bcx_popup.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#FDFEFF" android:endColor="#F2F7FBFD"/>
 <stroke android:width="1dp" android:color="#DEE9F1"/>
 <corners android:radius="18dp"/>
 <padding
  android:bottom="6dp"
  android:left="4dp"
  android:right="4dp"
  android:top="6dp" />
</shape>""")

# In-game overlay buttons (Java GUI launcher). They sit on the black GL
# surface, so the glass here is a light translucent pill with a white edge.
put("drawable/bcx_overlay_button.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#40FFFFFF">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#33FFFFFF"/>
   <stroke android:width="1dp" android:color="#66FFFFFF"/>
   <corners android:radius="12dp"/>
  </shape>
 </item>
</ripple>""")

put("drawable/bcx_overlay_button_pressed.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#59FFFFFF"/>
 <stroke android:width="1dp" android:color="#8CFFFFFF"/>
 <corners android:radius="12dp"/>
</shape>""")

# Primary action, used by every MineButton in the app.
put("drawable/bcx_button.xml", """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#40FFFFFF">
 <item>
  <shape android:shape="rectangle">
   <gradient android:angle="270" android:startColor="#5FBBC4" android:endColor="#35838F"/>
   <stroke android:width="1dp" android:color="#7FCBD2"/>
   <corners android:radius="17dp"/>
  </shape>
 </item>
</ripple>""")

# Stacked progress bar used by ProgressLayout child rows.
put("drawable/view_text_progressbar.xml", """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
 <item android:id="@android:id/background">
  <shape android:shape="rectangle">
   <solid android:color="#2E3E8F9B"/>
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


# --------------------------------------------------- restyle upstream assets ---
# Every screen that upstream painted flat now paints glass, without editing the
# layouts that reference these names.
put("drawable/mine_button_background.xml", """<?xml version="1.0" encoding="utf-8"?>
<selector xmlns:android="http://schemas.android.com/apk/res/android">
 <item android:drawable="@drawable/bcx_button" />
</selector>""")

put("drawable/background_card.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#FDFFFFFF" android:endColor="#F2F7FBFD"/>
 <stroke android:width="1dp" android:color="#E2ECF3"/>
 <corners android:radius="20dp"/>
 <padding
  android:bottom="@dimen/_2sdp"
  android:left="@dimen/_2sdp"
  android:right="@dimen/_2sdp"
  android:top="@dimen/_2sdp" />
</shape>""")

put("drawable/background_overlay.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#FBFFFFFF" android:endColor="#F1F6FAFD"/>
 <stroke android:width="1dp" android:color="#E2ECF3"/>
 <corners android:radius="18dp"/>
 <padding
  android:bottom="@dimen/padding_small"
  android:left="@dimen/padding_small"
  android:right="@dimen/padding_small"
  android:top="@dimen/padding_small" />
</shape>""")

put("drawable/background_control_editor.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#FDFFFFFF" android:endColor="#F2F7FBFD"/>
 <stroke android:width="1dp" android:color="#E2ECF3"/>
 <corners android:radius="20dp"/>
 <padding
  android:bottom="@dimen/padding_small"
  android:left="@dimen/padding_small"
  android:right="@dimen/padding_small"
  android:top="@dimen/padding_small" />
</shape>""")

put("drawable/background_icon_edit.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <solid android:color="#EBF5F8"/>
 <stroke android:width="1dp" android:color="#D6E8EE"/>
 <corners android:radius="100dp"/>
</shape>""")

put("drawable/background_line_unselected.xml", """<?xml version="1.0" encoding="utf-8"?>
<layer-list xmlns:android="http://schemas.android.com/apk/res/android">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#F8FBFD"/>
   <stroke android:width="1dp" android:color="#D6E3EC"/>
   <corners android:radius="14dp"/>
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
   <solid android:color="#F2FAFC"/>
   <stroke android:width="1dp" android:color="@color/minebutton_color"/>
   <corners android:radius="14dp"/>
  </shape>
 </item>
</layer-list>""")

put("drawable/menu_background.xml", """<?xml version="1.0" encoding="utf-8"?>
<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">
 <gradient android:angle="270" android:startColor="#FDFFFFFF" android:endColor="#F2F7FBFD"/>
 <stroke android:width="1dp" android:color="#E2ECF3"/>
 <corners android:radius="24dp"/>
</shape>""")

put("drawable/control_button.xml", """<?xml version="1.0" encoding="utf-8"?>
<selector xmlns:android="http://schemas.android.com/apk/res/android">
 <item android:state_pressed="true" android:drawable="@drawable/bcx_overlay_button_pressed" />
 <item android:drawable="@drawable/bcx_overlay_button" />
</selector>""")


# ---------------------------------------------------------------- layouts ----
# Flat page colour -> the shared glass gradient. Covers profile editor, file
# picker, mod browser, login, modpack creation, controller remapper and both
# orientation variants of the launcher shell.
GENERIC = (
    ("@color/background_app", "@drawable/bcx_bg"),
    ("@drawable/background_card", "@drawable/bcx_card_static"),
    ("@color/background_bottom_bar", "@drawable/bcx_dock"),
    ("?attr/colorBackgroundFloating", "@drawable/bcx_dock"),
)
for directory in ("layout", "layout-land"):
    for path in sorted((RES / directory).glob("*.xml")):
        source = path.read_text(encoding="utf-8")
        updated = source
        for before, after in GENERIC:
            updated = updated.replace(before, after)
        if updated != source:
            path.write_text(updated, encoding="utf-8")
        ET.parse(path)

# Spinner dropdowns otherwise keep the square white platform popup.
SPINNER = re.compile(
    r"<(Spinner|androidx\.appcompat\.widget\.AppCompatSpinner"
    r"|com\.kdt\.mcgui\.mcAccountSpinner)(\b[^>]*)>",
    re.S)


def glass_popup(match):
    attrs = match.group(2)
    if "popupBackground" in attrs:
        return match.group(0)
    attrs = attrs.rstrip()
    closing = ">"
    if attrs.endswith("/"):
        attrs = attrs[:-1].rstrip()
        closing = " />"
    return "<%s%s\n            android:popupBackground=\"@drawable/bcx_popup\"%s" % (
        match.group(1), attrs, closing)


for directory in ("layout", "layout-land"):
    for path in sorted((RES / directory).glob("*.xml")):
        source = path.read_text(encoding="utf-8")
        updated = SPINNER.sub(glass_popup, source)
        if updated != source:
            path.write_text(updated, encoding="utf-8")
        ET.parse(path)

# Mod browser rows are cards, not text inputs.
patch_text("layout/view_mod.xml", [
    ('android:background="@drawable/background_line"', 'android:background="@drawable/bcx_card"'),
])

# Launcher shell: the account bar and the settings button float on the glass
# backdrop instead of on a stray transparent rectangle.
patch_text("layout/activity_pojav_launcher.xml", [
    ('android:background="@android:color/transparent"', 'android:background="@drawable/bcx_bg"'),
])

# Log console: light glass instead of the old grey/black slabs.
patch_text("layout/view_logger.xml", [
    ('android:background="#555555"', 'android:background="@drawable/bcx_console_bar"'),
    ('android:background="#000000"', 'android:background="@drawable/bcx_console"'),
    ('android:alpha="0.8"', 'android:alpha="0.94"'),
    ('android:textIsSelectable="true"/>',
     'android:textIsSelectable="true"\n            android:textColor="@color/primary_text"/>'),
])

# Progress dock: white-on-white is unreadable once the bar turns into glass.
patch_text("layout/view_progress.xml", [
    ('android:textColor="@android:color/white"', 'android:textColor="@color/primary_text"'),
    ('app:srcCompat="@drawable/spinner_arrow"',
     'android:tint="@color/secondary_text"\n        app:srcCompat="@drawable/spinner_arrow"'),
])

# Two upstream views paint a solid system colour in Java; switch them to the
# same translucent dock used by the home page.
patch_java("com/kdt/mcgui/mcAccountSpinner.java", [
    ("        setBackgroundColor(getResources().getColor(R.color.background_status_bar));",
     "        setBackground(ResourcesCompat.getDrawable(getResources(), R.drawable.bcx_dock, null));"),
])
patch_java("com/kdt/mcgui/ProgressLayout.java", [
    ("        setBackgroundColor(getResources().getColor(R.color.background_bottom_bar));",
     "        setBackgroundResource(R.drawable.bcx_dock);"),
])


# ------------------------------------------------------------------- theme ---
DIALOG_STYLE = """    <style name="BlockCraftDialogTheme" parent="@style/Theme.AppCompat.Light.Dialog.Alert">
        <item name="android:windowBackground">@drawable/bcx_dialog</item>
        <item name="android:textColorPrimary">@color/primary_text</item>
        <item name="android:textColorSecondary">@color/secondary_text</item>
        <item name="colorAccent">@color/minebutton_color</item>
        <item name="colorControlNormal">@color/secondary_text</item>
    </style>

"""
for values_file in ("values/styles.xml", "values-land/styles.xml"):
    path = RES / values_file
    source = path.read_text(encoding="utf-8")
    # Glass page backdrop instead of a flat colour.
    source = source.replace(
        '<item name="android:windowBackground">@color/background_app</item>',
        '<item name="android:windowBackground">@drawable/bcx_bg</item>')
    # Every AlertDialog in the app inherits the glass background.
    if "BlockCraftDialogTheme" not in source:
        source = source.replace(
            '<item name="colorControlNormal">@color/secondary_text</item>',
            '<item name="colorControlNormal">@color/secondary_text</item>\n'
            '        <item name="alertDialogTheme">@style/BlockCraftDialogTheme</item>')
        source = source.replace("</resources>", DIALOG_STYLE + "</resources>")
    path.write_text(source, encoding="utf-8")
    ET.parse(path)

# FatalErrorActivity / ShowErrorActivity / ExitActivity run as DayNight dialogs,
# which turn into dark slabs on a dark-mode device. Give them the light glass
# dialog theme and point the manifest at it.
MANIFEST = Path("app_pojavlauncher/src/main/AndroidManifest.xml")
if not MANIFEST.is_file():
    raise SystemExit("AndroidManifest.xml not found")
manifest = MANIFEST.read_text(encoding="utf-8")
manifest = manifest.replace(
    'android:theme="@style/Theme.AppCompat.DayNight.Dialog"',
    'android:theme="@style/BlockCraftDialogActivity"')
MANIFEST.write_text(manifest, encoding="utf-8")
ET.parse(MANIFEST)

ACTIVITY_STYLE = """    <style name="BlockCraftDialogActivity" parent="@style/Theme.AppCompat.Light.Dialog">
        <item name="android:windowBackground">@drawable/bcx_dialog</item>
        <item name="android:textColorPrimary">@color/primary_text</item>
        <item name="android:textColorSecondary">@color/secondary_text</item>
        <item name="colorAccent">@color/minebutton_color</item>
        <item name="alertDialogTheme">@style/BlockCraftDialogTheme</item>
    </style>

"""
path = RES / "values/styles.xml"
source = path.read_text(encoding="utf-8")
if "BlockCraftDialogActivity" not in source:
    source = source.replace("</resources>", ACTIVITY_STYLE + "</resources>")
    path.write_text(source, encoding="utf-8")
ET.parse(path)

print("Applied BlockCraft X Liquid Glass to all remaining screens.")
