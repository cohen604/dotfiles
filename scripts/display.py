"""Check the ultrawide's current mode without changing the display."""

import json
import math
import shutil
import subprocess


def check_display(monitors):
    for monitor in monitors:
        modes = [mode for mode in monitor["availableModes"] if mode.startswith("3440x1440@")]
        if not modes:
            continue

        width, height = monitor["width"], monitor["height"]
        rate = monitor["refreshRate"]
        pixel_format = monitor["currentFormat"]
        print(f'{monitor["name"]}  {width}x{height}@{rate:.2f}Hz  {pixel_format}')
        vrr_capable = monitor.get("hardwareDetails", {}).get("vrrCapable")
        if monitor.get("vrr"):
            print("VRR is active.")
        elif vrr_capable:
            print("VRR is available and currently inactive.")
        elif vrr_capable is False:
            print("Hyprland reports VRR unavailable. Check Adaptive-Sync on the monitor.")

        # Hyprland rounds availableModes to two decimals but reports a more precise live rate.
        fastest = max(float(mode.split("@")[1].removesuffix("Hz")) for mode in modes)
        if (
            (width, height) == (3440, 1440)
            and math.isclose(rate, fastest, abs_tol=0.01)
            and pixel_format in ("XRGB2101010", "XBGR2101010")
        ):
            print("Hyprland is using the fastest advertised 3440x1440 mode with a 10-bit format.")
            return True

        print(f"Expected 3440x1440@{fastest:.2f}Hz with a 10-bit format.")
        print("Advertised modes:", *modes)
        return False

    print("No active display advertises 3440x1440.")
    return False


if __name__ == "__main__":
    if not shutil.which("hyprctl"):
        raise SystemExit("Run this inside the CachyOS Hyprland session.")
    try:
        monitors = subprocess.check_output(["hyprctl", "-j", "monitors"], text=True)
        if not check_display(json.loads(monitors)):
            raise SystemExit(1)
    except (subprocess.CalledProcessError, json.JSONDecodeError):
        raise SystemExit("Could not read the active Hyprland displays.") from None
