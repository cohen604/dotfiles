#!/usr/bin/env python3
"""Manage macOS and CachyOS package groups and configuration links."""

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLATFORMS = ("macos", "cachyos")


def host():
    if sys.platform == "darwin":
        return "macos"
    if sys.platform == "linux" and platform.freedesktop_os_release()["ID"] == "cachyos":
        return "cachyos"
    raise SystemExit("Installation and linking require macOS or CachyOS.")


def load_profile(name):
    path = ROOT / "profiles" / f"{name}.json"
    return json.loads(path.read_text())


def unique(names):
    return list(dict.fromkeys(names))


def resolve(target, requested):
    shared = load_profile("shared")
    local = load_profile(target)
    groups = unique(requested or shared["default"] + local["default"])

    available = shared["groups"].keys() | local["groups"].keys()
    unknown = sorted(set(groups) - available)
    if unknown:
        raise SystemExit(f"Unknown {target} group(s): {', '.join(unknown)}")

    items = defaultdict(list)
    for profile in (shared, local):
        for group in groups:
            entries = profile["groups"].get(group, {})
            for kind, names in entries.items():
                items[kind].extend(names)

    return groups, {kind: unique(names) for kind, names in items.items()}


def brew_bundle(groups, *args):
    env = os.environ.copy()
    env["HOMEBREW_DOTFILES_GROUPS"] = " ".join(groups)
    command = ["brew", "bundle", *args, "--file", ROOT / "Brewfile"]
    return subprocess.run(command, env=env).returncode


def in_pacman_repo(package):
    result = subprocess.run(["pacman", "-Si", package], capture_output=True)
    return result.returncode == 0


def install_linux(items):
    packages = list(items.get("packages", []))
    aur = []
    for package in items.get("aur", []):
        if in_pacman_repo(package):
            packages.append(package)
        else:
            aur.append(package)

    if aur and not shutil.which("paru"):
        raise SystemExit(f"Install paru to review AUR packages: {' '.join(aur)}")

    if packages:
        subprocess.run(["sudo", "pacman", "-S", "--needed", *packages], check=True)
    if aur:
        subprocess.run(["paru", "-S", "--needed", *aur], check=True)


def stow(packages, *, dry_run):
    if not packages:
        print("No Stow packages in the selected groups.")
        return

    command = ["stow", "--no-folding", "-d", ROOT, "-t", Path.home()]
    if dry_run:
        command.extend(["--simulate", "--verbose"])
    subprocess.run([*command, *packages], check=True)


def check_links(packages):
    ready = True
    for package in packages:
        folder = ROOT / package
        if not folder.is_dir():
            raise SystemExit(f"Missing Stow package: {package}")
        for source in folder.rglob("*"):
            if source.name in {".gitignore", ".DS_Store"} or not source.is_file():
                continue
            target = Path.home() / source.relative_to(folder)
            if target.resolve() != source.resolve():
                print(f"{package}: check {target}")
                ready = False
                break
    return ready


def doctor(target, groups, items):
    if target == "macos":
        print("Checking Homebrew-managed packages", flush=True)
        missing = brew_bundle(groups, "check", "--no-upgrade", "--verbose")
    else:
        packages = items.get("packages", []) + items.get("aur", [])
        missing = False
        if packages:
            print("Checking for missing pacman packages", flush=True)
            missing = subprocess.run(["pacman", "-T", *packages]).returncode

    links_ready = check_links(items.get("stow", []))
    if missing or not links_ready:
        raise SystemExit(1)
    print("Selected packages and links are in place.")


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = ["plan", "check-stow", "install", "stow", "bootstrap", "doctor"]
    parser.add_argument("action", choices=actions)
    parser.add_argument("--profile", choices=PLATFORMS, help="Preview another platform")
    parser.add_argument("groups", nargs="*", help="Omit to use the profile defaults")
    args = parser.parse_intermixed_args()
    if args.profile and args.action not in ("plan", "check-stow"):
        parser.error("--profile is for previews only")
    return args


def main():
    args = parse_args()
    target = args.profile or host()
    groups, items = resolve(target, args.groups)

    if args.action == "plan":
        print(f"{target}: {' '.join(groups)}")
        for kind, names in items.items():
            print(f"  {kind}: {' '.join(names)}")
        return
    if args.action == "doctor":
        doctor(target, groups, items)
        return

    links = items.get("stow", [])
    if args.action == "bootstrap" and links:
        if shutil.which("stow"):
            stow(links, dry_run=True)
        elif "stow" not in items.get("packages", []):
            raise SystemExit("Include the core group to install GNU Stow.")

    if args.action in ("install", "bootstrap"):
        if target == "macos":
            result = brew_bundle(groups)
            if result:
                raise SystemExit(result)
        else:
            install_linux(items)

    if args.action in ("check-stow", "stow", "bootstrap"):
        stow(links, dry_run=args.action == "check-stow")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)
    except OSError as exc:
        sys.exit(str(exc))
