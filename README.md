# Jaipur

A first-person open world of the real city of Jaipur, India: about 30 x 33 km at true scale, built from open map data and played in [Godot 4.8](https://godotengine.org). Walk, ride a superbike, take an auto-rickshaw, drive passengers for money. There are no missions: the city is the game.

![Hawa Mahal](docs/hawa-mahal.jpg)

| | |
|---|---|
| ![Jal Mahal at sunset](docs/jal-mahal.jpg) | ![Bazaar at night](docs/bazaar-night.jpg) |
| ![Albert Hall Museum](docs/albert-hall.jpg) | ![Amber Fort](docs/amber-fort.jpg) |
| ![Bazaar by day](docs/bazaar-day.jpg) | ![Patrika Gate](docs/patrika-gate.jpg) |
| ![Superbike](docs/superbike.jpg) | ![From the saddle](docs/superbike-view.jpg) |
| ![The old city from above](docs/old-city.jpg) | ![A lane at night](docs/lane-night.jpg) |

## What is in it
- The real street network with street names, building outlines, hills and lakes, and 24 landmarks such as Hawa Mahal, Amber Fort and Jal Mahal
- 19 vehicles with wheel-by-wheel physics: superbikes, cars, a jeep, auto-rickshaws, a bus, a truck, bicycles
- Traffic, people, shops, animals, rain, day and night, street lamps in the lanes
- Bounced light, a map with routes, first and third person, keyboard and gamepad

## Play
You need Linux (tested on CachyOS), [Godot 4.8](https://godotengine.org/download) as `godot` on the path, `curl`, about 6 GB of free disk space and a graphics card with 4 GB.

```sh
git clone https://github.com/rafeyshamim/jaipur-open-world.git
cd jaipur-open-world
./play.sh
```
The first start downloads the finished city (2.5 GB) from the [releases page](https://github.com/rafeyshamim/jaipur-open-world/releases) and prepares the models. On an RTX 3050 Laptop with 4 GB it runs at about 50 to 70 FPS in 1080p with "Ray traced", down to about 40 in busy streets; choose "Balanced" for more speed.

This is an early version. It was tested on one Linux computer only; there is no finished Windows or Steam build yet.

## Controls
| Key | What |
|---|---|
| W A S D, mouse | walk and look, or drive |
| Shift / Ctrl / Space | sprint / crouch / jump (handbrake when driving) |
| Left mouse | punch |
| E | do: get in, buy, sit, talk, get out |
| B | garage: any vehicle is brought to you, superbikes too |
| M | map: left click = route, right click = be there at once, wheel = zoom |
| F | pick up a passenger (stop an auto or a car beside somebody), earns money |
| H | an auto comes and drives you to the marked place |
| T | talk to Claude |
| C G R L | camera (first / third person), horn, radio, headlights |
| Esc | menu: picture quality, who you are, rain, people, traffic, time of day |

Gamepad: sticks, triggers = gas and brake, A jump, B crouch, Y use, X pick up a passenger, d-pad up garage, down lights, left auto, right radio, Back map, Start menu.

**Picture quality:** "Ray traced" lets light bounce between walls (signed distance field rays, no RTX hardware rays); "Best" is the sharpest; "Fast" is for weak computers.

## How real is it
**What is real:** roads, street names, places, building outlines, ground height, most building heights. **What is guessed:** colours, windows, shops and their names, lamps, trees, small lanes' width, missing houses (filled from a 2 m satellite layer).

**Claude in the city:** simple words work without anything else: "come", "wait", "follow me", "walk around", "go to Albert Hall", "where are you". Everything else needs a Claude Code session in this folder (see CLAUDE.md).

![Map](docs/map.jpg)

## Build and check
Rebuild the map: `python tools/fetch.py buildings osm dem cover heights`, `tools/prepare.py`, `tools/bake.py`, `tools/far.py` (all with `~/.cache/jaipur-venv/bin/python`); parts: `blender -b -P tools/kit.py`; landmarks: `tools/landmarks/build.py`.

`./check.sh PART` lets the game play and check itself (parts: base, drive, drive2, friend, taxi, fare, places, phys, fight, speed, fast, cost, zoo, looks, views), `./lint.sh` checks the scripts, `./shot.sh` takes pictures.

## Rights
Map data © OpenStreetMap contributors and Overture Maps, under the [ODbL](https://opendatacommons.org/licenses/odbl/1-0/); the city files on the releases page are a database made from it and are under the ODbL too. Models, textures and other sources keep their own licences, all listed in [CREDITS.md](CREDITS.md). The game's own code has no open licence for now: all rights reserved.

Vehicle and place names only describe what is shown. This project is not connected with any maker, monument authority or company.
