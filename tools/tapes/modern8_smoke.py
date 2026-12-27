"""Roof fire captured as small, local OpenVDB volumes.

This uses a Lagrangian particle model. Buoyant gas lifts clear of the open roof,
entrains cooler air, sheds soot and accelerates into the wind. The two impulses
follow the failing truss and shaft. It is an effect for this shot, not a CFD
reconstruction. No images of the fire, camera constraints or billboard cards.
"""
import os
from pathlib import Path

import numpy as np
import openvdb as vdb

ORIGIN = (-58., -24., 33.)
PITCH = 1.35
SHAPE = (148, 72, 100)
CACHE_ID = "quay_draft_1"


def _advect(stop):
    rng = np.random.default_rng(11873)
    # Pre-roll ten seconds. Each packet carries hot wood gas and a soot yield.
    xyz = np.zeros((0, 3))
    v = np.zeros((0, 3))
    size = temp = soot = age = np.zeros(0)
    for frame in range(-300, stop+1):
        n = 6
        impulse = np.exp(-((frame-104)/7.)**2) + 2.1*np.exp(-((frame-124)/6.)**2)
        p = np.column_stack((
            np.array([-21, -10, 3, 13, 22, 29]) + rng.normal(0, 4.4, n),
            rng.uniform(-2, 6, n), rng.uniform(36, 40, n)))
        p[0:2, 1] += 6.
        if rng.random() < min(1., impulse):
            p[0:3, 0] = rng.uniform(-17, 4, 3)
        energy = (rng.uniform(.75, 1.2, n) *
                  (np.array([.62, .78, .98, 1.32, 1.08, .9]) + impulse*np.array([.58,.62,.45,.09,0,0])))
        xyz = np.vstack((xyz, p))
        v = np.vstack((v, np.column_stack((rng.normal(0, 2.4, n),rng.normal(.3,1.9,n),energy*8.2))))
        size = np.append(size, rng.uniform(1.85,3.9,n))
        temp = np.append(temp, energy)
        soot = np.append(soot, np.array([.14,.18,.5,.96,.79,.6])*rng.uniform(.69,1.2,n))
        age = np.append(age, np.zeros(n))

        # Staggered rotating eddies over the nave. Downwind the column widens,
        # the specific heat drops and the rising velocity decays into shear.
        x, y, z = xyz.T
        t = frame / 30.
        wind = (1.-np.exp(-age*.51))*9.
        curl = np.column_stack((np.sin(.23*z-2.6*t+.19*y),
                                np.sin(.16*x-.14*z+1.7*t),
                                np.cos(.24*x+.19*y-.68*t)))
        v[:,2] += (temp*9. + (7.-v[:,2])*.36)/30.
        v[:,0] += (wind-v[:,0])*.048
        v[:,1] += (.92-v[:,1])*.025
        v += curl * .118
        temp *= np.exp(-(.8 + .32 * np.minimum(2., age)) / 30.)
        xyz += v/30.
        age += 1./30.
        size += (1.57 + np.minimum(age, 4.)*.09)/30.
        keep = (z < 192.) & (x < 158.)
        xyz, v, size, temp, soot, age = [a[keep] for a in (xyz,v,size,temp,soot,age)]
        if frame > 0:
            # Soot is cool at the rim. Heat falls off much faster with height.
            yield frame, (xyz-np.array(ORIGIN))/PITCH, size/PITCH, temp, soot * np.minimum(1., age*.78)


def _voxelise(xyz, radius, temp, smoke):
    # Blend into overlapping smooth kernels in local slabs. Coarser voxels
    # downstream reduce cost as the volume expands into the evening sky.
    def splat(shape, positions, radii, values):
        field = np.zeros(shape, dtype=np.float32)
        axes = [np.arange(length,dtype=np.float32) for length in shape]
        for p, r, mag in zip(positions, radii, values):
            if mag < .001:
                continue
            a,b,c = indices = tuple(slice(max(0, int(pos-r)), min(n, max(0,int(pos+r)+1)))
                                    for pos, n in zip(p, shape))
            dx,dy,dz = ((axis[s]-pos)**2 for axis,s,pos in zip(axes, indices,p))
            d = dx[:,None,None] + dy[None,:,None] + dz[None,None,:]
            k = np.maximum(0.,1.-d/(r*r))
            field[a,b,c] += k*k*mag
        return field
    heat = splat((86,42,38), xyz, radius, temp**1.65*.66)
    scale = 2
    soot = splat(tuple(i//scale for i in SHAPE), xyz/scale, radius/scale,
                 smoke*np.minimum(1., (4./radius)**2)*.19)
    return [(heat, "flame", 1), (soot, "density", scale)]


def bake(count):
    folder = Path(os.environ.get("PLATES", "builds/plates")).resolve().parent / CACHE_ID
    folder.mkdir(parents=True,exist_ok=True)
    start = folder / "smoke_0001.vdb"
    # Each VDB is installed atomically. An interrupted bake resumes on the
    # next visit. Validate even the middle frames when using a restored cache.
    if (folder / f"complete_{count}").exists() and all(
            (folder / f"smoke_{frame:04d}.vdb").is_file() for frame in range(1,count+1)):
        return start
    for frame,*fields in _advect(count):
        dest = folder / f"smoke_{frame:04d}.vdb"
        if dest.exists():
            continue
        out = []
        for a, name, mul in _voxelise(*fields):
            grid = vdb.FloatGrid()
            grid.name = name
            grid.gridClass = vdb.GridClass.FOG_VOLUME
            transform = vdb.createLinearTransform(voxelSize=PITCH*mul)
            transform.preTranslate(tuple(v / (mul * PITCH) for v in ORIGIN))
            assert np.allclose(transform.indexToWorld((0., 0., 0.)), ORIGIN)
            grid.transform = transform
            grid.copyFromArray(a, tolerance=.0005)
            out.append(grid)
        vdb.write(str(dest.with_suffix(".part.vdb")), grids=out)
        dest.with_suffix(".part.vdb").replace(dest)
        if frame in (1,30,100,150):
            print("VOLUME",frame, float(fields[2].max()), dest.stat().st_size, flush=True)
    (folder / f"complete_{count}").touch()
    return start

