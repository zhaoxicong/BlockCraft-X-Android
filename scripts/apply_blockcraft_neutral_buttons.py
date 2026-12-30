#!/usr/bin/env python3
"""BlockCraft X: turn the solid teal action buttons into neutral dark ones.

Every primary action in the launcher - 启动游戏, 开始游戏, 登录, 保存, 应用,
安装, the file selector and the Fabric installer - was drawn as a full-width
solid teal (#2F7D8A) bar. Against a white surface that reads as a green strip
rather than a button, which is the "green bar" reported on device.

The teal stays where it belongs: small links, switches, the account progress
line and the selection accent. The action buttons themselves become charcoal
(#1F2937) with white labels, which keeps one strong call to action per screen
without turning it into a green slab.

MineButton relied on the theme's dark label colour, so its text is forced to
white here; the plain Buttons that use bcx_play already ask for white text.
"""
from pathlib import Path
import xml.etree.ElementTree as ET

RES = Path("app_pojavlauncher/src/main/res")
JAVA = Path("app_pojavlauncher/src/main/java")
if not RES.is_dir() or not JAVA.is_dir():
    raise SystemExit("Android source tree not found")


def put(relative, source):
    path = RES / relative
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(source.strip() + "\n", encoding="utf-8")
    if path.suffix == ".xml":
        ET.parse(path)


def replace(path, before, after, label):
    source = path.read_text(encoding="utf-8")
    if after in source:
        return False
    if before not in source:
        raise SystemExit("Anchor not found (%s) in %s" % (label, path))
    path.write_text(source.replace(before, after, 1), encoding="utf-8")
    return True


# Primary action: one flat charcoal shape, the same 12dp radius as before.
BUTTON = """<?xml version="1.0" encoding="utf-8"?>
<ripple xmlns:android="http://schemas.android.com/apk/res/android" android:color="#1FFFFFFF">
 <item>
  <shape android:shape="rectangle">
   <solid android:color="#1F2937"/>
   <corners android:radius="12dp"/>
  </shape>
 </item>
</ripple>"""

put("drawable/bcx_play.xml", BUTTON)
# bcx_button is what mine_button_background points at, so this restyles every
# MineButton at once.
put("drawable/bcx_button.xml", BUTTON)

replace(JAVA / "com/kdt/mcgui/MineButton.java",
        "\t\tsetBackground(ResourcesCompat.getDrawable(getResources(), R.drawable.mine_button_background, null));\n",
        "\t\tsetBackground(ResourcesCompat.getDrawable(getResources(), R.drawable.mine_button_background, null));\n"
        "\t\tsetTextColor(Color.WHITE);\n",
        "mine button label colour")

for relative in ("drawable/bcx_play.xml", "drawable/bcx_button.xml"):
    if "#1F2937" not in (RES / relative).read_text(encoding="utf-8"):
        raise SystemExit("Button background was not rewritten: %s" % relative)
if "setTextColor(Color.WHITE);" not in (JAVA / "com/kdt/mcgui/MineButton.java").read_text(encoding="utf-8"):
    raise SystemExit("MineButton label colour was not applied")

print("Applied BlockCraft X neutral action buttons.")
