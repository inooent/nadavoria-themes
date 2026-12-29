# Contributing themes

New themes, fixes and ideas are welcome. For a new theme, open an issue first with a sketch or a few words, so that no
work is wasted. Problems with the app itself belong in [its own repository](https://github.com/stakova/nadavoria/issues).
Report security problems as [SECURITY.md](SECURITY.md) says, not in an issue.

## Set up

You need Windows 11 with Microsoft Edge, Python 3.9 or newer, and `nadavoria.exe` from the
[newest release of the app](https://github.com/stakova/nadavoria/releases/latest).

```powershell
git clone https://github.com/stakova/nadavoria-themes.git
cd nadavoria-themes
git config core.hooksPath .githooks
pip install pillow
$env:NADAVORIA_EXE = "<path to>\nadavoria.exe"
python tools/build.py papercut-light
```

The last line should end with `Papercut Light: fine`. [Make one](README.md#make-one) in the README says how to draw a theme
and which rules it must keep.

## Commit messages

Commits, and the titles of pull requests, follow
[Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/#summary): `type(scope): description`, for example
`fix(papercut-light): make the words easier to read`. The scope is best the theme's id and may be left out; `!` before
the colon marks a breaking change. The types are feat, fix, docs, style, refactor, perf, test, build, ci, chore and
revert. The `git config` line above makes git check this before it commits, and a check on GitHub does it again.

## Before you open a pull request

1. Build your theme with `python tools/build.py <id>`. It must end with "fine". The same check runs on every pull request.
2. Copy `out/<id>.theme` to `%APPDATA%\Nadavoria\themes\installed\` and look at it in the app: in a small and a large
   window, with music playing, and with the floating lyrics open if the theme draws them.
3. For a new theme, or one that looks different now, save `out/<id>.jpg` at 320 x 320 pixels as `pictures/<id>.jpg`. Add a
   new theme to the pictures in the README.

Leave `out/` out of the pull request, and do not change `index.json` by hand: both are made for each release.

## What a theme may hold

- **Your own work, or work the GPL-3.0 allows.** No logos, characters, album covers or pictures of others. Say in the pull
  request where anything that is not yours comes from.
- **Drawings and colours only.** `draw.js` runs once, on the computer that builds the theme, and only draws. It opens no
  files or addresses and loads no other scripts.
- **Readable words.** The build checks the contrast, but not what lies behind the words of a song. Look at that yourself.
- **Light, if you can.** A light theme costs at most one percentage point of one processor core more than the app's own
  look. Heavy themes are accepted, but only for a scene that is worth it.

## For those who review and release

Read `draw.js` and any change in `tools/` before you build a pull request: building runs them on your computer.

A merged theme is in the app once there is a new release. The app reads only the newest one, so build all themes with
`python tools/build.py` and add every `.theme`, every `.jpg` and `index.json` from `out/` to it.

## Licence

The themes are under the [GPL-3.0](LICENSE). By contributing, you agree that your contribution is, too.
