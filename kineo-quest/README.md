# Kineo Quest

Kineo Quest is a browser prototype of a gamified physiotherapy app for university students. It was produced by Blue Team for PhysioActivity as part of the Gamification of Health project (report dated 2 December 2026). The prototype turns the report's recommendations into something that can be clicked through on a phone or in a desktop browser.

The app is a single static page. There is no backend, no account system and no analytics.

## What the prototype covers

| Area | Implementation |
| --- | --- |
| Onboarding | Name entry and three preference questions (activity, level of guidance, club). Responses set the starting club and activity profile. |
| Home | Mochi the Moth on a meadow scene, level and XP bar, and a daily plan of four quests: Walk, Mobility, Strength and Stretch. |
| Quest sessions | A guided session with the matching Mochi animation and a countdown timer. The demo timer runs for 15 seconds. |
| Campus map | A pixel-art map of Highfield Campus with five checkpoints that make up the Campus Circuit. |
| GPS | Optional live location through the browser Geolocation API. A checkpoint is collected within 40 m. |
| Navigate | Destination search across the university area: campuses, GP surgeries, pharmacies and grocery stores. Pick a place from the list or drop a pin on the map. The app shows distance, walking time and direction, follows live GPS, and awards Health XP on arrival. Open in Maps hands over to turn-by-turn directions. |
| Clubs | A daily club leaderboard that can be scored by raw XP, participation or improvement. |
| Shop | Coins buy wardrobe items for Mochi (wings, headwear, tops, scarves, bottoms, shoes and eyewear), full sets at a 20% discount and example partner offers. Any item can be tried on before buying. |
| Wardrobe | Equip or remove owned items slot by slot, or apply a saved set. The result is layered live and shown on the home screen. |
| Progress | Plan completion, total XP and badges. |

## Running the prototype

Open `index.html` in a browser. No build step or server is needed for normal use.

The Geolocation API only works in a secure context. This means `https://` or `http://localhost`. Opened as a local file, most browsers will refuse the GPS request and the app falls back to tap-to-move. The simplest way to test GPS is to publish the repository with GitHub Pages, which serves over HTTPS, and open it on a phone.

If you are away from campus, the **Demo route** button walks Mochi round all five checkpoints automatically. Tapping the map also moves Mochi when GPS is off.

Progress is stored in the browser with `localStorage`. **Reset demo data** on the Me tab clears it.

## Building from source

`index.html` is generated. The readable source is `src/app.template.html`, which contains the markup, styles and script with three placeholders (`__CLIPS__`, `__IMG__`, `__WD__`) for image data. `scripts/build.py` reads the Mochi the Moth asset pack, reduces every sprite sheet, wardrobe layer and scene to a 96 px pixel grid on one shared 96-colour palette, and writes the result into `index.html` as inline data.

Requirements: Python 3.9 or later and Pillow.

```
pip install pillow
python scripts/build.py --pack path/to/Mochi_the_Moth_Asset_Packs
```

Options:

- `--pack` path to the unzipped asset pack. Defaults to `Mochi_the_Moth_Asset_Packs` in the working directory.
- `--template` path to the template. Defaults to `src/app.template.html`.
- `--out` output file. Defaults to `index.html`.

The asset pack is not included in this repository. It is listed in `.gitignore` so that it is not committed by accident.

## Repository layout

```
index.html               Built prototype, ready to open or host
src/app.template.html    Source with image placeholders
scripts/build.py         Asset pixelation and inlining
README.md
```

## Destination navigation

Places live in the `PL` array in `src/app.template.html`. Each entry holds an id, name, type (`campus`, `gp`, `pharm` or `shop`), street address, latitude and longitude.

The addresses were taken from University of Southampton and NHS pages and from a university halls guide. The coordinates were estimated by hand and are approximate, in some cases by a few hundred metres. For that reason:

- Arrival is detected within 75 m of the stored point, and the "I've arrived" button works within 250 m so that a slightly misplaced pin does not block progress.
- Open in Maps passes the street address, not the coordinates, so external directions land at the right door.
- The area map is a schematic. It shows a coastal band and Burgess Road (drawn through the places that have Burgess Road addresses). It does not show the real street network.

Before real use, replace the estimates in `PL` with surveyed coordinates and check each entry against the provider's website. GP availability changes, so the app does not show whether a surgery is accepting patients.

Walks to a destination award between 30 and 150 Health XP depending on distance. Visits to GP surgeries and pharmacies count towards the Health Errand badge, and visits to three different places earn Local Explorer.

**Search online** sends the typed text to OpenStreetMap's Nominatim service when no saved place matches. It needs an internet connection and a host that allows the request. Where it is blocked, the app asks the user to drop a pin instead. For anything beyond light prototype use, follow the Nominatim usage policy or swap in a different geocoder.

## Configuring the map

The map constants are near the top of the campus map section in `src/app.template.html`.

- `LAT0` and `LON0` set the real-world origin of the map. Positions are converted from GPS to metres relative to this point.
- `BLD` lists each building with a name, an east and north offset in metres from the origin, a size in map pixels and a roof colour. The first five entries are the Campus Circuit checkpoints, in order.
- `R` is the checkpoint radius in metres.
- `PX` is the number of metres represented by one map pixel.

The building offsets are approximate placements. Before any real use, measure each location and update `BLD` so that GPS arrival matches the physical entrance.

## Design decisions carried over from the report

- A single mascot is used in place of customisable avatars, to keep the brand consistent.
- There are no daily streaks. Quests can be completed in any order on any day.
- Location sharing is optional. Everything that depends on it has a manual alternative.
- Leaderboard scoring can be switched away from raw activity totals so that less active members still compete fairly.
- Health XP is awarded for a range of activities rather than step count alone.
- The app does not diagnose medical conditions. Clinical guidance stays with a qualified professional.

## Limitations

- Leaderboard entries, partner offers and the second club are placeholder data.
- Only fifteen places are included, and only two pharmacies. Add more to `PL` as needed.
- Quest timers are shortened for demonstration.
- Animation clips use Mochi's default look. Equipped items appear on the home screen and in the wardrobe, which use the layered neutral pose.
- Sessions are not verified. Manually logged activity can be falsified, which the report identifies as a risk for any production version.
- The prototype has not been tested with students. The report recommends a pilot before further investment.
- The page loads two fonts from Google Fonts. Without a connection it falls back to the system monospace font.

## Assets and licence

Mochi the Moth artwork, animation frames, outfits and scene art come from the supplied Mochi the Moth asset pack. Check the usage terms for that pack before publishing the built page, since `index.html` contains processed copies of those images.

No licence has been chosen for the code. Add a `LICENSE` file before making the repository public.

## Authors

Blue Team: Omar Yussuf, Angel Castellino, Ayesha Rahman and Dilovan Kznadar.
