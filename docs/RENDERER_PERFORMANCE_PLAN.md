# BlockCraft X Renderer and Frame-Pacing Engineering Plan

## Objective

Optimize sustained Minecraft Java Edition performance on Android. The target is stable frame pacing and correct rendering under real vanilla and modded workloads—not the largest renderer list or a short benchmark peak.

Primary target: iQOO Neo11 / Adreno 830 / 12 GB physical RAM.
Compatibility target: OPPO A5 Ultra / Dimensity 700 / 6 GB physical RAM.

No renderer is declared faster until measurements on the target device prove it.

## Current baseline discovered in Amethyst-Android v3_openjdk

The upstream base already contains:
- MobileGlues native package (`MobileGlues-release.aar`).
- Kopper/Zink native package (`kopper-zink-release.aar`).
- A Turnip/Freedreno Vulkan library and a Turnip loader hook.
- Renderer settings for MobileGlues, including GLSL cache size, ANGLE selection, error mode, timer query, compute shader and DSA toggles.
- Existing launcher preferences for render resolution ratio, sustained performance, alternate SurfaceView, forced VSync, Zink VSync, big-core affinity, Zink system-driver preference and shader dumping.

This means the first engineering task is not to add another renderer package. It is to understand the existing selection and native loading path, then measure each path with identical game workloads.

## Rendering paths to compare

1. **Existing OpenGL-compatible path** — control/baseline. Keep as the recovery path for maximum mod compatibility.
2. **MobileGlues** — measure startup, shader compilation/cache behavior, frame pacing, correctness and mod compatibility. Do not enable experimental extensions globally by default.
3. **Kopper/Zink** — test OpenGL-on-Vulkan translation separately from the OpenGL-compatible path. Zink is not a native Minecraft Vulkan renderer.
4. **Turnip/Freedreno driver path** — test only on supported Qualcomm/Adreno combinations and only through the supported loader path. Do not force it on non-Adreno devices or assume every phone firmware supports it.
5. **ANGLE path** — treat as a compatibility/diagnostic alternative, not a presumed performance win.

Renderer and driver are separate dimensions. A renderer must not silently change the system Vulkan driver, and a driver must not be globally forced for unrelated rendering paths.

## Performance profile design

Profiles should be explicit and reversible. They must not overwrite a user's custom Java arguments or per-instance settings.

### Adreno 830 performance profile (candidate, not yet validated)

- Start with the known-good OpenGL-compatible path and record the baseline.
- Test MobileGlues and Zink as separate options.
- Keep experimental MobileGlues extensions off until their correctness and performance are demonstrated.
- Test shader cache at controlled sizes; avoid unlimited cache growth.
- Compare VSync enabled/disabled at the same display refresh rate. Avoid assuming forced VSync is always faster.
- Compare alternate SurfaceView on/off and sustained-performance mode on/off.
- Benchmark 100%, 85%, 75% and 67% render-resolution scales. Resolution reduction should be an explicit quality/performance trade-off.
- Use a conservative memory budget based on physical RAM and leave Android sufficient headroom. Never count virtual RAM as physical memory.
- Do not pin all game threads to big cores by default; measure affinity because it can worsen thermals and scheduler behavior.

### Dimensity 700 compatibility profile (candidate)

- Keep the most compatible known-good OpenGL path as default.
- Start at a conservative resolution scale and memory budget.
- Do not expose or force Adreno-only Turnip settings.
- Test stability and thermal behavior before enabling sustained-performance or alternate-surface options by default.

## Benchmark protocol

For each run, record:
- Exact phone model, Android build, GPU, driver and renderer.
- Minecraft version, Java runtime, loader, mod list and shader/resource packs.
- Resolution scale, render distance, simulation distance, VSync, SurfaceView and sustained-performance settings.
- Cold-start time, time to first frame, average FPS, 1% low FPS, frame-time percentiles (p50/p95/p99), stutter count.
- CPU/GPU utilization when available, physical memory use, temperature and battery drain.
- Rendering correctness: missing textures, shader errors, flicker, black frames, UI/input problems.
- Session duration and crash/ANR outcome.

Use repeatable scenes and workloads:
1. Vanilla static scene and camera movement.
2. Chunk generation/travel.
3. Entity-heavy scene.
4. Common Fabric modpack.
5. Common Forge modpack.
6. Shader workload, where supported.

Run at least three repeated sessions per configuration after a warm-up. Compare medians and frame-time tails, not a single best FPS number. Reject any setting that improves peak FPS but materially worsens p95/p99 frame time, heat, correctness or stability.

## Safe implementation sequence

1. Map renderer selection, native library loading, EGL/Vulkan initialization and preference-to-environment-variable flow in the exact upstream commit used by this project.
2. Add read-only diagnostics that report detected GPU/driver/API and the selected renderer. Never infer the active renderer from a preference label alone.
3. Add a reversible per-instance performance profile that writes only supported preferences and preserves custom values.
4. Add a repeatable benchmark mode and exportable logs.
5. Only after device measurements, adjust defaults for Adreno 830 and Dimensity 700 independently.
6. Keep a one-tap safe fallback to the known-good OpenGL-compatible path.

## Guardrails

- Do not describe Zink as native Minecraft Vulkan.
- Do not force Turnip on devices without verified Adreno support.
- Do not globally enable experimental GL extensions.
- Do not inject speculative JVM flags or native driver overrides.
- Do not remove existing renderers until equivalent compatibility and rollback tests pass.
- Never modify game files, accounts, worlds or user preferences as a side effect of renderer switching.
- Keep launcher glass effects out of the in-game render path.
- Any renderer change requires a successful build, cold launch, in-game correctness check and sustained real-device benchmark before it can be called complete.

## Current status

This document records the engineering direction and the upstream components/settings identified. It is not a claim that a new renderer, automatic profile or performance improvement has already been implemented. The current app has not been benchmarked on the target devices as part of this change.
