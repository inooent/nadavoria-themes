"""Writes and pictures pixel art. `train.py` and `wayang.py` draw it, `build.py` calls `picture`.

A .px is 16 colours of 4 bytes (RGBA), then two pixels to a byte, the left one high.
"""
import json, sys
from pathlib import Path

THEMES = Path(__file__).parent.parent / "themes"


def save(theme, name, palette, px):
    """`px` is a list of rows of colour numbers."""
    out = bytearray()
    for i in range(16):
        h = palette[i] if i < len(palette) else "00000000"
        out += bytes.fromhex(h if len(h) == 8 else h + "ff")
    flat = [c for r in px for c in r]
    out += bytes(a << 4 | b for a, b in zip(flat[::2], flat[1::2]))
    file = THEMES / theme / f"{name}.px"
    file.write_bytes(out)
    if len(sys.argv) > 1:
        im = load(file, len(px[0]))
        im.resize((im.width * 4, im.height * 4), 0).save(Path(sys.argv[1]) / f"{theme}-{name}.png")


def load(file, wide):
    from PIL import Image
    data = file.read_bytes()
    numbers = [n for b in data[64:] for n in (b >> 4, b & 15)]
    im = Image.new("RGBA", (wide, len(numbers) // wide))
    im.putdata([tuple(data[n * 4:n * 4 + 4]) for n in numbers])
    return im


def picture(theme, to):
    """The middle of the scene over a piece of the player, on whose edge the walker nears its goal, as a JPEG of 640 x 640."""
    from PIL import Image
    read = lambda f: json.loads((theme / f).read_text("utf8"))
    art, look = read("pixel.json"), read("look.json")
    fine, walker = art["fine"], art["walker"]
    k = 4 // fine
    # Of a picture `wide` art pixels across, the part (x, y, w, h), put at (left, top) of the square.
    def put(im, box, left, top, k=k):
        x, y, w, h = box
        part = im.crop((x, y, x + w, y + h)).resize((w * k, h * k), 0)
        out.paste(part, (left, top), part)
    out = Image.new("RGB", (640, 640), look["surface"])
    scene, sprites = load(theme / "scene.px", 320 * fine), load(theme / "sprites.px", 320 * fine)
    low = 720 - 640  # so much of the sky is cut off
    put(scene, (80 * fine, low // k, 160 * fine, 180 * fine - low // k), 0, 0)
    if (theme / "passing.px").exists():
        city = load(theme / "passing.px", 320)
        put(city, (80, 0, 160, city.height), 0, art["passing_y"] * 4 - low, 4)
    edge = 548
    out.paste(look["surface"], (0, edge + 16, 640, 640))
    put(sprites, (0, 12 * fine, 160 * fine, 8 * fine), 0, edge)
    put(sprites, (0, 0, walker * fine, 12 * fine), 300 - walker * 4, edge - 48)
    put(sprites, (3 * walker * fine, 0, 12 * fine, 12 * fine), 540, edge - 48)
    out.save(to, quality=82)
