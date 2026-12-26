# PK Colosseum

Experimental native ARM64 recompilation for the GKD Pixel 2 running ZyperOS, also tested on the Anbernic RG28XX running muOS.

**Status (2026-12-25):** playable campaign test build, not a full-game release. This repository documents the work and includes a source-only controller-overlay patch; the port itself, original game data, executable, saves, generated code and movie caches are not distributed here. No affiliation with the original game's publishers is implied.

## What works

- Native ARM64 game code using Gekko recompilation and the Starlet runtime, not a conventional GameCube CPU emulator.
- Physical handheld display, controls, title/menu, save-card creation and reload, story opening, campaign exploration, dialogue, shops and double battles.
- D-pad mapped to analog movement by default, with L2 for the original digital D-pad. The RG28XX overlay allows individual A/B/X/Y/L/R/Z remapping, swapping default analog/digital directions, and a clean Quit Game action.
- Full native-resolution graphics with corrected indexed texture palettes and adaptive draw admission targeting 30 FPS.

## RG28XX controller support

The port was physically playtested on **Anbernic RG28XX / muOS** by the owner, who reported mixed controls. The final controller-overlay update was installed and verified on the RG28XX microSD card; host and ARM64 functional tests passed. Final physical button/quit validation is pending. Existing GKD control settings are unchanged. See [the RG28XX source patch, installation guidance and test evidence](research/rg28xx-controller-overlay/README.md). These tests are not RG28XX frame-rate benchmarks.

## Measured performance

Measurements on a GKD Pixel 2; game-clock speed and actual drawn frames are different metrics. These are representative measured windows, not guaranteed minimums across the full game.

| Scenario | Drawn FPS | Game speed / notes |
| --- | ---: | --- |
| Pyrite Town, extended walking | 29.96 average, 29.2 low | Near full speed |
| Phenac City, mixed walking route | 28.94 average, 24.0 low | 99.57–100.23% in warmed windows |
| Double battle, wide command camera | ~20 | ~99.9% |
| Double battle, attack/action views | ~24–29 | Near full speed |
| Opening story movie, updated local cache | ~27–29 fresh source frames/s | Full movie completed; occasional audio dips |
| Startup logo movies, updated local cache | ~30 fresh source frames/s | No source-frame skips in the tested run |

Town exploration can still have short movement jumps even at essentially full game-clock speed. Wide-angle double battles remain below the 24 FPS goal. Audio and scene-transition behavior need further playtesting. No claim of complete-game compatibility.

## Engineering notes

- A native coroutine bridge preserves the game's original custom thread dispatcher and separate call stacks.
- Optimizations include eager GX submission, bounded idle waits, adaptive frame admission, exact bulk matrix submission and shader sharing, palette correctness, and audio queue recovery.
- A local-only lossless cache of original decoded movie-frame data improves the opening playback while retaining original game audio and timing. The cache must be built from the user's own game data and is not published.
- Changes were compared with actual handheld measurements; candidates without a reliable gain were not promoted.

## Credits and references

- [Gekko recompilation](https://github.com/Producdevity/gekko-recomp) — PowerPC-to-native recompilation.
- [Starlet](https://github.com/Producdevity/starlet) — runtime, graphics and DSP/audio implementation.
- [SBC Port Overlay](https://github.com/Producdevity/sbc-port-overlay) — original MIT-licensed overlay; [RG28XX controller changes](research/rg28xx-controller-overlay/README.md) retain its license.
- [muOS](https://muos.dev/) — RG28XX handheld operating system.
- [SBC handheld development skill](https://github.com/Producdevity/sbc-handheld-development-skill) — handheld development and testing workflow.
- [dougchansan/pkmn-colosseum](https://github.com/dougchansan/pkmn-colosseum) — revision-matched reverse-engineering reference.
- [ZyperOS](https://github.com/tarikbc/ZyperOS) — handheld operating system.
- [Tales of Symphonia recomp](https://github.com/localhostidiot/tales-of-symphonia-recomp) and [Custom Robo](https://github.com/localhostidiot/custo-robot) — related porting and performance research.

Game rights remain with their respective owners. This is a documentation and source-patch project, not a downloadable game or installation package.

