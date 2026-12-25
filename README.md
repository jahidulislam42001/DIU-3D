# Daffodil International University campus in 3D

An interactive 3D model of Daffodil Smart City, the Daffodil International University campus at Birulia, Savar, Dhaka. It runs in the browser on a phone or a computer, with nothing to install.

![The Knowledge Tower and playground](docs/preview.jpg)

| | |
| --- | --- |
| ![From the air](images/from-the-air.jpg) | ![Knowledge Tower at night](images/knowledge-tower-night.jpg) |
| ![Main gate](images/main-gate.jpg) | ![Academic Building 1](images/academic-building-1.jpg) |
| ![Mosque](images/mosque.jpg) | ![Lake](images/lake.jpg) |

## What you can do

- Drag to turn, pinch or scroll to zoom.
- Jump to ten views: Knowledge Tower, from the air, main gate, entrance, playground, Academic Building 1, mosque, sports court, student halls and lake.
- Switch between morning, afternoon, sunset and night. At night the windows, lamps and name signs light up.
- Start the tour, which flies through all ten views.
- Walk around the campus on foot. Use the on-screen stick on a phone, or W A S D or the arrow keys on a computer.
- Show the names of the main places.

## What is in the model

- The Knowledge Tower: the 14-storey block with its lit name sign, the 11-storey wing with glass stairs and lifts, the round hall with its copper roof and glass dome, balconies, entrance steps and hanging canopy.
- The main gate with its oval pavilion, DIU letters and wing-shaped roofs.
- Academic Buildings 1, 2 and 3, the mosque, the Innovation Lab, Green Garden, the convention hall, the auditorium, the food court and the student halls.
- The grounds: playground, cricket pitch, sports court, golf green, Shaheed Minar, globe and other landmarks, the lake and its walkway.
- The surroundings: roads, fields, villages and woods, with about 8,000 trees.
- Moving cars, buses, campus shuttles and people.

## How it works

1. `blender/textures.py` draws every texture with code.
2. `blender/build.py` builds the geometry in Blender and bakes soft shadows into it.
3. `scripts/pack.mjs` compresses the model from 26 MB to 5.3 MB, so it loads faster on mobile data.
4. `docs/app.js` shows it with three.js. Rooms behind the glass are drawn by a shader, and the picture resolution drops by itself when a device cannot keep up.

## Files

| Path | What it is |
| --- | --- |
| `docs/` | The finished web page and the compressed model |
| `blender/` | Python scripts that build the campus in Blender |
| `blender/data/surroundings.json` | Outlines of nearby buildings, roads and water |
| `textures/` | Textures, drawn by `blender/textures.py` |
| `model/diu-campus.blend` | The full scene, to open in Blender |
| `model/diu-campus-full.glb` | The full scene for other 3D programs |
| `scripts/` | Compresses the model and bundles three.js |

## Build it again

Needs Node.js, and Python with `bpy`, `numpy`, `pillow` and `shapely`.

```
npm install
npm run build
```

To see the page on your computer, run `python3 -m http.server -d docs` and open http://localhost:8000. The `docs/` folder has no build step, so any static host works.

## How accurate it is

Positions and outlines come from open map data and satellite views. The fronts of the Knowledge Tower, the main gate, Academic Building 1 and the mosque follow photos closely. Nothing was surveyed on site.

Partly estimated: the backs of buildings, the roofs, the fronts of the student halls, the auditorium and the convention hall, the inside of the rooms, and the heights of the village houses. People, vehicles and most trees are placed for atmosphere.

## Sources

- [Daffodil International University](https://daffodilvarsity.edu.bd), campus map and photos
- [Wikimedia Commons, Daffodil International University](https://commons.wikimedia.org/wiki/Category:Daffodil_International_University)
- [Pexels, photo of the Knowledge Tower](https://www.pexels.com/photo/35385546/)
- Google Maps satellite view, for checking positions
- Outlines of surrounding buildings, roads and water: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) and [Overture Maps Foundation](https://overturemaps.org), release 2026-12-16. `blender/data/surroundings.json` is available under the [Open Database License](https://opendatacommons.org/licenses/odbl/1-0/).

No photos or map models are included. All geometry and textures were made for this project. The viewer uses [three.js](https://threejs.org) (MIT licence).

This is an independent model. It is not an official product of Daffodil International University.
