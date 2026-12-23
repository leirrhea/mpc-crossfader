#!/usr/bin/env python3
"""Build docs/index.html (the dynamic GitHub Pages generator) from template/page.html and the
Lua/INI templates. Run with --check to verify docs/index.html is up to date."""
import argparse
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent


def build():
    page = (ROOT / "template" / "page.html").read_text(encoding="utf-8")
    lua = (ROOT / "template" / "mvcTouchfader.lua.tmpl").read_text(encoding="utf-8")
    ini = (ROOT / "template" / "mvcTouchfader.ini.tmpl").read_text(encoding="utf-8")
    if "<!--LUA_TEMPLATE-->" not in page or "<!--INI_TEMPLATE-->" not in page:
        raise RuntimeError("template/page.html is missing template placeholders")
    return (page.replace("<!--LUA_TEMPLATE-->", lua)
                .replace("<!--INI_TEMPLATE-->", ini))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="only check that docs/index.html is current")
    args = ap.parse_args(argv)
    out = ROOT / "docs" / "index.html"
    html = build()
    if args.check:
        current = out.read_text(encoding="utf-8") if out.exists() else ""
        if current != html:
            print("docs/index.html is out of date; run tools/build_page.py", file=sys.stderr)
            return 1
        print("docs/index.html is up to date")
        return 0
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8", newline="\n")
    print("Wrote %s" % out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
