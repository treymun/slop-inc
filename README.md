# Slop Inc 8.1

**Windows x64** · [Download SlopInc.exe](https://github.com/treymun/slop-inc/releases/download/v8.1.0/SlopInc.exe) · [Release notes and checksum](https://github.com/treymun/slop-inc/releases/tag/v8.1.0) · [Player guide](docs/STORY_CAMPAIGNS.md)

![The control room, a globe on a CRT, a desk phone and a lit ON AIR sign](docs/screens8/signal.jpg)

Berlin, 02:13. Ward B has just posted eleven seconds of security video. Mara Weiss recognises the drawers at the back of the room. She recognises the nurse on the tape, too.

The recording was made four years before she was born.

**Slop Inc** is a single-player strategy horror game. Steer a fictional outbreak across a changing world. Decide who gets the last working transmitter. Read the letters that arrive after a city drops off the air. What you tell the public and what you keep in your file can lead to very different endings.

## Start here

Download the standalone **SlopInc.exe** above and run it on 64-bit Windows 10 or 11 with a Vulkan or DirectX 12 capable graphics card. All game data is embedded. The EXE is unsigned. The release page lists its SHA-256.

- For the mystery, choose **Scenarios → Stories → Night Shift → Play story**. Inspect the tape, try an edit and decide who gets a copy. Press **J** during play to reopen the account. The [case guide](docs/CASE_FILES.md) has a few pointers for the first night.
- For the strategy game, choose **Tutorial** or **New campaign**. Choose a year, turn the specimen and pick a starting country. Regular campaigns play without story or district choices. Press **L** and choose **Signals** (**Wires** in 1919) to see which newsrooms can still report. Each of the six strains has its own way of spending DNA.
- For a seat in the newsroom, choose **Observe**. Open the desk with **B** and tune in with **W**. In a story, witnesses make their own calls when time runs out. Observation earns no career credit.

| Night Shift · The inventory | Berlin · Waiting hall |
| --- | --- |
| ![First assignment and working copy](docs/screens8/night.jpg) | ![A morning on the street outside the waiting hall](docs/screens8/berlin.jpg) |

## Three editions of the world

Move between an atlas and a globe. Follow the day into the night, watch routes close and revisit a street after its lights go out. Every playable country has its own street composition with a second camera. The districts are stylised reconstructions. Locations, witnesses and the outcomes of your intervention are fictional.

![Campaign globe looking toward Europe and North Africa](docs/screens8/globe.jpg)

| 1919 · The Evening Gazette | 2019 · SNN World Report | Present day · SNN Live |
| --- | --- | --- |
| ![A printed dispatch with an illustration of Paris](docs/screens8/paper.jpg) | ![Nina Park at the television desk](docs/screens8/cable.jpg) | ![Jo Ellis on the overnight desk](docs/screens8/midnight.jpg) |

- **Twelve districts** can call on you for help in story scenarios. Send a crew or leave the decision to someone there. Routes, local services and earlier promises affect what arrives. Keep the receipt.
- **Nineteen cases** have four principal outcomes apiece. Work on a telephone exchange, fold a directory or match the reply inside a container. Nine original stories include an unlockable second account of Night Shift. Ten alternate histories revisit an event through the eyes of a witness.
- **The recording archive** includes 69 remastered originals, 70 originals carried over from 8.0 and the 13 story recordings introduced in 8.0. The seven optional **Dead letters** in the archive lead to a separate Bell Street recording. Press **U** for **Lost & found** to look for missed recordings in completed campaigns.
- **Six presenters** work across three eras. A bulletin can be interrupted, corrected or lost. Some reports are carried in print and captions only. The score responds to your campaign, from the first bulletin to the final silence.
- **A finished world** leaves a documentary, a private record and a map of what changed. Branch at a saved chapter and compare two outcomes. Make a challenge in the scenario workshop and share its code.

<details>
<summary>Inside the press room and the district office</summary>

| 1919 · The Proof Room | A signed receipt |
| --- | --- |
| ![Hart presents the paper alongside a locator map](docs/screens8/proofroom.jpg) | ![The district copy shows the terms and cost of a decision](docs/screens8/ledger.jpg) |

![First comparison after a finished 2019 observer run](docs/screens8/branches.jpg)

</details>

## At the map

| Default input | Action |
| --- | --- |
| Space · 1–4 · 5 | Pause, pick a speed or advance to a major event. Shift + 5 stops within a week. |
| Drag · wheel · F | Move the view, zoom or find a place |
| G · L · R | Switch atlas and globe, open layers or reset the view |
| Q or E · Tab | Open evolution or the world figures |
| N | Recent notices |
| J · C | Case file and district services in story scenarios |
| B · W or T at the desk | Read reports, watch the selected item or open the programme guide |
| H · F11 · F12 | Enter photo mode, toggle markers or save a PNG |
| F1 · Esc | Read the field guide or back out |

Options has a searchable list of controls, a controller pointer, letter remapping, colour and text settings, motion and flash reduction, separate street detail and sound controls. The recordings contain disturbing fictional events, interference and flicker. For a quieter session, disable automatic tape previews and read the evidence on paper.

## Returning players

Keep a copy of the entire `%APPDATA%\Godot\app_userdata\Slop Inc` folder before using an older release with the same profile. Regular campaigns resume without pending decisions. Earlier choices stay on file. Saves from optional story scenarios keep their previous story schedule.

## Build and credits

Use Godot 4.8 stable with the matching Windows export templates. Run these commands in the project root from PowerShell.

```powershell
New-Item -ItemType Directory -Force builds/win64 | Out-Null
godot --headless --path . --import
godot --headless --path . --export-release "Windows Desktop" builds/win64/SlopInc.exe
```

See the [engineering and test guide](docs/REMASTER.md), [asset credits](docs/ASSET_CREDITS.md) and [story and workshop guide](docs/STORY_CAMPAIGNS.md).
