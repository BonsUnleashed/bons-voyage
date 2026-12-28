"""The game's own rules for block states that depend on their neighbours (Minecraft 1.20.1), for structure templates.

A jigsaw piece is placed with knownShape = true: every state lands in the world exactly as the template stores it, and
nothing recomputes it. A wall without its sides therefore stands as a loose post until somebody places a block beside it.
connected() gives walls, fences, panes and stairs the state the game would give them; faults() lists cells that would drop,
fall or change at the first neighbour update.

Cells the template does not set are unknown ground: nothing connects to them.
"""

DIRS = {"north": (0, 0, -1), "south": (0, 0, 1), "west": (-1, 0, 0), "east": (1, 0, 0)}
OPP = {"north": "south", "south": "north", "west": "east", "east": "west", "up": "down", "down": "up"}
CCW = {"north": "west", "west": "south", "south": "east", "east": "north"}
STEP = dict(DIRS, up=(0, 1, 0), down=(0, -1, 0))
AIR = {"air", "cave_air", "void_air", "structure_void", "light"}
WALL_DEFAULT = {"up": "true", "north": "none", "south": "none", "east": "none", "west": "none", "waterlogged": "false"}
FENCE_DEFAULT = {"north": "false", "south": "false", "east": "false", "west": "false", "waterlogged": "false"}
STAIR_DEFAULT = {"facing": "north", "half": "bottom", "shape": "straight", "waterlogged": "false"}

# Blocks without a full side, apart from slabs, stairs, walls, fences and plants (their names give them away).
PARTIAL = {"chest", "trapped_chest", "ender_chest", "decorated_pot", "lectern", "stonecutter", "grindstone", "cauldron",
           "water_cauldron", "lava_cauldron", "campfire", "soul_campfire", "lantern", "soul_lantern", "chain", "end_rod",
           "ladder", "vine", "glow_lichen", "sculk_vein", "cobweb", "snow", "moss_carpet", "pointed_dripstone",
           "amethyst_cluster", "hanging_roots", "spore_blossom", "azalea", "flowering_azalea", "big_dripleaf",
           "big_dripleaf_stem", "small_dripleaf", "cave_vines", "cave_vines_plant", "twisting_vines",
           "twisting_vines_plant", "weeping_vines", "weeping_vines_plant", "grass", "fern", "dead_bush", "crimson_roots",
           "warped_roots", "nether_sprouts", "crimson_fungus", "warped_fungus", "lily_pad", "water", "lava", "fire",
           "soul_fire", "seagrass", "kelp", "kelp_plant", "sea_pickle", "bell", "scaffolding", "bamboo", "dirt_path",
           "farmland", "tripwire", "lever", "conduit", "brewing_stand", "enchanting_table", "anvil", "chipped_anvil"}
PARTIAL_END = ("_slab", "_stairs", "_wall", "_fence", "_fence_gate", "_carpet", "_candle", "_skull", "_head", "_button",
               "_pressure_plate", "_trapdoor", "_door", "_sign", "_banner", "_pane", "_torch", "_bars", "_bud", "_rail",
               "_coral", "_fan", "_sapling", "_tulip", "_mushroom", "_bed")
NEVER_JOIN = ("_leaves", "barrier", "carved_pumpkin", "jack_o_lantern", "melon", "pumpkin", "shulker_box")
DIRT = {"dirt", "grass_block", "podzol", "coarse_dirt", "mycelium", "rooted_dirt", "moss_block", "mud",
        "muddy_mangrove_roots"}
# BlockState.isSolid, the old "solid material" test: more than full cubes, and the one that ends a path underneath.
SOLID = {"lantern", "soul_lantern", "chain", "amethyst_cluster", "pointed_dripstone", "bell", "bamboo", "cobweb", "chest",
         "trapped_chest", "ender_chest", "decorated_pot", "campfire", "soul_campfire", "cauldron", "water_cauldron",
         "lava_cauldron", "lectern", "stonecutter", "grindstone", "enchanting_table", "brewing_stand", "anvil",
         "chipped_anvil", "dirt_path", "farmland"}
SOLID_END = ("_slab", "_stairs", "_wall", "_fence", "_door", "_trapdoor", "_pressure_plate", "_sign", "_banner", "_pane",
             "_bars", "_bed", "waystone")
GRAVITY = {"sand", "red_sand", "gravel", "suspicious_sand", "suspicious_gravel"}


def split(state):
    if "[" in state:
        name, props = state[:-1].split("[", 1)
        return name.split(":", 1)[1], dict(kv.split("=", 1) for kv in props.split(","))
    return state.split(":", 1)[1], {}


def is_wall(n):
    return n.endswith("_wall")


def is_fence(n):
    return n.endswith("_fence")


def is_pane(n):
    return n.endswith("_pane") or n == "iron_bars"


def is_stairs(n):
    return n.endswith("_stairs")


def full(n, p):
    if n in AIR or n in PARTIAL or n == "candle":
        return False
    if n.endswith("_slab"):
        return p.get("type", "bottom") == "double"
    return not n.endswith(PARTIAL_END) and not n.endswith("waystone")


def solid(cell):
    """BlockState.isSolid as far as a path below cares (it lets a fence gate through)."""
    return cell is not None and (full(*cell) or cell[0] in SOLID or cell[0].endswith(SOLID_END))


def sturdy(cell, face):
    """BlockState.isFaceSturdy(face, FULL)."""
    if cell is None:
        return False
    n, p = cell
    if n.endswith("_slab"):
        t = p.get("type", "bottom")
        return t == "double" or face == {"bottom": "down", "top": "up"}[t]
    if is_stairs(n):
        if face in ("up", "down"):
            return face == ("down" if p.get("half", "bottom") == "bottom" else "up")
        f, shape = p.get("facing", "north"), p.get("shape", "straight")
        if shape.startswith("outer"):
            return False
        if face == f:
            return True
        return shape == "inner_left" and face == CCW[f] or shape == "inner_right" and face == OPP[CCW[f]]
    if n in ("dirt_path", "farmland"):
        return face == "down"
    return full(n, p)


def center(cell, face):
    """BlockState.isFaceSturdy(face, CENTER): enough for lanterns and candles."""
    if sturdy(cell, face):
        return True
    if cell is None:
        return False
    n, p = cell
    if is_wall(n) or is_fence(n):
        return is_fence(n) or p.get("up", "true") == "true" or face == "down"
    if n in ("chain",):
        return p.get("axis", "y") == "y"
    if n == "decorated_pot":
        return True
    if n == "end_rod":
        return False
    if n.endswith("_trapdoor"):
        return p.get("open") != "true" and (p.get("half") == "top") == (face == "up")
    return n in ("azalea", "flowering_azalea") and face == "up" or n == "chest" and face == "down"


def covers(cell):
    """Which of a wall's five upper test areas the block above covers: sides plus 'post'."""
    if cell is None:
        return set()
    n, p = cell
    if sturdy(cell, "down") or n.endswith("_carpet"):
        return {"north", "south", "east", "west", "post"}
    if is_wall(n):
        got = {d for d in DIRS if p.get(d, "none") != "none"}
        if p.get("up", "true") == "true" or got >= {"north", "south"} or got >= {"east", "west"}:
            got.add("post")
        return got
    if is_fence(n):
        return {"post"} | {d for d in DIRS if p.get(d) == "true"}
    if n in ("lantern", "soul_lantern") and p.get("hanging", "false") == "false" or n in ("decorated_pot", "chest", "campfire"):
        return {"post"}
    if n == "chain" and p.get("axis", "y") == "y" or n.endswith("candle") or n == "end_rod":
        return {"post"}
    if n.endswith("waystone") or n.endswith(("_skull", "_head")) and "wall" not in n:
        return {"post"}
    if is_stairs(n):                       # top half stairs: the raised part reaches down
        return set()
    return set()


def joins(me, cell, face_of_cell):
    if cell is None:
        return False
    n, p = cell
    solid = sturdy(cell, face_of_cell) and not n.endswith(NEVER_JOIN)
    if is_wall(me):
        return is_wall(n) or solid or is_pane(n)
    if is_pane(me):
        return is_wall(n) or solid or is_pane(n)
    nether = ("nether_brick_fence",)
    return solid or is_fence(n) and (n in nether) == (me in nether)


def stair_shape(grid, pos):
    n, p = grid[pos]
    f, half = p.get("facing", "north"), p.get("half", "bottom")

    def at(d):
        c = grid.get(tuple(a + b for a, b in zip(pos, DIRS[d])))
        if c and is_stairs(c[0]):
            return c[1].get("facing", "north"), c[1].get("half", "bottom")
        return None

    def can(d):
        return at(d) != (f, half)

    behind, front = at(f), at(OPP[f])
    cross = {"north": "z", "south": "z", "east": "x", "west": "x"}
    if behind and behind[1] == half and cross[behind[0]] != cross[f] and can(OPP[behind[0]]):
        return "outer_left" if behind[0] == CCW[f] else "outer_right"
    if front and front[1] == half and cross[front[0]] != cross[f] and can(front[0]):
        return "inner_left" if front[0] == CCW[f] else "inner_right"
    return "straight"


def drip_thickness(grid, pos):
    """PointedDripstoneBlock.calculateDripstoneThickness, without merging two tips."""
    d = grid[pos][1].get("vertical_direction", "up")

    def way(q):
        c = grid.get(q)
        return c[1].get("vertical_direction", "up") if c and c[0] == "pointed_dripstone" else None

    ahead = tuple(a + b for a, b in zip(pos, STEP[d]))
    if way(ahead) != d:
        return "tip"
    if grid[ahead][1].get("thickness", "tip") in ("tip", "tip_merge"):
        return "frustum"
    return "middle" if way(tuple(a + b for a, b in zip(pos, STEP[OPP[d]]))) == d else "base"


def connected(grid):
    """{pos: new props} for every wall, fence, pane and stair whose stored state is not the one the game computes.
    grid: pos -> (name without namespace, props)."""
    grid = dict(grid)
    out = {}
    for pos in [q for q, (n, _) in grid.items() if is_stairs(n)]:
        n, p = grid[pos]
        want = dict(STAIR_DEFAULT, **p)
        want["shape"] = stair_shape(grid, pos)
        if want != dict(STAIR_DEFAULT, **p):
            out[pos] = want
    for pos, p in out.items():
        grid[pos] = (grid[pos][0], p)
    cells = [q for q, (n, _) in grid.items() if is_wall(n) or is_fence(n) or is_pane(n)]
    for pos in sorted(cells, key=lambda q: -q[1]):            # a wall asks the block above it, so work downwards
        n, p = grid[pos]
        side = {d: joins(n, grid.get(tuple(a + b for a, b in zip(pos, DIRS[d]))), OPP[d]) for d in DIRS}
        if is_wall(n):
            above = grid.get((pos[0], pos[1] + 1, pos[2]))
            cov = covers(above)
            want = dict(WALL_DEFAULT, waterlogged=p.get("waterlogged", "false"))
            for d in DIRS:
                want[d] = ("tall" if d in cov and "post" in cov else "low") if side[d] else "none"
            ns, ew = (side["north"], side["south"]), (side["east"], side["west"])
            if above and is_wall(above[0]) and above[1].get("up", "true") == "true":
                up = True
            elif not any(ns + ew) or ns[0] != ns[1] or ew[0] != ew[1]:
                up = True
            elif want["north"] == want["south"] == "tall" or want["east"] == want["west"] == "tall":
                up = False
            else:
                up = "post" in cov or bool(above) and above[0].endswith(("_sign", "_banner", "_pressure_plate", "torch"))
            want["up"] = str(up).lower()
            have = dict(WALL_DEFAULT, **p)
        else:
            want = dict(FENCE_DEFAULT, waterlogged=p.get("waterlogged", "false"), **{d: str(v).lower() for d, v in side.items()})
            have = dict(FENCE_DEFAULT, **p)
        if want != have:
            out[pos] = want
        grid[pos] = (n, want)
    return out


def faults(grid):
    """[(rule, pos, block, detail)] for cells the game would drop, close or change at the first update."""
    out = []

    def at(pos, d):
        return grid.get(tuple(a + b for a, b in zip(pos, STEP[d])))

    def known(pos, d):
        return tuple(a + b for a, b in zip(pos, STEP[d])) in grid

    for pos, (n, p) in grid.items():
        below, above = at(pos, "down"), at(pos, "up")
        bn, an = below[0] if below else None, above[0] if above else None

        def bad(rule, detail=""):
            out.append((rule, pos, n, detail))

        if n in ("lantern", "soul_lantern"):
            if p.get("hanging", "false") == "true":
                if not (above and center(above, "down")):
                    bad("hangs from nothing", an)
            elif not (below and center(below, "up")):
                bad("stands on nothing", bn)
        elif n == "candle" or n.endswith("_candle"):
            if not (below and center(below, "up")):
                bad("stands on nothing", bn)
        elif n.endswith("_carpet"):
            if known(pos, "down") and bn in AIR:
                bad("lies on nothing", bn)
        elif n == "snow":
            if bn in ("ice", "packed_ice", "barrier"):
                bad("snow on ice", bn)
            elif below and not sturdy(below, "up") and bn not in ("mud", "soul_sand") and not bn.endswith("_leaves"):
                bad("snow on a block that cannot hold it", bn)
        elif n == "ladder":
            back = OPP[p.get("facing", "north")]
            if not sturdy(at(pos, back), p.get("facing", "north")):
                bad("ladder without a wall", str(at(pos, back)))
        elif n == "vine":
            faces = [d for d in ("north", "south", "east", "west", "up") if p.get(d) == "true"]
            if not faces:
                bad("vine without a face")
            for d in faces:
                if sturdy(at(pos, d), OPP[d]) or at(pos, d) and at(pos, d)[0].endswith("_leaves"):
                    continue
                if d != "up" and above and an == "vine" and above[1].get(d) == "true":
                    continue
                bad("vine face without a block" if known(pos, d) else "vine face towards open ground", d)
        elif n in ("glow_lichen", "sculk_vein"):
            for d in STEP:
                if p.get(d) == "true" and not sturdy(at(pos, d), OPP[d]):
                    bad("lichen face without a block", d)
        elif n == "pointed_dripstone":
            d = "down" if p.get("vertical_direction", "up") == "up" else "up"
            c = at(pos, d)
            if not sturdy(c, OPP[d]) and not (c and c[0] == n and c[1].get("vertical_direction", "up") == p.get("vertical_direction", "up")):
                bad("dripstone without support", str(c))
            want = drip_thickness(grid, pos)
            if p.get("thickness", "tip") != want and not (want == "tip" and p.get("thickness") == "tip_merge"):
                bad("dripstone thickness", f"{p.get('thickness')} should be {want}")
        elif n in ("grass", "fern"):
            if below and bn not in DIRT | {"farmland"}:
                bad("plant on the wrong ground", bn)
        elif n == "dead_bush":
            if below and bn not in DIRT | {"sand", "red_sand", "suspicious_sand"} and "terracotta" not in bn:
                bad("plant on the wrong ground", bn)
        elif n in ("azalea", "flowering_azalea"):
            if below and bn not in DIRT | {"clay"}:
                bad("plant on the wrong ground", bn)
        elif n in ("crimson_roots", "warped_roots", "nether_sprouts", "crimson_fungus", "warped_fungus"):
            if below and bn not in DIRT | {"crimson_nylium", "warped_nylium", "soul_soil"}:
                bad("plant on the wrong ground", bn)
        elif n in ("hanging_roots", "spore_blossom"):
            if not center(above, "down"):
                bad("hangs from nothing", an)
        elif n in ("cave_vines", "cave_vines_plant"):
            if not (an == "cave_vines_plant" or sturdy(above, "down")):
                bad("hangs from nothing", an)
        elif n == "chain" and p.get("axis", "y") == "y":
            if an in AIR and not (below and center(below, "up")):
                bad("hangs from nothing", an)
        elif n in ("big_dripleaf", "big_dripleaf_stem"):
            if below and bn not in DIRT | {"clay", "farmland", "big_dripleaf", "big_dripleaf_stem"}:
                bad("stands on nothing", bn)
        elif n == "grass_block":
            if (p.get("snowy", "false") == "true") != (an == "snow"):
                bad("snowy grass", an)
        elif n == "amethyst_cluster":
            f = p.get("facing", "up")
            if not sturdy(at(pos, OPP[f]), f):
                bad("cluster without a block", str(at(pos, OPP[f])))
        elif n == "dirt_path":
            if solid(above):
                bad("path under a block turns to dirt", an)
        elif n in ("twisting_vines", "twisting_vines_plant"):
            if below and not bn.startswith("twisting_vines") and not sturdy(below, "up"):
                bad("stands on nothing", bn)
        if n in GRAVITY:
            if known(pos, "down") and (bn in AIR or bn in ("water", "lava") or below and not full(*below) and not sturdy(below, "up")
                                       and bn in ("grass", "fern", "vine", "snow")):
                bad("falls", bn)
            elif not known(pos, "down"):
                out.append(("rests on open ground", pos, n, ""))
        if n in ("chest", "trapped_chest"):
            if above and full(*above):
                bad("chest lid blocked", an)
            f = p.get("facing", "north")
            if sturdy(at(pos, f), OPP[f]):
                bad("chest faces a wall", at(pos, f)[0])
        if n == "water" and p.get("level", "0") == "0":
            for d in ("north", "south", "east", "west", "down"):
                if known(pos, d) and at(pos, d)[0] in AIR:
                    bad("water would run out", d)
                    break
    return out