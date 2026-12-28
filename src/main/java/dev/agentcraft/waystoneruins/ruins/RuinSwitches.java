package dev.agentcraft.waystoneruins.ruins;

import com.mojang.serialization.Codec;
import com.mojang.serialization.MapCodec;
import com.mojang.serialization.codecs.RecordCodecBuilder;
import dev.agentcraft.waystoneruins.VoyageConfig;
import dev.worldgen.lithostitched.registry.LithostitchedRegistryKeys;
import dev.worldgen.lithostitched.worldgen.placementcondition.PlacementCondition;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.TreeSet;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.RegisterEvent;
import org.apache.logging.log4j.LogManager;

/**
 * Bons Voyage 1.21.0: switching off a whole culture or a single ruin (common config, section ruins).
 *
 * Every ruin carries the spawn condition waystone_ruins:enabled with its name, its structure id and its groups. A ruin
 * that is switched off refuses every site; the game then gives the place to another ruin of the same structure set,
 * and Claims, which asks the same question, never lets a switched-off ruin keep others away.
 *
 * The answers of Claims are remembered for as long as a level is loaded, so the switches are read once, when the
 * server loads its first level, and stay fixed until the next world load.
 */
public final class RuinSwitches {
    private RuinSwitches() {
    }

    /** Config key -> what it covers. A great dungeon belongs to its school and to great_dungeons. */
    public static final Map<String, String> GROUPS = new LinkedHashMap<>();

    static {
        GROUPS.put("waybuilder", "The plain stone ruins found in every climate, and the Smugglers' Undercroft.");
        GROUPS.put("egyptian", "The Benben school: deserts and dry coasts.");
        GROUPS.put("greek", "The Herma school: temperate land and cherry groves.");
        GROUPS.put("babylonian", "The Kudurru school: badlands and mesas.");
        GROUPS.put("norse_and_celtic", "The Var\u00f0a school: snowfields, taiga and frozen peaks.");
        GROUPS.put("mayan_and_aztec", "The Sacbe school: jungles, swamps and rainforests.");
        GROUPS.put("sunken", "Small ruins sunk halfway into the ground.");
        GROUPS.put("river", "Shrines on river beds.");
        GROUPS.put("underground", "Crypts in the four cave types.");
        GROUPS.put("nether", "Nether ruins.");
        GROUPS.put("end", "End ruins.");
        GROUPS.put("great_dungeons", "The great dungeons of every school and dimension, and the First Waystone.");
    }

    private static final Set<String> KNOWN = ConcurrentHashMap.newKeySet();
    private static volatile Set<String> offGroups = Set.of();
    private static volatile Set<String> offRuins = Set.of();

    /** ruin = the building ("tholos"), id = this structure ("tholos_cherry"). Either name works in the config list. */
    public record Enabled(String ruin, String id, List<String> groups) implements PlacementCondition {
        public static final MapCodec<Enabled> CODEC = RecordCodecBuilder.mapCodec(i -> i.group(
                Codec.STRING.fieldOf("ruin").forGetter(Enabled::ruin),
                Codec.STRING.fieldOf("id").forGetter(Enabled::id),
                Codec.STRING.listOf().fieldOf("groups").forGetter(Enabled::groups)).apply(i, Enabled::new));

        public Enabled {
            KNOWN.add(ruin);
            KNOWN.add(id);
        }

        @Override
        public boolean test(PlacementCondition.Context context, BlockPos pos) {
            return isOn(this);
        }

        @Override
        public MapCodec<? extends PlacementCondition> codec() {
            return CODEC;
        }
    }

    static boolean isOn(Enabled ruin) {
        if (offRuins.contains(ruin.ruin()) || offRuins.contains(ruin.id())) return false;
        for (String group : ruin.groups()) {
            if (offGroups.contains(group)) return false;
        }
        return true;
    }

    /** Called when the server loads its first level, before any chunk is generated. */
    public static void freeze() {
        offGroups = Set.copyOf(VoyageConfig.offGroups());
        Set<String> ruins = new HashSet<>();
        for (String name : VoyageConfig.offRuins()) {
            String plain = name.trim().toLowerCase(java.util.Locale.ROOT);
            ruins.add(plain.startsWith("waystone_ruins:") ? plain.substring(15) : plain);
        }
        offRuins = Set.copyOf(ruins);
        if (offGroups.isEmpty() && offRuins.isEmpty()) return;
        var log = LogManager.getLogger("Bons Voyage");
        log.info("Bons Voyage ruins switched off: groups {}, single ruins {}", new TreeSet<>(offGroups), new TreeSet<>(offRuins));
        Set<String> unknown = new TreeSet<>(offRuins);
        unknown.removeAll(KNOWN);
        if (!unknown.isEmpty()) log.warn("Bons Voyage has no ruin called {}. Check ruins.disabled in bons_voyage-common.toml", unknown);
    }

    @Mod.EventBusSubscriber(modid = "waystone_ruins", bus = Mod.EventBusSubscriber.Bus.MOD)
    public static final class Setup {
        private Setup() {
        }

        /** The condition above, and the structure type of the ruins on the Nether floor. */
        @SubscribeEvent
        public static void register(RegisterEvent event) {
            event.register(LithostitchedRegistryKeys.PLACEMENT_CONDITION_TYPE, helper ->
                    helper.register(new ResourceLocation("waystone_ruins", "enabled"), Enabled.CODEC));
            event.register(Registries.f_256938_, helper ->
                    helper.register(new ResourceLocation("waystone_ruins", "nether_floor"), NetherFloor.TYPE));
        }
    }
}
