# MPC Touchfader A/B (Project Crossfader over MIDI CC)

[![Generator](https://img.shields.io/badge/generator-open-e83657?style=for-the-badge)](https://leirrhea.github.io/mpc-crossfader/)
[![Platforms](https://img.shields.io/badge/MPC%20OS%203.11%2B%20%C2%B7%20MIDI%20controller%20%C2%B7%20MIDI%20CC-2C2C32?style=for-the-badge)](#install-on-the-mpc)
[![CI](https://img.shields.io/github/actions/workflow/status/leirrhea/mpc-crossfader/ci.yml?branch=main&label=tests&style=for-the-badge)](https://github.com/leirrhea/mpc-crossfader/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-2C2C32?style=for-the-badge)](LICENSE)

[**🌐&nbsp;Open generator**](https://leirrhea.github.io/mpc-crossfader/) &nbsp;·&nbsp;
[**⚡&nbsp;Quick start**](#quick-start-dynamic-generator-page) &nbsp;·&nbsp;
[**⌨&nbsp;CLI generator**](#cli-generator) &nbsp;·&nbsp;
[**⚙&nbsp;Install on MPC**](#install-on-the-mpc) &nbsp;·&nbsp;
[**☕&nbsp;Support**](https://buymeacoffee.com/leirrhea)

![MPC Crossfader A/B - generator + Project Crossfader on the MPC](docs/preview.png)

A tiny MPC OS 3.11 controller script that lets you move the MPC's **Project Crossfader
(Q-Link Edit > Crossfader: Crossfader 1, Side A/B)** from any MIDI CC you choose. It is meant for
MPC hardware that has **no physical Touch Strip or Force-style crossfader** (MPC One / One+ and
similar models), where Akai's MIDI Control page still lists a *Touch Strip* row but there is no
physical strip to send it, so the crossfader A/B ("touchfader") cannot normally be moved.

The generated script calls the MPC's Lua API directly:

```lua
mpc.force.crossfader.Move(value / 127.0)   -- 0.0 = all A, 1.0 = all B
```

This works on the MPC One+ (verified on MPC OS 3.11.0.12) as well as other MPC OS 3.11 models,
even though the object lives under `mpc.force`.

## Quick start: dynamic generator page

Open the generator page (GitHub Pages, built from this repository's `main` branch):

**https://leirrhea.github.io/mpc-crossfader/**

Choose:

- **MIDI channel** 1-16
- **CC number** 0-127 (pick one your controller can send; avoid CCs already used by other gear)
- **MPC input port name** exactly as shown in the MPC's **Preferences > MIDI** input list (or in
  `/proc/asound/seq/clients` on the MPC). Examples:
  - `MPC One + MPC Studio Live MIDI Port` (MPC One+ built-in port)
  - `MPC Remote Out` (when using the `mpc-addin-remote` add-in / MPC Virtual Controller)
  - your external USB/BT MIDI controller's port name

Download `mvcTouchfader.lua` and `mvcTouchfader.ini`, then install them (below). The page builds
the files in your browser - nothing is uploaded.

**No add-in is required.** `mpc-addin-remote` is only needed by MPC Virtual Controller; this
script listens directly on your MIDI controller's MPC input port (or the MPC's built-in MIDI
port). Only pick `MPC Remote Out` if you actually use the add-in.

> If the GitHub Pages URL is not live yet, it only needs **Settings > Pages > Source: GitHub
> Actions** once on the repository; the included workflow deploys `docs/` on every push to `main`.
> You can also open `docs/index.html` locally or use the CLI generator.

## CLI generator

```sh
python tools/gen_touchfader.py --channel 1 --cc 20 \
    --port "MPC One + MPC Studio Live MIDI Port" --out ./out
```

Options: `--channel` (1-16, default 1), `--cc` (0-127, default 20), `--port` (required; default
`MPC One + MPC Studio Live MIDI Port`), `--out` (default current folder). It writes
`mvcTouchfader.lua` and `mvcTouchfader.ini`.

## Install on the MPC

1. On the MPC: **Preferences > Enhancements** -> enable **Enable Enhancements** and
   **Unverified Controller Scripts** (MPC OS 3.11+; user scripts are skipped otherwise).
2. Copy `mvcTouchfader.lua` and `mvcTouchfader.ini` into
   `/storage/MPC Documents/Devices/` (the `MPC Documents/Devices` folder on internal storage).
   Over SSH with key login:

   ```sh
   scp mvcTouchfader.lua mvcTouchfader.ini "root@<mpc-ip>:/storage/MPC Documents/Devices/"
   ```

   Or copy them from a USB drive to that folder.
3. Reload controller scripts: toggle **Unverified Controller Scripts** off and on again, or
   restart the MPC. The journal shows `MVC_TOUCHFADER_READY channel=<n> cc=<m>` once loaded.
4. On the MPC open **Q-LINK EDIT > CROSSFADER** (or just use tracks/programs assigned to sides
   A/B) and send CC values from your controller: **0 = all A**, **127 = all B**, linear in
   between.

To uninstall, delete both files from `MPC Documents/Devices` and reload scripts (or restart).

## How the `.ini` and script work

- `mvcTouchfader.ini` binds `input=<your port>` to the Lua script (only one input port is needed;
  the script sends no MIDI so there is no `output` line).
- `mvcTouchfader.lua` calls `AddCCToScript(channel - 1, cc)` in `OnLoad` (Lua MIDI channels are
  zero-based) and in `HandleMIDICC(channel, cc, value)` calls
  `mpc.force.crossfader.Move(value / 127.0)`. It removes the mapping in `OnUnload`.
- Only the selected channel/CC is consumed by the script; all other MIDI passes through to the
  MPC as usual.

## Why this instead of the Touch Strip UI?

MPC OS 3.11's Project Crossfader screen and `mpc.force.crossfader` exist on every model, but a
model without a Touch Strip has no physical control assigned to it, and the **MIDI Control >
Hardware > Touch Strip** mapping only configures MIDI *sent out* by a strip that is not there.
This script connects a MIDI input CC directly to the Lua crossfader API, which is the same call
used by the MPC Virtual Controller app's Q-Link helper.

## Notes and limits

- MPC OS 3.11 or later is required; the Lua API has no getter for the current crossfader
  position, so the script only moves it when your CC arrives (the MPC screen's A/B handle shows
  the result).
- If another controller script on the same input port already maps the same CC, choose a
  different channel/CC. The MPC Virtual Controller app's helper (`mvcQlinks.lua`) uses MIDI
  channel 16, CC 20 on `MPC Remote Out`; another script on that port should use a different CC
  or channel.
- Verified the underlying call and behaviour on an MPC One+ (MPC OS 3.11.0.12): CC values
  0/32/64/96/127 move the Project Crossfader linearly between A and B, and the MPC's on-screen
  crossfader handle follows. The standalone generated script uses the same `AddCCToScript` +
  `mpc.force.crossfader.Move(value / 127.0)` calls as the verified helper.
- No samples, copyrighted data, or code from Akai/Steinberg is included.

## Following the OpenMPC script notes

Before publishing this generator I checked the community notes in
[`open-mpc/mpc-controllers`](https://github.com/open-mpc/mpc-controllers) (maintained by sd88me)
and the new controller-script catalog section in
[`open-mpc/mpc-vst-plugins`](https://github.com/open-mpc/mpc-vst-plugins/blob/main/docs/ADDING_TO_THE_CATALOG.md):

- `.ini` starts with `[info]`, has `device`, `script` and `scriptVersion=1.0`, and **no `checksum`**
  (unsigned source scripts load with **Unverified Controller Scripts** on MPC OS 3.11+).
- The Lua script base name is plain (`mvcTouchfader`), the source is readable, and the script registers
  its CC in `OnLoad` / removes it in `OnUnload`.
- Per COMMUNITY C9, `OnLoad` can run more than once when the port reconnects, so the generated script
  now guards against registering the CC twice.
- The `input=` port must be the name of MPC's own ALSA sequencer client (check
  `/proc/asound/seq/clients` on the MPC, or Preferences > MIDI). On a wrong name the script loads but
  `OnLoad` never fires; the generator's port field is exactly this name.
- `mpc.force.crossfader.Move` is listed under the Force API in the notes; our live test on an MPC
  One+ (MPC OS 3.11.0.12) confirms the object exists there too and moves the Project Crossfader
  linearly with normalised 0.0-1.0 values. The Project Crossfader page's title (`Crossfader 1`) and
  the A/B assignment work the same.
- The catalog's new `catalog/controllers.json` entries are fixed controller packages (one `.ini` +
  `.lua` folder, a zip on a GitHub release, a real-device test report). This generator deliberately
  produces **per-user** files (channel/CC/input port), so it is a utility rather than a fixed
  controller listing; the generated files follow the same package rules and can be zipped into a
  controller folder with `tools/package_controller.py` once a port and CC are chosen.

## Repository layout

```
template/mvcTouchfader.lua.tmpl   Lua template (placeholders @@CHANNEL0@@, @@CHANNEL1@@, @@CC@@)
template/mvcTouchfader.ini.tmpl   INI template (placeholder @@PORT@@)
template/page.html                generator page shell (templates are embedded by build_page.py)
docs/index.html                   generated dynamic generator page (GitHub Pages)
tools/gen_touchfader.py           CLI generator / template renderer
tools/build_page.py               rebuilds docs/index.html (use --check in tests)
tests/test_touchfader.py          offline tests
.github/workflows/pages.yml       deploy docs/ to GitHub Pages
```

## License

MIT - see [LICENSE](LICENSE). Not affiliated with or endorsed by Akai Professional / inMusic.
