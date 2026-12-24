package dev.agentcraft.waystoneruins;

import com.mojang.serialization.MapCodec;
import dev.worldgen.lithostitched.worldgen.structure.DelegatingStructure;
import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.structure.Structure;
import net.minecraft.world.level.levelgen.structure.StructureStart;
import net.minecraft.world.level.storage.loot.LootContext;
import net.minecraft.world.level.storage.loot.parameters.LootContextParam;
import net.minecraft.world.level.storage.loot.parameters.LootContextParams;
import net.minecraft.world.level.storage.loot.predicates.LootItemCondition;
import net.minecraft.world.level.storage.loot.predicates.LootItemConditionType;
import net.neoforged.bus.api.SubscribeEvent;
import net.neoforged.fml.common.EventBusSubscriber;
import net.neoforged.neoforge.registries.RegisterEvent;

/**
 * NeoForge 1.21.1 only: "is the player inside this ruin?" for the advancements.
 *
 * Lithostitched replaces every structure that has a spawn condition with a wrapper. The wrapper has no number in the
 * structure registry, and Minecraft 1.21.1 goes by that number when it looks for the structure around a player, so its own
 * location check never finds one of our ruins. This condition compares the structures themselves. The piece test is the
 * same as in the game's check. Minecraft 1.20.1 looks structures up by name and does not need this.
 */
@EventBusSubscriber(modid = "waystone_ruins")
public record InRuin(ResourceKey<Structure> ruin) implements LootItemCondition {
    public static final MapCodec<InRuin> CODEC = ResourceKey.codec(Registries.STRUCTURE).fieldOf("ruin").xmap(InRuin::new, InRuin::ruin);
    public static final LootItemConditionType TYPE = new LootItemConditionType(CODEC);

    @SubscribeEvent
    public static void register(RegisterEvent event) {
        event.register(Registries.LOOT_CONDITION_TYPE, helper ->
                helper.register(ResourceLocation.fromNamespaceAndPath("waystone_ruins", "in_ruin"), TYPE));
    }

    @Override
    public LootItemConditionType getType() {
        return TYPE;
    }

    @Override
    public Set<LootContextParam<?>> getReferencedContextParams() {
        return Set.of(LootContextParams.ORIGIN);
    }

    private static Structure unwrap(Structure structure) {
        while (structure instanceof DelegatingStructure wrapped) structure = wrapped.delegate();
        return structure;
    }

    @Override
    public boolean test(LootContext context) {
        var origin = context.getParamOrNull(LootContextParams.ORIGIN);
        if (origin == null) return false;
        var level = context.getLevel();
        var pos = BlockPos.containing(origin);
        if (!level.isLoaded(pos)) return false;
        Structure wanted = unwrap(level.registryAccess().registryOrThrow(Registries.STRUCTURE).get(ruin));
        if (wanted == null) return false;
        var manager = level.structureManager();
        for (StructureStart start : manager.startsForStructure(new ChunkPos(pos), structure -> unwrap(structure) == wanted)) {
            if (start.isValid() && manager.structureHasPieceAt(pos, start)) return true;
        }
        return false;
    }
}
