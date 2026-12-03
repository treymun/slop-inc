"""Generate the found-footage tape sound library with the ElevenLabs sound-generation API.

Usage:  python tools/tapes/tape_sounds.py <path-to-key-file> [name ...]
Writes art_src/tapes/sounds/<name>.wav (mono 32 kHz). Existing files are skipped (delete one to regenerate it).
The key is read from a file so it never lands in shell history or the repo.
"""

import json
import os
import subprocess
import sys
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.abspath(os.path.join(HERE, "..", "..", "art_src", "tapes", "sounds"))
MIC = "recorded on a cheap 1990s camcorder microphone, close and slightly muffled"

SOUNDS = {
    # --- room beds (looped under each tape)
    "bed_ward": (f"Quiet hospital room ambience, steady fluorescent light hum, faint distant footsteps and a muffled intercom voice, {MIC}", 8.0),
    "bed_corridor": (f"Empty echoing hospital corridor ambience, buzzing fluorescent tubes, a distant door closing, {MIC}", 8.0),
    "bed_isolation": (f"Isolation ward ambience, steady ventilation air hiss, plastic sheeting rustling softly, faint electronic hum, {MIC}", 8.0),
    "bed_morgue": (f"Cold morgue room ambience, low refrigeration hum, slow water dripping, buzzing light, eerie stillness, {MIC}", 8.0),
    "bed_living": (f"Living room at night with an old CRT television left on showing loud white noise static, steady hiss and crackle, a clock ticking, {MIC}", 8.0),
    "bed_kitchen": (f"Home kitchen ambience in the daytime, refrigerator hum, faint birds outside the window, {MIC}", 8.0),
    "bed_bathroom": (f"Small tiled bathroom ambience, dripping tap, slight echo, faint extractor fan hum, {MIC}", 8.0),
    "bed_bedroom": (f"Bedroom at night, a loud mechanical alarm clock ticking steadily, a car passing outside, low room tone hiss, {MIC}", 8.0),
    "bed_waiting": (f"Clinic waiting room ambience, buzzing fluorescent lights, distant muffled chatter, vending machine hum, {MIC}", 8.0),
    "bed_office": (f"1990s office ambience, fluorescent hum, distant keyboard typing, a phone ringing far away, {MIC}", 8.0),
    # --- patient sounds (one-shots placed on animation events)
    "cough_m1": (f"A man's single harsh wet chesty cough, {MIC}", 0.9),
    "cough_m2": (f"A man's single dry hacking cough, {MIC}", 0.8),
    "cough_bed": (f"A weak sick man lying in a hospital bed gives one wheezing wet cough, {MIC}", 1.2),
    "sneeze_m": (f"A man inhales sharply twice then sneezes extremely loudly, {MIC}", 2.0),
    "retch_m": (f"A man retching and vomiting violently, liquid splattering onto a hard floor, {MIC}", 3.0),
    "nausea_f": (f"A woman gagging softly and swallowing hard, nauseous shaky breathing, {MIC}", 3.5),
    "hot_f": (f"An exhausted woman breathing heavily and sighing in oppressive heat, {MIC}", 3.5),
    "scratch": (f"Fingernails scratching skin hard and repeatedly, {MIC}", 2.5),
    "groan_m": (f"A sick man groaning weakly in pain, {MIC}", 2.0),
    "gasp_m": (f"A man gasping desperately for air, wet wheezing drowning breaths, {MIC}", 3.5),
    "wheeze_m": (f"A man wheezing and struggling to catch his breath, rasping lungs, {MIC}", 3.5),
    "shiver_f": (f"A woman shivering with fever, teeth chattering, trembling breaths, {MIC}", 3.5),
    "whimper_f": (f"A woman whimpering in pain, clutching her head, {MIC}", 3.0),
    "crawl_f": (f"A weak woman moaning and dragging herself across a carpeted floor, {MIC}", 4.0),
    "scream_m": (f"A man screaming hysterically then laughing madly, distorted and clipping, {MIC}", 3.5),
    "seizure_m": (f"A body convulsing and thrashing, choked grunts, limbs knocking on a hard floor, {MIC}", 3.5),
    "fall_body": (f"A body collapsing heavily onto a hard floor, {MIC}", 1.2),
    "fall_kitchen": (f"A woman collapsing onto a kitchen floor, a chair scraping, {MIC}", 1.5),
    "steps_hurry": (f"Hurried footsteps of a man in dress shoes on a hospital linoleum corridor, moving away, {MIC}", 4.0),
    "steps_shuffle": (f"Slow shuffling footsteps in socks on linoleum, an old man breathing heavily, {MIC}", 4.0),
    "steps_creep": (f"Cautious slow footsteps of a man in dress shoes approaching down an echoing corridor, nervous breathing, {MIC}", 4.5),
    "steps_stumble": (f"A man stumbling and lurching towards the camera, heavy uneven footsteps, grunting, {MIC}", 3.0),
    "choke_m": (f"A man choking, clutching his throat, strangled gasps, {MIC}", 3.0),
    "toss_f": (f"Loud bed sheets rustling and old bed springs creaking as a woman tosses and turns, restless frustrated sighs and groans, {MIC}", 4.5),
    "breath_coma": (f"Slow shallow breathing of an unconscious patient with a ventilator hissing, {MIC}", 4.0),
    "drip_sink": (f"Drops of liquid dripping into a porcelain sink, {MIC}", 2.5),
    "pain_m": (f"A man yelping in sharp sudden pain then grunting, {MIC}", 1.5),
    "squelch": (f"A short wet squelching pop, {MIC}", 0.6),
    "stomach_m": (f"Loud stomach gurgling and a man groaning in discomfort, {MIC}", 2.5),
    "breath_m_nervous": (f"A man breathing nervously, shaky uneven breaths, {MIC}", 3.5),
    "doze_f": (f"Slow tired breathing of an exhausted woman dozing off, a faint sigh, {MIC}", 4.0),
    "cam_bump": ("Camcorder microphone handling bump and fumbling noise", 0.8),
    "cam_grab": ("Someone grabbing a camcorder, loud microphone thump, scraping and rustling", 1.5),
    "pain_f": (f"A woman gasping in pain, {MIC}", 1.5),
    "laugh_m": (f"A man's slow quiet unhinged giggle, {MIC}", 2.5),
    # --- Transmission / Abilities tapes
    "bed_terminal": (f"Nearly empty airport departure gate late at night, air conditioning hum, a muffled distant PA announcement, a floor polisher far away, {MIC}", 8.0),
    "bed_basement": (f"Damp basement ambience, old water pipes knocking and groaning, a buzzing light bulb, faint dripping, {MIC}", 8.0),
    "bed_basement_wet": (f"Flooded basement ambience, water trickling and dripping steadily into standing water, pipes gurgling, echo, {MIC}", 8.0),
    "bed_barn": (f"Inside a poultry barn, many chickens clucking and shuffling in cages, wind against wooden walls, flies, {MIC}", 8.0),
    "bed_lab": (f"Laboratory at night, fume hood fan whirring, a centrifuge spinning, refrigerator hum, faint electronic beeps, {MIC}", 8.0),
    "bed_freezer": (f"Inside a walk-in cold room, loud refrigeration compressor hum and blowing fan, metal creaking from the cold, {MIC}", 8.0),
    "bed_heat": (f"Hot summer afternoon indoors, an electric fan whirring and rattling, loud cicadas outside the window, {MIC}", 8.0),
    "rats": (f"Rats squeaking and scurrying, tiny claws scratching on concrete and cardboard, {MIC}", 3.5),
    "mosquito": (f"A mosquito whining very close to the ear, buzzing around and fading in and out, {MIC}", 4.0),
    "slap_skin": (f"A woman slapping her own arm hard to kill a mosquito, an annoyed groan, {MIC}", 1.2),
    "hens_panic": (f"Chickens squawking in panic and flapping their wings in wire cages, {MIC}", 3.0),
    "steps_water": (f"A man wading slowly through ankle deep water in a basement, sloshing footsteps, heavy breathing, {MIC}", 5.0),
    "pa_chime": (f"An airport public address chime followed by a muffled unintelligible announcement about a cancelled flight, {MIC}", 4.5),
    # --- 1919 trench films (aged later as an old optical film soundtrack by film.py)
    "bed_trench": ("Outdoors in a muddy First World War trench in the daytime, wind gusting over the top, distant artillery rumbling and thudding far away, a few men murmuring, mud squelching", 8.0),
    "bed_trench_rain": ("Steady rain falling into a muddy First World War trench, pattering on sandbags and corrugated iron, water trickling, distant artillery rumbling", 8.0),
    "bed_trench_gas": ("An eerie quiet trench after a gas attack, wind hissing, a distant hand-cranked alarm rattle, muffled coughing far away, distant shelling", 8.0),
    "bed_trench_dusk": ("Evening in a First World War trench, crows cawing in the distance, cold wind, an occasional far-off rifle shot, distant guns rumbling", 8.0),
    "bed_trench_night": ("Night in a First World War trench, cold wind, crickets, distant machine gun bursts and the far thump of artillery, a flare fizzing high up", 8.0),
    "bed_trench_hot": ("Hot summer afternoon in a trench, flies buzzing loudly around, distant artillery rumbling, a skylark singing high above", 8.0),
    "bed_dugout": ("Inside an underground timber dugout, heavy shells exploding overhead muffled by earth, timbers creaking, soil trickling down, water dripping", 8.0),
    "bed_dugout_night": ("Underground dugout at night, quiet, wooden beams creaking, distant muffled explosions, rats scratching in the walls", 8.0),
    "bed_aidpost": ("A cramped First World War first aid post underground, rain drumming on a corrugated iron roof, wounded men moaning softly, a paraffin lantern hissing, distant shelling", 8.0),
    "bed_aidpost_night": ("A first aid post at night, rain on a corrugated iron roof, a lantern hissing, a far-off muffled explosion", 8.0),
    "bed_nomansland": ("Open shell-torn ground at dusk, a cold wind across mud, crows, distant artillery and the faint crack of rifle fire, barbed wire creaking", 8.0),
    "projector": ("An old hand-cranked 1910s cinema film projector running, a steady mechanical clatter and whirr", 8.0),
    "nausea_m": ("A man gagging softly and swallowing hard, nauseous shaky breathing", 3.5),
    "hot_m": ("An exhausted man breathing heavily and sighing in oppressive heat", 3.5),
    "toss_m": ("A man tossing and turning on a creaking wooden bunk, a rough wool blanket rustling, restless frustrated groans", 4.5),
    "doze_m": ("Slow tired breathing of an exhausted man dozing off, a faint sigh", 4.0),
    "shiver_m": ("A man shivering with fever, teeth chattering, trembling breaths", 3.5),
    "whimper_m": ("A man whimpering in pain, clutching his head, ragged breaths", 3.0),
    "crawl_mud": ("A weak wounded man moaning and dragging himself slowly through thick wet mud", 4.0),
    "fall_mud": ("A body collapsing heavily into thick wet mud and onto wooden duckboards, a wet splash", 1.2),
    "seizure_mud": ("A body convulsing and thrashing in mud, choked grunts, heavy boots knocking on wooden duckboards", 3.5),
    "steps_duck_creep": ("Cautious slow footsteps of heavy army boots on wet wooden duckboards in a muddy trench, nervous breathing", 4.5),
    "steps_duck_shuffle": ("Slow shuffling heavy army boots on wet wooden duckboards, a sick man breathing heavily", 4.0),
    "steps_duck_hurry": ("Hurried heavy army boots on wet wooden duckboards moving away, splashing through puddles", 4.0),
    "steps_mud_stumble": ("A man stumbling and lurching through mud, heavy uneven squelching footsteps coming closer, grunting", 3.0),
    "drip_wood": ("Drops of liquid dripping slowly onto wet wooden planks", 2.5),
    "gong": ("A metal gas alarm gong struck repeatedly in the distance, urgent", 3.0),
    "flare_pop": ("A flare pistol firing with a hollow pop, then a flare hissing and fizzing high in the sky", 3.0),
    "shell_whistle": ("An incoming artillery shell whistling overhead then exploding with a heavy boom not far away, earth raining down", 3.5),
    "breath_still": ("Slow shallow breathing of an unconscious man, a faint rattle in the chest", 4.0),
    "cam_knock": ("A heavy wooden hand-cranked film camera being knocked, a dull wooden thump", 0.8),
    "cam_grab_film": ("Someone grabbing a heavy hand-cranked film camera, a loud wooden thump, scraping and rustling", 1.5),
    # --- v6.1 remade / new Transmission + Abilities tapes and their 1919 films
    "tap_fill": (f"A kitchen tap running into a drinking glass, the water filling it with a rising pitch, then the tap turned off, {MIC}", 3.5),
    "gulp_m": (f"A man drinking a glass of water in big thirsty gulps, swallowing loudly, then a breath, {MIC}", 3.0),
    "glass_smash": (f"A drinking glass dropped onto a hard kitchen floor, shattering, water splashing, {MIC}", 1.5),
    "pills_rattle": (f"Pills rattling in a plastic pill bottle, the cap twisted off, pills tipped into a hand, {MIC}", 2.5),
    "slam_desk": (f"A loud bang: a man's fist slamming down hard on a table in anger, glass jars and test tubes rattling after the impact, {MIC}", 2.0),
    "error_beep": (f"A 1990s laboratory computer sounding a harsh repeating error alarm, three fast beeps over and over, {MIC}", 3.0),
    "shuffle_sync": (f"Several hospital patients shuffling slowly in perfect unison on linoleum, slippers dragging in step together, {MIC}", 4.0),
    "pigeons": ("Pigeons cooing and shuffling inside a wooden loft, wings flapping now and then", 8.0),
    "canteen_fill": ("A metal army water bottle dipped into a water butt, filling with bubbling glugging water, then lifted out dripping", 3.0),
    "boots_march": ("Several soldiers' heavy boots stepping slowly in perfect unison on wet wooden duckboards, step, pause, step", 4.0),
    # boot_step.wav is not generated: it is one step cut from boots_march.wav (1.68-2.23 s), so cues can land on each footfall
}


def generate(key, text, dur, dest):
    body = json.dumps({"text": text, "duration_seconds": max(0.5, dur), "prompt_influence": 0.5}).encode()
    req = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation", data=body, method="POST", headers={
        "xi-api-key": key, "Content-Type": "application/json", "Accept": "audio/mpeg"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r, open(dest, "wb") as f:
            f.write(r.read())
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"HTTP {e.code}: {e.read().decode(errors='replace')[:300]}")


def main():
    key = open(sys.argv[1], encoding="utf-8").read().strip()
    only = set(sys.argv[2:])
    os.makedirs(OUT, exist_ok=True)
    for name, (text, dur) in SOUNDS.items():
        if only and name not in only:
            continue
        wav = os.path.join(OUT, f"{name}.wav")
        if os.path.exists(wav):
            continue
        mp3 = os.path.join(OUT, f"{name}.mp3")
        try:
            generate(key, text, dur, mp3)
        except Exception as e:
            print(f"{name}: FAILED {e}", flush=True)
            continue
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", mp3, "-ac", "1", "-ar", "32000", wav], check=True,
                       stdin=subprocess.DEVNULL)
        os.remove(mp3)
        print(f"{name}: ok", flush=True)
    print("SOUNDS DONE")


if __name__ == "__main__":
    main()
