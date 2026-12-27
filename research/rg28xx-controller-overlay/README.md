# RG28XX muOS controller remapping and quit menu

This directory contains **source-only** changes to the MIT-licensed [Producdevity SBC Port Overlay](https://github.com/Producdevity/sbc-port-overlay), based on upstream revision [147129a3d0b4f3266b4a9627571ff6c5575440d8](https://github.com/Producdevity/sbc-port-overlay/commit/147129a3d0b4f3266b4a9627571ff6c5575440d8). Original copyright and license are retained in [LICENSE-SPO](LICENSE-SPO). No executable, game data or ROM download is included.

The changes were prepared for the **Anbernic RG28XX running muOS**; the existing GKD Pixel 2 release and default control configuration were not changed.

## Controller menu

Select the **Retro** control scheme on RG28XX and tap Menu/Guide to open the overlay (physically confirmed by the owner). If the RG28XX firmware mapping does not expose Guide, hold **L2 and tap Select** (not Start). Then open **Overlay → Remap Buttons**. Select a GameCube A/B/X/Y/L/R/Z action and press the desired physical face or shoulder button. An already-assigned physical button swaps with the previous assignment, preventing duplicates. Apply saves a per-game overlay configuration; Reset restores defaults in the draft and Cancel discards pending changes.

The **D-pad / Analog** row follows Game Z. Analog is the default (hold L2 temporarily for GameCube digital D-pad); selecting Digital reverses the behavior (hold L2 temporarily for analog movement). The overlay always uses raw direction/navigation inputs and system/exit controls remain reserved. The main Overlay tab also has **Quit Game**, which delivers SDL_QUIT to the existing normal game shutdown path instead of force-killing the process.

## Source application and local build

Check out the exact upstream overlay revision above, then from its root:

    git apply /path/to/spo-button-remap-quit-dpad.patch
    git apply /path/to/spo-pk-menu-fallback.patch
    cmake -S . -B build -G Ninja -DSPO_BUILD_TESTS=ON -DSPO_BUILD_PRELOAD=ON
    cmake --build build
    ctest --test-dir build --output-on-failure

Use a target ARM64 compiler/sysroot and SDL2/GLES appropriate for muOS. Do not use host libraries on the target. The patch includes host regression coverage. The additional SDL2 fixture (test-sdl2-preload.c, test-fake-controller.c) is entirely synthetic: build the fake controller as a shared SDL2 test library and the fixture against it and SDL2; select software GLES/offscreen display in the test environment, give SPO_CONFIG a new writable path, and preload the locally built overlay shim followed by the fake controller library. Never install the test-only fake controller library with the game.

## Validation scope

- Earlier RG28XX muOS builds were physically playtested by the owner, who reported mixed controls. The final mapping/quit update and subsequent direction-toggle update were installed and checksum-verified on the RG28XX microSD card; the owner has physically confirmed that Menu opens the overlay under the Retro control scheme; complete physical mapping/quit validation remains pending.
- Host overlay suite: all eight tests passed, including 100,000 randomized one-to-one assignment operations, config migration, persistence, resetting, cancelling and quit request handling.
- ARM64 core regression and synthetic SDL2/GLES event/polling fixture passed under QEMU, including physical button capture, R2 mapping, D-pad/L2 mode swap and normal SDL_QUIT delivery.
- 64 combinations of directional input, L2 held/released and mode selection were exercised against both actual title-specific GameCube input conversions. Analog and digital movement were mutually exclusive.
- These are control correctness checks, not a claim of RG28XX frame-rate or full-game compatibility.

Original game assets, game executables, translated game code, ROMs, disc/movie caches and saves are not included. See the project credits for the original recompiler/runtime and handheld tooling.

## PK Colosseum local integration

The private native game executable is unchanged. Build the patched overlay as an SDL2 preload shim (SPO_BUILD_PRELOAD=ON, with target SDL2 headers available) for RG28XX muOS. In the **RG28XX-specific** launcher, place the locally built library in the port directory and scope the preload to the game process only. Preserve existing arguments, caches, saves and other environment settings. Add the locally built shim to the game process's LD_PRELOAD list, preserving any unrelated libraries. Set SPO_CONFIG to a writable per-game overlay.ini in the port's release/conf directory; SPO_PORT_NAME to PK Colosseum. Do not preload two overlay libraries. The patch converts right-trigger/button events and polling, and flips L2 directional-mode selection for the existing native frontend. It does not modify or distribute the game executable. The GKD launcher is unchanged.

### Missing Guide button fallback

The extra PK-only patch is opt-in: set `SPO_PK_MENU_FALLBACK=1` on the game process, alongside `SPO_CONFIG`, `SPO_PORT_NAME`, and the single overlay preload. Set `SPO_SECOND_SCREEN=off` for the single-screen RG28XX. Source the normal muOS PortMaster control setup and preserve its SDL controller database. Menu/Guide continues to work; when unavailable, hold L2 and tap Select. Select is consumed only for this chord; Start+Select quit is unchanged. The game binary is not modified.

The ARM64 SDL2/GLES fixture `test-pk-menu-fallback.c` passes fallback opening, physical X/R2 capture, saved mapping, event and polling conversions, the 16000 L2 threshold, and a normal Guide-opened Quit Game. The owner physically confirmed Menu opens the overlay under the Retro control scheme; the fallback chord and complete remapping/quit behavior have not yet been physically verified.
