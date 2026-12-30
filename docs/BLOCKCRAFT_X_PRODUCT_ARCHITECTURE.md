# BlockCraft X — Product and Technical Architecture

## 1. Product identity

BlockCraft X is an Android launcher and runtime platform for the **real Minecraft: Java Edition**. It is not a Bedrock clone, a standalone voxel game, or a visual launcher mock-up.

The product must combine:
- The real Java Edition client and its existing Java mod ecosystem.
- A coherent launcher experience inspired by the workflow and feature organization of Fold Craft Launcher (FCL).
- A distinct horizontal-first Liquid Glass interface designed for Android phones.
- A performance-first graphics and runtime strategy, with measured fallbacks rather than marketing claims.

FCL is a reference for product workflows and architecture, not a source to copy blindly. FCL documents an HMCL-derived launcher core with the Amethyst/Pojav Android game backend. This repository currently builds from Amethyst-Android; adopting FCL-grade management capabilities therefore requires an explicit integration/porting plan and license review, not simply changing layouts.

## 2. Non-negotiable requirements

### Real Java Edition and mod compatibility
- Launch the genuine Minecraft Java client through an Android ARM64 JVM.
- Support installing and launching existing Java Edition Forge and Fabric mods directly, without converting them into Bedrock/add-on formats.
- Evaluate NeoForge and other loaders by upstream/game-version compatibility; never claim universal support.
- Preserve each game's native loader metadata, libraries, arguments, assets, and version isolation.
- Test representative modpacks and dependency chains, not only an empty vanilla client.
- Do not bundle Mojang/Microsoft copyrighted game assets or bypass account ownership/authentication requirements.

### Unified management
The eventual app should provide integrated workflows for:
1. Accounts and authentication (official Microsoft flow, supported offline/local profiles where permitted).
2. Minecraft versions and isolated game instances.
3. Loader installation: Forge, Fabric, and supported NeoForge versions.
4. Mods: browse/import, dependency awareness, enable/disable, conflict diagnostics.
5. Modpacks: import/export and installation with manifest-aware file handling.
6. Resource packs, shader packs, worlds/saves, screenshots, and game files.
7. Java runtimes: bundled/imported runtimes, architecture/version checks, per-instance selection.
8. Renderer/driver selection and diagnostics.
9. Touch controls, virtual mouse, keyboard, and gamepad mappings.
10. Logs, crash reports, backups, and safe recovery.

These are product targets. A page or button is not considered implemented until it invokes a real workflow, reports errors, and preserves user data.

### Performance and graphics
- Performance and stability take priority over decorative effects.
- Minecraft Java's established desktop rendering path is OpenGL. Android Vulkan work must be described accurately: Zink is an OpenGL-on-Vulkan translation path, not proof that Minecraft itself is a native Vulkan renderer.
- Keep a known-good OpenGL/GL compatibility fallback.
- Benchmark Zink and other supported renderer paths on the target GPU/driver combinations before selecting defaults.
- Evaluate Adreno/Turnip driver compatibility, shader correctness, frame pacing, memory use, thermals, and crash rate.
- Do not force a renderer or driver globally when a specific game version/mod requires another path.
- Liquid Glass effects belong to launcher UI only. Never add expensive blur/compositing to the in-game render loop.

## 3. Target devices and validation

Primary performance target:
- iQOO Neo11, Snapdragon/Adreno 830 class GPU, 12 GB physical RAM.
- Optimize for sustained performance, not just short peak FPS.

Secondary compatibility target:
- OPPO A5 Ultra, Dimensity 700 class device, 6 GB physical RAM.
- Treat virtual/extended RAM as storage-backed assistance, not equivalent to physical RAM.
- Provide conservative graphics defaults and avoid requiring high-end Vulkan features.

Every renderer or runtime change should be tested on both device classes where possible. Record Minecraft version, loader, Java runtime, renderer, driver, resolution, FPS/frame-time, memory, temperature, and session duration.

## 4. Technical architecture

### Runtime foundation
Keep Amethyst-Android as the current Android JVM/game backend while evaluating FCL/HMCL-derived launcher-core capabilities as a separate integration layer. Do not replace the backend with a custom voxel engine.

Responsibilities:
- Android shell: lifecycle, permissions, storage access, activities, insets, notifications.
- Launcher domain: accounts, instances, version metadata, downloads, loader installers, mod/resource management.
- Runtime orchestration: Java selection, JVM arguments, native libraries, environment, process lifecycle.
- Rendering bridge: OpenGL compatibility, Zink/Vulkan-backed translation where supported, driver plugins only after compatibility review.
- Input: touch controller, keyboard, mouse, and gamepad adaptation.
- Persistence: versioned settings/database and recoverable user data.

### FCL-inspired workflows
Use FCL as a reference for:
- Instance-centric version management.
- Integrated mod/pack/resource/shader/world management.
- Java runtime management.
- Renderer and driver extension points.
- Controller layout customization and diagnostics.

Do not copy FCL branding/assets or transplant code without checking the exact upstream license and preserving notices. FCL is GPL-3.0; Amethyst-Android is LGPL-3.0. Any code integration must be reviewed for license compatibility and source-distribution obligations before release.

### UI direction
- Landscape-first responsive workspace with a clear navigation rail, central instance/launch area, and contextual management panels.
- Liquid Glass visual language: soft light surfaces, translucent layered cards, subtle highlights, restrained blur, high-contrast typography.
- Maintain accessibility contrast and scalable text.
- Android 8+ / low-end devices receive lightweight translucent drawables; no live blur is required.
- System bars, edge-to-edge insets, keyboard, dropdowns, dialogs, and nested screens must share the same design system.
- Redesign all screens; do not leave old upstream headers, tab bars, or dark theme fragments embedded in the product.
- Preserve upstream view IDs/listeners during staged migration, or explicitly migrate their behavior before removing them.

## 5. Delivery phases and acceptance gates

### Phase A — Reliable foundation
- Reproducible build and app identity.
- License inventory and upstream attribution.
- No loss of existing game directories, accounts, worlds, controls, or settings during updates.
- Automated XML/resource/script checks.

### Phase B — Product shell and navigation
- Replace legacy launcher shell and navigation.
- Establish reusable Liquid Glass components and responsive landscape layouts.
- Each navigation destination opens a real screen, not a placeholder card.
- Test status/navigation bars, display cutouts, insets, and Android 13+ behavior.

### Phase C — Instance and loader management
- Instance isolation and version selection.
- Install and launch vanilla, Fabric, and Forge for supported versions.
- Add NeoForge only for verified compatible versions.
- Validate direct installation of existing Java mods and modpacks.

### Phase D — Unified content management
- Mods, modpacks, resource packs, shaders, saves, and file management.
- Safe import/export, backups, dependency/conflict feedback, and rollback.

### Phase E — Java, rendering, and input
- Runtime selection/import and diagnostics.
- OpenGL fallback plus measured Zink/Vulkan-backed options.
- Touch, virtual mouse, keyboard, and gamepad mapping.

### Phase F — Performance and quality
- Benchmark both target device classes.
- Tune frame pacing, memory pressure, thermals, shader compatibility, and startup time.
- Run long-session stability and data-integrity tests.

A phase is not complete because its screen exists. It is complete only after the underlying behavior and its acceptance tests pass.

## 6. Current status (honest snapshot)

- The project workflow checks out Amethyst-Android `v3_openjdk` and applies BlockCraft X branding/UI resource patches at build time.
- A custom landscape workspace and Liquid Glass styling have been drafted in the build-time patch script.
- The app still uses the Amethyst backend and its existing feature bindings.
- The current custom UI is not yet a complete FCL-equivalent launcher. Unified instance/mod/pack/Java/renderer management and the direct Forge/Fabric compatibility matrix still require implementation and device validation.
- No claim of successful current compilation or device validation should be made without a corresponding Actions run and test evidence.

## 7. Definition of done

BlockCraft X is ready for a public release only when a user can install the APK, authenticate appropriately, install a supported Java Edition version, install and launch existing compatible Forge/Fabric mods, manage their content in one app, select a suitable renderer/runtime, and preserve all personal data through upgrades and failures—with reproducible builds, tested device coverage, and complete license notices.
