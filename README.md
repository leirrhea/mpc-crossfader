# MPC Touchfader A/B (Project Crossfader over MIDI CC)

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

**https://leirrhea.github.io/mpc-touchfader/**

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
