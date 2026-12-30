#!/usr/bin/env python3
"""Fetch pinned source only, apply public port changes, and verify reproducible inputs."""
from pathlib import Path
from hashlib import sha256
import argparse
import json
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[1]
DEPS = ROOT / "deps"
PINS = json.loads((ROOT / "dependencies.json").read_text())
CHECKOUTS = {
    "gekko": DEPS / "gekko",
    "starlet": DEPS / "starlet",
    "overlay": DEPS / "overlay",
    "zstd": DEPS / "starlet/third_party/zstd",
}
URLS = {
    "gekko": "https://github.com/Producdevity/gekko-recomp.git",
    "starlet": "https://github.com/Producdevity/starlet.git",
    "overlay": "https://github.com/Producdevity/sbc-port-overlay.git",
}
STAMP = DEPS / "source-lock.json"

def git(directory, *args):
    return subprocess.check_output(["git", "-C", str(directory), *args])

def run(*args, cwd=ROOT, input=None):
    subprocess.run([str(x) for x in args], cwd=cwd, input=input, check=True)

def apply(directory, path):
    data = path.read_bytes().replace(b"\r\n", b"\n")
    run("git", "apply", "--check", "-", cwd=directory, input=data)
    run("git", "apply", "-", cwd=directory, input=data)

def state():
    result = {}
    for name, directory in CHECKOUTS.items():
        revision = git(directory, "rev-parse", "HEAD").decode().strip()
        if revision != PINS[name]:
            raise SystemExit(f"{name}: expected {PINS[name]}, got {revision}")
        diff = git(directory, "diff", "--binary", "HEAD", "--ignore-submodules=all")
        extra = {}
        for name_of_file in git(directory, "ls-files", "--others", "--exclude-standard", "-z").decode().split("\0"):
            if name_of_file:
                extra[name_of_file] = sha256((directory / name_of_file).read_bytes()).hexdigest()
        result[name] = {"revision": revision, "diff": sha256(diff).hexdigest(), "extra": extra}
    paths = list((ROOT / "patches").rglob("*"))
    paths += list((ROOT / "research/rg28xx-controller-overlay").glob("*.patch"))
    paths.append(ROOT / "dependencies.json")
    result["port_inputs"] = {
        str(p.relative_to(ROOT)): sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        for p in sorted(paths) if p.is_file()
    }
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true")
    parser.add_argument("--variant", choices=("normal", "zyper-checkpoint"), default="normal")
    args = parser.parse_args()
    global DEPS, CHECKOUTS, STAMP
    DEPS = ROOT / ("deps-zyper-checkpoint" if args.variant == "zyper-checkpoint" else "deps")
    CHECKOUTS = {"gekko": DEPS / "gekko", "starlet": DEPS / "starlet",
                 "overlay": DEPS / "overlay", "zstd": DEPS / "starlet/third_party/zstd"}
    STAMP = DEPS / "source-lock.json"
    if args.verify:
        if not STAMP.is_file() or json.loads(STAMP.read_text()) != state():
            raise SystemExit("Prepared dependencies differ from the pinned source. Use a fresh checkout.")
        print("Pinned sources and exact applied patches verified.")
        return
    if DEPS.exists():
        raise SystemExit(f"{DEPS.name}/ already exists. Use --verify or a fresh checkout rather than overwriting source.")
    DEPS.mkdir()
    for name, url in URLS.items():
        directory = CHECKOUTS[name]
        run("git", "clone", url, directory)
        run("git", "checkout", "--detach", PINS[name], cwd=directory)
    run("git", "submodule", "update", "--init", "--recursive", cwd=CHECKOUTS["starlet"])
    for name in ("gekko", "starlet"):
        apply(CHECKOUTS[name], ROOT / "patches" / f"{name}-port.patch")
        apply(CHECKOUTS[name], ROOT / "patches" / f"{name}-gameplay.patch")
        apply(CHECKOUTS[name], ROOT / "patches" / f"{name}-current-performance.patch")
        if args.variant == "zyper-checkpoint":
            apply(CHECKOUTS[name], ROOT / "patches" / f"{name}-zyper-checkpoint.patch")
        extra = ROOT / "patches/extra" / name
        if extra.is_dir():
            shutil.copytree(extra, CHECKOUTS[name], dirs_exist_ok=True)
    for name in ("spo-button-remap-quit-dpad.patch", "spo-pk-menu-fallback.patch"):
        apply(CHECKOUTS["overlay"], ROOT / "research/rg28xx-controller-overlay" / name)
    STAMP.write_text(json.dumps(state(), sort_keys=True, indent=2) + "\n")
    print(f"Pinned source dependencies prepared: {args.variant}.")

if __name__ == "__main__":
    main()
