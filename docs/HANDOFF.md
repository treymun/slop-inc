# Slop Inc: handoff

The current [Windows engineering guide](REMASTER.md) covers 8.0, including the studio, campaign records, save compatibility and test profiles. See [the story guide](STORY_CAMPAIGNS.md) for the playable introduction. The [7.0 build notes](REMASTER_7.md) and earlier records below preserve the project history.

## Previous 6.x engineering notes

The rest of this file documents the earlier versions. The old commands, asset sizes and file locations describe those versions.
`docs/AI_HANDOFF.md` is the long historical log. `docs/ARCHITECTURE.md` describes the original map renderer.

## 1. What it is

A Plague-Inc-style outbreak strategy game for Windows, made in Godot 4.7.2 (Forward+, typed GDScript). Public repo
`treymun/slop-inc`, branch `master`. Every version is a GitHub release with `SlopInc.exe` attached (the exe embeds
the game data).

- **Three eras** chosen in Campaign Setup: `e1919` (no flights, sepia map, 1919 borders), `e2019` and `modern`.
  The era changes the world data, rules, wording, fonts and look.
- **Six pathogens** (bacteria, virus, fungus, parasite, prion, revenant), four difficulties, 156 countries.
- **Scenarios**: 10 historical outbreaks and 8 original starts, defined as data in `MainMenu.gd`.
- **Found footage**: every trait has a short tape (VHS for 2019/modern, trench film for 1919). The big moments
  of a game (first case abroad, first death, lockdowns, riots, the Cure) and real events of the era on their real
  dates play their own tapes in a corner of the map (see section 9).
- End of game: a news broadcast with front pages, then the results screen with a replay map and an epilogue.

The owner's taste, learned over many sessions (keep to it):

- Plague Inc feel, but longer and slower games; counters tick once a day.
- No generic or "AI-looking" art. Real rendered 3D (Blender) beats flat clip-art.
- UI built from shapes, not outlined boxes. Each era has its own skin.
- Ships never cross land; landlocked countries have no ports; vehicles follow clean routes.
- Every trait gets a fitting video.
- Long, careful polish passes, checked with screenshots, are welcome.

## 2. Layout

```
src/sim/      pure deterministic simulation, no Nodes (SimEngine, SimState, SimData, SimRng, SimFlavor)
src/core/     GameState (autoload: settings, career, scene hand-off), SaveManager
src/audio/    AudioManager (autoload)
src/map/      WorldMapView (flat map: GPU shader, picking, vehicles, camera), GlobeView (3D globe)
src/ui/       ThemeFactory (all styling, per-era skins and fonts), EraStyle (per-era wording), EvolutionScreen,
              CountryInspector, WorldStatsOverlay, TimelineChart, NewsBroadcast, NewsTicker, OutbreakCard,
              TapeMonitor/TapeArchive, OptionsModal, EraIntro, FormatUtil
src/scenes/   MainMenu -> CampaignSetup -> GameSession (origin picker, then play) -> CampaignResultScreen
data/         balance.json (difficulties and era rules), geo/ (countries, era populations, sea lanes, blocs),
              upgrades/evolution_tree.json, archetypes/, modifiers/, events/ (news, flavour, era flavour)
assets/       map textures, shaders, art (specimens, portraits, result art), icons, fonts, audio, tapes (video)
art_src/      sources and big intermediates (has .gdignore; some folders are git-ignored, see .gitignore)
tools/        content pipelines (Python/Blender) and *_probe.tscn screen checks
tests/        test_sim_smoke.gd (fast), run_balance_and_qa.gd (slow balance sweep), scenario_sweep.gd (scenarios,
              era x pathogen, pathogen x gene)
screenshots/  era_modern/, era_e2019/, era_e1919/: every screen, refreshed by CaptureScreenshots
docs/media/   README images and trailer (tools/make_readme_media.py)
```

The biggest files: `WorldMapView.gd` (~3.2k lines), `SimEngine.gd`, `GameSession.gd` (~2.4k each),
`EvolutionScreen.gd`, `SimFlavor.gd`, `ThemeFactory.gd`, `MainMenu.gd`.

### How a game flows

1. `MainMenu` sets `GameState.pending_campaign_config` (a scenario's `cfg`, or nothing) and changes scene.
2. `CampaignSetup` fills in strain, pathogen, difficulty, genes and era, then opens `GameSession`.
3. `GameSession` shows the origin picker (unless `skip_origin_picker` and `starting_region_id` are set), then runs
   `SimEngine` on a timer. The HUD, inspector, evolution screen and overlays are built in code in `_ready`.
4. When the game ends, `NewsBroadcast` plays over the map, then `CampaignResultScreen` replays the snapshots.

A scenario config looks like this (see `_historical_scenarios()` in `MainMenu.gd`):

```gdscript
{"strain_name": "H1N1-1918", "archetype_id": "virus", "difficulty_id": "standard", "starting_region_id": "usa",
 "modifier_ids": [], "seed": 19180304, "skip_origin_picker": true, "era": "e1919"}
```

### Eras

- Rules: `data/balance.json` → `eras` (flights, spread and response multipliers, start year).
- World: `data/geo/eras.json` (per-era population and GDP) and `data/geo/era_1919/` (1919 borders and countries).
  Built by `tools/eras/*.py`.
- Look: `ThemeFactory.skin` picks fonts and panel styles; `world_map.gdshader` has an `era_grade`; `EraStyle` reads
  per-era wording from `data/events/era_flavor.json`.
- The menu and captures use `GameState.career["last_era"]`.

### The flat map

`WorldMapView` draws the map in one shader (`assets/shaders/world_map.gdshader`) from precomputed textures, and
draws tokens, labels, vehicles and selection in `_draw()` on top (`_map_rect.show_behind_parent = true` keeps that
order). Per-country state goes into a small float texture each frame. Picking uses `world_hit_id.png`.

Camera rules:

- `view_insets` (left, top, right, bottom, in pixels) is the part of the map covered by UI. `GameSession`
  `_update_map_insets()` sets it every frame from the origin panel, top bar, console and inspector.
- `_clamp_camera()` lets every corner of the map reach the clear area. `centre_for(uv, zoom)` gives the camera centre
  that puts `uv` in the middle of the clear area.
- Horizontal wrap: two extra strips (`_wrap_rects`) draw the map again past each edge, so East Asia and the Pacific
  can sit mid-screen. Picking wraps `uv.x`.
- `replay_lift` (0 to 1) brightens the map and thins the ash and weather for the end-game replays.

## 3. Commands

The Godot console binary on the owner's machine is
`C:\Users\<user>\OneDrive\Desktop\Tools\Godot_v4.7.2-stable_win64_console.exe`; below it is just `godot`.

| What | Command |
|---|---|
| Play from source | `godot --path .` |
| Re-scan classes (after adding a `class_name`) | `godot --headless --path . --import` |
| Smoke tests (seconds) | `godot --headless --path . --script res://tests/test_sim_smoke.gd`. Should print "ALL SMOKE TESTS PASSED!" |
| Balance sweep (30 to 60 min) | `godot --headless --path . --script res://tests/run_balance_and_qa.gd`. Rewrites `docs/BALANCE_DATA.json` |
| Scenario / era / gene sweep | `godot --headless --path . --script res://tests/scenario_sweep.gd -- mode=scen seeds=8` (see its header for `era`, `gene`, `scen=`, `set=` what-ifs). Shard it across processes for speed |
| Every screen, one era | `godot --path . --windowed --resolution 1600x900 res://tools/CaptureScreenshots.tscn -- era=e2019` (also `scale=1.3`, `out=<abs dir>`) |
| Export | `godot --headless --path . --export-release "Windows Desktop" builds/win64/SlopInc.exe` |
| Boot-check the export | `godot --main-pack builds/win64/SlopInc.exe --windowed --resolution 1600x900 --quit-after 600` |
| README images | `python tools/make_readme_media.py [trailer.webp]` |

Run captures and probes with `APPDATA` pointed at a scratch folder so the owner's saves and settings are not
touched. Do **not** set it for the export: the export templates live under the real `%APPDATA%\Godot`.

### Probes

`tools/*_probe.tscn` each open one part of the game, check it and save screenshots. Run them windowed. Most take an
output folder as the first user argument and `era=` / `scale=`. Useful ones:

- `origin_probe`: selects every country in the origin picker and reports any that push the panel off screen; saves
  Japan, the far-east pan and an in-play pan to New Zealand.
- `evo_fit_probe`: the Disease overview with many traits, reports anything under the bottom bar.
- `result_probe` (`era=`, `arch=`, `lethal`): the results screen.
- `broadcast_probe` (`era=`, `status=`, `lift=`, `mild`): plays a whole game to its end and captures the
  end-of-game cinematic.
- `era_ab_probe`: renders the same game states with two shader versions, to prove a change to one era leaves
  the others pixel-identical.
- `scenario_probe`: boots each scenario. `menu_probe`, `setup_probe`, `hud_probe`, `globe_probe`, `tape_probe`
  and the rest are named for what they show.
- `soak_probe`: the long one. Plays whole campaigns in every era and pathogen through the broadcast and results
  back to the menu, then every scenario and the tutorial, with a Godot logger hooked in to catch any error. Writes
  `soak_report.json` and screenshots (args in its header: `out=`, `games=all|e1919|era:arch[:diff[:origin]]`,
  `scen=all|none|0,5,tut`, `perf`, ...). About 75 minutes for everything.
- `token_edge_probe`: plants DNA and Cure tokens far off screen and under the country panel; they must pin to the
  edge of the clear map without stacking.
- `modal_probe`: every main-menu window; prints whether each fits the screen.
- `event_tape_probe` (`out_dir`, then `all`, `history` or `options`, `era=`): plays every event tape in the
  corner of the map, steps the calendar through each real event of the era, or shows the Options row.

Interface Size for a probe comes from the profile: point `APPDATA` at a scratch folder whose
`Godot/app_userdata/Slop Inc/profile.json` is `{"settings":{"ui_scale":1.3}}`.

Always look at the screenshots, at Interface Size 1.0 and 1.3 (`scale=1.3`): most layout bugs only show at 1.3.

## 4. Layout and Interface Size

- Base size 1600×900, `canvas_items` stretch, aspect `expand`. Interface Size (Options → Accessibility, 0.8 to 1.3)
  sets the root `content_scale_factor`, so at 1.3 on a 1600×900 window the UI lays out in about 1231×692.
- Screens fit themselves to the space they get:
  - `GameSession._fit_console()`: narrow console below 1440 logical px.
  - `GameSession._fit_origin_panel()`: sheds the description, then the portrait, then popular starts.
  - `CampaignSetup._fit_layout()`: narrow layout below 1500 px.
  - `CampaignResultScreen` `_compact` below 840 px high.
  - `EvolutionScreen._fit_overview()`: smaller specimen and chart on a short page.
  - `TimelineChart`: fewer axis labels when short.
  - `MainMenu._fit_modal()`: the menu windows (Scenarios, Genes, Career Record, Credits) never get taller than the
    window; their lists scroll.
  - `TapeArchive._fit_width()`: drops grid columns, then shrinks the player.
  - `GameSession._set_counter_size()`: resize the rolling HUD counters with this, never with a bare font override
    (the odometer that draws them keeps its own size, and would be clipped).
- Add the same kind of fit, and a probe, for any new screen.

## 5. Art and media pipelines

All use Blender at `%LOCALAPPDATA%\Programs\Blender\blender.exe` (a user-scope install) and Python with Pillow.

- **Specimens and result art**: `tools/specimens/build_specimens.py` models and renders them procedurally in
  Blender Cycles (`blender -b -P tools/specimens/build_specimens.py -- all`, about 35 s), and `finish_specimens.py`
  grades them into `assets/art/` (`--sheet` makes a contact sheet). The older Meshy scripts
  (`tools/meshy_specimens.py`, `tools/render_meshy_specimens.py`) write to the same files: don't re-run them.
  The originals they made are kept in `art_src/specimens/orig/`.
- **Country portraits** (the picture in the origin picker and country panel): `tools/build_country_plates.py`
  (modern) and `tools/eras/make_era_portraits.py` (1919). Both frame with `tools/plate_framing.py`.
  `tools/audit_country_plates.py [--era era_1919]` flags portraits that cut off their country.
- **Tapes**: `tools/tapes/` (scenes, `vhs.py` and `film.py` passes, sounds and music). Lists in `tapes.json` and
  `tapes_1919.json` (traits and plague events) and `tapes_hist.json` / `tapes_hist_1919.json` (real events). Each
  set's scenes live in its own `tape_sets_*.py` module. `vhs.py` and `film.py` rewrite their index from the one spec
  they ran with, so after any build run `python tools/tapes/build_indexes.py`, which merges every spec into
  `assets/tapes/index.json` and `assets/tapes_1919/index.json`; then `make_thumbs.py` and `level_tapes.py`. Big
  frame folders under `art_src/tapes/` are git-ignored and can be regenerated.
- **Portraits, plates and icons**: `tools/eras/make_era_portraits.py`, `tools/render_country_plates.py`,
  `tools/render_trait_icons.py`, `tools/make_app_icon.py` (also writes the `.ico` the export uses).
- **Close-zoom map layers**: `python tools/build_terrain_hd.py <ETOPO_2022_v1_60s_N90W180_surface.tif> <ne_dir>`
  (needs rasterio; the 466 MB ETOPO GeoTIFF and the Natural Earth 10m rivers are downloads, not kept in the repo:
  URLs in the script). Writes `world_relief_hd.png` (16384x8192 hillshade) and `world_rivers_hd.png` (8192x4096).
  Both are red-only images imported with VRAM compression, mipmaps and **channel pack = Optimized**, which makes
  Godot store them as one-channel BC4 (89 MB and 22 MB of video memory). With the default channel pack they come out
  as BC1 and the shading bands; with "high quality" on they double in size as BC7. `*.import` is git-ignored, so
  these two `.import` files are force-added (`git add -f`): a fresh clone would otherwise import the relief
  uncompressed, without mipmaps (384 MB of video memory and shimmering when zoomed out).
- **Ocean depth**: `python tools/build_terrain_hd.py <etopo.tif> <ne_dir> only=bathy` writes only
  `world_bathy.png` (8192x4096; R = log depth, G = sea-floor hillshade); a full run writes it too. Imported as BC5
  (RG, `channel_pack=1`, high quality off, ~45 MB); its `.import` is force-added like the relief's.
- **City names**: `python tools/build_cities.py <ne_10m_populated_places_simple.dbf>` writes `data/geo/cities.json`
  (`[name, lon, lat, pop, capital]`, sorted by population; over 150k people or a capital; names outside Latin-1 use
  the ASCII name because the label font lacks those glyphs).
- **Node glyphs** (`assets/icons/node_*.png`): 192 px, made from the 128 px masters of
  `tools/generate_node_icons.py` with an alpha S-curve so edges stay crisp at 150% scale. Every icon `.import` has
  `mipmaps/generate=true` (the canvas filter is linear-mipmap, so without mipmaps small icons shimmer).
- **Close-zoom detail layer**: `python tools/build_detail_hd.py <bm2016_dir> <ne_dir>` writes `world_detail.png`
  at 16384x8192 RGBA (R night lights, G roads + railways, B urban footprint, A land). Lights come from the eight NASA
  **Black Marble 2016** 500 m colour tiles (`BlackMarble_2016_{A..D}{1,2}.jpg`, URL in the script), decoded at half
  size and mosaicked; the moonlit ground is removed with a morphological opening that is **capped at 0.12** (without
  the cap a big city is wider than the opening and subtracts itself into a flat grey disc), and a warmth gate drops
  snow and bare desert. Urban = Natural Earth 10m urban areas joined with clustered lights. Needs ~6 GB of RAM, ~1
  minute. Imported as BC7 (high quality; ~170 MB of video memory with mipmaps). The shader reads its size with
  `textureSize`, so it does not care whether the layer is 8k or 16k. `tools/build_city_detail.py` (the old 8k
  layer from the 3 km 2012 lights) is superseded.
- **Audio**: ElevenLabs scripts in `tools/elevenlabs_*.py` and `tools/tapes/tape_sounds.py`. They need a key at run
  time; keys are never stored in the repo.
- **Trailer**: v3 (45 s, 6.10, the Revenant) is `tools/trailer/trailer3.gd` (in-game camera script, one plate per
  run), `record3.sh <appdata> <plates>` (capture to `art_src/trailer/v3/`), `edit3.py` (cut; `--stills` writes a
  review frame every half second) on `score_v3b.mp3` (`trailer_music.py <key> v3b`). `edit3.py` reuses `edit2.py`'s
  grading, lens, caption and audio helpers. v2 (`trailer2.gd`, `record2.sh`, `edit2.py`) still builds the 40 s cut.
  Both record scripts write a temporary `override.cfg`. Make sure it is gone afterwards; it is in `.gitignore` and must
  never ship.

## 6. Gotchas

- **Line endings.** About 50 files are CRLF in the working copy (most of `src/sim/`, `GameSession.gd`,
  `WorldMapView.gd`, `EvolutionScreen.gd`, `world_map.gdshader`, `news_templates.json`, many probes) and the rest LF.
  Keep each file's own endings: edit with a tool that preserves them, or in Python read bytes, detect `\r\n`, and
  write back the same. Git Bash's `grep` and `cat -A` hide the `\r`, so check with Python. A `sed -i` rewrites as LF.
- **HDR 2D.** The viewport uses HDR 2D. A screenshot read back with `get_texture().get_image()` must be converted:
  `img.convert(Image.FORMAT_RGBA8)` then `img.linear_to_srgb()`, or it saves too dark.
- **New `class_name` scripts** are not found until `--headless --import` has run.
- **Fonts** load at run time in `ThemeFactory`. Never set a project-wide custom font (it breaks headless runs).
- **Determinism.** `SimRng` state stays within 31 bits so saves survive JSON. Don't use `randf()` in `src/sim/`.
  Inside `SimRng`, call `self.seed()`: a bare `seed()` is Godot's global one. Until 6.2 that bug made every
  campaign play one random stream whatever its seed, so balance numbers from before 6.2 came from a single stream.
- **Freed nodes.** Fit functions can run after a rebuild; keep references untyped or check `is_instance_valid`.
- **Unsigned exe.** Windows SmartScreen warns on first run ("More info" → "Run anyway"). The README says so.
- **Secrets and paths.** Before any push, scan the diff for API keys and for local Windows paths with a username.
  Commits use a placeholder email, not the owner's.

## 7. Releasing

1. Bump the version in three places: `project.godot` (`config/version`), `export_presets.cfg`
   (`application/file_version` and `product_version`, four parts) and the `V6.x` strings in `MainMenu.gd` (footer
   and credits).
2. Run the smoke tests, refresh captures for all three eras, `--import`, export, boot-check.
3. Copy `builds/win64/SlopInc.exe` to the owner's desktop folder (`Desktop\Slop Inc\`), which is where they play.
4. Rebuild the README images if the look changed (`python tools/make_readme_media.py`, which also writes the
   site's shots), commit, tag `vX.Y.Z`, push, then `gh release create vX.Y.Z builds/win64/SlopInc.exe` with notes
   and the exe's SHA-256.
5. The website (https://treymun.github.io/slop-inc/) redeploys by itself: `.github/workflows/pages.yml` runs on
   any push that touches `site/` or `docs/media/`. It assembles `site/` with `docs/media`, the game's fonts and
   the app icon (a sparse checkout; the repository is several GB), so the site holds no copies of its own. The
   page reads the latest release's tag, date and size from the GitHub API and links straight to
   `releases/latest/download/SlopInc.exe`, so it needs no edit per release. Its era switch re-skins the whole page
   (`html[data-era]`, the words in `ERA` in `site/app.js`). Preview it locally by assembling the same folder and
   serving it with `python -m http.server`.
6. The browser version (https://treymun.github.io/slop-inc/play/): `python tools/make_web_maps.py` (only when the
   map art changed), `tools/build_web.sh <godot.exe>`, zip `builds/web/` without its `tapes*` folders, then
   `gh release upload web-build slop-inc-web.zip --clobber` and `gh workflow run pages.yml`. The `web-build`
   release is a prerelease on purpose: it must never become "Latest", or the site's exe links would point at it.

### The web build

It runs the Compatibility renderer, single-threaded (no special server headers), with 2D HDR off
(`hdr_2d.web=false`). What differs from desktop, and why:
- **Map textures.** WebGL leaves a canvas shader 8 texture slots and `world_map.gdshader` uses 12, so under
  `RENDERER_COMPATIBILITY` (`WEB_PACKED`) it reads packed copies from `assets/map/web/` (region ids in the base
  map's alpha, spread ids in `spread_ranks` alpha, relief/rivers/sea depth/sea-floor in one 8k texture, an 8k
  `world_detail`). `WorldMapView._setup_gpu_map` picks them by renderer. They are gitignored and regenerated by
  `tools/make_web_maps.py`, which also writes their import settings (`.import` files are not in git).
- **Colour.** Without HDR the shaders must not convert sRGB to linear: the `hdr_2d` global shader uniform
  (`[shader_globals]` in `project.godot`) is set to 0 by `GameState._ready`, and every shader's `to_linear` /
  `to_srgb` returns its input then.
- **Tapes.** The .ogv files are left out of the .pck (most of its size). `TapeMonitor._play_web` fetches each
  from `tapes/` or `tapes_1919/` next to the page on first play and caches it in `user://tape_cache/`.
- **Size.** About 126 MB of .pck plus a 40 MB engine (10 MB gzipped). The 16k maps never ship to the web.
- **Page and browser behaviour.** The loading page is `tools/web/shell.html` (the preset's custom HTML shell; it
  loads the site's fonts from `../fonts/`). In the browser there is no Quit button, Window Mode is "In the page" /
  "Fullscreen" (`GameState._apply_web_display`, which leaves the browser's own state alone at boot), and photos
  and result cards download through `GameState.web_download`.

## 8. Open ideas

From the 6.2 audits (bots stand in for players; each cell is 8 to 40 games, so small differences are noise):

- **Fungus swings.** On Normal its fortress line wins almost every game and its games are the shortest (about 550
  days against 720 to 900); on Brutal its best line wins well under half. Spore Burst puts it in a second country on
  day 4 from any origin, so Madagascar Spores' "island far from everywhere" never bites. A design fix to try: let
  Spore Burst work only once the origin is established (say 30 days, or 0.1% infected) in
  `SimEngine.can_use_active_ability`, then retune. Single-number tweaks didn't help.
- **Normal is a little generous**: 76 to 78% wins in the 6.2 sweeps against a 65 to 75% target. The lever is
  `standard.cure_points_k` (2.4), but most scenarios run on Normal, so rerun `scenario_sweep.gd` after any change.
- **Prion barely notices difficulty.** Its slow-burn line wins about 60% on both Brutal and Mega-Brutal (the others
  drop to 0 to 30% on Mega-Brutal). Its long silent spread starts the Cure late whatever the settings.
- **Strong starts make difficulty matter little.** A virus from China in 2019 wins nearly every game even on
  Mega-Brutal (the 2019 world is slow to react). Novel Coronavirus says so in its text rather than pretend.
- **Rare burnout with the world dead.** About one game in 2,000 ends in a burnout at 99.9% dead because one remote
  country (New Zealand) was never reached. `_step_stray_carriers` could raise its roll as the last countries remain.
- **World screen search** rebuilds about 1,250 controls each time (`WorldStatsOverlay._rebuild_region_rows`). 6.2
  waits for a 0.15 s pause in typing first; reusing rows would make it instant.
- **Scene changes** take 1 to 2 s behind the transition cover; the main menu (with its live globe) is the slowest.
- **A resumed game starts running** behind the fade-in (two ticks pass before the screen shows). Resuming paused
  is an option.
- Code signing for the exe.
- More scenarios; a custom-scenario loader from `user://scenarios/`.
- Localisation (all text is in code and JSON today).
- `docs/AI_HANDOFF.md`, `DEVELOPMENT_STATUS.md` and `BACKLOG.md` are older and partly out of date. Trust the code
  and this file first.

## 9. Versions 6.10.0 and 6.10.1: the Revenant (zombie pathogen)

6.10.1 polished it (the swarm look, the walking-dead HUD counter, sounds, the Uprising flash) and added trailer v3.

A sixth pathogen whose dead get back up. Sim in `SimEngine.gd` (search "Revenant" / "risen"), data in
`archetypes.json` (`revenant`), `evolution_tree.json` (category `undeath`) and `news_templates.json`.

- **The risen**: a fourth population per country, `rs["risen"]` (global `state.global_risen`, snapshot row index 11,
  `risen_pct`). Of each tick's deaths `rise_rate` get up. The risen count as infectious (`bite`) before the Cure, and
  maul the living outright at any time (cured included): a bitten victim rises at `rise_rate + 0.35`. They rot
  (`rot_rate`, by climate), and armies kill them (`army_day`, scaled by infrastructure, response, chaos, difficulty
  `local_recovery_mult` and the odds of living to dead). Once the Cure is out the armies drill and get better every
  month. The dead with nothing left to eat fall apart within weeks.
- **Hordes** (`_step_hordes`, daily): big risen populations march over land borders (closed or not, some turned back by
  defence) as `mode: "horde"` arrivals carrying `risen`. **Ghost ships** (`by_sea: true`) drift over sea links,
  preferring harbours the dead have not reached, and in the endgame (under 5% of the world alive) seek out every
  untouched island ("last harbours"), so a world of the dead does not lose to a few islands.
- **Endings**: victory needs every living person dead (the risen then count as dead). A Revenant loss is the Cure plus
  armies wiping out the dead; a war that makes no progress for 300 days after the Cure (`dead_stall_ref/tick`) ends
  with the dead contained, so there are no years-long trickles. Own end texts `end_victory_revenant` /
  `end_cure_revenant` (`_fmt_template` looks for `<key>_<archetype>` first).
- **Uprising** (ability): 5% of the dead in every country rise at once (more with Mass Graves), and for 21 days more
  rise, they barely rot and hordes triple.
- **Undeath tree**: a fifth evolution tab shown only for the Revenant (`EvolutionScreen`, colour `COL_UNDEATH`):
  17 traits in Hunger, Rising, Body and Horde lines plus the Dead Tide capstone. New stats: `grave_rise`,
  `uprising_mult`, `hunt_rate`, `drift_rate`, `bite_infect` (plus `bite`, `rise_rate`, `rot_rate`, `horde_rate`,
  `risen_armour`, `risen_alarm`). Undeath traits never mutate and add little to Cure complexity.
- **Look**: the walking dead swarm over the ash in phosphor green (state row 3 alpha, `risen_share` in
  `world_map.gdshader`: drifting, domain-warped gradient noise drawn to cities and roads, a dim halo and bright cores
  that glow at night; value noise there showed as grid blocks). Once the walking dead outnumber the sick, the HUD's
  big counter reads "N WALKING DEAD" in green and the sick move to the sub-line. Uprising flashes the screen edges
  green; hordes arriving moan (`horde_moan.wav`) and ghost ships creak (`ghost_ship.wav`), at most one every 5 s;
  the ability has its own sound (`ability_revenant.wav`; all three from `tools/elevenlabs_sfx.py`). Hordes walk as a knot of green figures and ghost ships are green. HUD, inspector, world
  stats, Disease tab and the timeline chart show the walking dead. Icons `node_rev_*.png` (render_trait_icons.py),
  specimen `specimen_revenant.png` (a dead neuron with virions; `build_specimens.py revenant`). Tapes `ab_risen`
  (MORGUE B / STAND TO), `ab_bite` (NIGHT DESK / BITTEN) and `ab_horde` (BLOCK C / OVER THE TOP) in both eras.
- **Balance** (bot `revenant_rise`, modern): Casual 100%, Normal ~67%, Brutal ~17%, Mega-Brutal 0%; 1919 Normal
  100% (parasite 88%, prion 100% there). Games run long (median ~1000 days on Normal). `tests/rev_trace.gd` traces
  one bot game day by day (`origin= seed= diff= every= watch=<region> until=`); `tools/risen_probe.tscn` screenshots
  a fast-forwarded Revenant game. Scenario NIGHT SHIFT (Germany, Normal) in `MainMenu.gd` and `scenario_sweep.gd`.

## 9a. Version 6.9.0: calmer, better-spaced traffic

No balance changes; the smoke tests pass. All in `src/map/WorldMapView.gd` (and the globe's copy in `GlobeView.gd`).

- **Fewer routes** (`_init_ambient_traffic`): candidates are ranked (major-to-major first, then routes touching a
  major hub, long hauls ahead of short) and no hub takes more than its share: five air or sea routes for a tier-1
  country, two for the rest (one more each in 2019's busy skies). Short hops (under 0.03 map widths for planes, 0.02
  for ships) are dropped, as are most minor links. About 75 air and 100 sea routes in the modern world, down from
  about 130 and 180, mostly with one carrier. Planes fly a little slower.
- **On-screen spacing** (`_draw_ambient_traffic`): carriers never sit closer than about 40 to 50 px, never cluster
  more than two to a 230 px patch of screen, keep clear of the plague's own carriers and the Cure's (last frame's
  positions in `_prio_pts`), and stay under a budget scaled by window size. Each carrier has a `crowd` value eased
  in `_process` on real time, so ones that lose their place fade rather than pop. Ones already showing keep flying
  unless they all but overlap another (no vanishing mid-route); a carrier that lands, leaves the screen or is hidden
  by zoom starts again as a newcomer. Ships anchored off a shut port are exempt (the queue is the point).
- **Quieter look**: ordinary planes and ships are a little smaller and softer, so the red and cyan carriers stand
  out. The dotted flown-path behind each carrier now waits for zoom 2.8 and fades in.
- **Globe**: the traffic setting is now honoured (it read a setting that does not exist), at most 18 carriers
  (10 on Light) with the same spacing, fading toward the planet's edge.
- `tools/vehicle_probe.tscn -- <out dir> [era=<id>] [hud]` captures six views (world, Europe, Asia, Atlantic, two
  close-ups) for checking traffic.

## 9a. Version 6.8.0: the news and the flavour

No balance changes; the smoke tests pass (plus a new almanac check).

- **The almanac** (`data/events/almanac.json`, `SimFlavor._step_almanac`): real events of each era go into the news
  on their real dates (kind `"world"`): 40 for 1919 to 1925, 33 for 2019 to 2024, 12 scheduled for 2026 to 2030.
  Each has the plain `text`, and optional `crisis`, `grim` and `end` wordings for a world with the disease known, a
  tenth dead or most dead (`SimEngine._ambient_phase`). With no wording for the world's state an event does not run,
  unless it is marked `always`. So the Tokyo Olympics open in a calm 2020, are postponed in a crisis and cancelled
  in a grim one. Dates are never shifted (unlike the modern history tapes). Tape events are not repeated.
- **News lists** (`src/ui/NewsStyle.gd`): one row builder for the news peek and the World screen. Each story has its
  kind's colour, its title as a kicker (plain filler has none), a calendar date (tooltip: the day) and its text.
  1919 lists read as typed dispatches (sentence case in the typewriter face). The ticker and toasts keep the full
  telegram. `NewsStyle.kind_color` is the one colour table (the ticker uses it too).
- **Front pages** (`NewsBroadcast._paint_paper`): issue number and the real weekday in the dateline, ears either side
  of the masthead (weather by season, the edition), and copy that opens with a city dateline ("PARIS — ..."). The
  copy is prose in every era: newspapers did not print telegrams.
- **Flavour pass** over `news_templates.json`, `flavor_text.json`, `evolution_tree.json` and `history_tapes.json`:
  anachronisms fixed (a 2019 space telescope, 1919 serum from eggs, plague crosses on 1919 doors, a misquoted
  disinfectant briefing), medicine in the symptom descriptions corrected (pneumonia, oedema, sepsis), weak lines
  rewritten and thin pools (adverts above all) filled out.
- `EraStyle.era_desc` rewords trait text for 1919 so it never promises plane travel; 1919's `srb` is the
  Kingdom of SCS (its name until 1929).

## 9a. Version 6.7.0: map and interface polish, and a website

No gameplay or balance changes; the smoke tests pass unchanged.

- **Ocean** (`ocean_color` in `world_map.gdshader`): shelves, slopes and trenches from `bathy_tex`, with a faint
  sea-floor hillshade that strengthens as you zoom in. 1919 gets a muted version.
- **Infected land** keeps its relief (`blood * (0.34 + 1.12 * relief)`), so mountains read through the red.
- **Closed-border stripes** are thinner and tighter close up (`s_close`).
- **Clouds** have crisper edges and more form; the **day/night line** has a golden glow (`terminator_glow`, warmer on
  land, dimmed in 1919).
- **Dying cities** fade through an ember glow (`light_ember`) instead of blinking straight off.
- **City names** (`WorldMapView._draw_city_labels`): from zoom 2.45 with country names set to All and the
  `city_names` setting on (Options > Map & Camera). The population floor drops as you zoom; at most `CITY_MAX` per
  frame, placed on a coarse grid (`_city_grid`) that also respects country labels. Red when the country is
  infected, dim when it is dead; capitals get a square. In 1919 `data/geo/era_1919/city_names.json` gives period
  names (Petrograd, Danzig, Bombay; `Name@lon` tells apart two places with one name) and drops cities not founded yet.
- **Traffic**: planes and ships grow slightly near MAX_ZOOM; longer contrails with a haze; ships leave a foam wake
  along their lane from zoom 2.6.
- **Hover card** has a routes row (air, sea and land: open, closed or none) above the trend line.
- **Modals** (`ThemeFactory.pop_in`): the root fades and the main card (`_main_card`, the largest panel) slides up
  16 px and scales from 0.98. Uses metas `pop_tw` / `pop_y0`; always check `has_meta` before `get_meta`.
- **Disease screen**: the purchase ripple follows the curved links, and newly affordable traits flash a ring.
- **Notices**: a repeated notice bumps "xN" on the card that is showing instead of queueing again. The last 30
  (`NOTICE_HIST_MAX`) are kept; a NOTICES chip in the corner or the N key opens the list (Esc closes it).
- **Colourblind mode** is now a choice, `cb_mode` = off / rg / by. `high_contrast` is derived from it in
  `apply_settings()` and still drives the healthy-town colour; old profiles with high contrast on migrate to `rg`.
  The shader's `cb_mode` uniform swaps the Spread, Reach and Cure ramps, and `_LensLegend.CB_RAMPS` matches them.
- **Fixes from a full screenshot review.** `ThemeFactory.pop_in` waits one frame before the rise (the card's
  container had not centred it yet, so Options opened stuck to the top edge). The HUD odometers clip to the line of
  text (`_Odometer.fit()`; rolling digits used to show above and below the counter). `MainMenu._fit_left_col()`
  drops the globe readout and then wire-feed lines until Quit to Desktop fits (it fell off the screen at 1.3x and
  in 2019). The cloud domain warp is +-0.5 cells (at +-0.8 it folded and combed the clouds into streaks); cyclone
  arms are broken up by the cloud noise. The end-of-game dead world (`replay_lift`) is rust-red with the odd ember
  instead of tan. Era tiles on the setup screen keep their line art clear of the text. Trait names in the Disease
  overview have tooltips (a narrow column trims them).
- **Keyboard navigation** (`GameState._setup_keyboard_nav`): arrows, Tab or Enter with nothing focused grab the
  first button of the top `kb_nav_root` node (Options, the pause menu, the main menu's modal layer; else the
  scene, but not GameSession). An amber ring (`_FocusRing`, CanvasLayer 126) eases between focused controls and
  hides as soon as the mouse moves.

## 9a. Version 6.6.0: close-up map detail and a new Options window

No gameplay or balance changes; the smoke tests pass unchanged.

- **Map close-up** (`world_map.gdshader`, all behind `map_detail`, Options > Graphics > Close-Up Detail, off on
  the Low preset). Zoomed in (`dz`/`dzc`): real ~2 km relief from `relief_hd_tex` (contrast lifted about flat
  ground) in place of the 10 km hillshade; rivers from `river_hd_tex` traced crisp with a bicubic sample and an
  `fwidth` threshold; roads re-sharpened the same way from `detail_tex` and the blurred far-zoom road glow mostly
  dropped; city lights bicubic. Country fill and borders use `region_vote` (a 4x4 B-spline-weighted vote over the
  nearest-sampled region ids) so they follow curves instead of atlas texels, and borders are drawn from the vote
  margin. Below `px < 1.0` the spread ranks use `spread_mask` + `sample_rank_m`: the country-masked lookup over 4x4
  cells with B-spline weights (one id mask per pixel shared by all outbreak layers), so fronts are curves, not
  25 km cell steps. The old procedural ridge noise is gone. At MAX_ZOOM on 900p an atlas texel is ~2 px and a
  spread cell ~5 px; the 16k relief is ~0.5 px per texel there (1:1 at 4K).
- **Close-up lights and towns.** `world_detail.png` is now 16384x8192 from the 500 m Black Marble 2016 tiles (was
  8192 from the 3 km 2012 composite), so towns are points and city shapes rather than smeared veins. The procedural
  city-block Voronoi uses full jitter plus a cell-scale warp so blocks don't line up in rows (they read as square
  pixels at QHD). Checked at 2560x1600 with a profile whose resolution is 2560x1600 (`--resolution` alone is
  overridden by the saved profile).
- **Settings.** `GameState.DEFAULT_SETTINGS` is the one list of settings and defaults (`settings` copies it, the
  reset uses it, `reset_settings_keys()` / `is_setting_default()` serve Options). New: monitor, frame rate limit
  (`Engine.max_fps`), save power in background (15 fps unfocused, `GameState._notification`), FPS counter
  (`_apply_fps_overlay`), line MSAA (`root.msaa_2d`), glow strength, map brightness and screen vignette (shader
  uniforms; the vignette switch also hides the HUD tension vignette), country names all/large/none and name size,
  zoom speed, invert zoom, edge panning, news preview toggle, announcer and ambience volumes (`AudioManager`),
  pause when the window loses focus (`GameSession._notification`) and reduce flashing (country arrival flash,
  border snap and first-case flicker in `WorldMapView`). `apply_window_resolution` no longer re-centres a window
  that is already the right size (it used to snap back on every volume change).
- **Options window** (`OptionsModal.gd`, rewritten). Every row is one entry in `_schema()`; pages, search
  (Ctrl+F, matches titles, descriptions and tags across pages), the amber "changed" dot, the per-row reset arrow,
  dimmed dependent rows (`on` / `on_val` / `on_not`), Reset This Page and Reset Everything (each needs a second
  press) all come from it. New page Map & Camera. Ctrl+Tab cycles pages. Sliders save 0.4 s after they settle;
  Interface Size applies when the slider is let go. `tools/options_probe.tscn -- <out> [scale]` captures the states
  the screenshot run does not reach.

## 9a. Version 6.5.0: readability, fewer boxes, live specimen, Auto-Collect

No gameplay or balance changes; the smoke tests pass unchanged.

- **Fixes.** Closure tags at one spot group into one ("3 PORTS SHUT", `WorldMapView._draw_closure_flashes`); the
  Modern display font keeps its word spaces (`ThemeFactory.FONTS` takes a 5th "extra word space" value); the globe's
  cloud shell no longer tears (`GlobeView` shell hash); country names step off markers (`_marker_rects`,
  `extra_marker_rects` for overlays such as the results origin tag).
- **Map.** Calmer settled red, thinner zoomed-out traffic, border tape softer from far away; Spread, Reach and Cure
  each show a colour key under the mode buttons (`GameSession._LensLegend`). A country's name flares red with a rule
  under it for a few seconds at its first case (`WorldMapView._scan_first_cases`).
- **Fewer outlined boxes (Modern).** Gene chips (padlock icon for locked ones), tabs, buttons, cards, panels, text
  fields and picker chips lose their outlines; the ready pulse on HUD buttons is a soft glow fill with a lit left
  edge instead of a breathing outline (`GameSession._PulseRim`).
- **Filled space.** Setup shows the special ability and how the pathogen plays side by side, plus a STARTING
  STRENGTHS strip (`CampaignSetup._StrengthStrip`); the menu shows the globe's own outbreak; the Disease page shows the
  ability and whether it is ready.
- **Live specimen.** The Disease page's well (`EvolutionScreen._OverviewAperture`) is a microscope field: cells of
  the pathogen's own shape thicken as the world gets sicker, the stain follows infectivity/severity/lethality, the
  specimen reddens with lethality, and a ring of ticks inside the rim records every trait (amber transmission, red
  symptoms, blue abilities, violet for its own mutations).
- **Charts** scale to their data (`TimelineChart._scale_top`, economy plotted as ECON. LOST); a very short chart keeps
  just the floor and top labels.
- **World screen** BORDERS column: air, sea and land gates as icons, struck through when shut (`_GateStrip`).
- **End game.** Front pages print the campaign's own reports; when the event log (last 140 entries) no longer holds
  an early edition's dates, its copy is written from the snapshots (`NewsBroadcast._paper_body_from_figures`).
  The replay tint is a warm sepia. Clicking a "How it happened" line jumps the replay to that day.
- **HUD news peek.** Resting the pointer on the headline drops the last six reports under the bar (`_NewsPeek`).
- **Auto-Collect Tokens** (Options > Gameplay, `auto_collect`, off by default, with a warning that it can flatten a
  game). Tokens are collected through `SimEngine.collect_bubble`, the same as a click, for the full amount and with no
  score cost, a beat after they appear (`GameSession._auto_collect_tick`); GRAB ALL hides while it is on.
- `CaptureScreenshots` adds `07l_news_peek.png` and prints an `AUTO-COLLECT:` line as a check.

## 9a. Version 6.4.0: visual, spectacle & anti-slop UI overhaul

Three consecutive high-craft visual and UI passes over the entire game while preserving simulation determinism, accessibility (`reduced_motion`, `high_contrast`), Photo Mode (`H`), and distinct era identities (`1919`, `2019`, `Modern`):

- **Wave 1 — Core Visual Clarity & World Feedback (`WorldMapView.gd`, `world_map.gdshader`, `EvolutionScreen.gd`, `GameSession.gd`)**: Added live Cure Lab beacons, disruption glitch bursts, and Cure-release radial shockwaves; reshaped 4-state global map contrast curves (uninfected, infected, fallen, cured); added visible border-lockdown and quarantine snap animations; added living bio-flow pulses and golden symptom combo bridges in the Evolution hex web; added reactive HUD tension vignette and era-matched breaking-news sweep bar.
- **Wave 2 — Spectacle, Globe Parity, Dossiers & Micro-Juice (`GlobeView.gd`, `WorldMapView.gd`, `CountryInspector.gd`, `country_portrait.gdshader`, `TimelineChart.gd`, `WorldStatsOverlay.gd`, `CampaignResultScreen.gd`, `GameSession.gd`)**: Built archetype signature active-ability map/globe FX + HUD buff timer rail; brought 3D Globe to parity with Cure flights, oriented aircraft/steamers, ambient traffic, and elevated 3D cloud parallax; upgraded Country Inspector with era viewfinder overlays, Cure Lab ribbons, 3-Hub open/closed icon strips, and peak sparklines; added milestone timeline pins, consortium research bars, and results verdict spotlight + origin replay HUD; added glass bio-bubbles, ship Kelvin bow wakes, twin jet contrails, and early Patient Zero crosshair.
- **Wave 3 — Whole-Game Anti-Slop UI Overhaul (`ThemeFactory.gd`, `MainMenu.gd`, `CampaignSetup.gd`, `OptionsModal.gd`, `GameSession.gd`, `CountryInspector.gd`, `EvolutionScreen.gd`, `WorldStatsOverlay.gd`, `TimelineChart.gd`, `CampaignResultScreen.gd`, `WorldMapView.gd`)**: Replaced generic dark-mode SaaS styling in the Modern skin (`Inter`, `14–999px` rounded pills, white iOS segmented thumbs, red neon CTA halos, iOS toggle bubbles) with a precision-machined "Crisis Ops" visual language (`Barlow-Bold`/`SemiBold` + `IBM Plex Mono SemiBold`, `2–3px` bevels, hairline steel frames, arterial crimson plates, machined alloy slide switches, subtle corner registration ticks); replaced Campaign Setup's orange specimen glow with a dark-field electron microscope aperture; unified Era tabs and Gene chips; fixed Evolution Disease tab symptom clipping, uneven trait columns, and double-boxed chart; deduplicated Country Inspector's middle tag to show live Cure/Response status; shifted `TimelineChart`'s playhead tag clear of milestone pins; updated `export_presets.cfg` so `Barlow-Bold.ttf` and `IBMPlexMono-SemiBold.ttf` ship in the Windows export.

## 9a. Version 6.3.2: bug-fix release

A broad review and bug-fix pass across simulation data, gameplay logic, audio/session wiring, HDR 2D shaders, map/globe overlays, and responsive UI:

- **Geo data & simulation (`data/geo/`, `SimEngine.gd`)**: Removed bogus cross-ocean `land_links` in modern (`jpn<->rus`, `twn<->chn`, `cbn<->ven`, `pac<->png`) and 1919 (`ita<->tur`), added `bgr<->tur` in 1919, cleared sea hubs on `geo` and `ken`, switched `land_open` checks to `land_links`, fixed Bacteria Adaptive Resonance pre-combo salience clamp, set mutated devolve delta to `+2` DNA, blocked removing prerequisite nodes required by owned children, gated late-symptom Cure rollback (`sym_rb_`), emitted `collected` events for `collect_all_bubbles()`, allowed post-cure Fungus spores in `_step_arrivals()`, preserved response/closure/heat updates on zero-active countries, halted collapsed-country corridor launches, scaled `explain_blockers()`, and synced victory 100% collapsed counts.
- **Session, audio & save/load (`AudioManager.gd`, `GameState.gd`, `GameSession.gd`, `MainMenu.gd`, `CampaignSetup.gd`, `FormatUtil.gd`, `EraStyle.gd`, `EraIntro.gd`)**: Added ref-counted music/crackle ducking and volume preservation; fixed borderless monitor offset & windowed resize; restored `ui_state` on load (`selected_region_id`, `map_mode`, tutorial progress) with Resume error modals and Cure-100 crisis music; fixed 1919 scenario thumbnails, copy, ASCII minus signs, serum cinematic, Cure 50/90 toasts, clipped date label (`_date_clip`), compact top bar, era-aware history tapes, globe `KEY_R` reset, and photo-mode PiP suppression.
- **Shaders, map & globe (`old_film.gdshader`, `sepia_photo.gdshader`, `ui_backdrop.gdshader`, `world_map.gdshader`, `WorldMapView.gd`, `GlobeView.gd`)**: Added linear↔sRGB conversion and black gating to HDR 2D film/photo shaders, gated `ui_backdrop` margin rule, scaled `world_map` restored lights uniformly by `light_gain`; fixed `dead_cov` double division, antimeridian route math, 1919 Cure steamers using `sea_links`, horizontal wrap overlay/label replication, colourblind token tints, `GlobeView` WASD/reset camera, horizon-split arcs, Tier 2 labels, edge token pips, and pop FX.
- **UI & accessibility (`ThemeFactory.gd`, `TapeMonitor.gd`, `OptionsModal.gd`, `EvolutionScreen.gd`, `CountryInspector.gd`, `WorldStatsOverlay.gd`, `TimelineChart.gd`, `NewsTicker.gd`, `NewsBroadcast.gd`, `OutbreakCard.gd`)**: Decoupled `TapeMonitor` archive skin/static/ducking; fitted modals, Overview/Evolve screens, `CountryInspector` (era wealth tiers), `WorldStatsOverlay` columns, `TimelineChart` hover/`0%` labels/colourblind palette, `NewsTicker` reduced-motion/telegraph hold, `NewsBroadcast` single film pass & tape bounds, `OutbreakCard` wrapped feats, and `ThemeFactory` compact ornaments & tween races.

## 9a. Version 6.3.1: the tapes fixed up

A quality pass over all 47 event and history tapes.

- **Real people.** The modern history tapes filled their crowds with hand-built peg figures and the 1919 street films
  with block mannequins. Every visible person is now a rigged Meshy character, cloned with tints, time offsets and IK
  gestures: `tools/tapes/hist_people.py` (modern) and `crowd()`/the clone code in `tape_sets_hist_1919.py` (1919).
- **Poses.** The sitting clips (`Chair_Sit_Idle_M`, `Dozing_Elderly`) carry a 0.3-0.4 m hip offset; seated people
  are now placed for it. Standing idles play only calm windows (`Mirror_Viewing` frames 0-18 or 150-176).
- **Sound stays in sync.** Every ev_ spec now pins `fx.events` to its events, so animation changes can't move cues.
- **Fixes:** syringes reach arms (`arm_at: "auto"`, `jab_contact()`), masks show, caps fit heads (the soldier's
  built-in helmet is cropped first), blankets drape bodies (`drape_blanket()`), boxes rounded (`soften()`),
  1918-era poster wording, calendar dates. `make_textures_ev_1919_fix.py` writes the replacement textures.
- **Stickers.** The event-tape label shows just the campaign date (the "POSTED" prefix cut labels off).
- **Careful:** `tapes_hist_1919.json` is now edited by hand; re-running `make_specs_hist_1919.py` would undo these
  films' changes. Same for any generator behind `tapes_1919.json` / `tapes.json` ev_ entries.

## 9b. Version 6.3: event and history tapes

The plague's big moments and real events of each era now play found tapes, like the trait tapes.

- **Event tapes.** `src/ui/EventTapeFeed.gd` (under the HUD, above the map) slides a small monitor in under the
  news ticker, plays the tape once with its set's score (ducking the game music) and slides it away; click to
  dismiss. Each tape plays once a campaign, recorded in `SimState.flavor["ev_tapes"]` (the sim never reads
  `flavor`, so saves and determinism are unaffected). `GameSession` triggers them: the first case abroad, the
  disease discovered, the first lockdown, Cure research started, half done and finished, riots, a fallen nation,
  every country infected, and deaths passing the first, 1%, 10% and 50% (`_check_death_tapes`). It hides the tape
  while the Evolve, World or Options screens, photo mode or the end of the game are up. `ev_extinction` (victory)
  and `ev_cure` (defeat) play in the end broadcast instead (`NewsBroadcast`).
- **Campaign dates.** Event tapes happen on the campaign's own date, not on the tape's. The camcorder event tapes
  are encoded without the burned-in date and time (`"clock": false` in the spec's vhs block; `vhs.write_index` then
  writes the start time as `"clock"` in the index). `TapeMonitor` draws the clock over the picture itself: the
  campaign date (`stamp`, set by `EventTapeFeed` and `NewsBroadcast`) above the tape's own time of day, ticking, in
  the same 5x7 font, through the CRT shader (`osd_tex`). The stickers show the campaign date too (camcorder and
  1919 films). The archive shows the date each tape was first seen (career `tape_dates`). Trait tapes keep their
  burned-in 1997 dates.
- **History tapes.** `data/events/history_tapes.json` lists real events per era with their dates (1919 to 1922,
  2019 to 2021, 2026 to 2029). `GameSession._check_history_tapes()` checks once a game day; on the event's date the
  headline goes on the news ticker (display only, no sim effect) and the tape with the same id plays. Events dated
  before the campaign's start never play; "modern" starts on 14 March of the computer's current year.
  The headline holds the ticker for 10 s (`HISTORY_HOLD_MS`) against routine filler (ambient, world, economy,
  advert, letter); urgent stories still replace it at once.
- **Sets.** 2019 and today play the 1997 camcorder tapes in `assets/tapes/`, 1919 plays the old films in
  `assets/tapes_1919/`. Scores: `music_bulletin` (plague events), `music_archive` (real events),
  `music_newsreel` (1919 real events); the 1919 plague films use the trench scores.
- **Setting.** Options → Gameplay → "Event Tapes" (`event_tapes`, on by default).
- **Tape Archive** groups tapes into Traits, Events and History sections.
- **Captures.** `CaptureScreenshots` turns event tapes off so the map shots stay clear, then shoots one on purpose
  (`07k_event_tape.png`). `make_readme_media.py` also builds `docs/media/tapes.webp`, six tapes looping in a grid
  (the list is `REEL` at the bottom of the script).
- **Profile migration fix.** `GameState._migrate_old_user_dir()` used to copy the old Clade Zero autosave again
  whenever there was no Slop Inc autosave. It now copies once, only when there's no Slop Inc profile yet.

## 10. Version 6.2

A polish release. Nothing new to play; a lot put right.

- **The seed bug.** `SimRng._init` never seeded the generator, so every campaign ran the same random sequence
  whatever its seed (first flights, token drops, mutations). It now calls `self.seed(seed_value)`. Old saves store
  the generator state, so they carry on exactly as before. Any balance numbers from before 6.2 came from one
  sequence; `docs/BALANCE_DATA.json` was rebuilt after the fix.
- **Balance.** Mega-Brutal's Cure is faster (`apex.cure_points_k` 2.35 to 2.6): with the same seeds and every
  origin, it went from 33% wins to 20% (target 15 to 25), against Brutal's 46%. The main sweep's difficulty rows give
  Mega-Brutal only five easy origins, so read them with care. East Asian Drift lost its free gene (it is labelled Brutal and now plays like it). Catalytic
  Harvest is 15% more DNA per token (was 25%; it was the strongest gene by far). Novel Coronavirus stays Normal and
  says it is the gentlest historical outbreak: it wins almost every game on any difficulty, so harder settings
  only made the label dishonest.
- **Victory counts the whole world dead.** When the last people die, any stragglers still counted as healthy,
  sick or recovered are moved into the dead, so the end screens show 100%.
- **Tokens.** `WorldMapView._layout_tokens()` places every DNA and Cure token once per frame. Off-screen tokens
  pin to the edge of the clear map (never under the country panel) and step apart so they don't stack. On the
  wrapped map a token shows on the copy of the world nearest the middle. Check with `token_edge_probe`.
- **HUD counters.** The rolling digits (`_Odometer`) took the old font size when the console went compact, so it
  read "0 DEA" at large Interface Sizes. `_set_counter_size()` sets both. Each digit is now placed by measuring
  the text before it, so digits never drift.
- **Windows that fit.** `TapeArchive._fit_width()` drops grid columns and shrinks the player on narrow windows.
  `MainMenu._fit_modal()` caps Career Record, Scenarios, Genes and Credits to the screen height; their lists
  scroll inside. Tape tiles without a label show the trait's name.
- **Text.** A full proofreading pass: the scenario history notes are more accurate, British spelling throughout,
  "Spore Burst" in headlines, "a month" not "one months", minus signs (−) in the Disease screen, 1919 telegram
  wording ("PER CENT") and an era-styled news tooltip. The 1919 Cure no longer credits the League of Nations.
- **1919 sense.** No Planes gauge in an era without flights; the tutorial says ports and railways.
- **World screen search** waits for a pause in typing (or Enter) before rebuilding the list, so typing stays smooth.
- **Cinematic date line.** A dark plate sits behind the "DAY n · date" line so it reads on a bright map.
- **Captures show a real ending.** `CaptureScreenshots` plays a lethal bacteria to a true victory (seed 424242)
  for the results and news screens rather than staging one. It prints `capture ending: ...`.
- **New tests and probes.** `tests/scenario_sweep.gd` (bots on every scenario), `soak_probe`, `token_edge_probe`,
  `modal_probe`. The smoke test switches off random mutation in its detection check, since real seeds can now
  mutate a visible symptom.

## 11. Version 6.1

- Origin picker: the panel never runs off screen. Long names wrap, and it sheds detail on short screens.
- The map scrolls past both edges and wraps, so East Asia, Japan and the Pacific can be centred and picked.
  The camera keeps targets clear of the HUD.
- Ten historical scenarios (five in 1919, five modern), each with a short history note.
- End-of-game cinematic (`NewsBroadcast`): the map was close to black once the world had died, and the papers
  and tape dimmed it further. Now, with `replay_lift` at 1, the dead land is a relief-lit rust and the night side
  is lifted (1919 had no city lights, so its night land was black). The dimming behind the papers and tape is
  lighter (`DIM_PAPERS`, `DIM_TAPE`). In 1919 the newsreel titles no longer vanish while the film plays: a
  `BackBufferCopy` gives the film filter a fresh copy of the screen. Check it with `broadcast_probe` (`era=`,
  `lift=` to compare).
- The front pages sit clear of the headline. The results replay uses the same lift, and the results screen fits
  short windows.
- Interface Size 1.3 pass: campaign setup, HUD console, Disease overview and results screen all fit.
- New app icon and menu emblem. Specimen and result art pass. 1919 map and portrait framing pass.
- The GitHub page was redesigned, with a banner, era strip, trailer and screenshots.
