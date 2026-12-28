# PK Colosseum

Experimental native ARM64 GameCube recompilation targeting **30 FPS** on the GKD Pixel 2. Includes an RG28XX/muOS controller-overlay build path. This public source build is separate from the earlier private optimized device builds; full-game compatibility and all performance targets are not guaranteed.

## Build and install

You need your own USA revision 0 disc image (`GC6E01`, ISO/GCM or RVZ), an ARM64 target with SDL2 and OpenGL ES 3.1, and Linux development tools (Ubuntu under WSL2 works). No commercial game files, assets, translated executable, movie cache, or private saves are supplied.

On ARM64 Ubuntu/Debian, install Git, Python 3, CMake, Ninja, pkg-config, a C/C++ compiler, SDL2 and GLES development packages. Then, from a fresh clone:

    python3 tools/setup_port.py --disc ~/games/colosseum.rvz --output ~/pk-port --device gkd-pixel2

On x86-64 Ubuntu 24.04, enable the ARM64 package architecture and configure the appropriate ARM package sources. Install `gcc-aarch64-linux-gnu`, `g++-aarch64-linux-gnu`, `libsdl2-dev:arm64`, `libgles-dev:arm64`, `libegl-dev:arm64`, and the Git/CMake/Ninja/Python/pkg-config tools above. Add `--arm64-prefix /usr` to the setup command, or specify a compatible target SDK with `--toolchain /path/to/toolchain.cmake`.

The script fetches pinned upstream **source**, applies the port's source patches, compiles the ARM64 runtime, and stages a new private folder with the supplied disc. The runtime checks the actual disc revision and main executable hash; first start translates the game locally. Allow time for initial translation and shader warming. No game or prebuilt cache is downloaded. `--check` validates inputs without building or copying.

Copy the **contents** of `~/pk-port` to your SD card's games partition root. For GKD/ZyperOS the layout is `Roms/Ports/PK Colosseum.sh` beside `Roms/Ports/pk-colosseum/`. In Ports choose PK Colosseum. Do not overwrite existing saves without a backup.

For RG28XX/muOS, use `--device rg28xx`; this builds the MIT-licensed overlay shim and stages the launch entry under `ROMS/PORTS/` and payload under root `ports/`. Select the Retro control scheme; Menu opens the overlay, including remapping, D-pad/analog mode and Quit. See [overlay details](research/rg28xx-controller-overlay/README.md). This exact newly built public package requires handheld confirmation; prior private RG28XX controls were tested separately.

## Validation

The pinned source compiled and linked as an ARM64 executable using GCC 13.3. The actual runtime verified the local USA revision 0 RVZ's DOL identity, and the synthetic coroutine compatibility fixture passed. The exact public build also cold-booted into real Pokémon Center gameplay on physical GKD Pixel 2 hardware using a native offscreen QA display path, reaching 30 drawn FPS at full game speed in that scene. On-panel launch, town/battle performance, and this exact RG28XX package remain unverified. This is a source-only release path, not a copy of an earlier private optimized binary. See [verification details](VERIFICATION.md).

## License and credits

Port-authored source and modifications are licensed under GPL-3.0-or-later; linked upstream runtime source retains its original GPL-3.0 terms. The independent controller overlay retains its MIT license. See [LICENSE](LICENSE) and [CREDITS](CREDITS.md).

Core recompiler/runtime: [Producdevity/Gekko Recomp](https://github.com/Producdevity/gekko-recomp) and [Starlet](https://github.com/Producdevity/starlet). Handheld guidance: [SBC Handheld Development Skill](https://github.com/Producdevity/sbc-handheld-development-skill). Overlay: [SBC Port Overlay](https://github.com/Producdevity/sbc-port-overlay). The original game belongs to its respective rights holders; this project is unofficial.
