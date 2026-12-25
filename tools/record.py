"""Records and pictures the drawings of a theme, with Microsoft Edge and `stage.html`. `build.py` calls it.

What comes out of a recording is JSON as the app's src/ui/scene.rs reads it.
"""
import html, subprocess, sys, tempfile
from pathlib import Path

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"


def edge(theme, folder, query, *more):
    """Opens the stage with the theme on it, and gives back what Edge prints."""
    look = (theme / "look.json").read_text("utf8")
    js = (theme / "draw.js").read_text("utf8") + f"\nTHEMES.at(-1).id='it';THEMES.at(-1).colors={look};"
    page = Path(folder) / "page.html"
    page.write_text((Path(__file__).parent / "stage.html").read_text("utf8").replace("<!--SCENES-->", f"<script>\n{js}\n</script>"), "utf8")
    run = [EDGE, "--headless=new", "--disable-gpu", "--disable-extensions", f"--user-data-dir={folder}/profile", "--hide-scrollbars", "--enable-logging=stderr", *more, page.as_uri() + "?id=it&" + query]
    r = subprocess.run(run, capture_output=True, timeout=900)
    for line in r.stderr.decode("utf8", "replace").splitlines():
        if ":CONSOLE" in line and "chrome-extension" not in line:
            print(line)
    return r.stdout.decode("utf8", "replace")


def record(theme):
    """The drawings as JSON text."""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        out = edge(theme, d, "record", "--virtual-time-budget=1000000", "--dump-dom")
    if "RECORDING" not in out:
        sys.exit(f"{theme.name}: " + html.unescape(out[out.rfind("FAILED"):][:600]))
    return html.unescape(out.split("<pre>RECORDING")[1].split("END</pre>")[0])


def picture(theme, to, wide):
    """The window, so wide and high, with the floating one over it if that is drawn, as a JPEG of 640 x 640."""
    from PIL import Image
    query = f"size={wide}x{wide}&t=.6"
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        # What went wrong takes the place of the drawing on the page.
        out = edge(theme, d, query, "--virtual-time-budget=2000", "--dump-dom")
        if "</svg>" not in out:
            sys.exit(f"{theme.name}: no picture. " + html.unescape(out[out.rfind("FAILED:"):][:600]))
        shot = Path(d) / "shot.png"
        edge(theme, d, query, f"--window-size={wide},{wide}", f"--force-device-scale-factor={1280 / wide}", f"--screenshot={shot}", "--virtual-time-budget=2000")
        with Image.open(shot) as i:
            i.convert("RGB").resize((640, 640), Image.LANCZOS).save(to, quality=82)
