# Hpa-An Drive

A browser game and 3D map of Hpa-An, Kayin State, Myanmar, built from real map and terrain data. Drive and walk the real streets, cross the Thanlwin River, and find 41 places: 12 limestone caves you can walk into, pagodas, markets, universities and more.

![Driving towards Mount Zwegabin in the game](preview_game.jpg)

## Play the game

1. Download `Hpa-An Drive.html`.
2. Open it in an up-to-date browser. On iPhone, you need iOS 16.4 or newer.

Everything is inside that one file, so there is nothing to install. It works with a keyboard and mouse, or with touch controls on phones and tablets.

### Keyboard controls

| Key | Action |
| --- | --- |
| W A S D / arrows | Drive, or walk when on foot |
| F | Get out, or get into a nearby vehicle |
| Shift | Run (on foot) |
| Space | Jump (on foot) or handbrake (in a car) |
| E | Kick a football; hold for a harder shot |
| M | Open the map; click a place to get directions (orange dots are caves) |
| C | Change camera; drag the mouse to look around |
| R | Go back to the road |
| H / N | Horn / sound on or off |

The start screen shows the touch controls on phones and tablets.

## What's in this project

| Path | Contents |
| --- | --- |
| `Hpa-An Drive.html` | The finished game |
| `Hpa-An_3D_map.blend` | 3D map for Blender |
| `Hpa-An_3D_map_with_sights.blend` | Larger 3D map that includes the sights |
| `sight_pictures/` | Pictures of the map and its sights, including Mount Zwegabin, Kyauk Ka Lat Pagoda and Saddan Cave |
| `game/` | Game source, build scripts and earlier versions |
| `mapdata/` | OpenStreetMap data and terrain height tiles |
| `build_hpaan.py`, `build_hpaan_sights.py` | Scripts that build the two Blender maps |

## Rebuild

Run these from the project folder. Replace `C:\path\to\hpaan` with its full path. The build scripts overwrite the existing output files.

Build the 3D maps (needs [Blender](https://www.blender.org/)):

```
blender -b -P build_hpaan.py -- "C:\path\to\hpaan"
blender -b -P build_hpaan_sights.py -- "C:\path\to\hpaan"
```

Pack the files in `game/` into `Hpa-An Drive.html` (needs Python 3). `game.js` holds the world and the driving, `real.js` draws the picture, and `textures/` holds the surface images:

```
python game/pack.py "C:\path\to\hpaan"
```

To change the map area or add a place, edit `sights_part.py`, then rebuild `game/data.bin` before packing:

```
blender -b -P game/export_data.py -- "C:\path\to\hpaan"
```

## Caves

Saddan, Hai Sin (Saddan boat side), Kawgun, Yathaypyan, Bayin Nyi, Nat Ye Kan, Kaw Ka Taung, Padamya, Htaung Wi, Bat Cave, Shwe Kyar Pwint and Eait Hsar Tha Ya. The cliffs and halls are artistic models, not surveys of the real caves.

## Credits

- Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), available under the Open Database License (ODbL)
- Heights: Terrain Tiles
- Positions of Htaung Wi, Padamya and Nat Ye Kan caves: [Temple Caves in Kayin and Mon Province Myanmar](https://www.researchgate.net/publication/391670351_Temple_Caves_in_Kayin_and_Mon_Province_Myanmar)
- Textures, plants and people: see [game/CREDITS.md](game/CREDITS.md)
