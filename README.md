# Themes for Nadavoria

Themes for [Nadavoria](https://github.com/stakova/nadavoria), a music player for Windows. They are for versions of the
app that get their themes from Settings.

A **light** theme dresses the player, the page and the floating lyrics, and stands still but for the progress line. It
costs next to nothing. The two in pixel art, Last Train and Wayang, are as light, but they move, and they leave the
floating lyrics plain. A **heavy** one also has a scene beside the page that changes with the song, and needs more of the
processor.

## Light

| | | |
|:-:|:-:|:-:|
| ![](pictures/batik-light.jpg)<br>Batik Tulis Light | ![](pictures/blueprint-light.jpg)<br>Blueprint Light | ![](pictures/atlas-light.jpg)<br>Night Atlas Light |
| ![](pictures/papercut-light.jpg)<br>Papercut Light | ![](pictures/terrarium-light.jpg)<br>Terrarium Light | |
| ![](pictures/train.jpg)<br>Last Train | ![](pictures/wayang.jpg)<br>Wayang | |

## Heavy

| | | |
|:-:|:-:|:-:|
| ![](pictures/batik.jpg)<br>Batik Tulis | ![](pictures/blueprint.jpg)<br>Blueprint | ![](pictures/atlas.jpg)<br>Night Atlas |
| ![](pictures/papercut.jpg)<br>Papercut | ![](pictures/terrarium.jpg)<br>Terrarium | |

## Make one

You need Python with Pillow, Microsoft Edge, and a `nadavoria.exe` that knows `--check-theme`.

1. Copy `themes/papercut-light/` to `themes/<id>/`. An id has up to 40 of `a-z`, `0-9` and `-`.
2. Write the name and one sentence into `about.txt`, colours and fonts into `look.json`, and draw in `draw.js`.
3. Build it. This writes `out/<id>.theme` and a picture, `out/<id>.jpg`, and has the app check the theme:

   ```bash
   NADAVORIA_EXE="<path to>/nadavoria.exe" python tools/build.py <id>
   ```

4. Copy the `.theme` file to `%APPDATA%\Nadavoria\themes\installed\`, start the app, and choose it in Settings.

Without an id, `build.py` builds all themes and lists them in `out/index.json`.

### What to draw

`draw.js` adds an object to `THEMES`. Its functions get an SVG group `g` and draw into it with `el(name, attributes, parent)`:

| | Size | Where |
|---|---|---|
| `ground(g)` | 3840 x 2160 | Behind the page. Its lower right corner lies in the window's. |
| `panel(g)` | 2600 x 112 | The player. `y` goes from -24 to 88; what is above 0 rises over its edge. |
| `bar(g, w)` | `w` long | The progress line. Returns a function that gets the place in the song, 0 to 1. |
| `float(g)` | 1200 x 600 | The floating lyrics. Its lower edge lies on the window's. |

One unit is one pixel at 100 % scaling. Nothing is stretched: of `panel` and `float` the left half is shown from the left
end and the right half from the right end, as far as the window goes. A floating window can be higher than 600, so let what
stands at its sides go on upwards, to about `y` = -3400.

A heavy theme has `scene(g)` in place of `ground` and `float`, 1200 x 720, which returns a function as `bar` does.

### Rules

The build ends with an error, and says where, if one of these is broken:

- `text` and `dim` have a contrast of at least 4.5 : 1 to `background` and `surface`.
- Above the player, each colour channel of `ground` or `scene` stays less than 40 (of 255) away from `background`. Behind
  the player, below `y` = 2044 of `ground`, anything goes.
- In `float`, everything but the outer 12 pixels has a contrast of at least 4.5 : 1 to `text` and `dim`.
- Only `g`, `path`, `circle`, `ellipse`, `rect`, `line`, `polyline` and `polygon` are used, with clip paths, and gradients
  in `userSpaceOnUse`. There are no masks, filters, blend modes or text.
- Nothing lies further than 10,000 units from the origin.

These nobody checks but you:

- On the player, keep clear of the cover, the title, the times and the buttons, in a narrow window too. There is room
  above `y` = 9 and below `y` = 79.
- In `float`, let what lies behind words be soft and without lines.
- A light theme costs at most one percentage point of one processor core more than the app's own look.

A `.theme` file is compressed JSON: data, never code. It holds at most 4 MB, and 16 MB unpacked.

### Pixel art

Last Train and Wayang are pictures of 16 colours instead of drawings. `tools/train.py` and `tools/wayang.py` paint them;
`pixel.json` says how the app puts them together.

## Licence

[GPL-3.0](LICENSE), like the app. The themes hold no fonts; they name fonts of Windows, and Last Train one that is part
of the app.
