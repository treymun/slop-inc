# 8.0 Windows checks

These are development measurements, taken on a 16 GB Windows machine with integrated AMD Radeon Graphics and a 120 Hz display. The Windows pack was exported from a fresh Godot 4.8 import of commit `288b466`. These short samples are useful for spotting regressions. They are not a recommended specification or a prediction for another computer.

## Renderer

The performance driver opened the embedded pack in the Windows Godot runtime using Vulkan, Forward+, an isolated profile, a warm driver cache and a silent audio device. The first camera was near Paris. UI rates include the application's own throttling of the small and expanded street textures. **Frames per second** below refer to the application window. Texture totals are per-renderer estimates in MiB. A cold first launch can take longer to compile shaders.

| Sample | Low · 1919 · 720p | Medium · 2019 · 900p | High · present · 1080p |
| --- | ---: | ---: | ---: |
| Live atlas | 120 | 118 | 119 |
| City zoom | 120 | 104 | 86 |
| Expanded street | 113 | 96 | 62 |
| Second camera | 115 | 102 | 74 |
| Globe | 120 | 116 | 107 |
| On air | 116 | 107 | 84 |
| Texture memory at atlas | 297 | 597 | 614 |
| Texture memory on air | 401 | 905 | 984 |

Short stalls are visible on entry. On this run the slowest frame on the initial country inspection took 124–140 ms. Opening a studio took 129–201 ms. The longest news desk frame dropped from 304 to 71 ms at High and 225 to 60 ms at Low between the two tested packs. Presenter uploads now begin after the first page is visible. The globe and high-resolution map detail use more memory than a flat atlas on Low.

## Data and playback

| Check | Observed coverage |
| --- | --- |
| Isolated project suite | 17 probes passed, covering the clock, two service systems, archive, saves, branch records, workshop, station, recordings, preferences, empty archives, tutorial navigation and audio. |
| Compatibility corpus | 33 saved campaigns, 73 chapters and six profiles. Preserved older schedules and prior challenge codes. |
| Cases | 139 full-clock routes and 436 reachable sequences in the separate branch check. Nineteen files with 76 principal outcomes. |
| New sources | 13 of 13 installed, filed and replayed. Checked 78 caption intervals and 32 evidence marks on the picture and paper paths. |
| Preserved library | Compared files, posters and catalogue entries with the 139 entries at `4f836265`. |
| World views | 156 territories in each modern atlas and 127 in the historical atlas. Checked 483 distinct place addresses including secondary service locations, with two views per district. Geometry comparisons exclude signs and colour. |
| Standalone EXE | Started a new profile using the embedded game, opened Scenarios and Night Shift, played the Berlin inventory, tuned in to the live desk, saved the Berlin run and closed the window. Also exercised setup, evolution and saving a PNG from the map. |

## Independent review

Three independent reviews covered presentation, story and save handling. The final game checks ran in isolated Windows profiles. The camera and input drivers used the shipped scenes, simulated keys, clicks and button signals. Full campaign tests also advanced the clock in larger steps.

- Night Shift ran for 1,498 days, Homeward Bound for 830 days, and an observed 2019 alternate history for 595 days. The runs ended with 45, 33 and four saved turning points. The checks followed all three through the documentary, the six sections of the archive and a jump back to a dated map.
- The first comparison now shows a timeline and the available branches. The final film preserves the case epilogue and the family’s last word separately. Chapter changes while paused update the projection, weather and lighting. The final overview fits the whole planet.
- Eight additional long campaigns delivered 183 hearings. Earlier copies could present a single response after a route disappeared. A stranded district can now place the material in local custody. The final dates stayed identical across those eight pairs.
- All 152 recordings played in the built-in player. The review used 456 dated frame samples and the player’s sound output. New scenes also received individual motion and sound review. The 139 older films still vary in animation quality and reuse some sounds.
- The opening tutorial and reloading its saved position passed at 720p with 130% interface scaling and at 1080p. Stereo, controller and display behaviour on other hardware can vary.

Coverage reflects the Windows development passes. Controller checks used simulated input. There was no physical controller or second computer in this test. No browser export was made. The [engineering guide](REMASTER.md) describes the repeatable tests.

