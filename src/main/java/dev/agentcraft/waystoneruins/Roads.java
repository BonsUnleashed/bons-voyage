package dev.agentcraft.waystoneruins;

import dev.agentcraft.waystoneruins.protect.WaystoneProtection;
import java.util.*;
import net.blay09.mods.balm.api.Balm;
import net.blay09.mods.waystones.api.WaystoneTeleportEvent;
import net.blay09.mods.waystones.api.WaystoneOrigin;
import net.blay09.mods.waystones.api.WaystonesAPI;
import net.blay09.mods.waystones.block.WaystoneBlockBase;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.BrushableBlock;
import net.minecraft.world.level.saveddata.maps.MapDecoration;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Waystone arrivals, the floor tap and the charts. Server side. No tick handler or world scan. */
@Mod.EventBusSubscriber(modid = "waystone_ruins", bus = Mod.EventBusSubscriber.Bus.FORGE)
public final class Roads {
    private Roads() {}
    public static void listen() {
        Balm.getEvents().onEvent(WaystoneTeleportEvent.Post.class, e -> {
            var ctx = e.getContext();
            if (!(ctx.getEntity() instanceof ServerPlayer player)) return;
            var target = ctx.getTargetWaystone();
            if (target == null || !player.m_284548_().m_46472_().equals(target.getDimension())) return;
            var stone = target.getPos();
            if (stone == null || player.m_20183_().m_123331_(stone) > 25) return;
            // Some Waystones versions record the upper half as the target.
            // Keep the search relative to the actual base, including sunken approaches.
            var half = player.m_284548_().m_8055_(stone);
            if (half.m_60734_() instanceof WaystoneBlockBase && half.m_61138_(WaystoneBlockBase.HALF)
                    && half.m_61143_(WaystoneBlockBase.HALF)==net.minecraft.world.level.block.state.properties.DoubleBlockHalf.UPPER)
                stone=stone.m_7918_(0,-1,0);
            if (target.getOrigin() == WaystoneOrigin.DUNGEON ||
                    (target.getOrigin() == WaystoneOrigin.WILDERNESS &&
                        WaystoneProtection.insideRuin(player.m_284548_(),stone)))
                Landing.check(player,stone);
        });
    }

    private static void say(ServerPlayer player, String text) {
        player.m_5661_(Component.m_237113_(text),false);
    }
    static boolean echo(ServerLevel l, BlockPos pos) {
        // Only the same column, and only authored access features inside a ruin.
        if (!WaystoneProtection.insideRuin(l,pos)) return false;
        // Suspicious sand and gravel keep their brushing, sneaking or not.
        if (l.m_8055_(pos).m_60734_() instanceof BrushableBlock) return false;
        for (int i=1; i<=9; i++) {
            Block b = l.m_8055_(pos.m_7918_(0,-i,0)).m_60734_();
            if (b==Blocks.f_50155_ || b==Blocks.f_50087_ || b==Blocks.f_50618_ || b==Blocks.f_50325_) return true;
        }
        return false;
    }
    static boolean chart(ItemStack stack) {
        return stack.m_150930_(Items.f_42516_) && stack.m_41783_()!=null && "chart".equals(stack.m_41783_().m_128461_("Voyage"));
    }
    static ItemStack map(ServerLevel level,BlockPos dest) {
        ItemStack result = MapItem.m_42886_(level,dest.m_123341_(),dest.m_123343_(),(byte)2,true,true);
        MapItemSavedData.m_77925_(result,dest,"+",MapDecoration.Type.RED_X);
        result.m_41714_(Component.m_237113_("Lost Road  /  X "+dest.m_123341_()+"  Z "+dest.m_123343_()));
        return result;
    }
    static void survey(ServerPlayer p,ServerLevel l,BlockPos here,ItemStack paper) {
        // Read registered stones, never call /locate or resolve a chunk remotely.
        var known = new HashSet<UUID>();
        for (var w : WaystonesAPI.getActivatedWaystones(p)) known.add(w.getWaystoneUid());
        var next = WaystonesAPI.getAllWaystones(p.m_20194_())
            .filter(w -> w.isValid() && w.getOrigin()==WaystoneOrigin.DUNGEON && l.m_46472_().equals(w.getDimension()))
            .filter(w -> !known.contains(w.getWaystoneUid()) && w.getPos()!=null && w.getPos().m_123331_(here)>96*96)
            .min(Comparator.comparingDouble(w -> w.getPos().m_123331_(here)));
        if (next.isEmpty()) {
            say(p,"The ink stays pale. Try again after another crossing has been surveyed in this dimension.");
            return;
        }
        var result = map(l,next.get().getPos());
        paper.m_41774_(1);
        if (!p.m_36356_(result)) p.m_36176_(result,false);
    }

    @SubscribeEvent
    public static void use(PlayerInteractEvent.RightClickBlock event) {
        if (!(event.getEntity() instanceof ServerPlayer player) || player.m_5833_()) return;
        var l = player.m_284548_();
        var pos = event.getPos();
        var stack = event.getItemStack();
        if (stack.m_150930_(Items.f_271356_)) {
            if (!player.m_6144_() || !echo(l,pos)) return;
            say(player,"Something wooden rings beneath the stone.");
        } else if (chart(stack) && l.m_8055_(pos).m_60734_() instanceof WaystoneBlockBase &&
                   WaystoneProtection.insideRuin(l,pos)) {
            survey(player,l,pos,stack);
        } else return;
        event.setCanceled(true);
    }
}
