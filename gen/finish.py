"""1.22.1: the last pass over a finished ruin, right before it is written.

A jigsaw piece lands in the world exactly as its template stores it (states.py). This pass settles the ruin the way the
game would have left it: walls, fences and stairs join their neighbours, chests open towards free space, and nothing is
stored that would drop, fall or run out when a player touches the block beside it.

It draws no random numbers and never touches a waystone, a chest's contents or a dig site, so everything else in the
ruin stays as designed. Running it twice changes nothing.
"""
import collections
import copy
import zlib

import states
from archaeology import GREEN_THEMES
from core import parse_state

M = "minecraft:"
AIR = (M + "air", None)
SIDES = ("north", "south", "east", "west")
SOIL = {"dirt", "coarse_dirt", "rooted_dirt", "podzol"}
PLANTS = {"grass", "fern", "dead_bush"}
DRIFT = {"sandstone": "sand", "cut_sandstone": "sand", "smooth_sandstone": "sand", "chiseled_sandstone": "sand",
         "red_sandstone": "red_sand", "cut_red_sandstone": "red_sand", "smooth_red_sandstone": "red_sand"}
FIRM = {"sand": "sandstone", "red_sand": "red_sandstone"}
MOSSY_WALLS = {"default": 0.15, "frozen": 0.15}
# The blocks above these shafts are meant to fall: a gravel plug marks the way in.
PLUGS = {"gravel"}
# Straight masonry: a stone held by nothing but a corner is a leftover here. Domes, ribs and lattices do that on purpose.
STRAIGHT = {"arch", "colonnade_temple", "waybuilder_workshop"}


def text(name, props):
    return M + name + ("[" + ",".join(f"{k}={props[k]}" for k in sorted(props)) + "]" if props else "")


def cell(state, be=None):
    if state.startswith(M + "jigsaw") and be:
        state = be["final_state"]
    name, props = parse_state(state)
    return name.split(":", 1)[1], dict(props or {})


def grid_of(b):
    return {p: cell(s, be) for p, (s, be) in b.blocks.items()}


def step(p, d):
    v = states.STEP[d]
    return p[0] + v[0], p[1] + v[1], p[2] + v[2]


class Finish:
    def __init__(self, b, ground=None, weathered=False, wet=False):
        self.b, self.ground, self.weathered, self.wet = b, ground, weathered, wet
        self.g = grid_of(b)
        self.count = collections.Counter()

    def put(self, p, name, why, **props):
        state, be = self.b.blocks.get(p, (None, None))
        assert not be, f"{self.b.name}/{self.b.theme_name}: {why} would replace {state} with its contents at {p}"
        self.b.blocks[p] = (text(name, props), None)
        self.g[p] = (name, dict(props))
        self.count[why] += 1

    def clear(self, p, why):
        """Take a block out. At or below the ground an absent cell keeps the natural ground, above it stays open."""
        self.put(p, "air", why)

    def name(self, p):
        return self.g[p][0] if p in self.g else None

    def cells(self, *names):
        return sorted(p for p, (n, _) in self.g.items() if n in names)

    # ---- one rule each

    def loose_pieces(self):
        """Weathering takes a column away and can leave its capital or a piece of lintel in the air."""
        if self.b.theme_name == "end":                 # drifting islets belong there
            return
        solid = {p for p, (n, _) in self.g.items()
                 if n not in states.AIR and n not in ("water", "lava", "vine", "snow", "moss_carpet")}
        straight = self.b.name in STRAIGHT
        left = set(solid)
        while left:
            todo = [left.pop()]
            piece = set(todo)
            while todo:
                x, y, z = todo.pop()
                for dx in (-1, 0, 1):
                    for dy in (-1, 0, 1):
                        for dz in (-1, 0, 1):
                            q = (x + dx, y + dy, z + dz)
                            if q in left and (not straight or abs(dx) + abs(dy) + abs(dz) == 1):
                                left.discard(q)
                                piece.add(q)
                                todo.append(q)
            if straight and (len(piece) > 3 or all(self.name(p).endswith(("_stairs", "_slab")) for p in piece)):
                continue                               # a roof of steps holds corner to corner
            if len(piece) > 12 or any(self.b.blocks[p][1] for p in piece):
                continue
            if self.ground is not None and min(p[1] for p in piece) <= self.ground:
                continue
            if any(step(p, d) not in self.g for p in piece for d in states.STEP if self.ground is None or d == "down"):
                continue                               # it may rest on ground the template does not hold
            for p in sorted(piece):
                self.clear(p, "loose piece in the air")
                for d in states.STEP:
                    if self.name(step(p, d)) in ("vine", "snow", "moss_carpet") and step(p, d) in self.b.blocks:
                        self.clear(step(p, d), "loose piece in the air")

    def snow(self):
        for p in self.cells("snow"):
            below = self.g.get(step(p, "down"))
            if below and (below[0] in ("packed_ice", "ice") or not states.sturdy(below, "up")):
                self.clear(p, "snow the block below cannot hold")
        for p in self.cells("grass_block"):
            snowy = str(self.name(step(p, "up")) == "snow").lower()
            if self.g[p][1].get("snowy", "false") != snowy:
                self.put(p, "grass_block", "snowy grass", snowy=snowy)

    def soil(self):
        for p in self.cells("dirt_path"):
            if states.solid(self.g.get(step(p, "up"))):
                self.put(p, "coarse_dirt", "path under a block")
        beds = [p for p in self.cells(*PLANTS) if self.name(p) != "dead_bush" and self.name(step(p, "down")) == "dirt"]
        while self.b.theme_name in GREEN_THEMES:       # the middle of a bed of bare soil stays soil, a row of it does not
            edge = [q for p in beds for q in [step(p, "down")] if self.name(q) == "dirt"
                    and sum(self.name(step(q, d)) in SOIL for d in SIDES) < 2]
            if not edge:
                break
            for q in edge:
                self.put(q, "grass_block", "grass under a plant", snowy="false")
        for p in self.cells(*PLANTS):
            q = step(p, "down")
            below = self.g.get(q)
            if below is None or below[0] in ("grass_block", "moss_block"):
                continue
            n = below[0]
            if self.g[p][0] == "dead_bush":
                if n in DRIFT:
                    if self.name(step(q, "down")) in states.AIR:
                        self.clear(p, "plant without soil")
                    else:
                        self.put(q, DRIFT[n], "sand under a dead bush")
            elif n not in states.DIRT:
                self.put(q, "moss_block", "moss under a plant")

    def falling(self):
        for p in self.cells(*states.GRAVITY):
            n, below = self.g[p][0], step(p, "down")
            if n in PLUGS or self.name(below) not in states.AIR | {"water", "lava"} or below not in self.g:
                continue
            if n in FIRM:
                self.put(p, FIRM[n], "sand over a hollow")
            else:                                      # a dig site: carry it on a block like the ones around it
                around = collections.Counter(self.name(step(p, d)) for d in SIDES if step(p, d) in self.g
                                             and states.full(*self.g[step(p, d)]) and self.name(step(p, d)) not in states.GRAVITY)
                like = min(around, key=lambda k: (-around[k], k))
                props = next(self.g[step(p, d)][1] for d in SIDES if self.name(step(p, d)) == like)
                self.put(below, like, "support under a dig site", **props)

    def hanging(self):
        """Top to bottom: what hangs needs something to hang from, all the way up."""
        for p in sorted(self.g, key=lambda q: (-q[1], q)):
            n, props = self.g[p]
            up = self.g.get(step(p, "up"))
            if n == "vine":
                keep = {}
                for d in (*SIDES, "up"):
                    on = props.get(d) == "true"
                    if on:
                        near = self.g.get(step(p, d))
                        on = bool(near) and (states.sturdy(near, states.OPP[d]) or near[0].endswith("_leaves")) \
                            or d != "up" and bool(up) and up[0] == "vine" and up[1].get(d) == "true" \
                            or near is None and (self.ground is None or step(p, d)[1] <= self.ground)
                    keep[d] = str(on).lower()
                if "true" not in keep.values():
                    self.clear(p, "vine without a wall")
                elif keep != {d: props.get(d, "false") for d in keep}:
                    self.put(p, "vine", "vine side without a wall", **keep)
            elif n in ("cave_vines", "cave_vines_plant"):
                if up and up[0] != "cave_vines_plant" and not states.sturdy(up, "down"):
                    self.clear(p, "hangs from nothing")
            elif n == "chain" and props.get("axis", "y") == "y" or n in ("lantern", "soul_lantern") and props.get("hanging") == "true":
                below = self.g.get(step(p, "down"))
                if up and up[0] in states.AIR and not (n == "chain" and below and states.center(below, "up")):
                    self.clear(p, "hangs from nothing")

    def standing(self):
        for p in self.cells("moss_carpet"):
            if self.name(step(p, "down")) in states.AIR and step(p, "down") in self.g:
                self.clear(p, "moss on nothing")
        for p in self.cells("lantern", "soul_lantern", "candle"):
            q = step(p, "down")
            if self.g[p][1].get("hanging") != "true" and self.name(q) in states.AIR and q in self.g:
                around = collections.Counter(self.g[step(q, d)][0] for d in SIDES if step(q, d) in self.g
                                             and states.full(*self.g[step(q, d)]) and not self.b.blocks[step(q, d)][1])
                assert around, f"{self.b.name}: nothing to stand {self.g[p][0]} on at {p}"
                self.put(q, min(around, key=lambda k: (-around[k], k)), "block under a light")
        for p in sorted(self.cells("twisting_vines", "twisting_vines_plant"), key=lambda q: q[1]):
            below = self.g.get(step(p, "down"))
            if below and not below[0].startswith("twisting_vines") and not states.sturdy(below, "up"):
                self.clear(p, "vine on nothing")
        for p in self.cells("big_dripleaf", "big_dripleaf_stem"):
            q = step(p, "down")
            if self.name(q) in states.AIR and q in self.g:
                self.clear(p, "leaf on nothing")
                if self.name(step(p, "up")) in ("big_dripleaf", "big_dripleaf_stem"):
                    self.clear(step(p, "up"), "leaf on nothing")

    def dripstone(self):
        for p in self.cells("pointed_dripstone"):
            props = self.g[p][1]
            root = "down" if props.get("vertical_direction", "up") == "up" else "up"
            held = self.g.get(step(p, root))
            if held and held[0] == "pointed_dripstone" and held[1].get("vertical_direction", "up") == props.get("vertical_direction", "up"):
                continue
            if held and not states.sturdy(held, states.OPP[root]):
                self.clear(p, "dripstone without a block")
        for up in ("up", "down"):                      # from the point back to the root
            tips = [p for p in self.cells("pointed_dripstone") if self.g[p][1].get("vertical_direction", "up") == up]
            for p in sorted(tips, key=lambda q: -q[1] if up == "up" else q[1]):
                props, want = self.g[p][1], states.drip_thickness(self.g, p)
                if props.get("thickness", "tip") not in (want, "tip_merge"):
                    self.put(p, "pointed_dripstone", "dripstone thickness", **dict(props, thickness=want))

    def water(self):
        """A pool that a passage cuts open ends in a kerb instead of running down the passage."""
        for p in self.cells("water"):
            if self.g[p][1].get("level", "0") != "0" or self.ground is not None and p[1] > self.ground:
                continue
            if any(step(p, d) in self.g and self.name(step(p, d)) in states.AIR for d in SIDES):
                n, props = self.g[step(p, "down")]
                if states.full(n, props):
                    self.put(p, n, "kerb at a cut pool", **props)

    def chests(self):
        for p in self.cells("chest", "trapped_chest"):
            state, be = self.b.blocks[p]
            n, props = self.g[p]
            facing = props.get("facing", "north")
            if props.get("type", "single") != "single" or not states.sturdy(self.g.get(step(p, facing)), states.OPP[facing]):
                continue

            def room(d):
                q, n = step(p, d), 0
                while n < 3 and (self.wet if q not in self.g else     # an absent cell of a river-bed ruin is water
                                 self.name(q) in states.AIR | PLANTS | {"snow", "moss_carpet", "water"}):
                    q, n = step(q, d), n + 1
                return n

            best = max((states.OPP[facing], *SIDES), key=room)
            if room(best):
                props["facing"] = best
                self.b.blocks[p] = (text(n, props), be)
                self.count["chest turned to the open side"] += 1

    def mossy_walls(self):
        """Was a random swap while the ruin is placed. A swapped wall lost its sides, so the choice is made here."""
        share = self.weathered and MOSSY_WALLS.get(self.b.theme_name)
        for p in self.cells("cobblestone_wall") if share else ():
            if zlib.crc32(f"{self.b.name}:{getattr(self.b, 'seed', 0)}:{p}".encode()) % 1000 < share * 1000:
                if not self.b.blocks[p][1]:
                    self.put(p, "mossy_cobblestone_wall", "mossy wall", **self.g[p][1])

    def joints(self):
        for p, props in states.connected(self.g).items():
            state, be = self.b.blocks[p]
            assert not be, f"{self.b.name}: {state} at {p} carries data"
            self.b.blocks[p] = (text(self.g[p][0], props), None)
            self.g[p] = (self.g[p][0], props)
            self.count["joined " + ("stairs" if states.is_stairs(self.g[p][0]) else "wall")] += 1

    def run(self):
        for rule in (self.loose_pieces, self.falling, self.water, self.snow, self.soil, self.hanging, self.standing,
                     self.dripstone, self.chests, self.mossy_walls, self.joints):
            rule()
        return self.count


LOG = collections.defaultdict(collections.Counter)     # sid -> what this pass changed, for the build log
LEFT = {}                                              # sid -> cells that would still change; the build ends on any


def apply(b, sid, ground=None, weathered=False, wet=False):
    LOG[sid] += Finish(b, ground, weathered, wet).run()
    left = [f for f in states.faults(grid_of(b)) if not allowed(f)]
    left += [("not joined", p, b.blocks[p][0], str(q)) for p, q in states.connected(grid_of(b)).items()]
    left += again(b, sid, ground, weathered, wet)
    if left:
        LEFT[sid] = left


def again(b, sid, ground, weathered, wet):
    """A second pass has to change nothing. It runs on the ruin as it stands while waystone chests are switched off, so the
    block the gate puts back is settled too. Returns every other cell that came out differently."""
    chest, was = getattr(b, "waystone_chest", None), getattr(b, "waystone_chest_restore", None)
    off = copy.copy(b)
    off.blocks, off.waystone_chest = dict(b.blocks), None
    if not chest:
        was = "air"
    elif was == "void":
        del off.blocks[chest]
    else:
        off.blocks[chest] = AIR if was == "air" else (was, None)
    Finish(off, ground, weathered, wet).run()
    now = off.blocks.get(chest)
    if chest and was not in ("air", "void") and parse_state(now[0]) != parse_state(was):
        state, be = b.blocks[chest]
        be = {k: v for k, v in be.items() if k != "WasBlock"}
        if now == AIR:
            b.waystone_chest_restore = "air"
        else:
            name, props = parse_state(now[0])
            be["WasBlock"] = {"Name": name, "Properties": dict(props)} if props else {"Name": name}
            b.waystone_chest_restore = now[0]
        b.blocks[chest] = (state, be)
        LOG[sid]["block under a switched-off chest"] += 1
    return [("changes in a second pass", p, str(b.blocks.get(p)), str(off.blocks.get(p)))
            for p in sorted(b.blocks.keys() | off.blocks.keys()) if p != chest and b.blocks.get(p) != off.blocks.get(p)]


def verdict():
    """Called once at the end of the build: what was settled, and an error if anything is left."""
    total = collections.Counter()
    for count in LOG.values():
        total += count
    print("settled:", ", ".join(f"{n} {why}" for why, n in total.most_common()))
    if LEFT:
        lines = [f"  {sid}: {len(cells)} cells, {cells[:4]}" for sid, cells in sorted(LEFT.items())]
        raise ValueError(f"{len(LEFT)} ruins hold cells that would change when touched\n" + "\n".join(lines))


def allowed(fault):
    rule, _, name, _ = fault
    return rule in ("rests on open ground", "vine face towards open ground") or rule == "falls" and name in PLUGS