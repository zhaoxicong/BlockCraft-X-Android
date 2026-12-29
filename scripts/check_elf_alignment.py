#!/usr/bin/env python3
"""Report 16 KB ELF PT_LOAD alignment for native libraries inside an APK.

This is an audit only: it does not modify binaries or claim to repair alignment.
"""
from __future__ import annotations

import glob
import struct
import sys
import zipfile
from pathlib import Path

PAGE_SIZE = 16 * 1024
PT_LOAD = 1


def inspect_elf(data: bytes):
    if len(data) < 64 or data[:4] != b"\x7fELF":
        return None, "not an ELF file"
    elf_class, encoding = data[4], data[5]
    if elf_class != 2 or encoding != 1:
        return None, "expected 64-bit little-endian ELF"
    try:
        header = struct.unpack_from("<16sHHIQQQIHHHHHH", data, 0)
        phoff, phentsize, phnum = header[5], header[9], header[10]
        if phentsize < 56 or phoff + phentsize * phnum > len(data):
            return None, "invalid program-header table"
        aligns = []
        for i in range(phnum):
            off = phoff + i * phentsize
            p_type, _, _, _, _, _, _, p_align = struct.unpack_from("<IIQQQQQQ", data, off)
            if p_type == PT_LOAD:
                aligns.append(p_align)
        if not aligns:
            return None, "no PT_LOAD segments"
        return aligns, None
    except (struct.error, IndexError):
        return None, "ELF parse error"


def main() -> int:
    apks = glob.glob("app_pojavlauncher/build/outputs/apk/**/*.apk", recursive=True)
    if not apks:
        print("ERROR: no APK found", file=sys.stderr)
        return 2
    report = ["BlockCraft X / Amethyst native ELF 16 KB alignment audit",
              f"Required PT_LOAD p_align: >= 0x{PAGE_SIZE:x}", ""]
    failures = []
    checked = 0
    for apk in apks:
        with zipfile.ZipFile(apk) as zf:
            for name in sorted(zf.namelist()):
                if not name.startswith("lib/") or not name.endswith(".so"):
                    continue
                data = zf.read(name)
                aligns, error = inspect_elf(data)
                checked += 1
                if error:
                    line = f"UNKNOWN  {name}: {error}"
                    failures.append(line)
                else:
                    bad = [a for a in aligns if a < PAGE_SIZE]
                    status = "PASS" if not bad else "CHECK"
                    line = f"{status:6}  {name}: LOAD alignments " + ", ".join(f"0x{x:x}" for x in aligns)
                    if bad:
                        failures.append(line)
                report.append(line)
    report += ["", f"Native libraries inspected: {checked}",
               f"Libraries requiring review: {len(failures)}",
               "", "CHECK/UNKNOWN entries need source-level rebuild or vendor fixes.",
               "APK zip alignment alone does not repair ELF PT_LOAD alignment."]
    Path("elf-16kb-alignment-report.txt").write_text("\n".join(report) + "\n")
    print("\n".join(report))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
