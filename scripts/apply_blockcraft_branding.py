#!/usr/bin/env python3
"""Apply the first BlockCraft X product-identity patch to checked-out Amethyst source.

This deliberately changes only app identity strings and application/provider IDs.
The Java namespace and upstream implementation remain untouched for compatibility.
"""
from pathlib import Path

gradle = Path("app_pojavlauncher/build.gradle")
strings = Path("app_pojavlauncher/src/main/res/values/strings.xml")
if not gradle.is_file() or not strings.is_file():
    raise SystemExit("Expected Amethyst Android source files were not found")

g = gradle.read_text(encoding="utf-8")
s = strings.read_text(encoding="utf-8")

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

if '<string name="app_name" translatable="false">Amethyst</string>' not in s:
    raise SystemExit("Branding patch anchor not found in strings.xml")
s = s.replace(
    '<string name="app_name" translatable="false">Amethyst</string>',
    '<string name="app_name" translatable="false">BlockCraft X</string>', 1
)
s = s.replace('Amethyst has unexpectedly crashed', 'BlockCraft X has unexpectedly crashed')

gradle.write_text(g, encoding="utf-8")
strings.write_text(s, encoding="utf-8")
print("Applied BlockCraft X branding and isolated application/provider IDs.")
