"""Builds themes: `python tools/build.py [id ...]`, or all of them without an id.

From `themes/<id>/` it writes `out/<id>.theme` and `out/<id>.jpg`, then has the app check the themes:
set NADAVORIA_EXE to a nadavoria.exe that knows `--check-theme`. Needs Microsoft Edge and Pillow.

A theme is `about.txt` (its name, and a line about it), `look.json`, and either `draw.js` or pixel art:
`scene.px`, `sprites.px`, perhaps `passing.px`, and `pixel.json` with what these do not say, which is
the rest of `PixelArt` in the app's src/pack.rs. It ends with an error if anything is missing or wrong.
"""
import json, os, subprocess, sys, tempfile, zlib
from pathlib import Path

from record import picture, record

ROOT = Path(__file__).parent.parent
OUT = ROOT / "out"


def title(folder):
    return folder.joinpath("about.txt").read_text("utf8").splitlines()[0]


def pack(folder):
    read = lambda f: json.loads((folder / f).read_text("utf8"))
    theme = {"format": 1, "id": folder.name, "name": title(folder), "heavy": False, "look": read("look.json")}
    if (folder / "draw.js").exists():
        theme["drawn"] = json.loads(record(folder))
        theme["heavy"] = "scene" in theme["drawn"]
    else:
        px = {k: folder / f"{k}.px" for k in ("scene", "sprites", "passing")}
        theme["pixel"] = read("pixel.json") | {k: p.read_bytes().hex() for k, p in px.items() if k != "passing" or p.exists()}
    return theme


def check(exe, files):
    """Prints what the app says of the themes by name, and whether all are fine."""
    # An older app knows no `--check-theme` and opens its window: with a folder of its own, and not for long.
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        try:
            r = subprocess.run([exe, "--check-theme", *files.values()], capture_output=True, timeout=30, env=os.environ | {"NADA_DATA": d})
        except subprocess.TimeoutExpired:
            print(f"{exe} did not answer. Does it know --check-theme?")
            return False
    said = r.stdout.decode("utf8", "replace")
    print(said + r.stderr.decode("utf8", "replace"), end="")
    silent = [n for n in files if not any(l.startswith(f"{n}: ") for l in said.splitlines())]
    if silent:
        print(f"{exe} said nothing of {', '.join(silent)}. Does it know --check-theme?")
    return r.returncode == 0 and not silent


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf8")
    exe = os.environ.get("NADAVORIA_EXE") or sys.exit("Set NADAVORIA_EXE to the program that checks the themes.")
    # The app names a theme by its title, so two of the same could not be told apart. All are looked at, built now or not.
    titles = {}
    for folder in sorted((ROOT / "themes").iterdir()):
        other = titles.setdefault(title(folder), folder)
        if other != folder:
            sys.exit(f"{other} and {folder} are both called {title(folder)}.")
    ids = list(dict.fromkeys(sys.argv[1:])) or sorted(p.name for p in (ROOT / "themes").iterdir())
    OUT.mkdir(exist_ok=True)
    for id in ids:
        for kind in ("theme", "jpg"):
            (OUT / f"{id}.{kind}").unlink(missing_ok=True)
    files, bare = {}, []
    for id in ids:
        folder, file = ROOT / "themes" / id, OUT / f"{id}.theme"
        theme = pack(folder)
        file.write_bytes(zlib.compress(json.dumps(theme, ensure_ascii=False, separators=(",", ":")).encode(), 9))
        print(f"{file}: {file.stat().st_size / 1024:.1f} KB")
        files[theme["name"]] = file
        if "drawn" in theme:
            # A scene has no room beside the page in a smaller window.
            picture(folder, OUT / f"{id}.jpg", 1100 if theme["heavy"] else 800)
        else:
            bare.append(id)
    fine = check(exe, files)
    if bare:
        print(f"No shop picture of {', '.join(bare)}: nothing here pictures pixel art yet.")
    sys.exit(0 if fine and not bare else 1)
