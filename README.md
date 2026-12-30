# Hpa-An Drive

A browser game and 3D map of Hpa-An, Kayin State, Myanmar, built from real map and terrain data. Drive and walk the real streets, cross the Thanlwin River, and find 58 places: 12 limestone caves you can walk into, pagodas, markets, universities and more.

![Driving towards Mount Zwegabin in the game](preview_game.jpg)

## Play the game

1. Download `Hpa-An Drive.html`.
2. Open it in an up-to-date browser. On iPhone, you need iOS 16.4 or newer.

Everything is inside that one file, so there is nothing to install. It works with a keyboard and mouse, or with touch controls on phones and tablets.

### Install it as an app

On the website, press **Install app** on the start screen. The game gets its own icon, opens full screen and works without internet after the first visit.

- Android and computers (Chrome, Edge): the button installs it.
- iPhone and iPad: the button shows the steps (Share, then Add to Home Screen).

New versions arrive by themselves: the app saves the new version when it finds one, and uses it the next time it is opened. The app files (icons, `manifest.webmanifest`, `sw.js`) are in `app/`. Vercel copies them beside the game.

The website uses the `web/` folder: a small page and its big files, so that it opens fast. `game/pack.py` writes both `web/` and `Hpa-An Drive.html` (the one-file version for a double click). Always push the whole `web/` folder.

### Keyboard controls

| Key | Action |
| --- | --- |
| W A S D / arrows | Drive, or walk when on foot |
| F | Get out, or get into a nearby vehicle |
| Shift | Run (on foot) |
| Space | Jump (on foot) or handbrake (in a car) |
| E | Talk, buy, look or ring a bell; near a football, kick (hold for a harder shot) |
| G | Earth view: see everything from the sky, then land anywhere |
| J | Things to do |
| P | Take a photo |
| T | Pass the time (sunrise, morning, afternoon, sunset, night) |
| Enter | Get directions to the next thing to do |
| Esc | Menu and settings, or close what is open |
| M | Open the map; click a place to get directions (orange dots are caves) |
| C | Change camera; drag the mouse to look around |
| R | Go back to the road |
| H / N | Horn / sound on or off |

The start screen shows the touch controls on phones and tablets.

## On the screen

- **Goal card (top):** shows the next thing to do nearby. Go shows the way with an arrow, a distance and a red line on the map.
- **Menu:** pauses the game. Map, Earth view, camera, time of day, sound, picture quality, how to play, and start again from zero.
- **Map:** drag, pinch or scroll. Filter by caves, sights, offices, schools, football fields, things to do or places not found yet. A taxi asks before you pay.
- The game remembers your place, vehicle, time of day, money and progress on the same device.

## Language

English and Burmese (မြန်မာ). Choose on the start page or in the menu. All Burmese text is in `game/lang.js`: English on the left, Burmese on the right. To correct a word, change the Burmese part, then run `python game/pack.py .` from the project folder. Village and ward names come from OpenStreetMap.

## Things to do

There are 32 things to do at 13 places. Press J to see the list.

- **Kan Thar Yar Lake:** walk the bridge, buy a snack, chat with a local, watch the sunrise
- **Mount Zwegabin:** climb to the top, ring the bell, see the sunrise, photograph the monkeys
- **Kyauk Ka Lat Pagoda:** cross the footbridge, climb the steps, photograph the view, feed the fish
- **Kawgun Cave:** see the carvings and the great Buddha, climb to the viewpoint
- **Bat Cave:** go by boat, climb to the viewing platform, watch the bats fly out at dusk
- **Morning Market:** buy breakfast and woven Karen cloth, take a photo
- **Saddan Cave:** walk through the hill to a hidden lake, take a canoe out
- **Lumbini Garden:** walk between the rows of Buddhas
- **Mount Taung Wine:** hike the steps to the top
- **Yathaypyan Cave:** walk the skywalk, photograph the monkeys
- **Bayin Nyi Cave:** bathe in the hot spring
- **Shweyinhmyaw Pagoda:** find the frog and the dragon, watch the sun set by the river
- **Kaw Ka Taung Cave:** walk beside the line of monks, give a donation

Monkeys live at Mount Zwegabin, Bayin Nyi, Yathaypyan and Kawgun. At the first two they follow you and may steal your snack.

You can also rent a scooter near the clock tower, or take a taxi from the map. The steps, stalls and prices are invented for the game.

## Earth view

Press G, or open the map and choose Earth view. Drag to move, scroll or pinch to zoom, right-drag to turn and tilt, and tap a name to fly there. "Land here" puts you on the nearest road. Everything is drawn by the game from open map data; no satellite pictures are used.

## Neighbourhoods

Buildings stand where the real ones stand. They come from OpenStreetMap and from Microsoft's open building map. Trees stand where the ESA WorldCover map shows tree cover. Lakes and flooded fields around the sights come from the same map.

To build this again: run `game/get_real_positions.ps1` (downloads the open data to `mapdata/real`), then `pip install numpy shapely rasterio`, then `python game/areas.py .` (writes `game/areas.bin`), then `python game/pack.py .`.

Approximate: about 28,000 houses are placed along the real streets, in the new eastern neighbourhood in villages under trees and around the sights, because the open data misses many houses there. Building heights, single trees, the Zwekabin Stadium, the golf course, the airport runway, the creek and its north channel (`game/creek.json`) and the ponds (`game/ponds.json`) are approximate too.

## Government buildings

The Kayin State Hluttaw, the Kayin State Government Office and the Cultural Museum are modelled from photos. The town hall and the hospital stand where OpenStreetMap has them. The High Court, Advocate General, District and Township Administration, Combined Office and Highways offices are placed on or near the street in their public address, so the exact building is a guess.

Burmese lettering uses the shapes of Noto Sans Myanmar (SIL Open Font License).

## What's in this project

| Path | Contents |
| --- | --- |
| `Hpa-An Drive.html` | The finished game |
| `Hpa-An_3D_map.blend` | 3D map for Blender |
| `Hpa-An_3D_map_with_sights.blend` | Larger 3D map that includes the sights |
| `sight_pictures/` | Pictures of the map and its sights, including Mount Zwegabin, Kyauk Ka Lat Pagoda and Saddan Cave |
| `app/` | Icons and files that make the website installable |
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

Pack the files in `game/` into `Hpa-An Drive.html` (needs Python 3). `game.js` holds the world and the driving, `real.js` draws the picture, `do.js` holds the activities, `ui.js` holds the menus and the map, `lang.js` holds the Burmese text, and `textures/` holds the surface images:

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

## Kyone Htaw Waterfall

The real waterfall is about 67 km north of Hpa-An, outside the map, so it is a separate small valley. Open the map (M) and press Taxi beside "Kyone Htaw Waterfall". Use the taxi there, or the map, to come back. The curved fall, green pool and golden rock shelf follow photos of the real place; the size and the land around it are made for the game.

## How the people behave

- Everybody has a reason to be outside: going home, or walking to a place that is open at that hour. They come out of houses and go back into houses.
- They stop at the edge of a road, look, and cross when it is free. They walk around each other and around parked vehicles.
- Some walk with a friend. Friends who meet stop to talk. Visitors walk around a sight, look at it, and leave after some time.
- If somebody is knocked down, the nearest person runs to help.
- There are few people and cars late at night. Stalls are closed from 11 pm to 5 am.

## Leaving the road

- Off the road the ground is soft: the vehicle slows down (car about 40 km/h), shakes, makes dust and leaves wheel marks. With only the wheels of one side on the grass, the car pulls to that side.
- The game says that you are off the road, and how far away and on which side the road is. If you are stuck, press R.
- Other vehicles stay on the road. If you push one onto the grass, it steers back to its lane.
