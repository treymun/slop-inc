"""Neutral geometry, age, articulation and rig landmarks for the cast.

Uses MakeHuman core CC0 *data* only. See the production guide for sources.
Only the head, wearable detail and hands are emitted. All of the costumes
and performances belong to our original characters.
"""
import gzip
import json
import os
import zipfile
import functools
from pathlib import Path
import numpy as np

DATA = Path(os.getenv("SLOP_HUMANS", "builds/actor-data")).resolve()
_CACHE = DATA / "maps"
ARCHIVE = zipfile.ZipFile(DATA / "system.zip")
cache = functools.lru_cache(maxsize=96)
FACIAL = "expression/units/caucasian/"


def xyz(a):
    return a[..., [0, 2, 1]] * np.array([.1, -.1, .1])


def parse(text):
    verts, uvs, faces, tex, groups = [], [], [], [], {}
    group = "default"
    for line in text.splitlines():
        if line.startswith("v "):
            verts.append([float(x) for x in line.split()[1:4]])
        elif line.startswith("vt "):
            uvs.append([float(x) for x in line.split()[1:3]])
        elif line.startswith("g "):
            group = line.split()[1]
        elif line.startswith("f "):
            items = [c.split("/") for c in line.split()[1:]]
            f = [int(i[0])-1 for i in items]
            groups.setdefault(group, set()).update(f)
            if group in ("default", "body"):
                faces.append(f)
                tex.extend(int(i[1])-1 for i in items)
    return np.array(verts), faces, np.array(uvs)[tex], {k:sorted(v) for k,v in groups.items()}


V, F, UV, GROUP = parse((DATA/"3dobjs/base.obj").read_text(encoding="utf-8"))
RIG = json.loads((DATA/"rigs/standard/rig.default.json").read_text(encoding="utf-8"))
WEIGHTS = json.loads((DATA/"rigs/standard/weights.default.json").read_text(encoding="utf-8"))["weights"]


@cache
def target(name):
    path = DATA / "targets" / (name+".target.gz")
    arr = np.zeros_like(V)
    with gzip.open(path, "rt") as inp:
        ds = np.loadtxt(inp)
    arr[ds[:, 0].astype(int)] = ds[:, 1:]
    return arr


def point(v, bone, end="head"):
    p = RIG[bone][end]
    if p["strategy"] == "CUBE":
        return v[GROUP[p["cube_name"]]].mean(axis=0)
    if p["strategy"] == "VERTEX":
        return v[p["vertex_index"]]
    if p["strategy"] == "MEAN":
        return v[p["vertex_indices"]].mean(axis=0)
    raise ValueError(p)


def subset(mask):
    faces, tex, offset = [], [], 0
    ids = np.flatnonzero(mask)
    inv = np.full(len(mask), -1, dtype=int)
    inv[ids] = np.arange(len(ids))
    for f in F:
        if all(mask[i] for i in f):
            faces.append([int(inv[i]) for i in f])
            tex.extend(UV[offset:offset+len(f)])
        offset += len(f)
    return ids, faces, np.array(tex)


@cache
def piece(name):
    """Fit a wearable to the same landmark set as the performer."""
    f = ARCHIVE.read(name+".mhclo").decode()
    vertex, face, uv, _ = parse(ARCHIVE.read(name+".obj").decode())
    scale = {}
    rows, started = [], False
    for line in f.splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith(("x_scale", "y_scale", "z_scale")):
            k,a,b,c = line.split()
            scale[k[0]] = (int(a),int(b),float(c))
        if line.startswith("verts "):
            started = True
        elif started:
            nums = line.split()
            if not nums[0].isnumeric():
                continue
            if len(nums)==1:
                nums = [nums[0]]*3 + [1,0,0,0,0,0]
            rows.append([float(x) for x in nums])
            if len(rows)==len(vertex):
                break
    arr = np.array(rows)
    assert len(arr) == len(vertex), name
    inds = arr[:, :3].astype(int)
    coeff = arr[:, 3:6, None]
    off = arr[:, 6:]
    def fit(v):
        ratios = []
        for i, axis in enumerate("xyz"):
            if axis in scale:
                a,b,d = scale[axis]
                ratios.append(abs(v[a,i]-v[b,i])/d)
            else:
                ratios.append(1)
        return (v[inds] * coeff).sum(axis=1) + off * np.array(ratios)
    return fit, face, uv


def texture(name):
    if not name.endswith(".png"):
        name = next(s for s in ARCHIVE.namelist() if s.startswith(name+"/") and s.endswith(".png") and "normal" not in s)
    dst = _CACHE / name
    if not dst.is_file():
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_suffix(".tmp"+str(os.getpid()))
        tmp.write_bytes(ARCHIVE.read(name))
        tmp.replace(dst)
    return str(dst)


# Character id selects a stable, art-directed mix of age, bone, skin, cut and iris.
# Each can appear with different wardrobe or lighting in another recording.
CAST = [
    ("caucasian",.12,"oval",.35,-.28,"bob02","short03","grey"),
    ("asian",.24,"square",.28,.18,"ponytail01","short04","brown"),
    ("african",.45,"rectangular",.21,-.13,"afro01","short02","brownlight"),
    ("caucasian",.52,"triangular",.30,.13,"braid01","short01","green"),
    ("asian",.09,"round",.55,-.26,"bob01","short03","brown"),
    ("caucasian",.66,"square",.47,.27,"ponytail01","short04","blue"),
    ("caucasian",.25,"diamond",.28,-.10,"long01","short02","bluegreen"),
    ("african",.20,"oval",.20,.06,"afro01","short04","brown"),
    ("asian",.57,"rectangular",.42,.09,"braid01","short02","brown"),
    ("caucasian",.03,"round",.42,.03,"ponytail01","short03","green"),
    ("caucasian",.35,"square",.33,.24,"bob01","short01","grey"),
    ("caucasian",.64,"oval",.14,-.30,"bob02","short04","brownlight"),
    ("african",.64,"diamond",.26,.18,"afro01","short04","brown"),
    ("asian",.26,"triangular",.16,-.14,"long01","short01","brown"),
    ("caucasian",.15,"rectangular",.26,.23,"bob02","short02","brown"),
    ("african",.04,"square",.32,.04,"braid01","short02","brownlight"),
    ("asian",.64,"oval",.38,.13,"ponytail01","short03","brown"),
    ("caucasian",.47,"round",.45,.34,"braid01","short03","blue")
]


@cache
def shape(identity, female):
    ethnic, age, face, amount, jaw, cut_f, cut_m, iris = CAST[identity%len(CAST)]
    sex = "female" if female else "male"
    directory = "old" if age>.56 else ("middleage" if age>.28 else "young")
    skin = texture("skins/"+directory+"_"+ethnic+"_"+sex)
    mix = "macrodetails/"+ethnic+"-"+sex+"-"
    body = V + target(mix+"young")*(1-age) + target(mix+"old")*age
    body += target("head/head-"+face)*amount
    body += target("chin/chin-width-"+("incr" if jaw>0 else "decr"))*abs(jaw)
    body += target("nose/nose-scale-horiz-"+("incr" if identity%3==0 else "decr"))*.14
    return body, skin, (cut_f if female else cut_m), iris


if __name__=="__main__":
    for i, female in ((0,True),(10,False),(2,True)):
        raw, skin, hair, iris = shape(i,female)
        v = xyz(raw)
        head = point(v,"head")
        print("Crown", i, head, "Eyes", point(v,"eye.L")-head)
        print("wrist",point(v,"wrist.L"), "fingers",point(v,"finger3-1.L"),point(v,"finger3-3.L","tail"))
        ids = np.array(GROUP["body"])
        for x in v[ids][v[ids,2]>head[2]-.047]-head,:
            print("head range",x.min(0), x.max(0))
        for pr in ["hair/"+hair+"/"+hair,"eyes/high-poly/high-poly","teeth/teeth_base/teeth_base","eyebrows/eyebrow001/eyebrow001"]:
            fit,fs,uv=piece(pr)
            p=xyz(fit(raw))-head
            print(pr,p.min(0).round(3),p.max(0).round(3),len(fs))


def normalize(v):
    return v/max(1e-9,float(np.linalg.norm(v)))


def rot(axis, angle):
    """Rotation in a wrist-local basis, angle in degrees."""
    a,b,c = normalize(np.array(axis,dtype=float))
    cross = np.array([[0,-c,b],[c,0,-a],[-b,a,0]])
    r = np.deg2rad(angle)
    return np.eye(3)+np.sin(r)*cross+(1.-np.cos(r))*(cross@cross)


def basis(forward, radial):
    x = normalize(forward)
    z = normalize(np.cross(x,radial))
    return np.array([x, np.cross(z,x), z]).T


@cache
def glove(identity, female, side):
    """Retain skin, nail and joint topology. Pose each digit through three
    phalanges in its own local frame. Intermediate shapes keep knuckles
    moving through arcs rather than telescoping into the palm."""
    suffix = "."+side[0]
    sign = 1 if suffix==".R" else -1
    raw = shape(identity,female)[0]
    v = xyz(raw)
    wrist = point(v,"wrist"+suffix)
    bone = lambda i,j: "finger%d-%d"%(i,j)+suffix
    joint = lambda i,j: point(v,bone(i,j))-wrist
    frame = basis(joint(3,1),joint(2,1)-joint(5,1))
    local = (v-wrist) @ frame
    mask = np.zeros(len(v),dtype=bool)
    mask[GROUP["body"]] = True
    mask &= (local[:,0] > -.069) & (local[:,0] < .24) & (np.linalg.norm(local[:,1:],axis=1)<.115)
    ids, faces, uv = subset(mask)
    coords = local[ids].copy()
    # Continue enough of the wrist under a rolled sleeve to bear a turn.
    cuff = np.clip((-coords[:,0]-.004)/.057,0.,1.)
    coords[:,1:] *= (1.+cuff*.26)[:,None]
    # Match the span of the longer glove on the office rig.
    coords *= 1.055 if female else 1.036
    idx = np.full(len(v),-1,dtype=int)
    idx[ids] = np.arange(len(ids))
    weights = {}
    centers = {}
    for i in range(1,6):
        for j in range(1,4):
            name = bone(i,j)
            w = WEIGHTS[name]
            centers[name] = (joint(i,j)@frame) * (1.055 if female else 1.036)
            pairs = np.array([(idx[u],p) for u,p in w if idx[u]>=0])
            weights[name] = pairs[:,0].astype(int),pairs[:,1,None]

    def bend(t):
        moved = coords.copy()
        for i in range(1,6):
            # Each digit has a progressively deeper arc toward the hypothenar.
            delta = np.array([0.,0.,0.])
            matrix = np.eye(3)
            for j in range(1,4):
                name = bone(i,j)
                if i==1:
                    # Oppose the thumb before bringing it onto the first two fingers.
                    angle = (16., 10., 18.)[j-1]
                    twist = (48., 2., 0.)[j-1]
                    yaw = (-17.,-22.,-10.)[j-1]
                    movement = rot([1.,0.,0.],-sign * t * twist) @ rot([0.,0.,1.], t*yaw) @ rot([0.,1.,0.], sign*t*angle)
                else:
                    close = (39.,59.,34.)[j-1]+(i-3)*2.
                    yaw = (-8.,1.,9.,14.)[i-2] if j==1 else 0.
                    movement = rot([0.,0.,1.],yaw*t) @ rot([0.,1.,0.],sign*t*close)
                c = centers[name]
                delta = delta + matrix @ (c - movement@c)
                matrix = matrix@movement
                ids_, w = weights[name]
                moved[ids_] += w*(coords[ids_]@(matrix-np.eye(3)).T+delta)
        return moved
    return coords, faces, uv, [bend(t) for t in (.34,.67,1.)]

