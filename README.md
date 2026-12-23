![Bons Voyage cover - AI-generated promotional concept art](https://github.com/BonsUnleashed/bons-voyage/releases/download/v1.19.3/bons-voyage-cover.png?banner=20261009)

# Bons Voyage

**Discover the ruins. Reconnect the world.**

The Waybuilders are gone. Their waystones still work.

![A sandstone step pyramid on a beach at sunset, the sun behind its gateway and the waystone inside it](media/step-pyramid-sunset.webp)

**[Try the 1.21.0 beta](https://github.com/BonsUnleashed/bons-voyage/releases/tag/v1.21.0-beta.3)** for Forge 1.20.1 or NeoForge 1.21.1

**[Download stable 1.20.0](https://github.com/BonsUnleashed/bons-voyage/releases/tag/v1.20.0)** for Minecraft 1.20.1 Forge · [Changelog](CHANGELOG.md) · [Build from source](BUILDING.md) · [Watch the trailer](https://github.com/BonsUnleashed/bons-voyage/releases/download/v1.19.3/bons-voyage-trailer.mp4) (103 s, in a 500-mod pack with shaders)

Requires Waystones, Balm and Lithostitched. Free, MIT licensed, client and server. Also on CurseForge and Modrinth.

Bons Voyage adds more than 190 ruins of a lost civilization to Minecraft. Every ruin houses a working [Waystones](https://www.curseforge.com/minecraft/mc-mods/waystones)
waystone. Some stand in the open. Others wait behind sealed doors, under courtyards,
on the sea floor, in the Nether and in the End.

**Bring a brush. Look twice.**

[GitHub releases](https://github.com/BonsUnleashed/bons-voyage/releases) · [CurseForge](https://www.curseforge.com/minecraft/mc-mods/bons-voyage) · [Modrinth](https://modrinth.com/mod/bons-voyage).

## What you will find

- **Roadside remains.** Arches, cairns, broken rings, well shrines and watch posts,
  dressed for six kinds of country: temperate, mossy, sandy, frozen, cherry and badlands.
- **Grand temples.** Great halls, colonnades, pyramids and courts, with hidden rooms
  behind seals, hatches and weak walls.
- **Crypts.** Four underground families: deep, lush, dripstone and sculk. The beta adds eleven new layouts,
  among them a walled garden, a cistern and a hall of stone organ pipes.
- **Sunken and drowned ruins** on ocean floors and river beds.
- **The great dungeons.** The biggest site of each school, with the deepest vaults and
  the only monster spawners in the mod.
- **Nether and End ruins**, named in tongues of their own. In the beta each of the five Nether lands has a ruin
  of its own, and End ruins also stand in End biomes added by other mods.
- **The Origin.** The First Waystone, about one in every 1,900-block square of the Overworld.
- **In the 1.21.0 beta:** sealed toll offices beside some of the larger ruins, a few old expedition
  books, and charts that turn into a map to a ruin you have not used yet.

## Five schools

The Waybuilders are fictional. Their five schools draw on real traditions, and each is
named for a stone its builders raised to mark the world:

| School | Named for | Where | Ruins |
|---|---|---|---:|
| Benben | the first stone, where the world began | Deserts and dry coasts | 15 |
| Herma | the stone heaps that marked the roads | Temperate forests, plains and cherry groves | 23 |
| Kudurru | the carved stones that kept the borders | Badlands and mesas | 11 |
| Varða | the cairns that guide travellers over the mountains | Snowfields, taiga and frozen peaks | 17 |
| Sacbe | the white stone roads through the forest | Jungles, swamps and rainforests | 11 |

A waystone activated inside a school's ruin takes a name in that school's tongue, from
337 curated names ("Sekh-Amara", "The Olive Gate", "Ishtar-Kalla", "Fjordwatch",
"The Jade Stair"). Stones outside a ruin are named by Waystones as usual.

## How it plays

1. **Read the site.** A lone marker, a wall that ends too soon, a court laid out toward nothing.
2. **Find the way in.** About a quarter of the eligible ruins conceal a room that is not on the surface.
3. **Brush for relics.** Suspicious sand and gravel hold sherds and valuables.
4. **Earn the better chest.** Four tiers: open crypt, curiosity cache, hidden treasury, Waybuilder hoard.
5. **Activate the stone** and travel with Waystones' normal rules and your own settings.

Seven advancements mark the way, from the first traces to Where the Way Began.

## Installation

Choose a single build for your Minecraft version. Install it and all three matching
dependencies on both the client and server. Both new builds are in beta.

| Required mod | Forge 47.4.16+ on 1.20.1 | NeoForge 21.1.252+ on 1.21.1 | Download |
|---|---|---|---|
| Waystones | 14.1.21 | 21.1.48 | [CurseForge](https://www.curseforge.com/minecraft/mc-mods/waystones) · [Modrinth](https://modrinth.com/mod/waystones) |
| Balm | 7.3.44 | 21.0.68 | [CurseForge](https://www.curseforge.com/minecraft/mc-mods/balm) · [Modrinth](https://modrinth.com/mod/balm) |
| Lithostitched | 1.4.11 | 1.4.11 | [CurseForge](https://www.curseforge.com/minecraft/mc-mods/lithostitched) · [Modrinth](https://modrinth.com/mod/lithostitched) |

Ruins appear in **newly generated chunks**. Existing terrain is not changed. Back up
your world before changing mods. If you ran an earlier Bons Voyage or Waystone Ruins
build, replace the old jar; named waystones keep their names, and the retired naming
companion is included now, so do not install it separately.

## Good to know

- **One ruin per site.** Every ruin claims the ground around it, and where two would
  meet the smaller gives way. In testing no two surface ruins stood closer than about
  150 blocks.
- **Waystones stay put.** Survival players cannot break the waystone of a ruin, so the
  stones you find are still there for the next traveller. Creative players can.
- **A chest at every waystone, if you want one.** Off by default; switch it on in
  `config/bons_voyage-common.toml`. The loot comes from vanilla chest tables, so items
  other mods add to them can turn up too.
- **Rarity is yours to tune.** `spacing_multiplier` in `config/bons_voyage-common.toml`
  spreads every ruin out or brings them closer. Each of the 29 structure sets also has
  ordinary spacing and separation values that a datapack or Structurify can change.
- **Modded biomes are covered.** The biome lists name more than 400 biomes from over
  twenty biome mods, including Terralith, Biomes O' Plenty, Regions Unexplored,
  Oh The Biomes We've Gone, Atmospheric and Better End, with Forge biome tags as the fallback.
- **Leave out what you don't like.** In the beta, the `[ruins]` section of `config/bons_voyage-common.toml` has one
  switch for each culture and kind of ruin, and a list for single ruins.
- **Placement checks.** The beta does less work to keep ruins apart while the world generates.
- **Lighter site checks (1.19.3).** A ruin checks the ground at fewer points while it
  looks for a site, about half as many in fresh terrain, and sits as flat as before.
- **Removable.** Ruins already generated stay as ordinary blocks and their waystones
  keep working. The mod adds no items, blocks or dimensions.
- The mod id is `waystone_ruins`. 195 structures take part in generation; four
  older IDs stay registered so existing worlds load. The beta’s 589 templates include
  variants, mirrored copies and attached pieces.

## Credits

Created by **BonsUnleashed**. Developed with AI assistance. Code and authored data are
released under the **MIT License**; the source and build script are included with every
release.
See NOTICE for provenance.

Thanks to BlayTheNinth for Waystones and Balm, and to Apollo and the Lithostitched
contributors for the world-generation library. Bons Voyage is an independent add-on.

## Places worth finding

| | |
|---|---|
| ![The Ishtar Gate below a striped mesa at golden hour](media/ishtar-gate-mesa.webp) | ![A sandstone temple below red cliffs](media/temple-of-ra-cliffs.webp) |
| ![A round stone tower in snow below white peaks, blossom around it](media/broch-peaks.webp) | ![Sunbeams on the white marble of a nymphaeum](media/nymphaeum-walk.webp) |

New in the 1.21.0 beta:

| | |
|---|---|
| ![A long hall of pale bone arches in a misty teal valley, blue soul fire at its far end](media/nave-of-ribs.webp) | ![Inside a dark red timber hall with benches along the walls and a fire burning in the middle](media/lodge-crimson-forest.webp) |
| ![A waystone on dark steps between glowing turquoise trunks, a purple sky behind it](media/grove-warped.webp) | ![A waystone between dark brick kilns, red crystals and red grass around it](media/ember-kilns.webp) |
| ![A lit waystone in a paved court between tall basalt columns, under a pink Nether sky](media/court-of-columns.webp) | ![A ruined bell tower on purple pillars in a glowing violet and turquoise End jungle](media/belfry-betterend.webp) |
| ![A small purple temple with a stepped stone roof between orange End trees](media/shard-monastery-betterend.webp) | ![A waystone on a stone platform between candles, in a hall with tall dripstone columns](media/organ-pipes-dripstone.webp) |
| ![A mossy waystone in a small stone room full of moss, flowering azalea and glow berries](media/walled-garden-lush.webp) | ![The mossy remains of a stone bridge and a waystone under clear river water](media/broken-bridge-river.webp) |
| ![A ruined sandstone courtyard at golden hour, tall dune grass on one side and purple wisteria on the other](media/courtyard-dunes-evening.webp) | ![A walled courtyard of red sandstone with a pale waystone in the middle, savanna trees behind it](media/courtyard-badlands-evening.webp) |
| ![A mossy waystone between tall stone pillars in a dark jungle, vines hanging behind it](media/courtyard-jungle.webp) | ![A ruined stone courtyard covered in snow, a dark spruce forest behind it](media/courtyard-snow.webp) |
| ![A small stone barrow with four carved pillars and a waystone in a green meadow](media/barrow-meadow.webp) | ![A small stone barrow with snow on its pillars and patches of ice on its floor, on a rocky slope](media/barrow-frostlands.webp) |
| ![A mud brick trading court with two roofed wings and a pale waystone, in front of striped badlands hills](media/common-exchange-badlands.webp) | ![A small windowless stone building beside a ruined hall in a birch forest](media/toll-office-birches.webp) |

The screenshots are unedited game captures from a 500-mod pack with Complementary Unbound shaders.
The underground rooms were photographed with night vision.
