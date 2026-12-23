#!/usr/bin/env python3
"""Offline tests for the touchfader generator templates, CLI and generated Pages page."""
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import build_page  # noqa: E402
import gen_touchfader  # noqa: E402


class TouchfaderGeneratorTests(unittest.TestCase):
    def test_lua_template_substitution(self):
        lua = gen_touchfader.generate_lua(3, 74)
        self.assertIn("local MIDI_CHANNEL = 2 -- zero-based: MIDI channel 3", lua)
        self.assertIn("local MIDI_CC = 74", lua)
        self.assertIn("mvcTouchfader.mappings.script.AddCCToScript(MIDI_CHANNEL, MIDI_CC)", lua)
        self.assertIn("RemoveCCToScript(MIDI_CHANNEL, MIDI_CC)", lua)
        self.assertIn("mpc.force.crossfader.Move(value / 127.0)", lua)
        self.assertIn("function mvcTouchfader.HandleMIDICC(channel, cc, value)", lua)
        self.assertIn("local mapped = false", lua)
        self.assertIn("if mapped then", lua)
        self.assertNotIn("@@", lua)

    def test_ini_template_substitution(self):
        ini = gen_touchfader.generate_ini("MPC One + MPC Studio Live MIDI Port")
        self.assertIn("input=MPC One + MPC Studio Live MIDI Port", ini)
        self.assertIn("script=mvcTouchfader.lua", ini)
        self.assertIn("scriptVersion=1.0", ini)
        self.assertNotIn("output=", ini)
        self.assertNotIn("@@", ini)

    def test_validation(self):
        for ch in (0, 17, -1):
            with self.assertRaises(ValueError):
                gen_touchfader.generate_lua(ch, 20)
        for cc in (-1, 128, 200):
            with self.assertRaises(ValueError):
                gen_touchfader.generate_lua(1, cc)
        for port in ("", "   ", "Bad, Port", "Line\nBreak"):
            with self.assertRaises(ValueError):
                gen_touchfader.generate_ini(port)

    def test_cli_writes_both_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            r = subprocess.run(
                [sys.executable, str(ROOT / "tools" / "gen_touchfader.py"),
                 "--channel", "16", "--cc", "20", "--port", "MPC Remote Out", "--out", tmp],
                capture_output=True, text=True)
            self.assertEqual(r.returncode, 0, r.stderr)
            lua = (pathlib.Path(tmp) / "mvcTouchfader.lua").read_text(encoding="utf-8")
            ini = (pathlib.Path(tmp) / "mvcTouchfader.ini").read_text(encoding="utf-8")
            self.assertIn("local MIDI_CHANNEL = 15 -- zero-based: MIDI channel 16", lua)
            self.assertIn("local MIDI_CC = 20", lua)
            self.assertIn("input=MPC Remote Out", ini)
            self.assertIn("CC 20 on MIDI channel 16", r.stdout)

    def test_pages_builder_and_embedded_templates(self):
        html = build_page.build()
        self.assertEqual(html, (ROOT / "docs" / "index.html").read_text(encoding="utf-8"))
        self.assertIn('id="lua-template"', html)
        self.assertIn('id="ini-template"', html)
        self.assertIn("@@CHANNEL0@@", html)
        self.assertIn("@@CHANNEL1@@", html)
        self.assertIn("@@CC@@", html)
        self.assertIn("@@PORT@@", html)
        self.assertIn("mpc.force.crossfader.Move(value / 127.0)", html)
        self.assertIn("mvcTouchfader.ini", html)
        self.assertIn("MPC Remote Out", html)
        self.assertIn('rel="icon" href="favicon.ico"', html)
        self.assertIn('rel="icon" type="image/png" href="icon.png"', html)
        self.assertIn('class="logo" src="icon.png"', html)
        self.assertTrue((ROOT / "docs" / "favicon.ico").is_file())
        self.assertTrue((ROOT / "docs" / "icon.png").is_file())
        self.assertIn("github-pages", (ROOT / ".github" / "workflows" / "pages.yml").read_text(
            encoding="utf-8").lower())


if __name__ == "__main__":
    unittest.main()
