"""1.21.0-beta.3: one ruin for each kind of Nether biome, standing on the Nether floor.

Up to beta.2 every Nether ruin could appear in every Nether biome, and all but two were closed rooms sunk into the
netherrack. These five stand in the open and are built from what grows or cools around them:
  nether wastes     ember_kilns     the brickworks: beehive kilns round a yard
  crimson forest    crimson_lodge   a timber hall, half eaten by wart
  warped forest     warped_grove    a ring of planted stems tied together by one beam
  soul sand valley  rib_nave        a path of lamps through the ribs of something very large
  basalt deltas     column_court    a court cut into standing basalt columns
Floor at y=2 like the surface ruins, and built through the same steps (footings, headroom, access check). The site is
chosen by the NetherFloor structure type, because heightmaps return the Nether's roof.
"""
from designs6 import AIR, coffin, column, fix, keep, slab, stair
from interiors import candles, hanging_lantern, standing_lantern
from master import gable_ends, gable_roof


def disc(cx, cz, r):
    n = int(r) + 1
    return [(x, z) for x in range(cx - n, cx + n + 1) for z in range(cz - n, cz + n + 1)
            if (x - cx) ** 2 + (z - cz) ** 2 <= r * r]


def pave(b, cells, role="floor"):
    for x, z in sorted(cells):
        b.fill(x, 0, z, x, 1, z, "cobble")
        b.set(x, 2, z, role)


def empty(b, x, y, z):
    return b.blocks.get((x, y, z), (AIR,))[0] == AIR


# ---------------------------------------------------------------- nether wastes

def kiln(b, cx, cz, door, lit):
    """A beehive kiln five blocks wide: brick skin, firing chamber, open crown."""
    dx, dz = {"north": (0, -1), "south": (0, 1), "west": (-1, 0), "east": (1, 0)}[door]
    for x in range(cx - 2, cx + 3):
        for z in range(cz - 2, cz + 3):
            far = max(abs(x - cx), abs(z - cz))
            steps = abs(x - cx) + abs(z - cz)
            if steps == 4:
                continue
            fix(b, x, 2, z, "brick")
            if far == 2:
                for y in (3, 4, 5):
                    b.set(x, y, z, "brick")
                if steps == 2:
                    b.set(x, 5, z, "accent")
            else:
                for y in (3, 4, 5):
                    fix(b, x, y, z, AIR)
                if steps:
                    b.set(x, 6, z, "brick")
                if steps == 1:
                    b.set(x, 7, z, slab(b))
    fix(b, cx, 6, cz, AIR)                              # the crown stays open for the smoke
    for y in (3, 4):
        fix(b, cx + 2 * dx, y, cz + 2 * dz, AIR)
    fix(b, cx + 2 * dx, 5, cz + 2 * dz, "chiseled")
    if lit:
        fix(b, cx, 2, cz, "minecraft:netherrack")
        fix(b, cx, 3, cz, "minecraft:campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    else:
        b.set(cx, 3, cz, "accent")
        b.set(cx - dz, 3, cz + dx, "accent")
        b.set(cx - dz, 4, cz + dx, slab(b))


def ember_kilns(b):
    """Nether wastes: the brickworks. Three kilns, one still hot, round a yard with the stone on the loading dock."""
    pave(b, disc(7, 7, 7.4))
    for x, z in disc(7, 7, 7.4):
        if b.rng.random() < .10:
            b.set(x, 2, z, "minecraft:netherrack")
    kiln(b, 2, 4, "east", True)
    kiln(b, 12, 4, "west", False)
    kiln(b, 3, 11, "east", False)
    if not b.pristine:                                  # the third one has burst
        for p in ((1, 5, 12), (1, 5, 11), (2, 6, 11), (2, 6, 12), (1, 4, 12), (2, 5, 13), (3, 6, 12), (3, 6, 10), (4, 6, 11),
                  (2, 6, 10), (4, 6, 12), (4, 6, 10), (3, 7, 12), (3, 7, 10), (2, 7, 11), (4, 7, 11), (3, 5, 13)):
            b.blocks.pop(p, None)
        for x, z in ((6, 13), (5, 13), (7, 12)):
            b.set(x, 3, z, "accent" if x == 5 else slab(b))
    b.fill(6, 3, 1, 8, 3, 3, "brick", protect=True)     # loading dock
    for x in (6, 7, 8):
        b.stairs(x, 3, 4, "north")
    fix(b, 7, 3, 2, "chiseled")
    b.waystone(7, 4, 2, facing="south")
    for x in (6, 8):
        column(b, x, 1, 4, 5)
        fix(b, x, 6, 1, slab(b))
    keep(b, 6, 5, 8, 14, 2)
    for (x, z), n in zip(((11, 8), (12, 8), (11, 9), (12, 9), (13, 8), (12, 10)), (2, 2, 1, 2, 1, 0)):
        b.fill(x, 3, z, x, 3 + n, z, "accent")          # stacked bricks, never sent
    b.set(11, 5, 9, slab(b))
    fix(b, 10, 3, 12, "brick_wall")
    standing_lantern(b, 10, 4, 12)
    b.pot(13, 3, 10)
    b.pot(5, 3, 7)
    b.suspicious(9, 2, 9)
    b.suspicious(5, 2, 8)


# ---------------------------------------------------------------- crimson forest

def fallen_bay(b, p):
    """Which cells of the collapsed bay are gone: everything high, and a ragged edge towards the standing part."""
    _, y, z = p
    return z >= 12 or (y >= 7 and z >= 11) or b.rng.random() < (.75 if y >= 6 else .45)


def crimson_lodge(b):
    """Crimson forest: a steep timber hall on a stone sill. The forest has taken the south bay back."""
    x1, z1 = 10, 14
    b.foundation(0, 0, x1, z1)
    b.fill(0, 2, 0, x1, 2, z1, "cobble")
    b.fill(1, 2, 1, x1 - 1, 2, z1 - 1, "floor")
    posts = [(x, z) for x in (0, x1) for z in (0, 4, 8, 12)] + [(3, 0), (7, 0)]
    for x, z in posts:
        b.fill(x, 3, z, x, 6, z, "pillar", protect=True)
    for z in range(0, 13):                              # walls between the posts, windows left open
        for x in (0, x1):
            if (x, z) in posts:
                continue
            b.set(x, 3, z, "brick")
            b.set(x, 4, z, "plank" if z % 4 != 2 else AIR)
            b.set(x, 5, z, "plank")
            b.set(x, 6, z, "plank")
    for x in range(1, x1):
        if (x, 0) not in posts:
            b.set(x, 3, 0, "brick")
            for y in (4, 5, 6):
                b.set(x, y, 0, "plank")
    gable_roof(b, 0, 0, x1, 12, 6, axis="z", overhang=1)
    gable_ends(b, (0,), 0, 0, x1, 12, 6, 6, axis="z", role="plank")
    for z in (4, 8):                                    # tie beams carry the lamps
        for x in (0, x1):
            fix(b, x, 6, z, "pillar")
        for x in range(1, x1):
            fix(b, x, 7, z, "minecraft:stripped_crimson_stem[axis=x]")
    if not b.pristine:                                  # the south bay is open to the forest
        for p in [q for q in b.blocks if q[2] >= 10 and q[1] >= 4 and q not in b.protected]:
            if fallen_bay(b, p):
                del b.blocks[p]
        for x, z in ((0, 13), (1, 13), (0, 14), (10, 13), (10, 14), (9, 14), (9, 13)):
            b.set(x, 3, z, "minecraft:nether_wart_block")
        for x, y, z in ((0, 4, 13), (1, 3, 11), (1, 3, 12), (9, 3, 12), (9, 3, 11), (10, 4, 13)):
            b.set(x, y, z, "minecraft:nether_wart_block")
        b.set(1, 4, 12, "minecraft:shroomlight")
        b.set(9, 4, 12, "minecraft:shroomlight")
    for x, z in ((2, 12), (3, 13), (8, 13), (7, 14), (2, 14), (8, 11)):
        b.set(x, 2, z, "minecraft:crimson_nylium")
        b.set(x, 3, z, b.rng.choice(("minecraft:crimson_roots", "minecraft:crimson_fungus")))
    b.fill(3, 3, 1, 7, 3, 2, "brick", protect=True)     # the high seat
    for x in (4, 5, 6):
        b.stairs(x, 3, 3, "north")
    fix(b, 3, 3, 3, "brick")
    fix(b, 7, 3, 3, "brick")
    fix(b, 5, 3, 1, "chiseled")
    b.waystone(5, 4, 1, facing="south")
    for x in (3, 7):
        candles(b, x, 4, 2, 4, "red")
    for z in (6, 7, 8):                                 # fire trench down the middle, burning at one spot only
        fix(b, 5, 2, z, "minecraft:polished_blackstone")
    fix(b, 5, 3, 7, "minecraft:campfire[facing=north,lit=true,signal_fire=false,waterlogged=false]")
    hanging_lantern(b, 3, 6, 4, 0)
    hanging_lantern(b, 7, 6, 8, 0)
    for x, f in ((1, "west"), (9, "east")):             # benches along both walls
        for z in (5, 6, 7):
            fix(b, x, 3, z, stair(b, f))
    keep(b, 3, 4, 4, 14, 2)
    keep(b, 6, 4, 7, 14, 2)
    b.pot(1, 3, 1)
    b.pot(9, 3, 1)
    b.pot(9, 3, 9)
    b.suspicious(2, 2, 9)
    b.suspicious(8, 2, 9)


# ---------------------------------------------------------------- warped forest

BEAM = ((5, 1), (6, 1), (7, 1), (8, 1), (9, 1), (10, 2), (11, 3), (12, 4), (13, 5), (13, 6), (13, 7), (13, 8), (13, 9), (12, 10),
        (11, 11), (10, 12), (9, 13), (8, 13), (7, 13), (6, 13), (5, 13), (4, 12), (3, 11), (2, 10), (1, 9), (1, 8), (1, 7), (1, 6),
        (1, 5), (2, 4), (3, 3), (4, 2))


def warped_grove(b):
    """Warped forest: stems planted in a ring and tied by one beam, the stone where the paths cross."""
    c = 7
    pave(b, disc(c, c, 6.9), "minecraft:warped_nylium")
    for i in range(15):                                 # crossing paths
        for j in (-1, 0, 1):
            for x, z in ((i, c + j), (c + j, i)):
                if (x - c) ** 2 + (z - c) ** 2 <= 47:
                    b.set(x, 2, z, "floor")
    stems = [(11, 3), (11, 11), (3, 11), (3, 3)]
    gates = [(5, 1), (9, 1), (13, 5), (13, 9), (9, 13), (5, 13), (1, 9), (1, 5)]
    broken = [] if b.pristine else [b.rng.choice(((9, 13), (5, 13)))]
    for x, z in gates + stems:
        b.fill(x, 0, z, x, 2, z, "cobble")
        b.fill(x, 3, z, x, 5 if (x, z) in broken else 7, z, "pillar", protect=True)
    gone = {(x, z) for bx, bz in broken for x, z in BEAM if abs(x - bx) + abs(z - bz) <= 2}
    for i, (x, z) in enumerate(BEAM):
        n = BEAM[(i + 1) % len(BEAM)]
        if (x, z) in gone:
            continue
        b.set(x, 8, z, "plank", protect=True)
        if x != n[0] and z != n[1] and n not in gone:   # fill the diagonal steps so the beam hangs together
            b.set(x, 8, n[1], "plank", protect=True)
    for x, z in stems:                                  # living crowns on the four thick stems
        fix(b, x, 8, z, "pillar")
        for i, k in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            fix(b, x + i, 9, z + k, "minecraft:warped_wart_block")
        fix(b, x, 10, z, "minecraft:shroomlight" if x == z else "minecraft:warped_wart_block")
    for bx, bz in broken:                               # the fallen top of the broken stem
        side = 1 if bx > c else -1
        for i in (1, 2):
            b.set(bx + side * i, 3, bz - 2, "minecraft:warped_stem[axis=x]")
    for x, z in ((7, 1), (13, 7), (1, 7)):
        hanging_lantern(b, x, 6, z, 1, soul=True)
    b.fill(c - 1, 3, c - 1, c + 1, 3, c + 1, "brick", protect=True)
    for i in (-1, 0, 1):
        b.stairs(c + i, 3, c - 2, "south")
        b.stairs(c + i, 3, c + 2, "north")
        b.stairs(c - 2, 3, c + i, "east")
        b.stairs(c + 2, 3, c + i, "west")
    fix(b, c, 3, c, "chiseled")
    b.waystone(c, 4, c, facing="south")
    keep(b, c, 10, c, 13, 2)
    keep(b, c, 1, c, 4, 2)
    grow = [(x, z) for x, z in disc(c, c, 5.6) if min(abs(x - c), abs(z - c)) > 1 and empty(b, x, 3, z) and (x, 2, z) not in b.protected]
    for x, z in b.rng.sample(grow, 13):
        kind = b.rng.choice(("warped_roots", "nether_sprouts", "warped_fungus", "twisting_vines", "warped_roots"))
        if kind == "twisting_vines":
            b.set(x, 3, z, "minecraft:twisting_vines_plant")
            b.set(x, 4, z, "minecraft:twisting_vines[age=25]")
        else:
            b.set(x, 3, z, "minecraft:" + kind)
    b.pot(4, 3, 5)
    b.pot(10, 3, 9)
    b.suspicious(9, 2, 5)
    b.suspicious(5, 2, 9)


# ---------------------------------------------------------------- soul sand valley

def bone(axis):
    return f"minecraft:bone_block[axis={axis}]"


def rib_nave(b):
    """Soul sand valley: ribs of something very large, kept upright, with a lamp-lit path beneath them to the stone."""
    c = 6
    for z in range(21):
        for x in range(1, 12):
            if (x in (1, 11) or z in (0, 20)) and (x * 3 + z * 5) % 4 == 0:
                continue
            b.fill(x, 0, z, x, 1, z, "cobble")
            b.set(x, 2, z, "minecraft:soul_soil" if abs(x - c) > 1 or b.rng.random() < .25 else "floor")
    for z in (4, 7, 10, 13):                            # each rib leans in and meets the spine at y=10
        for x, inward in ((1, 1), (11, -1)):
            b.fill(x, 0, z, x, 2, z, "cobble")
            for y in (3, 4, 5, 6, 7):
                fix(b, x, y, z, bone("y"))
            if not b.pristine and (z, x) in ((7, 11), (13, 1)):
                continue                                # two are broken off at the shoulder
            for step, y, axis in ((1, 7, "x"), (1, 8, "y"), (1, 9, "y"), (2, 9, "x"), (2, 10, "x"), (3, 10, "x"), (4, 10, "x")):
                fix(b, x + inward * step, y, z, bone(axis))
    for z in range(3, 16):                              # spine with raised vertebrae
        fix(b, c, 10, z, bone("z"))
        if z % 3 == 1:
            fix(b, c, 11, z, bone("y"))
    for z, y in ((2, 9), (1, 8)):                       # the tail bends down to the ground
        fix(b, c, y, z, bone("y"))
        fix(b, c, y + 1, z, bone("z"))
    b.fill(c, 0, 0, c, 2, 0, "cobble")
    for y in range(3, 9):
        fix(b, c, y, 0, bone("y"))
    for x in range(c - 3, c + 4):                       # the skull rests at the far end; its open jaw is the way in
        for z in range(16, 20):
            side = abs(x - c)
            for y in range(6, (8 if side < 3 and z < 19 else 7) + 1):
                fix(b, x, y, z, bone("z"))
            if side == 3:
                b.fill(x, 0, z, x, 2, z, "cobble")
                for y in (3, 4, 5):
                    if z < 18 or (y == 3 and z == 18):
                        fix(b, x, y, z, bone("y"))
    fix(b, c, 9, 16, bone("z"))
    fix(b, c, 9, 15, bone("y"))
    fix(b, c - 2, 7, 19, "minecraft:soul_lantern[hanging=false,waterlogged=false]")     # one lit eye, one empty
    fix(b, c + 2, 7, 19, AIR)
    for x in (c - 2, c, c + 2):                         # upper teeth
        fix(b, x, 5, 19, bone("y"))
    for x in (c - 1, c, c + 1):
        for z in range(14, 21):
            for y in (3, 4):
                fix(b, x, y, z, AIR)
    b.fill(c - 1, 3, 2, c + 1, 3, 4, "brick", protect=True)     # the stone stands where the heart would be
    for x in (c - 1, c, c + 1):
        b.stairs(x, 3, 5, "north")
    fix(b, c, 3, 3, "chiseled")
    b.waystone(c, 4, 3, facing="south")
    for x in (c - 1, c + 1):
        candles(b, x, 4, 2, 3)
    for z in (6, 9, 12):
        for x in (c - 2, c + 2):
            fix(b, x, 3, z, "brick_wall")
            standing_lantern(b, x, 4, z, soul=True)
    keep(b, c - 1, 6, c + 1, 19, 2)
    coffin(b, 2, 3, 8, "z")
    b.pot(9, 3, 11)
    b.pot(3, 3, 5)
    b.suspicious(9, 2, 8)
    b.suspicious(3, 2, 12)
    b.suspicious(8, 2, 3)


# ---------------------------------------------------------------- basalt deltas

def column_court(b):
    """Basalt deltas: standing basalt cooled into columns; the builders levelled the middle and left the rest."""
    c = 8
    for x, z in disc(c, c, 8.3):
        shift = z // 2 % 2                              # columns are two by two, offset like brickwork
        gx, gz = (x + shift) // 2, z // 2
        r = ((gx * 2 + .5 - shift - c) ** 2 + (gz * 2 + .5 - c) ** 2) ** .5
        noise = (gx * 73 + gz * 151 + gx * gz * 37 + b.seed * 29) % 7
        b.fill(x, 0, z, x, 1, z, "cobble")
        if r < 4.6 or (z > c and abs(x - c) < 3):
            b.set(x, 2, z, "floor")
            continue
        rise = min(8, max(0, int((r - 4) * 1.05 + (c - z) * .22 + noise * .55 - 1.1)))
        b.fill(x, 2, z, x, 2 + rise, z, "minecraft:polished_basalt[axis=y]" if noise % 3 == 0 else "minecraft:basalt[axis=y]")
        if noise == 4 and rise:
            b.set(x, 2 + rise, z, "minecraft:smooth_basalt")
    b.fill(c - 1, 3, c - 3, c + 1, 3, c - 1, "brick", protect=True)
    for x in (c - 1, c, c + 1):
        b.stairs(x, 3, c, "north")
    fix(b, c, 3, c - 2, "chiseled")
    b.waystone(c, 4, c - 2, facing="south")
    for x in (c - 1, c + 1):
        fix(b, x, 4, c - 3, "brick_wall")
        standing_lantern(b, x, 5, c - 3, soul=True)
    keep(b, c - 1, c + 1, c + 1, 16, 2)
    for x, h in ((c - 3, 4), (c + 3, 3)):               # two columns the masons had begun to dress
        b.fill(x, 2, c, x, 1 + h, c, "minecraft:polished_basalt[axis=y]", protect=True)
        fix(b, x, 2 + h, c, "chiseled" if x < c else slab(b))
    if not b.pristine:
        for x in (c + 2, c + 3):
            b.set(x, 3, c + 2, "minecraft:polished_basalt[axis=x]")
    for x, z in ((c - 2, c + 3), (c + 2, c - 3)):
        if empty(b, x, 3, z):
            b.pot(x, 3, z)
    b.suspicious(c + 2, 2, c + 1)
    b.suspicious(c - 2, 2, c - 1)


# theme -> designs; build.py adds each group to the "nether" set
NETHER_FLOOR = {"nether_wastes": {"ember_kilns": ember_kilns}, "crimson": {"crimson_lodge": crimson_lodge},
                "warped": {"warped_grove": warped_grove}, "soul": {"rib_nave": rib_nave}, "basalt": {"column_court": column_court}}
