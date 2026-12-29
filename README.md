# Happy Aquarium Server

A preservation project for **Happy Aquarium**, the CrowdStar Facebook game (2009) later
operated by 101XP until its shutdown around 2021. This repository contains a small Python
server that emulates the original backend so the surviving game client can boot and be
played again in a browser, through [Ruffle](https://ruffle.rs/).

![Happy Aquarium running on this server](docs/screenshot.png)

> **Status: early work in progress.** The client boots into a working tank and the store
> works. The original item catalogue was recovered, but almost all the original art is lost:
> part of it was recreated from old pictures or borrowed from Fish with Attitude.

## Status

- [x] Original 101XP client boots (preloader, HUD, Harold, settings, day/night light)
- [x] Player saves (coins, pearls, tank contents, client metadata) persisted as JSON
- [x] Original item catalogue (304 items with their real prices, levels, timers and sizes)
- [x] Store and purchasing (only items with art: the original Clownfish, plus 42 animals, 23 decorations and 2 chests that were recreated)
- [x] Placing decorations (their position is saved)
- [x] Renaming fish and tanks
- [x] Fish swim and animate in the tank
- [x] Feeding
- [x] Buying food in the store's Feed tab
- [x] Cleaning the tank
- [x] Daily treasure chest (coins once a day, "play again" for pearls)
- [x] Fish growth
- [x] Music (published by its composer)
- [ ] Selling fish
- [ ] Breeding
- [ ] UI text (`lang/en.xml` is lost: some labels show raw `TXT_*` keys)
- [ ] Original tanks, gravels, wallpapers, decorations and most fish (lost, see [wanted list](docs/ASSET_FORMATS.md#wanted))
- [ ] Sound effects (lost; served as silence)
- [ ] Neighbors, gifts, expeditions, mini-games

## Play

1. Install [Python](https://www.python.org/downloads/) 3.9 or newer.
2. Download the zip from the [releases](https://github.com/besuper/HappyAquarium/releases) and extract it.
3. Start the file for your system:
   - **Windows:** double-click `start-windows.bat`.
   - **Linux:** run `./start-linux.sh` in a terminal.
   - **macOS:** double-click `start-macos.command`. macOS blocks it the first time: allow it in
     System Settings > Privacy & Security > Open Anyway.

The first start needs an internet connection. The game then opens in your browser: close the
window of the script to stop it.

**Updating:** your saves are in the `data` folder. Copy it from the old version into the new one.

The rest of this page is for developers.

## Requirements

- Python **3.9+**
- A modern browser (Chrome, Firefox, Edge)

## Installation

```bash
git clone https://github.com/besuper/HappyAquarium
cd HappyAquarium
```

Create a virtual environment and install the dependencies:

```bash
python -m venv .venv
```

Activate it, on Windows:

```bash
.venv\Scripts\activate
```

or on Linux / macOS:

```bash
source .venv/bin/activate
```

then:

```bash
pip install -r requirements.txt
```

## Usage

```bash
python -m happyaquarium
```

Open <http://localhost:8080/> and wait for the game to load.

| Option | Default | |
|---|---|---|
| `--port` | `8080` | |
| `--host` | `127.0.0.1` | use `0.0.0.0` to play from another device on your network |
| `--debug` | off | Flask debug mode with auto-reload |

Each player gets their own save: `http://localhost:8080/?user=alice` plays as `alice`
(letters, digits, `_` and `-`, up to 32 characters). Without `?user=` you play as `player`.

Saves live in `data/players/<user>.json`. Delete a file to start that player over.

## Configuration

All settings live in [`config.json`](config.json).
Restart the server after editing it.
Actions read the configuration through `ctx.config`.

## Project layout

```
happy-aquarium-server/
├── happyaquarium/          Flask application
│   ├── __init__.py         routes: play page, /assets CDN, /comm/<action>.php API
│   ├── __main__.py         command line entry point
│   ├── config.py           loads config.json
│   ├── storage.py          JSON player saves
│   ├── swf.py              on-the-fly fixes to the original client
│   ├── actions/            one file per comm/<action>.php call
│   ├── game/
│   │   ├── catalog.py      items, tanks, gravel, store, feature flags
│   │   ├── levels.py       XP chart (same formula as the client)
│   │   ├── pollution.py    dirt build-up over time
│   │   ├── treasure.py     daily chest refill and payout
│   │   └── data/           original 2010 CrowdStar catalogue (populate_store.php)
│   └── templates/play.html page embedding the client with Ruffle
├── config.json             server settings and game balance values
├── assets/                 the game CDN (original files, recreated assets, generated stubs)
├── tools/
│   ├── make_stub_swf.py    regenerates the placeholder SWFs
│   └── missing_assets.py   lists the catalogue's art files missing from assets/
├── docs/                   protocol and asset format notes
└── data/players/           player saves (git-ignored)
```

## Contributing

The most valuable contribution is **original game files**. If you played Happy Aquarium,
your browser cache, an old hard drive or a Flash cache folder may still hold some of them.
`python tools/missing_assets.py` prints every art file the original catalogue references
and that has no file yet, with its exact path. The originals of the
recreated assets are still wanted too. Drop a recovered file into
`assets/` at that path and the item appears in the game with its original data.
See also the [wanted list](docs/ASSET_FORMATS.md#wanted).

Code contributions are welcome too: the easiest way to find the next missing feature is to
play, watch the server log for `unhandled comm call`, and add a file for it in
`happyaquarium/actions/`:

```python
from . import action
from ._common import OK


@action("clean_tank")
def clean_tank(ctx):
    ctx.player["coins"] += 10   # ctx.player is saved after the call
    return OK
```

Modules in that folder are picked up automatically. `ctx` carries the player's save, the configuration,
the POST parameters and the CDN URL; pass `saves=False` for read-only calls.

## Credits

- **CrowdStar** original developer of Happy Aquarium
- **101XP** operator of the game in its final years (the client build used here)
- **PandaFake** saved the 2021 client files this project is built on
- [**Ruffle**](https://ruffle.rs/) the Flash Player emulator that runs the client
- The [Happy Aquarium Wiki](https://happyaquarium.fandom.com/) community, for documenting the game

## Disclaimer

This is a non-commercial fan preservation project. It is not affiliated with, endorsed by,
or connected to CrowdStar, 101XP or Facebook. Happy Aquarium and all related assets are the
property of their respective owners. The game files are included only to keep this piece of
history playable. If you are a rights holder and want something removed, please open an issue.

## License

The server code in this repository is released under the license in [LICENSE](LICENSE).
The game files in `assets/` are not covered by it (see the disclaimer above).
