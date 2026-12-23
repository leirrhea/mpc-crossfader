#!/usr/bin/env python3
"""Generate mvcTouchfader.lua and mvcTouchfader.ini for a chosen MIDI channel/CC/input port.

The generated controller script runs on MPC OS 3.11+ (Unverified Controller Scripts) and moves
the Project Crossfader (Q-Link Edit > Crossfader: Crossfader 1, A/B) with
mpc.force.crossfader.Move(value / 127.0). This lets hardware without a physical Touch Strip or
Force crossfader (MPC One / One+ etc.) move the A/B crossfader from any MIDI CC you choose.
"""
import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def validate_channel(channel):
    if not isinstance(channel, int) or isinstance(channel, bool) or not (1 <= channel <= 16):
        raise ValueError("MIDI channel must be 1-16")
    return channel


def validate_cc(cc):
    if not isinstance(cc, int) or isinstance(cc, bool) or not (0 <= cc <= 127):
        raise ValueError("CC number must be 0-127")
    return cc


def validate_port(port):
    port = str(port or "").strip()
    if not port:
        raise ValueError("input port name is required")
    if "," in port:
        raise ValueError("input port name cannot contain a comma")
    if "\n" in port or "\r" in port:
        raise ValueError("input port name cannot contain a line break")
    return port


def generate_lua(channel, cc):
    validate_channel(channel)
    validate_cc(cc)
    text = (ROOT / "template" / "mvcTouchfader.lua.tmpl").read_text(encoding="utf-8")
    return (text.replace("@@CHANNEL0@@", str(channel - 1))
                .replace("@@CHANNEL1@@", str(channel))
                .replace("@@CC@@", str(cc)))


def generate_ini(port):
    port = validate_port(port)
    text = (ROOT / "template" / "mvcTouchfader.ini.tmpl").read_text(encoding="utf-8")
    return text.replace("@@PORT@@", port)


def write_files(out_dir, channel, cc, port):
    out = pathlib.Path(out_dir or ".")
    out.mkdir(parents=True, exist_ok=True)
    lua_path = out / "mvcTouchfader.lua"
    ini_path = out / "mvcTouchfader.ini"
    lua_path.write_text(generate_lua(channel, cc), encoding="utf-8", newline="\n")
    ini_path.write_text(generate_ini(port), encoding="utf-8", newline="\n")
    return lua_path, ini_path


def main(argv=None):
    ap = argparse.ArgumentParser(
        description="Generate mvcTouchfader.lua + mvcTouchfader.ini for an MPC Project Crossfader "
                    "(touchfader A/B) CC mapping.")
    ap.add_argument("--channel", type=int, default=1, help="MIDI channel 1-16 (default 1)")
    ap.add_argument("--cc", type=int, default=20, help="MIDI CC number 0-127 (default 20)")
    ap.add_argument("--port", default="MPC One + MPC Studio Live MIDI Port",
                    help="MPC MIDI input port name the controller sends to "
                         "(default: MPC One + MPC Studio Live MIDI Port; use "
                         "'MPC Remote Out' with mpc-addin-remote, or your controller's port)")
    ap.add_argument("--out", default=".", help="output folder (default: current folder)")
    args = ap.parse_args(argv)
    try:
        lua_path, ini_path = write_files(args.out, args.channel, args.cc, args.port)
    except ValueError as e:
        ap.error(str(e))
        return 2
    print("Wrote %s" % lua_path)
    print("Wrote %s" % ini_path)
    print()
    print("Copy both files to '/storage/MPC Documents/Devices/' on the MPC (MPC OS 3.11+), enable")
    print("Preferences > Enhancements > Enable Enhancements and Unverified Controller Scripts,")
    print("then toggle that enhancement off/on (or restart the MPC) to load the script.")
    print("Send CC %d on MIDI channel %d: 0 = all A, 127 = all B." % (args.cc, args.channel))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
