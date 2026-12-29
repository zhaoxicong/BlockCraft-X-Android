#!/usr/bin/env python3
"""Apply BlockCraft X product identity to the checked-out Amethyst source."""
from pathlib import Path
import re

root = Path("app_pojavlauncher/src/main")
gradle = Path("app_pojavlauncher/build.gradle")
strings = root / "res/values/strings.xml"
if not gradle.is_file() or not strings.is_file():
    raise SystemExit("Expected Amethyst Android source files were not found")

g = gradle.read_text(encoding="utf-8")
replacements = {
    'applicationId "org.angelauramc.amethyst"': 'applicationId "com.blockcraftx.launcher"',
    'resValue "string", "app_name", "Amethyst (Debug)"': 'resValue "string", "app_name", "BlockCraft X (Debug)"',
    'resValue "string", "app_short_name", "Amethyst (Debug)"': 'resValue "string", "app_short_name", "BlockCraft X"',
    "resValue 'string', 'application_package', 'org.angelauramc.amethyst.debug'": "resValue 'string', 'application_package', 'com.blockcraftx.launcher.debug'",
    "resValue 'string', 'storageProviderAuthorities', 'org.angelauramc.amethyst.scoped.gamefolder.debug'": "resValue 'string', 'storageProviderAuthorities', 'com.blockcraftx.launcher.scoped.gamefolder.debug'",
    "resValue 'string', 'shareProviderAuthority', 'org.angelauramc.amethyst.scoped.controlfolder.debug'": "resValue 'string', 'shareProviderAuthority', 'com.blockcraftx.launcher.scoped.controlfolder.debug'",
    'resValue "string", "app_name", "Amethyst"': 'resValue "string", "app_name", "BlockCraft X"',
    'resValue "string", "app_short_name", "Amethyst"': 'resValue "string", "app_short_name", "BlockCraft X"',
    "resValue 'string', 'storageProviderAuthorities', 'org.angelauramc.amethyst.scoped.gamefolder'": "resValue 'string', 'storageProviderAuthorities', 'com.blockcraftx.launcher.scoped.gamefolder'",
    "resValue 'string', 'application_package', 'org.angelauramc.amethyst'": "resValue 'string', 'application_package', 'com.blockcraftx.launcher'",
}
for old, new in replacements.items():
    if old not in g:
        raise SystemExit(f"Branding patch anchor not found in build.gradle: {old}")
    g = g.replace(old, new, 1)
gradle.write_text(g, encoding="utf-8")

# Patch every localized app label, not only the default English resource.
for file in (root / "res").glob("values*/strings.xml"):
    data = file.read_text(encoding="utf-8")
    data = re.sub(
        r'(<string\\s+name="app_name"[^>]*>)Amethyst(?: \\(Debug\\))?(</string>)',
        r'\\1BlockCraft X\\2', data
    )
    data = re.sub(
        r'(<string\\s+name="app_short_name"[^>]*>)Amethyst(?: \\(Debug\\))?(</string>)',
        r'\\1BlockCraft X\\2', data
    )
    file.write_text(data, encoding="utf-8")

# Adaptive launcher icon used by Android 8+ (including Android 13).
res = root / "res"
(res / "drawable").mkdir(parents=True, exist_ok=True)
(res / "values").mkdir(parents=True, exist_ok=True)
(res / "drawable/blockcraft_icon_foreground.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#1237C8" android:pathData="M54,8 L94,31 L94,77 L54,100 L14,77 L14,31 Z"/>
    <path android:fillColor="#16D9F5" android:pathData="M54,15 L86,33 L54,51 L22,33 Z"/>
    <path android:fillColor="#1765F5" android:pathData="M22,33 L54,51 L54,88 L22,70 Z"/>
    <path android:fillColor="#7138E8" android:pathData="M86,33 L54,51 L54,88 L86,70 Z"/>
    <path android:fillColor="#70F4FF" android:pathData="M54,24 L74,35 L54,46 L34,35 Z"/>
    <path android:fillColor="#087DEB" android:pathData="M34,40 L50,49 L50,68 L34,59 Z"/>
    <path android:fillColor="#9A5BFF" android:pathData="M74,40 L58,49 L58,68 L74,59 Z"/>
    <path android:fillColor="#24C8FF" android:pathData="M50,49 L58,49 L58,78 L50,78 Z"/>
</vector>
""", encoding="utf-8")
(res / "values/blockcraft_icon_colors.xml").write_text("""<?xml version="1.0" encoding="utf-8"?>
<resources><color name="blockcraft_icon_background">#071A55</color></resources>
""", encoding="utf-8")
adaptive = """<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/blockcraft_icon_background"/>
    <foreground android:drawable="@drawable/blockcraft_icon_foreground"/>
</adaptive-icon>
"""
for name in ("ic_launcher.xml", "ic_launcher_round.xml"):
    target = res / "mipmap-anydpi-v26" / name
    if not target.is_file():
        raise SystemExit(f"Expected adaptive icon resource missing: {target}")
    target.write_text(adaptive, encoding="utf-8")

print("Applied BlockCraft X app labels, application IDs, and adaptive launcher icons.")
