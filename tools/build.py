"""Builds themes: `python tools/build.py [id ...]`, or all of them without an id.

From `themes/<id>/` it writes `out/<id>.theme` and `out/<id>.jpg`, then has the app check the themes:
set NADAVORIA_EXE to a nadavoria.exe that knows `--check-theme`. Needs Microsoft Edge and Pillow.

A theme is `about.txt` (its name, and a line about it), `look.json`, and either `draw.js` or the
pictures of pixel art: `scene.px`, `sprites.px` and perhaps `passing.px`.
"""
import json, os, subprocess, sys, zlib
from pathlib import Path

from record import picture, record

ROOT = Path(__file__).parent.parent
OUT = ROOT / "out"
# What the pictures of pixel-art themes do not say; see `PixelArt` in the app's src/pack.rs.
PIXEL = {
    "train": {"passing_y": 74, "walker": 36, "goal": True, "fine": 1,
              "lights": [[30, 119], [92, 119], [126, 134], [150, 121], [204, 119], [276, 120]]},
    "wayang": {"walker": 12, "goal": True, "fine": 2},
}


def pack(folder):
    name = folder.joinpath("about.txt").read_text("utf8").splitlines()[0]
    theme = {"format": 1, "id": folder.name, "name": name, "heavy": False, "look": json.loads((folder / "look.json").read_text("utf8"))}
    if (folder / "draw.js").exists():
        theme["drawn"] = json.loads(record(folder))
        theme["heavy"] = "scene" in theme["drawn"]
    else:
        px = {k: folder / f"{k}.px" for k in ("scene", "sprites", "passing")}
        theme["pixel"] = PIXEL[folder.name] | {k: p.read_bytes().hex() for k, p in px.items() if k != "passing" or p.exists()}
    return theme["heavy"], zlib.compress(json.dumps(theme, ensure_ascii=False, separators=(",", ":")).encode(), 9)


if __name__ == "__main__":
    exe = os.environ.get("NADAVORIA_EXE") or sys.exit("Set NADAVORIA_EXE to the program that checks the themes.")
    OUT.mkdir(exist_ok=True)
    files = []
    for id in sys.argv[1:] or sorted(p.name for p in (ROOT / "themes").iterdir()):
        files.append(OUT / f"{id}.theme")
        heavy, packed = pack(ROOT / "themes" / id)
        files[-1].write_bytes(packed)
        print(f"{files[-1]}: {files[-1].stat().st_size / 1024:.1f} KB")
        # shortcut: pixel art gets no picture yet, until the first such theme moves here.
        if (ROOT / "themes" / id / "draw.js").exists():
            # A scene has no room beside the page in a smaller window.
            picture(ROOT / "themes" / id, OUT / f"{id}.jpg", 1100 if heavy else 800)
    # A program with a window prints into a pipe only.
    check = subprocess.run([exe, "--check-theme", *files], capture_output=True)
    print(check.stdout.decode("utf8", "replace"), end="")
    sys.exit(check.returncode)
