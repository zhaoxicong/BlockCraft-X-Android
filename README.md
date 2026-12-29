# BlockCraft X

BlockCraft X is an Android launcher project targeting Minecraft: Java Edition.

## Project direction

The project uses [Amethyst-Android](https://github.com/AngelAuraMC/Amethyst-Android) as its initial technical base because it already provides an Android Java Edition launcher architecture and supports Forge and Fabric mod loading.

The initial milestone is to establish a reproducible Android build in GitHub Actions. The first workflow builds the upstream Amethyst source as a baseline; it is **not yet a customized BlockCraft X APK**.

## Build the baseline APK

1. Open the **Actions** tab in this repository.
2. Select **Build Android APK**.
3. Select **Run workflow**.
4. Wait for the workflow to finish, then download the `amethyst-android-base-debug` artifact from the run's Artifacts section.

The build uses the upstream `v3_openjdk` branch and its recursive Git submodules. Build details and supported mod loaders are documented in the upstream repository.

## Planned development

- Rebrand the launcher as BlockCraft X while retaining required upstream notices.
- Improve unified management of game versions, Forge/Fabric mods, resource packs, shaders, and saves.
- Benchmark rendering paths on target Adreno devices; retain a compatible fallback instead of forcing Vulkan.
- Keep Minecraft game assets user-supplied through a lawful account/download flow. They are not bundled in this repository or APK.

## Licensing

The upstream Amethyst project is licensed under LGPL-3.0. This repository must preserve applicable license texts, notices, and source-availability obligations for redistributed or modified components. Third-party dependencies may have separate licenses.
