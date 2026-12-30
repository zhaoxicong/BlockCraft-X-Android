# BlockCraft X

BlockCraft X is an Android platform for running the **real Minecraft: Java Edition**. The product combines an FCL-inspired launcher workflow with a custom horizontal Liquid Glass interface and an Amethyst-Android runtime foundation.

## Non-negotiable product goals

- Run the genuine Minecraft Java Edition client on Android; this is not a Bedrock clone or a custom voxel-game replacement.
- Directly install and run existing Java Edition Forge and Fabric mods for compatible Minecraft versions. NeoForge and other loaders must be validated against their upstream compatibility ranges; no universal-support claims without tests.
- Bring versions/instances, Java runtimes, mods, modpacks, resource packs, shaders, saves, controls, and renderer configuration into one coherent Android app.
- Prioritize sustained performance and stability on the iQOO Neo11 / Adreno 830 class target, while retaining conservative fallbacks for lower-end Android devices.
- Evaluate Vulkan-backed rendering honestly. Minecraft Java's established rendering path is OpenGL; Zink translates OpenGL to Vulkan and is not the same as a native Minecraft Vulkan renderer. Keep a working OpenGL fallback and benchmark before choosing defaults.
- Keep Liquid Glass effects in the launcher UI, not in the game's render loop.
- Preserve user accounts, game files, worlds, controls, and settings through updates. Never bundle copyrighted Minecraft assets or bypass legitimate account requirements.

## FCL reference and architecture

Fold Craft Launcher (FCL) is the reference for feature organization and workflows—not a visual or code copy. Its documented design combines HMCL-derived launcher functionality with the Amethyst-Android game backend. BlockCraft X currently builds on Amethyst-Android, so FCL-grade instance management, loader installation, resource management, Java management, renderer plugins, and controller workflows must be implemented or integrated deliberately.

- FCL official documentation: https://fcl-team.github.io/docs/intro
- FCL source: https://github.com/FCL-Team/FoldCraftLauncher
- Current runtime foundation: https://github.com/AngelAuraMC/Amethyst-Android

FCL is GPL-3.0 and Amethyst-Android is LGPL-3.0. Any code reuse or integration must preserve notices and undergo license-compatibility review before distribution.

## Current development state

- GitHub Actions checks out Amethyst-Android `v3_openjdk` and applies BlockCraft X identity and UI changes at build time.
- A landscape-first Liquid Glass launcher shell has been drafted, retaining key Amethyst view IDs and launch bindings.
- The launcher shell is being replaced; the current UI is not yet a complete FCL-equivalent product.
- Unified instance/mod/pack/Java/renderer management, direct Forge/Fabric compatibility validation, and target-device performance benchmarks remain work in progress.
- No build or device-test success is claimed unless a corresponding Actions run and real-device evidence exist.

## Roadmap

1. Reproducible builds, app identity, license inventory, and data-preservation safeguards.
2. Replace legacy navigation and screens with a coherent horizontal Liquid Glass workspace.
3. Implement instance/version management and verified Forge/Fabric installation and launch workflows.
4. Build unified mods, modpacks, resource packs, shaders, saves, and file management.
5. Implement Java runtime management, renderer selection, diagnostics, and control customization.
6. Benchmark OpenGL and Vulkan-backed paths on Adreno 830; retain compatible fallbacks.
7. Validate performance, frame pacing, memory, thermals, stability, and data integrity on both high- and lower-end devices.

A screen is not considered a feature until its real workflow, error handling, persistence, and acceptance tests are implemented. See [the full product and technical architecture](docs/BLOCKCRAFT_X_PRODUCT_ARCHITECTURE.md).

## Build

Open the **Actions** tab, run **Build Android APK**, and download the `blockcraft-x-debug` artifact when available. The workflow builds a debug/test APK from upstream Amethyst-Android plus the BlockCraft X build-time patch.

## Game assets and accounts

Minecraft game files and account credentials are not bundled in this repository or APK. Users must obtain game assets through a lawful, supported account/download flow.

## Licensing

Amethyst-Android is licensed under LGPL-3.0. FCL is GPL-3.0. This project must preserve applicable license texts, notices, source-availability obligations, and dependency-specific licenses for any redistributed or modified components.
