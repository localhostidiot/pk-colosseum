# Reproducibility and validation

This records the independently rebuilt public source port and distinguishes older release hardware measurements from the exact public executable. The runtime is compiled from pinned source dependencies; it verifies and translates an owner-supplied disc locally. The source repository contains neither commercial assets nor generated guest code.

## Clean source builds

The ARM64 runtime at source revision `b722f80379e6dcc3836f40395a75ee321f7ec63c` was compiled independently in two fresh clones with GCC 13.3 and the pinned dependency revisions in `dependencies.json`. Both produced the identical ELF SHA-256:

`730d4b82b655a3b69b045b998b94cda06127c02dcbf899c2cad2e6899cd19f13`

This hash is a reference for the tested toolchain, not a guarantee that every compiler version produces byte-identical output. Both dependency manifests were verified. Deliberate modifications to an added dependency header were detected by the manifest check.

The verified USA revision 0 disc identity was GC6E01, with main DOL SHA-1 `870e8b9693ca780782d80f22a6a4572d8ba9458f`. Verification is against the actual locally supplied disc; renaming another revision does not bypass it.

## Game-free regression tests

After the build described in the README:

```sh
python3 tools/prepare.py --verify
cmake --build build-arm64 --target colosseum-coroutine-fixture
# Cross-built fixture on an ARM64 host, or via QEMU user-mode:
qemu-aarch64 -L /usr/aarch64-linux-gnu build-arm64/colosseum-coroutine-fixture
# Standalone native-host input mapping regression:
g++ -std=c++23 -O2 -Ideps/gekko/frontend/src -Ideps/starlet/include     tests/pixel2_controls.cpp deps/starlet/src/host/pad.cpp -o /tmp/pk-control-test
/tmp/pk-control-test
```

The coroutine fixture passed 32 checks. The controller mapping fixture passed on both x86-64 and ARM64, including all sixteen directional combinations and exclusive L2 switching at the documented threshold. The RG28XX overlay ARM64 test suite passed all eight tests, including shared-preload environment handling; this does not replace physical controller testing.

## Startup and gameplay

An ARM64 QEMU cold start translated 8,674 functions, approximately 5.4 MiB of code. QEMU's protected RAM tracking encountered a fault during intro. A separate diagnostic mode without tracking ran for 150 seconds and exited normally; the normal launcher does not enable it. The exact same public ARM64 build was then cold-tested on a physical GKD Pixel 2 (RK3326, Mali G31/Panfrost, OpenGL ES 3.1) at 640×480 with a native offscreen QA SDL library and normal protected RAM tracking. It translated the owner-supplied RVZ, rendered the 3D title, loaded a local practice save via Continue, and rendered real 3D gameplay in the Pokémon Center. In a steady sample there, it produced 30.0 drawn FPS, 59.9 game fields/s, and 99.90% game-step clock speed. The session was intentionally stopped after about five minutes when the device was needed. This tested real hardware rendering and gameplay, not the device's on-panel launcher, a campaign town benchmark, a battle, or the RG28XX package. No production files were changed and no performance comparison against the prior private build is implied.

## December 29 host-only gameplay update

The new source path retains the pinned Gekko and Starlet dependencies and adds only portable host-side changes: exact linked shader sharing, exact resident indexed geometry reuse across relocated source arrays, game-commanded SDL controller motor routing, and Gekko's pending-gather/draw-done sequencing correction. The launcher retains the normal 30 drawn-FPS limit and full-quality rendering. Reuse can be disabled with `PK_RENDER_OPTIMIZATIONS=0`. The original game data, privately generated caches and optional unpublished game/SDK native replacements are not distributed.

A fresh dependency fetch and clean ARM64 GCC 13.3 build of this updated source produced the following executable SHA-256:

`42663fe6e01be87b2a02876c4832f1d800aba7f832ee40a221ec82e1fa3c385f`

This is the hash for this tested toolchain, not a cross-compiler bit-identity guarantee. The exact dependency manifest passed verification. The staged local GKD runtime matched the executable hash and its standalone shell launcher passed syntax checking. The runtime validated an owner-supplied USA revision 0 RVZ's DOL hash, translated 8,674 functions locally with an empty translation cache, and completed a 12-second startup smoke on ARM64 QEMU/llvmpipe with the two rendering reuse optimizations enabled. It exited normally, including ordinary memory card saving. This is a software-rendered startup check, not a physical FPS benchmark or full-game validation.

Synthetic tests on the updated source passed: the 32-check coroutine fixture; pending gather (no early finish, no pending gather, later display-list token 17); FIFO; display-list lifetime; SI motor command routing and ordinary input reply; and virtual SDL controller per-slot routing, start/stop, blocked update, hotplug, unsupported controller and teardown. Starlet's independent game-free renderer and program-cache suites passed with reuse enabled and disabled. The added fixtures compare independently linked shader state to aliased programs, check one-time program destruction, and require byte-identical vertices and stable tracked generation before relocating a geometry cache entry; changed input bytes, format, stride, encoding and FIFO traffic must miss.

Run the synthetic tests after preparing the source:

```sh
cmake --build build-arm64 --target colosseum-coroutine-fixture gx_pending_finish_run gx_fifo_run gx_lifetime_run si_motor colosseum-rumble-fixture
for test in colosseum-coroutine-fixture gx_pending_finish_run gx_fifo_run gx_lifetime_run si_motor colosseum-rumble-fixture; do
    SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy qemu-aarch64 -L /usr/aarch64-linux-gnu "build-arm64/$test" || exit 1
done
cmake -S deps/starlet -B build-starlet-host -G Ninja -DSTARLET_TESTS=ON -DSTARLET_GLES=OFF -DSTARLET_GLES_INCLUDE_DIR=/usr/include -DSTARLET_HOST=OFF -DCMAKE_BUILD_TYPE=Release
cmake --build build-starlet-host --target starlet_gx_gles_renderer_tests starlet_gx_gles_program_cache_tests
ctest --test-dir build-starlet-host -R 'starlet_gx_gles_(renderer|program_cache)' --output-on-failure
COLO_GEOMETRY_RELOCATE=64 COLO_PROGRAM_STATS=1 ctest --test-dir build-starlet-host -R 'starlet_gx_gles_(renderer|program_cache)' --output-on-failure
```

For native ARM64 builds the fixture executables can be run directly instead of through QEMU. The virtual-controller test requires SDL2 2.24 or newer for virtual motor callbacks. The fake-GLES tests require GLES development headers even though they do not need a real GPU.

Previous physical GKD testing of the corresponding host changes used separate private release binaries, unchanged resolution, and locally owned game media. Exact shader sharing reduced repeated driver linking substantially; the guarded geometry relocation optimization reduced five matched severe moving-town intervals exceeding 80 ms to zero in the release A/B and preserved full game-step clock. Some unmatched long intervals remained. Authentic game-commanded motor output was separately exercised, and the later Gekko graphics timing correction passed real PK movement/menu checks at approximately 30 drawn FPS and 99.9% actual game clock. These are historical measurements of the individual changes, not a claim that the freshly rebuilt public executable is byte-identical to or physically benchmarked against the private release. No claim of a fixed 30 unique FPS in every town or wide battle is made.

The lower-resolution experiment, inconclusive timer or terminal-plan alternatives, and invisible-draw/fog optimization that affected no draws in the tested scenes are not included in this release.

## Current renderer and optional checkpoint source update

Both variants were freshly prepared from the same pinned upstream revisions, applying independently verified variant-specific dependency manifests; the complete `tools/setup_port.py` ARM64 cross-build and private staging command succeeded for each. The exact executable SHA-256 values for the tested compiler are:

- Normal (no native checkpoint support): `582a00430be3f5bfca2762f707f37c404b130189812d00dc7b593584eb8c42e2`.
- Optional ZyperOS checkpoint variant: `a5297fb60a820f70195e476f215adf13a6859c9b08321a324058ac16a0f161cd`.

Previously tested private builds using the corresponding host renderer changes (CMPR, geometry, state identity and buffer-pool scheduling) reduced a cold Pyrite entry's worst observed completed frame gap from about 100 ms to 83 ms in repeated matched physical GKD runs, with approximately 30 unique FPS and 99.9% game-step clock once warm. Remaining transitions can still stutter. These are historical physical measurements of the corresponding changes, not hardware performance measurements of the new clean public executables. The source path excludes the privately generated shader descriptor ranking and movie cache, and any unpublished game-native replacements. No private data is necessary for the source build.

The checkpoint variant is a separate compile-time opt-in (`PK_ZYPER_CHECKPOINT=ON`), using the installed firmware's experimental state API; the normal build remains free of that integration. See README for the exact firmware whitelist line. The physical checkpoint verification concerned the corresponding private runtime, not the newly rebuilt public executable or every stock firmware. The original ordinary memory-card saves are unaffected by the choice of build.

Both newly built launchers pass `sh -n`. The normal ARM64 binary verified the owner-supplied disc, translated its 8,674 functions into an initially empty local cache, and completed a 12-second QEMU/offscreen llvmpipe startup, saving ordinary card data on exit. With that locally translated cache, the optional binary completed a 12-second software-rendered ARM64 smoke using a synthetic ZyperOS state API: late checkpoint requests deferred until the safe renderer boundary; runtime callbacks registered in order 10/50, release and reverse take-back succeeded, and ordinary card saving completed on normal exit. The mock was not real CRIU, real firmware, or a cold device restore. A first mock attempt during cold translation failed due to its synthetic request timing; no successful physical checkpoint claim is made for this source update.

All six existing ARM64 game-free fixtures passed: coroutine 32 checks, pending gather, FIFO, display-list lifetime, SI motor and virtual SDL rumble. Both host fake-GLES renderer/program-cache suites passed with the updated fast paths enabled and under their defaults. Software QEMU startup checks used the existing diagnostic no-RAM-tracking mode because of the earlier QEMU fault; the actual staged launchers do not set it.
