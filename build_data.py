import json, math
from geometry import (S, OX, OY, H_WALL, WALLS, ROOMS, LABELS, TERRACE,
                      HEDGES, PORCH_POSTS, PORCH_BEAM, GARAGE_DOOR, ROOF_BLOCKS)

def M(p):
    return [round((p[0] - OX) * S, 3), round((p[1] - OY) * S, 3)]

def poly(pts):
    return [M(p) for p in pts]

solids = []      # {c:[8 corners x,y,z], col}
panes = []       # glass

WALL_COL = '#e8e2d6'
GLASS_COL = '#9fc4d8'

def box_between(p0, p1, t, y0, y1, col):
    x0, z0 = M(p0); x1, z1 = M(p1)
    dx, dz = x1 - x0, z1 - z0
    L = math.hypot(dx, dz)
    if L < 1e-4: return
    nx, nz = -dz / L, dx / L
    hx, hz = nx * t / 2, nz * t / 2
    c = [
        [x0 - hx, y0, z0 - hz], [x0 + hx, y0, z0 - hz], [x1 + hx, y0, z1 - hz], [x1 - hx, y0, z1 - hz],
        [x0 - hx, y1, z0 - hz], [x0 + hx, y1, z0 - hz], [x1 + hx, y1, z1 - hz], [x1 - hx, y1, z1 - hz],
    ]
    solids.append({'c': [[round(v, 3) for v in p] for p in c], 'col': col})

for (p0, p1), t, ops in WALLS:
    L = math.hypot(p1[0] - p0[0], p1[1] - p0[1])
    ops = sorted(ops, key=lambda o: o[0])
    cut = 0.0
    for a, b, kind, sill, hh in ops:
        am, bm = a * S, b * S
        if am > cut:
            A = (p0[0] + (p1[0] - p0[0]) * cut / L, p0[1] + (p1[1] - p0[1]) * cut / L)
            B = (p0[0] + (p1[0] - p0[0]) * am / L, p0[1] + (p1[1] - p0[1]) * am / L)
            box_between(A, B, t, 0.0, H_WALL, WALL_COL)
        P = (p0[0] + (p1[0] - p0[0]) * am / L, p0[1] + (p1[1] - p0[1]) * am / L)
        Q = (p0[0] + (p1[0] - p0[0]) * bm / L, p0[1] + (p1[1] - p0[1]) * bm / L)
        if kind == 'win':
            if sill > 0.01:
                box_between(P, Q, t, 0.0, sill, WALL_COL)
            top = sill + hh
            if top < H_WALL - 0.01:
                box_between(P, Q, t, top, H_WALL, WALL_COL)
            panes.append({'p0': M(P), 'p1': M(Q), 't': 0.05, 'y0': sill, 'y1': top})
        elif kind == 'door':
            box_between(P, Q, t, hh, H_WALL, WALL_COL)
        cut = bm
    if cut < L - 1e-3:
        A = (p0[0] + (p1[0] - p0[0]) * cut / L, p0[1] + (p1[1] - p0[1]) * cut / L)
        box_between(A, p1, t, 0.0, H_WALL, WALL_COL)

floors = []
for pts, name, area, col in ROOMS:
    lp = LABELS[name]
    floors.append({'pts': poly(pts), 'name': name, 'area': area, 'col': col,
                   'lab': M((lp[0], lp[1]))})

data = {
    'walls': solids,
    'glass': panes,
    'floors': floors,
    'terrace': {'pts': poly(TERRACE), 'col': '#cdbb9e'},
    'hedges': [{'pts': poly(h), 't': 1.0, 'h': 0.9} for h in HEDGES],
    'porch': {
        'pts': poly([(368.4, 229.2), (493.1, 229.2), (493.1, 285.9), (368.4, 285.9)]),
        'posts': [poly([a, (a[0], b[1]), b, (b[0], a[1])]) for a, b in PORCH_POSTS],
        'beam': {'p0': M(PORCH_BEAM[0]), 'p1': M(PORCH_BEAM[1]), 't': PORCH_BEAM[2], 'y': 2.45, 'h': 0.30},
    },
    'garageDoor': {'p0': M(GARAGE_DOOR[0]), 'p1': M(GARAGE_DOOR[1]), 't': 0.12, 'h': 2.15, 'col': '#6d6f72'},
    'roofs': [{'pts': poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])} for x0, y0, x1, y1 in ROOF_BLOCKS],
}

with open('plan_data.json', 'w') as f:
    json.dump(data, f)
print('walls:', len(solids), 'glass:', len(panes), 'floors:', len(floors))
