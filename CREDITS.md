# Credits and license boundary

- [Producdevity / Gekko Recomp](https://github.com/Producdevity/gekko-recomp) at `bfaa0a5f0ccdb1a47e81d4fc0efe3118f9ef0df8`, GPL-3.0. Native PowerPC recompilation and runtime foundation.
- [Producdevity / Starlet](https://github.com/Producdevity/starlet) at `dec0ed98c6edeeb6c8d7b2f315b57599e9982928`, GPL-3.0. GPU, DSP/audio, optical-disc and host interfaces.
- [Producdevity / SBC Port Overlay](https://github.com/Producdevity/sbc-port-overlay) at `147129a3d0b4f3266b4a9627571ff6c5575440d8`, MIT; its original copyright and license remain in [LICENSE-SPO](research/rg28xx-controller-overlay/LICENSE-SPO).
- [zstd](https://github.com/facebook/zstd) at `794ea1b0afca0f020f4e57b6732332231fb23c70`, BSD (upstream dual-license terms retained by the source checkout).
- [SBC Handheld Development Skill](https://github.com/Producdevity/sbc-handheld-development-skill), for the handheld workflow.
- [dougchansan/pkmn-colosseum](https://github.com/dougchansan/pkmn-colosseum), MIT, used as revision-matched structural/reference information, checked against a locally owned disc. Its reconstructed original game code, data, symbols, generated outputs and SDK routines are **not copied into this public repository**. See its [LICENSE](https://github.com/dougchansan/pkmn-colosseum/blob/master/LICENSE) and [NOTICE](https://github.com/dougchansan/pkmn-colosseum/blob/master/NOTICE).

The title-specific public bridge uses handwritten host fibers for the game's existing cooperative context interface, retaining the guest's original dispatcher and other routines. Only a small text configuration and port-authored/runtime-source patches are provided, along with synthetic tests. Optional unpublished native replacements of game/SDK routines, translated code caches, movie caches, original DOL/REL, commercial assets and saves are deliberately excluded.

Port-authored source is GPL-3.0-or-later; upstream Gekko/Starlet GPL-3.0 source and MIT overlay retain original notices and terms. [LICENSE](LICENSE) contains the GPLv3 text. The original game's rights are unaffected by these licenses. AI-assisted development and testing.
