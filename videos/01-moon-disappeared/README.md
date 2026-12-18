# Video 1: What if the moon disappeared tonight?

Vertical short-form video in a miniature-diorama style: macro depth of field, ambient occlusion, warm candle light, hand-made props on vintage parchment maps.

Version 2 adds textured materials with surface relief (lacquered wood, paper, siding, shingles, rock), thousands of flock-grass blades, detailed figurines, fluffier cotton clouds, a cratered moon with relief, moving city traffic, shoreline rocks, a bobbing boat, drifting dust in the light, and the real Earth.

- **File:** `moon-disappeared-1080x1920-60fps.mp4`
- **Specs:** 1080×1920 (9:16), 60 fps, H.264 High at 20 Mbps, AAC 320 kbps stereo, about 54 s
- **Audio:** ElevenLabs narration ("Jack – Documentary Narrator") over a generated tension score, mixed to −14 LUFS
- **Subtitles:** burned in, timed to the narration

## Shots

| Time | Scene |
|---|---|
| 0–5.9 s | Backyard diorama: the moon hangs free in the sky, flickers and bursts into dust |
| 5.9–10.2 s | Brass orrery: the moon dissolves off its arm and the stars come out |
| 10.2–19.6 s | Observatory: scientists watch hologram screens lose the moon and flatten the tide graph |
| 19.6–28.6 s | Storm coast: the tide pulls back, lightning, lighthouse |
| 28.6–40.4 s | Rooftop: a lone figure looks up while the city lights go out under a full star sky |
| 40.4–54 s | Earth floating in stars, then pull back to reveal it is a model on a candlelit desk |

## Render on your own PC (uses your graphics card)

`render/` holds the whole scene plus a one-command renderer. The video on GitHub was rendered on a cloud machine without a graphics card, so the newest scene changes (real moon, real star sky, no brass rod) are in the scene but not yet in the MP4 above.

1. Install [Node.js](https://nodejs.org) 20 or newer, and Google Chrome or Microsoft Edge.
2. Download this repository (branch `claude/gracious-davinci-5s6eqp`), for example with **Code → Download ZIP**, and unzip it.
3. Open a terminal in `videos/01-moon-disappeared/render` and run:

```
npm install
npm run render
```

A browser window opens and renders every frame; leave it open and visible until it finishes. The terminal prints your graphics card on the `Graphics:` line and warns if it is not being used. The finished video is saved as `videos/01-moon-disappeared/moon-disappeared-1080x1920-60fps-gpu.mp4` (1080×1920, 60 fps, 20 Mbps).

- `npm run render:test` renders the first 3 seconds only, as a quick check.
- `npm run render:standard` renders at 1080×1920 directly instead of rendering at 4K and downscaling (faster, a little less sharp).
- Options: `node render.mjs --from 0 --to 600 --out clip.mp4 --quality high|standard --headless`

### What is in `render/`

- `index.html`: the three.js scene (all six dioramas, camera moves, post effects, subtitles)
- `render.mjs`: the renderer (local web server, browser with the GPU, frames piped to ffmpeg with the soundtrack)
- `audio/mix.flac`: the final narration and music mix
- `music.py`: generates the score with numpy
- `sky.py`: builds the star and Milky Way textures

### Credits

- Earth maps and moon map (`tex/earth_*`, `tex/moon_1024.jpg`): three.js examples (`examples/textures/planets`, release r160), based on NASA imagery.
- Stars (`tex/stars.bin`, about 41,000 stars down to magnitude 8, real positions, brightness and colors) and the Milky Way outline behind `tex/milkyway.jpg`: [d3-celestial](https://github.com/ofrohn/d3-celestial) data by Olaf Frohn (BSD-3-Clause), from the Yale Bright Star and Hipparcos catalogues.
