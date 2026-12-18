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
| 0–5.9 s | Backyard diorama: the moon on its brass rod flickers and bursts into dust |
| 5.9–10.2 s | Brass orrery: the moon dissolves off its arm and the stars come out |
| 10.2–19.6 s | Observatory: scientists watch hologram screens lose the moon and flatten the tide graph |
| 19.6–28.6 s | Storm coast: the tide pulls back, lightning, lighthouse |
| 28.6–40.4 s | Rooftop: a lone figure looks up while the city lights go out under a full star sky |
| 40.4–54 s | Earth floating in stars, then pull back to reveal it is a model on a candlelit desk |

## Source

`source/` holds everything needed to re-render:

- `scene.html`: the three.js scene (all six dioramas, camera moves, post effects, subtitles)
- `render.js`: renders frame ranges headlessly with Playwright and pipes them to ffmpeg
- `preview.js`: renders single frames for checking shots
- `music.py`: generates the score with numpy

Earth maps (`earth_atmos_2048.jpg`, `earth_lights_2048.png`, `earth_clouds_1024.png`, `earth_specular_2048.jpg`, `earth_normal_2048.jpg`) come from the three.js examples (`examples/textures/planets`, release r160) and are based on NASA imagery. Put them in a `tex/` folder next to `index.html`.

To re-render, put `scene.html` in a folder as `index.html`, run `npm i three@0.160.0` there, serve it on port 8765 (for example `python3 -m http.server 8765`), then run `node render.js <first-frame> <last-frame> out.mp4`.
