# Reproducibility and validation

This records the public source build, not the earlier private optimization build. The runtime is compiled from pinned source dependencies; it verifies and translates an owner-supplied disc locally. The source repository contains neither commercial assets nor generated guest code.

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
