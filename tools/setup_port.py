#!/usr/bin/env python3
"""Stage a source-only ARM64 port with your own local GameCube ISO."""
import argparse
import json
import os
from pathlib import Path
import platform
import shutil
import struct
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
TITLE, GAME_ID, TARGET, FOLDER = "PK Colosseum", "GC6E01", "pokemon-colosseum", "pk-colosseum"
ISO_SIZE = 1459978240

def fail(message):
    raise SystemExit(message)

def run(*args, cwd=ROOT, env=None):
    print("+", " ".join(map(str, args)), flush=True)
    subprocess.run([str(a) for a in args], cwd=cwd, env=env, check=True)

def validate_disc(path, number):
    if not path.is_file():
        fail(f"Disc not found: {path}")
    with path.open("rb") as f:
        header = f.read(32)
    if header[:4] == b"RVZ\x01":
        print("RVZ format recognized; runtime validates disc identity and DOL.")
        return "disc.rvz"
    if path.stat().st_size != ISO_SIZE or header[:6] != GAME_ID.encode() or header[6:8] != bytes([number,0]) or header[28:32] != bytes.fromhex("c2339f3d"):
        fail(f"{path}: expected USA {GAME_ID}, revision 0, full ISO or RVZ.")
    print("Raw ISO header/size OK; the runtime validates the actual executable.")
    return "disc.iso"

def validate_elf(path, shared=False):
    if not path.is_file():
        fail(f"Not found: {path}")
    with path.open("rb") as f:
        header = f.read(64)
    if (len(header) < 64 or header[:6] != b"\x7fELF\x02\x01"
            or struct.unpack_from("<H", header, 18)[0] != 183):
        fail(f"{path}: expected a 64-bit little-endian AArch64 ELF.")
    if struct.unpack_from("<H", header, 16)[0] not in ((3,) if shared else (2, 3)):
        fail(f"{path}: expected {'shared library' if shared else 'executable'}.")
    print(f"ARM64 ELF header OK: {path}")

def prepared_pk(checkpoint):
    variant = "zyper-checkpoint" if checkpoint else "normal"
    deps = ROOT / ("deps-zyper-checkpoint" if checkpoint else "deps")
    if deps.exists():
        run(sys.executable, ROOT / "tools/prepare.py", "--variant", variant, "--verify")
    else:
        run(sys.executable, ROOT / "tools/prepare.py", "--variant", variant)
    return deps

def build(args, need_overlay):
    if platform.system() != "Linux":
        fail("Use Linux (Ubuntu under WSL2 is OK), or supply an existing local runtime.")
    native = platform.machine().lower() in ("aarch64", "arm64")
    if not native and not args.arm64_prefix and not args.toolchain:
        fail("Cross-build requires --arm64-prefix /usr (or target prefix) or --toolchain.")
    for tool in ("git", "cmake", "ninja"):
        if not shutil.which(tool):
            fail(f"Missing build tool: {tool}")
    deps = prepared_pk(args.zyper_checkpoint)
    from hashlib import sha256
    toolchain = args.toolchain or (None if native else ROOT / "cmake/arm64-linux-gnu.cmake")
    signature = (str(toolchain), str(args.arm64_prefix), args.zyper_checkpoint, platform.machine(), os.environ.get("CC", ""),
                 os.environ.get("CXX", ""), os.environ.get("CFLAGS", ""), os.environ.get("CXXFLAGS", ""))
    key = sha256(repr(signature).encode() + (toolchain.read_bytes() if toolchain else b"")).hexdigest()[:12]
    common = ["-G", "Ninja", "-DCMAKE_BUILD_TYPE=Release"]
    if toolchain:
        common.append(f"-DCMAKE_TOOLCHAIN_FILE={toolchain}")
    if args.arm64_prefix:
        common.append(f"-DPORT_ARM64_PREFIX={args.arm64_prefix}")
    runtime = args.runtime
    if not runtime:
        target = ROOT / ("build-arm64-" + key)
        run("cmake", "-S", ROOT, "-B", target, *common,
            f"-DPK_ZYPER_CHECKPOINT={'ON' if args.zyper_checkpoint else 'OFF'}")
        run("cmake", "--build", target, "--target", TARGET, "--parallel", args.jobs)
        runtime = target / TARGET
    overlay = args.overlay
    if need_overlay and not overlay:
        target = ROOT / ("build-overlay-" + key)
        env = os.environ.copy()
        if toolchain and args.arm64_prefix:
            prefix = args.arm64_prefix
            env["PKG_CONFIG_LIBDIR"] = ":".join(str(p) for p in
                (prefix / "lib/aarch64-linux-gnu/pkgconfig", prefix / "share/pkgconfig"))
        run("cmake", "-S", deps / "overlay", "-B", target, *common,
            "-DSPO_BUILD_PRELOAD=ON", "-DSPO_BUILD_TESTS=OFF", "-DSPO_BUILD_EXAMPLES=OFF", env=env)
        run("cmake", "--build", target, "--target", "spo_preload", "--parallel", args.jobs, env=env)
        overlay = target / "libspo_preload.so"
    return runtime, overlay

LAUNCH = r"""#!/bin/sh
set -eu
ports=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd -P)
@ROOT@
saves="$root/saves"
cd "$root"
test -x "./@TARGET@" && test -r "./@DISC@" && test -r "./@CFG@" || {
    printf '%s\n' 'Missing locally built game runtime, config or disc. See README.' >&2
    exit 1
}
mkdir -p "$saves" "$root/cache"
@EXTRA@
@CHECKPOINT@
export SDL_AUDIODRIVER="${SDL_AUDIODRIVER:-alsa}" SDL_JOYSTICK_HIDAPI=0
export GCRT_VI=lock MESA_SHADER_CACHE_DIR="$root/cache" XDG_CACHE_HOME="$root/cache"
export COLO_REQUIRE_PHYSICAL_DISPLAY=1 COLO_GX_DONE_FLUSH=1 COLO_ADAPTIVE_DRAW=1 COLO_GAPP_IDLE=1
export STARLET_EARLY_AX_ASYNC=1 GCRT_REVERB=sync
export COLO_AUDIO_BUFFER_MS=240 COLO_AUDIO_PREFILL_MS=120 COLO_AUDIO_DRIFT_FIX=1 COLO_AUDIO_RECOVERY=1
# Byte-identical immutable geometry and shader-plan reuse; no rendering-quality change.
if [ "${PK_RENDER_OPTIMIZATIONS:-1}" = 0 ]; then
    unset COLO_SHADER_ALIAS COLO_GEOMETRY_RELOCATE COLO_STATE_PRELINK_LIST COLO_CPU_PLAN_PRIORITY_LIST
    export COLO_GEOMETRY_TABLE=0 COLO_TEXTURE_DECODE_FAST=0 COLO_ALIAS_STATE_REUSE=0 COLO_GL_NAME_POOL=0 COLO_STATE_PLAN_IDENTITY=0 COLO_NAME_WAIT_EXISTING=0 COLO_NAME_PRE_PRESENT=0 COLO_CPU_PLAN_PREWARM=0
else
    export COLO_SHADER_ALIAS=1 COLO_GEOMETRY_RELOCATE=256
    export COLO_GEOMETRY_TABLE=1 COLO_TEXTURE_DECODE_FAST=1 COLO_ALIAS_STATE_REUSE=1 COLO_GL_NAME_POOL=1 COLO_STATE_PLAN_IDENTITY=1 COLO_NAME_WAIT_EXISTING=1 COLO_NAME_PRE_PRESENT=1
    # Only locally generated cache descriptions, never supplied game data.
    if [ "${PK_LOCAL_SHADER_PREWARM:-0}" = 1 ] && [ -s "$root/cache/programs.list" ]; then
        export COLO_STATE_PRELINK_LIST="$root/cache/programs.list" COLO_STATE_PRELINK_DISK=1 COLO_CPU_PLAN_PREWARM=1
    fi
fi
exec "./@TARGET@" "$root/@DISC@" "$saves" "$root/cache" --draw-rate 30 >"$root/last-run.log" 2>&1
"""

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--disc", type=Path, required=True, help="your USA revision 0 ISO/GCM or RVZ")
    p.add_argument("--output", type=Path, required=True, help="new private staging directory outside repository")
    p.add_argument("--device", choices=["gkd-pixel2", "rg28xx", "generic"], default="gkd-pixel2")
    p.add_argument("--layout", choices=["zyperos", "muos", "paperplane", "portable"])
    p.add_argument("--arm64-prefix", type=Path)
    p.add_argument("--toolchain", type=Path)
    p.add_argument("--jobs", type=int, default=4)
    p.add_argument("--runtime", type=Path, help="optional existing locally built ARM64 runtime")
    p.add_argument("--config", type=Path, help="alternate matching config for --runtime only")
    p.add_argument("--overlay", type=Path, help="optional existing local ARM64 RG28XX preload")
    p.add_argument("--check", action="store_true", help="validate input headers only; no copy/build")
    p.add_argument("--zyper-checkpoint", action="store_true",
                   help="optional experimental ZyperOS save-state build; GKD Pixel 2 only")
    args = p.parse_args()
    for name, value in vars(args).items():
        if isinstance(value, Path):
            setattr(args, name, value.expanduser().resolve())
    output = args.output
    if output.exists() or output == ROOT or ROOT in output.parents or not output.parent.is_dir():
        fail("Use a new output directory outside the repo; create its parent first.")
    if args.zyper_checkpoint:
        if args.device != "gkd-pixel2" or args.layout not in (None, "zyperos"):
            fail("--zyper-checkpoint requires GKD Pixel 2 and ZyperOS layout.")
        if args.runtime or args.overlay:
            fail("--zyper-checkpoint requires building the matching runtime from source.")
    if args.config and not args.runtime:
        fail("--config is for an explicitly supplied --runtime only.")
    cfg = args.config or ROOT / "colosseum.cfg"
    if not cfg.is_file() or not cfg.stat().st_size:
        fail("Missing matching configuration file.")
    if args.jobs < 1:
        fail("--jobs must be positive.")
    if args.toolchain and not args.toolchain.is_file():
        fail("Toolchain file not found.")
    if args.arm64_prefix and not args.arm64_prefix.is_dir():
        fail("ARM64 development prefix not found.")
    disc = validate_disc(args.disc, 0)
    if args.runtime:
        validate_elf(args.runtime)
    if args.overlay:
        if args.device != "rg28xx":
            fail("Only preload the controller overlay on RG28XX.")
        validate_elf(args.overlay, shared=True)
    if args.check:
        print("Input header check complete. Nothing copied, built or downloaded.")
        return
    runtime, overlay = args.runtime, args.overlay
    if not runtime or (args.device == "rg28xx" and not overlay):
        runtime, overlay = build(args, args.device == "rg28xx")
    validate_elf(runtime)
    if overlay:
        validate_elf(overlay, shared=True)
    if shutil.disk_usage(output.parent).free < args.disc.stat().st_size + runtime.stat().st_size + 16*1024*1024:
        fail("Not enough free space for the new stage.")
    layout = args.layout or {"gkd-pixel2":"zyperos", "rg28xx":"muos", "generic":"portable"}[args.device]
    if layout == "muos":
        launches, payloads = output / "ROMS/PORTS", output / "ports"
        root_line = 'root="$ports/../../ports/pk-colosseum"'
    elif layout in ("zyperos", "paperplane"):
        launches = payloads = output / "Roms" / ("Ports" if layout == "zyperos" else "PORTS")
        root_line = 'root="$ports/pk-colosseum"'
    else:
        launches = payloads = output / "Ports"
        root_line = 'root="$ports/pk-colosseum"'
    root_line += '\nroot=$(CDPATH= cd -- "$root" && pwd -P)'
    data = payloads / FOLDER
    data.mkdir(parents=True)
    launches.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(runtime, data / TARGET)
    (data / TARGET).chmod(0o755)
    shutil.copyfile(cfg, data / "colosseum.cfg")
    shutil.copyfile(args.disc, data / disc)
    extra = ""
    if args.device in ("gkd-pixel2", "rg28xx"):
        extra += "\nexport GCRT_PIXEL2=1"
    if args.device == "gkd-pixel2":
        extra += "\nexport SDL_GAMECONTROLLERCONFIG='19000000010000000221000000010000,gkd_pixel2_joypad,a:b0,b:b1,x:b3,y:b2,back:b8,start:b9,leftshoulder:b4,rightshoulder:b5,dpup:b10,dpdown:b11,dpleft:b12,dpright:b13,lefttrigger:b6,righttrigger:b7,-lefty:b10,+lefty:b11,-leftx:b12,+leftx:b13,crc:d243,platform:Linux,'"
    if overlay:
        shutil.copyfile(overlay, data / "controller-overlay.so")
        extra += ('\nexport SPO_CONFIG="$root/overlay.ini" SPO_PORT_NAME="PK Colosseum" SPO_SECOND_SCREEN=off SPO_PK_MENU_FALLBACK=1\n'
                  'export LD_PRELOAD="$root/controller-overlay.so$' + '{LD_PRELOAD:+:$LD_PRELOAD}"')
    if args.zyper_checkpoint:
        checkpoint = r'''# Optional firmware-owned state mode; no changes to firmware or whitelist made here.
[ -n "${ZY_STATE_FDS:-}" ] || {
    printf '%s\n' 'ZyperOS state mode unavailable. Add PK Colosseum.sh to portstates.txt and launch from the shelf, or build the normal variant.' >&2
    exit 2
}
export LD_LIBRARY_PATH="/usr/lib/zyperos/states${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export GCRT_STATE_HEAP_TRIM=1 GCRT_STATE_GX_WORKER=1 GCRT_STATE_GL_WORKER=1 GCRT_STATE_BOUNDED_FINISH=1 GCRT_STATE_FINISH_BOUNDARIES=2 GCRT_STATE_ASYNC_PRESENT=1 GCRT_PRESENT_INLINE=1
'''
    else:
        checkpoint = r'''# Normal port: no firmware checkpoint support.
[ -z "${ZY_STATE_FDS:-}" ] || {
    printf '%s\n' 'This is the normal build. Remove its launcher from portstates.txt or build the optional checkpoint variant.' >&2
    exit 2
}
'''
    launcher = LAUNCH
    for name, value in (("ROOT", root_line), ("TARGET", TARGET), ("DISC", disc),
                        ("CFG", "colosseum.cfg"), ("EXTRA", extra), ("CHECKPOINT", checkpoint)):
        launcher = launcher.replace("@" + name + "@", value)
    path = launches / (TITLE + ".sh")
    path.write_bytes(launcher.encode())
    path.chmod(0o755)
    print(f"Staged {TITLE}: {output}. Copy its contents to the games SD partition root.")
    print("First launch translates your own disc locally. Keep the staged directory, disc, cache and saves private.")

if __name__ == "__main__":
    main()
