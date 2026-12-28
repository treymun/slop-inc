"""Bake our six on-air roles. CPU only. No runtime dependency on authoring data.

Run get_cast8.py first and set SLOP_HUMANS. Requires numpy, opencv-python-
headless and embreex. The working directory supplied here is *outside* res://.
Then run build_studio_cast.gd to pack the models for Godot.
"""
from pathlib import Path
import os
import sys
import re
import json
import functools

import cv2
import numpy as np
from embreex.rtcore_scene import EmbreeScene
from embreex.mesh_construction import TriangleMesh

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tapes"))
import cast_geo8 as geo

# Shape, fit, age, silhouette, brow, iris, colour, suit, posture.
ROLES = {
    "park":   (1, True, .37, "long01", 11, "brown", "443161", "female_elegantsuit01", -.13),
    "cole":   (7, False, .24, "short04", 8, "brown", "392726", "male_elegantsuit01", .15),
    "ellis":  (6, True, .14, "ponytail01", 5, "green", "ba7c65", "female_elegantsuit01", .23),
    "morgan": (14, False, .17, "short02", 7, "brownlight", "392720", "male_casualsuit03", -.16),
    "hart":   (10, False, .42, "short01", 10, "grey", "58473b", "male_elegantsuit01", .16),
    "bell":   (11, False, .69, "short04", 1, "blue", "a59b8e", "male_elegantsuit01", -.20),
}
HERE = Path(sys.argv[1]).resolve()
HERE.mkdir(exist_ok=True, parents=True)
cv2.setNumThreads(1)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def frame(along, pole):
    a = unit(along)
    b = unit(np.cross(a, pole))
    return np.stack([a, b, np.cross(a, b)], axis=1)


def morph(key):
    if "*" in key:
        return morph(key.replace("*", "left")) + morph(key.replace("*", "right"))
    return geo.target(geo.FACIAL + key)


def arm_pose(raw, joint, lead, scale):
    """Upper limbs scoped to table height. Lock the wrists in the table
    plane. A restrained rest pose leaves the shoulders free to breathe."""
    v = raw - joint
    posed = v.copy()
    for side, sign in [("L", 1.), ("R", -1.)]:
        anchor = lambda name: geo.point(raw, name + "." + side) - joint
        base, elbow, wrist = map(anchor, ["upperarm01", "lowerarm01", "wrist"])
        kin = unit(elbow - base)
        # Solve the elbow for a target on the far half of the script.
        # The projecting set is in metres. The authoring model is not.
        x = sign * (.144 + lead * sign * .019)
        z = .233 - lead*sign*.108
        wrist2 = np.array([x, -.363, z])/scale
        aim = unit(wrist2 - base)
        length = np.linalg.norm(wrist2-base)
        upper = np.linalg.norm(elbow-base)*.948
        lower = np.linalg.norm(wrist-elbow)*.944
        reach = (upper**2 - lower**2 + length**2)/(2.*length)
        spread = np.sqrt(max(0., upper**2 - reach**2))
        pole = np.array([.89*sign,-1.,-.16])
        elbow2 = base + aim*reach + spread*unit(pole - aim*np.dot(aim,pole))
        direction = unit(elbow2-base)
        q = unit(wrist2-elbow2)
        arm = frame(direction, q) @ frame(kin, wrist - elbow).T * .948
        fore = frame(q, direction) @ frame(wrist - elbow, kin).T * .944
        home = frame(anchor("finger3-1") - wrist, anchor("finger2-1") - anchor("finger5-1"))
        tip = unit([-sign*(.543+lead*sign*.355), -.019, .919])
        palm = frame(tip, np.cross(tip,[0.,1.,0.])*sign)
        rest = (v-wrist) @ home
        # A slight roll to the little finger. Gather the digits into a
        # relaxed fan instead of leaving them frozen in a spread bind pose.
        move = rest.copy()
        for digit in range(1,6):
            turn = np.eye(3)
            slide = np.zeros(3)
            for bone in range(1,4):
                part = "finger%d-%d" % (digit,bone)
                hinge = (anchor(part)-wrist) @ home
                curl = (.0, 7., 5.)[bone-1] if digit==1 else (8., 13., 6.)[bone-1]
                yaw = (-12., -6., 0., 4., 9.)[digit-1] if bone==1 else 0.
                r = geo.rot([0,0,1], sign*curl) @ geo.rot([0,1,0], yaw)
                slide += turn @ (hinge-r@hinge)
                turn = turn @ r
                entries = np.array(geo.WEIGHTS[part+"."+side])
                ids = entries[:,0].astype(int)
                move[ids] += entries[:,1,None] * (rest[ids] @ (turn-np.eye(3)).T + slide)
        # Flatten the contact patch without sinking fingertips into the wood.
        hands = move @ palm.T + wrist2
        depth = np.maximum(0., -hands[:,1]*scale - .383)
        hands[:,1] += (depth - .014*np.tanh(depth/.014))/scale
        # The shirt comes down with the same vertex weights as the arm.
        wa = np.zeros(len(raw))
        wb = np.zeros(len(raw))
        for name, weights in geo.WEIGHTS.items():
            if not name.endswith("." + side):
                continue
            if not name.startswith(("upperarm", "lowerarm", "wrist", "metacarpal", "finger")):
                continue
            weights = np.array(weights)
            dest = wa if name.startswith("upperarm") else wb
            dest[weights[:,0].astype(int)] += weights[:,1]
        u = (v - base) @ arm.T + base
        f = (v - elbow) @ fore.T + elbow2
        factor = np.clip((rest[:,0]+.284)/.426, .0, 1.)[:,None]
        f = f*(1-factor) + hands*factor
        posed += (u - v) * wa[:,None] + (f - v) * wb[:,None]
    return posed + joint


def gesture(points):
    # The desk-side elbow stays planted. A forearm lifts the outer edge
    # of the hand clear of the script, followed by a small turn at the wrist.
    p = points.copy()
    fixed = np.array([-.234,-.375,.079])
    wrist = np.array([-.144,-.363,.233])
    amount = np.clip((p[:,2]-.054)/.081,0.,1.) * np.clip((-p[:,1]-.21)/.088,0.,1.)
    amount *= np.clip((.007-p[:,0])/.033,0.,1.)
    turn = np.clip((p[:,2]-.211)/.038,0.,1.)
    hinge = (p-wrist) @ (geo.rot([0,0,1],19) @ geo.rot([0,1,0],-7)).T + wrist
    p += turn[:,None] * (hinge-p)
    swing = geo.rot([1,0,0],-14) @ geo.rot([0,1,0],-5)
    p = (p-fixed) @ swing.T + fixed
    return (p-points) * amount[:,None]


def normals(v, faces):
    p = v[faces]
    cross = np.cross(p[:,1] - p[:,0], p[:,2] - p[:,0])
    result = np.zeros_like(v)
    for corner in faces.T:
        np.add.at(result, corner, cross)
    return unit(result)


def orbit(count):
    k = np.arange(count)
    y = 1. - (2. * k + 1.) / count
    r = np.sqrt(1. - y * y)
    return np.stack([r * np.cos(k * 2.399963), y, r * np.sin(k * 2.399963)], 1)


# Bake local occlusion in the closed wardrobe, never in screen coordinates.
# Exclude transparent eyelashes, corneas and cards from the occluder.
def ambient(items):
    v = []
    t = []
    offset = 0
    for m in items:
        if m.kind not in ("skin", "suit", "enamel"):
            continue
        v.append(m.v)
        t.append(m.tri + offset)
        offset += len(m.v)
    scene = EmbreeScene()
    handle = TriangleMesh(scene, np.concatenate(v).astype("f"), np.concatenate(t).astype("i"))
    dirs = orbit(104)
    for m in items:
        if m.kind in ("iris", "brow", "lashes", "tongue", "hair"):
            continue
        p = (m.v + m.n * .00082).astype("f")
        comp = np.zeros(len(p))
        total = np.zeros(len(p))
        for d in dirs:
            cos = m.n @ d
            idx = cos > .015
            a = p[idx]
            if not len(a):
                continue
            dist = scene.run(a, np.broadcast_to(d, a.shape).copy().astype("f"), query="DISTANCE")
            comp[idx] += cos[idx] / (1. + np.minimum(dist, 5.) * 47.)
            total[idx] += cos[idx]
        ao = comp / np.maximum(.0001, total)
        m.col = np.clip(m.col * (1 - ao[:,None] * [.74,.81,.87]), .07, 1.)


def mat_path(name):
    return geo.texture(name)


def publish_image(source, key, longest):
    target = HERE / (key + ".webp")
    data = cv2.imdecode(np.fromfile(source, np.uint8), cv2.IMREAD_UNCHANGED)
    if max(data.shape[:2]) > longest:
        r = longest / max(data.shape[:2])
        data = cv2.resize(data, dsize=None, fx=r, fy=r, interpolation=cv2.INTER_AREA)
    ok, out = cv2.imencode(".webp", data, [cv2.IMWRITE_WEBP_QUALITY, 94])
    if not ok: raise RuntimeError(key)
    target.write_bytes(out)
    return target.name


def delete_mask(path):
    cut = np.zeros(len(geo.V), dtype=bool)
    raw = geo.ARCHIVE.read(path + ".mhclo").decode()
    if "delete_verts" in raw:
        for a,b in re.findall(r"\b(\d+)(?:\s*-\s*(\d+))?", raw.split("delete_verts")[-1]):
            cut[int(a):int(b or a)+1] = True
    return cut


class Piece:
    def __init__(self, kind, v, faces, uvs, image, shade="ffffff", head=True):
        self.kind = kind
        self.image = image
        self.head = head
        self.v = v
        self.shade = shade
        self.col = np.ones_like(v)
        self.poses = {}
        assert all(len(face) == 4 for face in faces)
        indices = np.asarray(faces)
        order = [0,1,2, 0,2,3]
        self.tri = indices[:,order].reshape(-1,3)
        self.n = normals(self.v, self.tri)
        # Separate UV seams but use the original geometry for smooth normals.
        uv = uvs.copy()
        uv[:,1] = 1 - uv[:,1]
        temp = np.column_stack([indices.ravel(), uv])
        catalog, codec = np.unique(temp, axis=0, return_inverse=True)
        self.indices = codec.reshape(-1,4)[:,order].reshape(-1,3)[:,[0,2,1]].copy()
        self.ids = catalog[:,0].astype(int)
        self.uv = catalog[:,1:3]

    def pose(self, name, delta):
        if np.abs(delta).max() > .00003:
            self.poses[name] = delta

    def binary(self, root, handle):
        prefix = root + "_" + self.kind
        limit = {"skin":2048, "suit":1536, "iris":768, "lashes":512, "brow":384}.get(self.kind, 1024)
        photo = publish_image(self.image, prefix, limit)
        def floats(x):
            handle.write(np.ascontiguousarray(x, dtype="<f4").tobytes())
        h = self.ids
        floats(self.v[h])
        floats(self.n[h])
        floats(self.uv)
        # Blend the neck into the clavicles, leaving both hands fixed.
        y = self.v[h,1]
        z = self.v[h,2]
        amount = np.clip((y + .163)/.126 + np.clip((z-.037)/.047,0.,1.) * .84,0.,1.)
        amount = np.where(y < -.186, 0., amount)
        amount = amount * amount * (3 - 2*amount)
        floats(np.column_stack([self.col[h], amount if self.kind=="skin" else np.ones(len(y))]))
        handle.write(self.indices.astype("<i4").tobytes())
        for shift in self.poses.values():
            floats(self.v[h] + shift[h])
            floats(normals(self.v + shift, self.tri)[h])
        return dict(kind=self.kind, image=photo, color=self.shade, vertices=len(h),
                    triangles=len(self.indices), poses=list(self.poses.keys()), head=self.head)


def portions(v, mask, faces, uv):
    quads = np.asarray(faces)
    good = mask[quads].all(axis=1)
    q = quads[good]
    present, codec = np.unique(q.ravel(), return_inverse=True)
    return present, codec.reshape(-1,4), uv.reshape(-1,4,2)[good].reshape(-1,2)


def build(name):
    identity, female, age, hair, brow, iris, tint, outfit, lead = ROLES[name]
    mix = list(geo.CAST[identity])
    mix[1] = age
    geo.CAST[identity] = tuple(mix)
    raw, complexion, _, _ = geo.shape(identity, female)
    raw = raw.copy()
    emphasis = {
        "hart": {"head-fat-decr":.23, "chin-height-incr":.34, "chin-cleft-incr":.47, "nose-scale-depth-incr":.21},
        "bell": {"head-fat-incr":.50, "head-scale-horiz-incr":.18, "head-age-incr":.43, "nose-scale-horiz-incr":.38},
        "park": {"chin-triangle":.37, "head-oval":.22, "mouth-scale-horiz-incr":.18},
        "cole": {"chin-height-incr":.13, "head-rectangular":.29, "chin-width-incr":.28},
        "ellis": {"head-round":.32, "nose-scale-horiz-incr":.21, "head-fat-incr":.16, "mouth-scale-horiz-incr":.21},
        "morgan": {"chin-cleft-incr":.21, "nose-scale-vert-incr":.34, "head-rectangular":.45}
    }
    for key,value in emphasis[name].items():
        raw += value * geo.target(key.split("-")[0]+"/"+key)
    raw += morph("eyebrows-*-inner-up") * .164
    raw += morph("mouth-corner-puller") * (.22 if name in ("ellis","park") else .069)
    raw += morph("eye-*-slit") * (.04 if name in ("ellis", "park") else .13)
    raw += morph("mouth-parling") * .015
    joint = geo.point(raw, "head")
    # Normalize eye lines without giving the six presenters identical builds.
    factor = {"park":.109, "ellis":.108, "cole":.098, "morgan":.097}.get(name, .10)
    arms = arm_pose(raw, joint, lead, factor)
    position = lambda pts: (pts - joint) * factor
    parts = []
    clothes = "clothes/" + outfit + "/" + outfit

    face = {
        "Blink": morph("eye-*-closure"),
        "Part": .433 * morph("mouth-open") + .30 * morph("mouth-parling"),
        "Round": .85 * morph("mouth-pursing") + .18 * morph("mouth-protusion"),
        "Wide": .64 * morph("mouth-retraction") + .16 * morph("mouth-corner-puller"),
        "Press": morph("mouth-compression") * .73,
        "Worry": morph("eyebrows-*-inner-up") * .62 + morph("mouth-depression") * .35,
        "Read": morph("eyebrows-*-down") * .37 + morph("eye-*-slit") * .28,
        "Lift": morph("eyebrows-*-up") * .78 + morph("eye-*-opened-up") * .28,
    }
    # Split at the shoulder seam, safely inside the collar. A short feathered
    # region in the neck carries chin action while the jacket stays on the torso.
    suit_fit, fs, uv = geo.piece(clothes)
    outfit_v = position(suit_fit(arms))
    use, q, u = portions(outfit_v, outfit_v[:,1] > -.66, fs, uv)
    suit = Piece("suit", outfit_v[use], q, u, mat_path(clothes+"_diffuse.png"), head=False)
    suit.pose("Cue", gesture(suit.v))
    parts.append(suit)
    base = position(arms)
    body = np.zeros(len(arms), dtype=bool)
    body[geo.GROUP["body"]] = True
    body &= ~delete_mask(clothes)
    # Only the visible throat, face, and the arms at the desk.
    head = ((base[:,1] > -.278) & (abs(base[:,0]) < .152)) | (base[:,1] > -.122)
    hands = (base[:,1] < -.245) & (base[:,1] > -.62) & (base[:,2] > .142)
    use, q, u = portions(base, body & (head | hands), geo.F, geo.UV)
    profile = Piece("skin", base[use], q, u, complexion, head=False)
    for label, delta in face.items():
        profile.pose(label, delta[use] * factor)
    profile.pose("Cue", gesture(profile.v))
    parts.append(profile)

    def add(kind, folder, image, tint="ffffff", linked=True):
        path = folder + "/" + folder.split("/")[-1]
        fit, qs, tex = geo.piece(path)
        neutral = position(fit(raw))
        part = Piece(kind, neutral, qs, tex, mat_path(image or folder), tint)
        parts.append(part)
        if linked:
            for label, delta in face.items():
                part.pose(label, position(fit(raw+delta)) - neutral)
        return part
    eyes = add("iris", "eyes/high-poly", "eyes/materials/" + iris + "_eye.png", "d9cfc7", False)
    centres = []
    for side in ("L","R"):
        centres.append(position(geo.point(raw, "eye." + side)))
    for axis, label in [([0,1,0],"LookX"), ([1,0,0],"LookY")]:
        spin = geo.rot(np.asarray(axis), 18.91)
        after = eyes.v.copy()
        for j, center in enumerate(centres):
            mask = eyes.v[:,0] > 0 if j == 0 else eyes.v[:,0] < 0
            after[mask] = (eyes.v[mask] - center) @ spin.T + center
        eyes.pose(label, after - eyes.v)
    brows = add("brow", "eyebrows/eyebrow%03d" % brow, "", "704b3b" if name != "bell" else "a89b8b")
    brows.v[:,2] += .00084
    brows.v[:,1] = (brows.v[:,1]-.046)*1.11+.046
    add("lashes", "eyelashes/eyelashes01", "", "46322e")
    add("enamel", "teeth/teeth_base", "", "bca58e")
    add("tongue", "tongue/tongue01", "", "c77974")
    locks = add("hair", "hair/" + hair, "", tint, False)
    locks.col *= np.clip(1. + (locks.v[:,1:2]-.11)*1.4, .65, 1.)

    ambient(parts)
    data = {"id":name, "eye":np.array(centres).mean(0).tolist(), "pose":lead, "parts":[]}
    with (HERE/(name+".meshdata")).open("wb") as stream:
        for piece in parts:
            data["parts"].append(piece.binary(name, stream))
    (HERE/(name+".json")).write_text(json.dumps(data), encoding="utf8")
    print(name, sum(p["triangles"] for p in data["parts"]), "tris", flush=True)


if __name__ == "__main__":
    for role in (sys.argv[2:] or list(ROLES)):
        build(role)
