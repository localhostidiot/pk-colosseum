# PK Colosseum

Experimental native ARM64 GameCube recompilation targeting **30 FPS** on the GKD Pixel 2. Includes an RG28XX/muOS controller-overlay build path. This is an independent, unofficial fan port; it is not affiliated with, endorsed by, or sponsored by Nintendo, The Pokémon Company, Game Freak, or Genius Sonority. All original game names, trademarks and game content belong to their respective rights holders. Full-game compatibility and all performance targets are not guaranteed.

## Build and install

You need your own USA revision 0 disc image (`GC6E01`, ISO/GCM or RVZ), an ARM64 target with SDL2 and OpenGL ES 3.1, and Linux development tools (Ubuntu under WSL2 works). No commercial game files, assets, translated executable, movie cache, or private saves are supplied.

On ARM64 Ubuntu/Debian, install Git, Python 3, CMake, Ninja, pkg-config, a C/C++ compiler, SDL2 and GLES development packages. Then, from a fresh clone:

    python3 tools/setup_port.py --disc ~/games/colosseum.rvz --output ~/pk-port --device gkd-pixel2

On x86-64 Ubuntu 24.04, enable the ARM64 package architecture and configure the appropriate ARM package sources. Install `gcc-aarch64-linux-gnu`, `g++-aarch64-linux-gnu`, `libsdl2-dev:arm64`, `libgles-dev:arm64`, `libegl-dev:arm64`, and the Git/CMake/Ninja/Python/pkg-config tools above. Add `--arm64-prefix /usr` to the setup command, or specify a compatible target SDK with `--toolchain /path/to/toolchain.cmake`.

The script fetches pinned upstream **source**, applies the port's source patches, compiles the ARM64 runtime, and stages a new private folder with the supplied disc. The runtime checks the actual disc revision and main executable hash; first start translates the game locally. The default launch enables the current verified host-renderer improvements: exact shader and geometry reuse, byte-identical CMPR texture decode, stable shader-state identity, and bounded buffer-name allocation/refill scheduling. The original controller-motor commands and graphics timing correction are retained. Rendering remains full quality; set `PK_RENDER_OPTIMIZATIONS=0` in the launcher environment to disable the optional renderer paths for troubleshooting. Optional local shader warming is enabled with `PK_LOCAL_SHADER_PREWARM=1` only when `cache/programs.list` exists from your own local run; no game-specific cache data is supplied. Allow time for initial translation and shader warming. No game or prebuilt cache is downloaded. `--check` validates inputs without building or copying.

Copy the **contents** of `~/pk-port` to your SD card's games partition root. For GKD/ZyperOS the layout is `Roms/Ports/PK Colosseum.sh` beside `Roms/Ports/pk-colosseum/`. In Ports choose PK Colosseum. Do not overwrite existing saves without a backup.

For RG28XX/muOS, use `--device rg28xx`; this builds the MIT-licensed overlay shim and stages the launch entry under `ROMS/PORTS/` and payload under root `ports/`. Select the Retro control scheme; Menu opens the overlay, including remapping, D-pad/analog mode and Quit. See [overlay details](research/rg28xx-controller-overlay/README.md). This exact newly built public package requires handheld confirmation; prior private RG28XX controls were tested separately.

## Optional ZyperOS port save states (experimental)

The normal build above is the default and supports ordinary in-game saves. To build the separate, optional ZyperOS checkpoint-enabled runtime for the GKD Pixel 2, instead use:

    python3 tools/setup_port.py --disc ~/games/colosseum.rvz --output ~/pk-zyper-port --device gkd-pixel2 --zyper-checkpoint

Use the same compiler/SDK options as the normal build. Install only one variant at a time: both intentionally use `Roms/Ports/PK Colosseum.sh` and the same payload directory. Back up your ordinary save directory before upgrading. The optional variant requires a ZyperOS firmware build with its experimental SDL2 port-state API. Its output is source-built locally, not a firmware update. Stock RC2 firmware only enables the tested Tile World port by default; PK Colosseum is not an official supported checkpoint title.

After installation, manually open `zyperos/portstates.txt` (in the firmware's ZyperOS directory beside `launch.sh`) and add this exact launcher filename on its own line, without quotation marks:

    PK Colosseum.sh

The firmware compares the filename exactly. Without that entry and a compatible firmware launch from the shelf, the checkpoint build cannot register the Save/Load hooks. The build script does not modify the firmware or this whitelist. Remove the line when returning to the normal variant. Use ZyperOS's shelf Save/Load menu rather than launching the binary directly. First verify ordinary in-game saving; keep it as the reliable fallback. Ordinary memory-card saves are separate from native process checkpoints. Do not expect old `.state` checkpoints to work across runtime builds or firmware updates; retain normal card saves and only remove obsolete checkpoints separately. Do not share generated checkpoints, discs or caches.

The optional variant has been built and checked offline with the state-callback API; the exact new public package and unmodified stock RC2 firmware still require a physical device test. A firmware with an optional safe renderer-swap gate may offer faster save/resume, but the port does not supply or require that firmware patch (the standard registered fallback is used where the gate is unavailable).

## Validation

The original public build compiled from pinned ARM64 source and was tested in actual Pokémon Center gameplay on a physical GKD Pixel 2, reaching 30 drawn FPS at full game speed. This update brings the current proven host-only graphics and controller improvements into the reproducible source path, not the private binary or its game-derived caches. Both normal and optional checkpoint builds compile and stage from pinned source. The exact updated packages still need a physical handheld retest; no all-area speed claim is made. See [verification details](VERIFICATION.md) for the distinct source-build and hardware evidence.

## License and credits

Port-authored source and modifications are licensed under GPL-3.0-or-later; linked upstream runtime source retains its original GPL-3.0 terms. The independent controller overlay retains its MIT license. See [LICENSE](LICENSE) and [CREDITS](CREDITS.md).

Core recompiler/runtime: [Producdevity/Gekko Recomp](https://github.com/Producdevity/gekko-recomp) and [Starlet](https://github.com/Producdevity/starlet). Handheld guidance: [SBC Handheld Development Skill](https://github.com/Producdevity/sbc-handheld-development-skill). Overlay: [SBC Port Overlay](https://github.com/Producdevity/sbc-port-overlay). The original game belongs to its respective rights holders; this project is unofficial.
