#!/usr/bin/env python3
"""Bundle the NG-GL4ES renderer into the APK.

Upstream lists `opengles2` (NG-GL4ES / "Krypton Wrapper") but does not build it,
so Tools.getCompatibleRenderers() hides it: the check is literally "does
libng_gl4es.so exist in the native library directory". This patch drops the
prebuilt library into jniLibs, which makes the entry appear without touching
any Java.

Source: FCL-Team/NG-GL4ES (MIT, gl4es fork by BZLZHH), the AAR FCL ships in
FCL/libs/NG-GL4ES-release.aar. Verified before bundling:

* SONAME is libng_gl4es.so, the exact name JREUtils.loadGraphicsLibrary()
  opens for `opengles2`;
* DT_NEEDED is only libandroid/liblog/libm/libdl/libc, so nothing else has to
  be packaged;
* it exports glXGetProcAddress/glXGetProcAddressARB plus the GL entry points
  LWJGL resolves through -Dorg.lwjgl.opengl.libname.

Caveat, deliberately not hidden: the shipped binaries are 4 KB page aligned
(PT_LOAD align 0x1000). On a 16 KB page device they will not load, and
JREUtils.loadGraphicsLibrary() falls back to MobileGlues, so the failure is
graceful - but the 16 KB audit report will list them as CHECK.
"""
from pathlib import Path
import shutil

PREBUILT = Path("prebuilt/ng-gl4es")
JNI_LIBS = Path("app_pojavlauncher/src/main/jniLibs")
ABIS = ("arm64-v8a", "armeabi-v7a")
LIBRARY = "libng_gl4es.so"

if not PREBUILT.is_dir():
    raise SystemExit("prebuilt/ng-gl4es not found next to the source tree")
if not JNI_LIBS.is_dir():
    raise SystemExit("Android jniLibs directory not found")

copied = []
for abi in ABIS:
    source = PREBUILT / abi / LIBRARY
    if not source.is_file():
        raise SystemExit("missing prebuilt library: %s" % source)
    if source.read_bytes()[:4] != b"\x7fELF":
        raise SystemExit("not an ELF file: %s" % source)
    target_dir = JNI_LIBS / abi
    target_dir.mkdir(parents=True, exist_ok=True)
    target = target_dir / LIBRARY
    shutil.copyfile(source, target)
    copied.append("%s (%.1f MB)" % (abi, target.stat().st_size / 1048576.0))

print("Bundled NG-GL4ES: " + ", ".join(copied))
print("The opengles2 entry now passes Tools.getCompatibleRenderers(); "
      "4 KB-aligned, so 16 KB page devices fall back to MobileGlues.")
