"""Hand props for the recording desk. Use the existing Slop Inc foley rushes.
The screen can start speaking at any moment. Keep the cues small, brief,
and dryer than the material heard through the actual decks.
"""
from field8 import Stage, ROOT

CUES = {
    "satchel": (.71, -30),
    "fold": (.42, -33),
    "margin": (.36, -35),
    "unseal": (.87, -27),
    "pencil": (.36, -32),
    "spool": (.38, -34),
    "deck": (.32, -35),
    "index": (.39, -33),
    "clip": (.23, -33),
    "file": (.52, -31),
}


def make(key, sec, level):
    m = Stage(dict(id=key,source="Work lamp",rate=30,indices=range(round(sec*30))))
    if key == "satchel":
        m.fx("satchel",3,-9.,-.13,.08,.88,.96,.176,.22,74,6500)
        m.fx("envelope",6,-13.,.24,1.28,1.87,1.21,.18,.17,114,7600)
        m.fx("clunk",12,-16.,.12,.60,.89,.68,.132,.13,94,3206)
    if key == "fold":
        m.fx("envelope",3,-13.,-.25,1.19,1.73,1.28,.265,.08,100,7000)
        m.fx("sleeve",5,-13.,.16,1.90,2.53,1.17,.215,.12,120,6126)
        m.scuff(2,.27,-17.,-.08,416,9196,.076)
    if key == "margin":
        m.fx("writing",3,-11.,-.19,1.87,2.54,1.23,.31,.12,330,7733)
        m.fx("writing",7,-16.,.09,2.58,3.12,1.37,.197,.18,236,5980)
    if key == "unseal":
        m.fx("leather",3,-9.,-.13,.13,.72,1.07,.224,.17,90,4047)
        m.fx("drawer",6,-16.,.17,.81,1.47,1.32,.075,.22,209,7026)
        m.scuff(3,.41,-15.,.24,513,7829,.05)
        m.fx("stamp",13,-8.,.14,1.04,1.68,.91,.184,.4,74,5800)
        m.modal(13,142,.27,-19.,.14,.43,(1.,1.81,2.55),.16)
    if key == "pencil":
        m.fx("pen",2,-8.,.06,.81,1.41,1.04,.186,.09,229,5456)
        m.fx("writing",5,-13.,-.09,1.86,2.5,1.41,.318,.18,383,8050)
    if key == "spool":
        m.fx("lid",2,-15.,.26,.50,.94,1.19,.184,.24,240,5403)
        m.fx("lock",4,-11.,-.14,.18,.58,1.14,.106,.33,130,4406)
    if key == "deck":
        m.fx("check",2,-12.,.1,.83,1.29,1.19,.144,.18,162,3998)
        m.fx("clunk",4,-16.,-.23,.57,.97,.82,.162,.22,110,5572)
    if key == "index":
        m.fx("satchel",2,-18.,-.25,1.51,2.01,1.21,.273,.16,221,8870)
        m.fx("pen",5,-16.,.23,.25,.66,.95,.231,.18,234,6599)
    if key == "clip":
        m.fx("pen",2,-12.,.05,3.81,4.31,1.21,.151,.19,202,6220)
        m.modal(2,732,.133,-27.,.10,.9,(1.,1.5,4.1),.3)
    if key == "file":
        m.fx("sleeve",3,-11.,.13,.68,1.49,1.05,.359,.19,114,5360)
        m.fx("stamp",8,-10.,-.08,3.14,3.78,.70,.212,.32,88,2718)
    m.space(.21,.008,.23,4800)
    m.finish(ROOT/"assets/audio/sfx"/("desk_"+key+".wav"),level,-11.)


if __name__ == "__main__":
    for name, details in CUES.items():
        make(name,*details)
