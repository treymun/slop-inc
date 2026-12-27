# Story campaigns

Open **Scenarios → Original Stories**. Each of the eight starting stories has two decisions and four endings. The ending closes that chapter. Your campaign continues on the map.

**Night Shift** plays both choices before dawn. Other stories give you time between chapters. Your journal shows the date of the next edition and the progress of any optional objectives. Each decision creates a checkpoint in the campaign archive. Branching from a checkpoint lets you try the other choice without changing the saved original.

While a story is open, use **Tab** or the arrow keys to move between choices and **Enter** to select. **Page Up**, **Page Down**, **Home** and **End** scroll long reports. With reduced motion or reduced flashing turned on, the story opens on a still. Use **Play Footage** to watch the clip or **Show Still** to stop it. A still also counts toward the Tape Archive when event tapes are enabled.

Press **J** on the map or use **Journal** from the pause menu to read the dispatches again. You can follow or mute a correspondent on the news wire. Either way, their letters stay in the journal. A map clue points to a country on the map or globe. Select that country to collect the evidence. Use **Reveal & Collect** in the journal if you get stuck. Solve both clues for 4 DNA and a final message that changes with your ending.

Each era has its own correspondents, broadcaster and two interruptions. The second broadcast remembers your choice in the first. These reports also appear in regular campaigns, outside the tutorial.

## Watch recovered footage

Open **Tape Archive** from the main menu. Choose camcorder tapes or 1919 films. **Found Only** hides the static tiles. Select a thumbnail or press **Play** to begin with the first recovered clip. Use **Prev** and **Next** to step through the collection. You can switch filters without interrupting playback. Two of Mara’s endings reveal something extra, one in the archive and another in the original stories list.

## Make and share a challenge

Open **Scenarios → Create & Share** to set a starting country, era, seed, difficulty and character. Write an opening and two endings. The first choice pays 3 DNA immediately. The second pays 6 DNA if the player collects three tokens within 30 days.

Two options work independently.

- **Second choice** turns the original two endings into follow-up dispatches on day 24. Give each dispatch two choices and write the four possible endings. The first option in either branch pays 2 DNA now. The other pays 5 DNA in 12 days.
- **Map clues** adds two locations after any ending. Pick two different countries on the selected era’s map. Give each a clue, an evidence title and a message for the discovery. Both locations must be found in order. The reward is 4 DNA.

Use **Play Your Story** to try the draft. **Save** keeps it on this computer. The menu remembers the 20 most recent saved or played challenges. **Copy Code** and **Copy JSON** put the start on the clipboard. Neither uploads anything.

You can switch between scenario tabs while writing. Save before closing the menu or loading another community story. The counters beside longer fields turn amber when the text is empty or exceeds its limit. Line breaks in the editor become spaces in the shared text.

To play someone else's challenge, paste a code or JSON into the box at the top, select **Load**, check the preview, then choose **Play Loaded**. Community stories also populate the editor. A shared code carries a starting position and story, so other players can make their own choices.

### Example challenge

```json
{
  "version": 1,
  "story_id": "community",
  "title": "The Last Train",
  "thread": "Robin Bell",
  "prompt": "The train has arrived with every seat empty. One suitcase is still warm.",
  "left": "Open the case",
  "first": "A tiny train circles the lining, right on time.",
  "right": "Board the train",
  "second": "Everyone you know is waiting in the next carriage.",
  "era": "modern",
  "starting_region_id": "gbr",
  "archetype_id": "bacteria",
  "difficulty_id": "standard",
  "strain_name": "Night Express",
  "seed": 140319,
  "modifier_ids": []
}
```

### Optional fields

Add either or both fields below to the example object. With `branches`, the original `first` and `second` texts become the next dispatch on their respective routes. The two objects inside `branches` provide their choices and endings in A, B order.

```json
{
  "branches": [
    {
      "left": "Lift the engine",
      "first": "The passengers in the tiny windows point up at you.",
      "right": "Check its clock",
      "second": "It stops when the station clock starts."
    },
    {
      "left": "Ask for a ticket",
      "first": "Their tickets are for the day you were born.",
      "right": "Pull the brake",
      "second": "The train stops in front of your childhood home."
    }
  ],
  "trail": [
    {
      "region_id": "fra",
      "clue": "Find a station in Paris.",
      "title": "The left luggage office",
      "text": "A porter hands you the lost ticket. Its destination is Rome."
    },
    {
      "region_id": "ita",
      "clue": "Trace the ticket to Rome.",
      "title": "Platform zero",
      "text": "The same porter hands you your suitcase."
    }
  ]
}
```

The code is a `SLOP1-` prefix followed by Base64-encoded UTF-8 JSON. Both formats accept at most 8192 characters. The loader checks the era, country, starting options, route lengths and text fields before building a campaign. Rewards come from fixed templates. No scripts or asset paths are imported.

## Development

- `data/events/story_campaigns.json` contains the authored decision trees, clues, optional goals, contacts and world broadcasts.
- `src/sim/StoryCampaign.gd` owns the state under `SimState.flavor.story`. It uses no random draws. Choices and investigations are timestamped in the action log. Timed rewards settle on the daily clock and when using an ability.
- `src/ui/StoryDirector.gd` presents choices, saves pre-choice checkpoints, runs the journal and displays the bonus reel. The original story ending unlocks are stored in the profile.
- `src/sim/ChallengeCode.gd` validates challenges. `src/ui/ScenarioWorkshop.gd` handles editing and the clipboard.
- `godot --headless --path . --script res://tests/test_stories.gd` exercises 36 original paths, a hidden opening, save and resume, map clues, both sharing formats, four custom paths and all three eras. It clears the live news queue before checking the saved letters, decisions, evidence and replay editions.
- For the UI smoke test, point the test process's `APPDATA` at an isolated scratch folder named `story-test`, then run `godot --headless --path . --script res://tools/story_probe.gd -- isolated`. The probe writes a test profile, campaign slots and checkpoints. Running without `--headless` also captures images in the scratch folder.
