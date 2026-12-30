#!/usr/bin/env python3
"""Enable 16 KB ELF LOAD alignment for BlockCraft X native build inputs.

Applies Android's documented NDK r27-and-lower linker flags to every
ndk-build module in Amethyst and upgrades ByteHook to its 16 KB-capable line.
Prebuilt libraries outside these build inputs are still checked by the APK audit.
"""
from pathlib import Path

gradle = Path("app_pojavlauncher/build.gradle")
makefile = Path("app_pojavlauncher/src/main/jni/Android.mk")
if not gradle.is_file() or not makefile.is_file():
    raise SystemExit("Expected Amethyst native build files are missing")

g = gradle.read_text(encoding="utf-8")
old_dep = "implementation 'com.bytedance:bytehook:1.0.10'"
new_dep = "implementation 'com.bytedance:bytehook:1.1.2'"
if g.count(old_dep) != 1:
    raise SystemExit("Expected exactly one ByteHook 1.0.10 dependency declaration")
g = g.replace(old_dep, new_dep, 1)
gradle.write_text(g, encoding="utf-8")

mk = makefile.read_text(encoding="utf-8")
clear = "include $(CLEAR_VARS)"
flag = "LOCAL_LDFLAGS += -Wl,-z,max-page-size=16384 -Wl,-z,common-page-size=16384"
count = mk.count(clear)
if count < 5:
    raise SystemExit(f"Unexpected ndk-build module count: {count}")
if flag in mk:
    raise SystemExit("16 KB linker flags already present; refusing duplicate patch")
mk = mk.replace(clear, clear + "\n" + flag)
old_linkerhook = "LOCAL_LDFLAGS := -z global # Used so symbol resolving prioritizes this over everything else"
new_linkerhook = "LOCAL_LDFLAGS += -z global # Used so symbol resolving prioritizes this over everything else"
if mk.count(old_linkerhook) != 1:
    raise SystemExit("Could not safely preserve linkerhook's existing -z global flag")
mk = mk.replace(old_linkerhook, new_linkerhook, 1)
makefile.write_text(mk, encoding="utf-8")

# Static assertions: each locally-built module receives both required flags.
if mk.count(flag) != count:
    raise SystemExit("Not all ndk-build modules received the 16 KB linker flags")
if "LOCAL_LDFLAGS := -z global" in mk:
    raise SystemExit("linkerhook assignment would override the 16 KB flags")
if new_dep not in g:
    raise SystemExit("ByteHook upgrade verification failed")

print(f"Configured 16 KB ELF linker flags for {count} ndk-build modules; upgraded ByteHook to 1.1.2.")
