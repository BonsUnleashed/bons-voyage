"""1.22.1: every block state in every ruin is the one the game would give it (states.py, finish.py)."""
import copy
import tempfile
import unittest

import build
import finish
import states
from core import Build
from nbt import read_nbt


def design(dname, theme):
    return next(designs[dname] for cfg in build.SETS.values() for designs, t, _ in build.set_groups(cfg) if t == theme and dname in designs)


def made(dname, theme, kind="surface", **kw):
    """(template root, finished build log) of one design, built the way the release is."""
    fn = design(dname, theme)
    with tempfile.TemporaryDirectory() as tmp:
        sid, root, _ = build.build_template(dname, fn, theme, kind, tmp, sid=f"{dname}_{theme}_test", **kw)
    return root


def cells(root):
    out = {}
    for b in root["blocks"]:
        p = root["palette"][b["state"]]
        out[tuple(b["pos"])] = finish.cell(finish.text(p["Name"].split(":", 1)[1], p.get("Properties") or {}), b.get("nbt"))
    return out


def scene(blocks, theme="default", name="scene"):
    b = Build(name, theme)
    for p, state in blocks.items():
        b.blocks[p] = ("minecraft:" + state, None)
    return b


class StateRules(unittest.TestCase):
    def test_a_row_of_posts_becomes_a_wall(self):
        b = scene({(x, 0, 0): "cobblestone_wall[up=true]" for x in range(3)})
        finish.apply(b, "row", ground=-1)
        middle, end = (states.split(b.blocks[(x, 0, 0)][0])[1] for x in (1, 0))
        self.assertEqual((middle["east"], middle["west"], middle["up"]), ("low", "low", "false"))
        self.assertEqual((end["east"], end["west"], end["up"]), ("low", "none", "true"))

    def test_a_row_of_soil_under_plants_is_grass_from_end_to_end(self):
        b = scene({(x, y, 0): ("dirt", "grass")[y] for x in range(4) for y in (0, 1)})
        finish.apply(b, "row_test", ground=0)
        self.assertEqual({states.split(b.blocks[(x, 0, 0)][0])[0].split(":")[-1] for x in range(4)}, {"grass_block"})

    def test_the_middle_of_a_bed_stays_soil(self):
        b = scene({(x, y, z): ("dirt", "grass")[y] for x in range(3) for y in (0, 1) for z in range(3)})
        finish.apply(b, "bed_test", ground=0)
        self.assertEqual({states.split(b.blocks[(x, 0, z)][0])[0].split(":")[-1] for x in range(3) for z in range(3)}, {"dirt"})

    def test_a_wall_under_a_block_is_tall(self):
        b = scene({(0, 0, 0): "cobblestone_wall", (1, 0, 0): "stone", (0, 1, 0): "stone", (1, 1, 0): "stone"})
        finish.apply(b, "tall", ground=-1)
        self.assertEqual(states.split(b.blocks[(0, 0, 0)][0])[1]["east"], "tall")

    def test_nothing_joins_ground_the_template_does_not_hold(self):
        b = scene({(0, 0, 0): "oak_fence"})
        finish.apply(b, "alone", ground=-1)
        self.assertEqual({states.split(b.blocks[(0, 0, 0)][0])[1].get(d, "false") for d in states.DIRS}, {"false"})

    def test_stairs_turn_the_corner(self):
        grid = {(0, 0, 0): ("stone_stairs", {"facing": "north"}), (0, 0, -1): ("stone_stairs", {"facing": "east"})}
        self.assertEqual(states.stair_shape(grid, (0, 0, 0)), "outer_right")

    def test_dripstone_narrows_to_its_tip(self):
        b = scene({(0, 0, 0): "stone", **{(0, y, 0): "pointed_dripstone[vertical_direction=up,thickness=tip]" for y in (1, 2, 3, 4)}})
        finish.apply(b, "drip")
        self.assertEqual([states.split(b.blocks[(0, y, 0)][0])[1]["thickness"] for y in (1, 2, 3, 4)], ["base", "middle", "frustum", "tip"])

    def test_a_path_ends_under_anything_solid(self):
        ends = ("spruce_slab[type=bottom]", "spruce_stairs[facing=north]", "chest[facing=north]", "decorated_pot", "campfire",
                "water_cauldron[level=3]", "soul_lantern[hanging=false]", "stone")
        for above in ends + ("air", "ladder[facing=north]", "snow[layers=1]", "moss_carpet"):
            grid = {(0, 0, 0): ("dirt_path", {}), (0, 1, 0): states.split("minecraft:" + above)}
            self.assertEqual("path under a block turns to dirt" in {f[0] for f in states.faults(grid)}, above in ends, above)

    def test_a_lantern_on_a_path_gets_firm_ground(self):
        b = scene({(0, 0, 0): "dirt_path", (0, 1, 0): "lantern[hanging=false]"})
        finish.apply(b, "light_test", ground=0)
        self.assertEqual([b.blocks[(0, y, 0)][0] for y in (0, 1)], ["minecraft:coarse_dirt", "minecraft:lantern[hanging=false]"])

    def test_a_vine_needs_a_whole_block_to_climb_from(self):
        b = scene({(0, 0, 0): "decorated_pot", (0, 1, 0): "twisting_vines_plant", (0, 2, 0): "twisting_vines[age=25]",
                   (1, 0, 0): "stone", (1, 1, 0): "twisting_vines_plant", (1, 2, 0): "twisting_vines[age=25]"}, "warped")
        finish.apply(b, "climb_test")
        self.assertEqual([b.blocks[(x, 2, 0)][0] for x in (0, 1)], ["minecraft:air", "minecraft:twisting_vines[age=25]"])

    def test_the_check_names_what_would_change(self):
        grid = {(0, 0, 0): ("air", {}), (0, 1, 0): ("sand", {}), (1, 0, 0): ("packed_ice", {}), (1, 1, 0): ("snow", {}),
                (2, 1, 0): ("vine", {"east": "true"}), (3, 1, 0): ("air", {})}
        self.assertEqual({f[0] for f in states.faults(grid)}, {"falls", "snow on ice", "vine face without a block"})


class FinishPass(unittest.TestCase):
    def test_snow_never_lies_in_the_ground(self):
        for dname, theme in (("runestones", "viking"), ("mead_hall", "viking"), ("jarl_barrow", "viking"), ("arch", "frozen")):
            root = made(dname, theme)
            low = [p for p, (n, _) in cells(root).items() if n == "snow" and p[1] <= root["_ground_level"]]
            self.assertEqual(low, [], (dname, theme))

    def test_finished_ruins_have_nothing_left_to_settle(self):
        for dname, theme, kind in (("well_shrine", "mossy", "surface"), ("serpent_pyramid", "mayan", "surface"),
                                   ("mouth_of_the_underworld", "mayan", "surface"), ("grand_crypt", "deep", "cave")):
            grid = cells(made(dname, theme, kind))
            self.assertEqual([f for f in states.faults(grid) if not finish.allowed(f)], [], dname)
            self.assertEqual(states.connected(grid), {}, dname)
        self.assertEqual({k: v for k, v in finish.LEFT.items() if k.endswith("_test")}, {})

    def test_twice_is_the_same_as_once_and_contents_stay(self):
        fn = design("serpent_pyramid", "mayan")
        b = Build("serpent_pyramid", "mayan")
        b.ground_y = fn.ground
        fn(b)
        held = {p: copy.deepcopy(be) for p, (_, be) in b.blocks.items() if be}
        finish.apply(b, "once_test", fn.ground, weathered=True)
        once = copy.deepcopy(b.blocks)
        finish.apply(b, "twice_test", fn.ground, weathered=True)
        self.assertEqual(once, b.blocks)
        self.assertEqual(held, {p: be for p, (_, be) in b.blocks.items() if be})

    def test_the_falling_thread_reaches_the_pool(self):
        grid = cells(made("mouth_of_the_underworld", "mayan"))
        falling = sorted(p for p, (n, q) in grid.items() if n == "water" and q.get("level") == "8")
        self.assertEqual(len(falling), 4)
        x, _, z = falling[0]
        top, bottom = grid[(x, falling[-1][1] + 1, z)], grid[(x, falling[0][1] - 1, z)]
        self.assertEqual((top[0], bottom[0]), ("water", "water"))
        self.assertTrue(all(states.full(*grid[tuple(a + b for a, b in zip((x, falling[-1][1] + 1, z), v))]) for v in states.DIRS.values()))

    def test_the_cell_under_a_switched_off_chest_is_settled(self):
        seen = 0
        for dname, theme in (("broken_ring", "frozen"), ("mead_hall", "viking"), ("turf_longhouse", "viking"), ("stone_ship", "viking")):
            root = made(dname, theme)
            grid = cells(root)
            chest, be = next((tuple(b["pos"]), b["nbt"]) for b in root["blocks"]
                             if b.get("nbt", {}).get("LootTable", "").startswith("waystone_ruins:chests/waystone_chest/"))
            was = be.get("WasBlock")
            grid[chest] = finish.cell(finish.text(was["Name"].split(":", 1)[1], was.get("Properties") or {})) if was else ("air", {})
            self.assertEqual([f for f in states.faults(grid) if not finish.allowed(f)], [], dname)
            self.assertEqual(states.connected(grid), {}, dname)
            seen += 1
        self.assertEqual(seen, 4)

    def test_gravel_plugs_still_fall(self):
        grid = cells(made("grand_crypt", "deep", "cave"))
        self.assertTrue([f for f in states.faults(grid) if f[0] == "falls" and f[2] == "gravel"])

    def test_a_leftover_ends_the_build(self):
        finish.LEFT["broken"] = [("falls", (0, 1, 0), "sand", "air")]
        try:
            with self.assertRaisesRegex(ValueError, "broken"):
                finish.verdict()
        finally:
            del finish.LEFT["broken"]

    def test_no_random_swap_can_undo_a_joined_block(self):
        for theme in build.PROCESSORS:
            for rule in build.processor_json(theme)["processors"][0]["rules"]:
                self.assertFalse(rule["output_state"]["Name"].endswith(("_wall", "_fence", "_stairs", "_pane", "_slab")), rule)


if __name__ == "__main__":
    unittest.main()