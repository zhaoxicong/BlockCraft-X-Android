# BlockCraft X

BlockCraft X is an Android platform for running Minecraft: Java Edition, built on the Amethyst-Android launcher/runtime foundation.

## Product goal

- Run the real Minecraft: Java Edition client on Android.
- Preserve compatibility with existing Java mod ecosystems (Forge, Fabric, and NeoForge where upstream and the relevant game version support them).
- Manage game versions, Java runtimes, mods, resource packs, shaders, and saves from one Android app.
- Prioritize performance on Adreno GPUs while retaining compatible renderer fallbacks. Vulkan paths such as Zink are to be benchmarked, not assumed to be universally faster or equivalent to native Minecraft Vulkan.
- Target high visual quality without sacrificing mod compatibility or stability.

## Current development state

The GitHub Actions build starts from the upstream Amethyst-Android `v3_openjdk` source and applies the first BlockCraft X product-identity patch during the build:
- App display name: BlockCraft X.
- Android application ID: `com.blockcraftx.launcher` (debug builds use the `.debug` suffix).
- Scoped game-folder and control-folder provider authorities use the BlockCraft X application namespace.
- Upstream Java namespace and launcher implementation are intentionally retained at this stage to avoid breaking internal component references.

This is the first customized build step, not the finished product. The current work has not yet delivered a redesigned UI, new mod-loader implementation, or renderer changes.

## Roadmap

1. Establish reproducible builds and a distinct BlockCraft X application identity. **In progress.**
2. Bring the upstream source into a maintainable project structure and preserve all required upstream/third-party license notices.
3. Build unified in-app management for versions, Java runtimes, mod loaders, mods, resource packs, shaders, and saves.
4. Validate Forge/Fabric/NeoForge installation and launch across supported Minecraft versions.
5. Benchmark OpenGL and Vulkan-backed rendering paths on target Adreno devices; fix native-library alignment and compatibility issues based on reports.
6. Optimize performance, frame pacing, memory use, thermals, controls, and visual quality on real devices.

## Build

Open the **Actions** tab, run **Build Android APK**, and download the `blockcraft-x-debug` artifact when available.

The workflow downloads upstream Amethyst source and applies the BlockCraft X branding patch before building. The APK is a debug/test build.

## Game assets and accounts

Minecraft game files and account credentials are not bundled in this repository or APK. Users must obtain game assets through a lawful, supported account/download flow.

## Licensing

Amethyst-Android is licensed under LGPL-3.0. This project must preserve applicable license texts, notices, and source-availability obligations for redistributed or modified components. Third-party dependencies may have separate licenses.
