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
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.item.MapItem;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.saveddata.maps.MapDecoration;
import net.minecraft.world.level.saveddata.maps.MapItemSavedData;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Server-side interactions. No tick handler or world scan. */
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

    private record Reading(Object realm, BlockPos cap, int era, int step, long until) {}
    private static final Map<ServerPlayer,Reading> READINGS = new WeakHashMap<>();
    private static final String[] ERA = {"first","union","last"};
    private static final String[] CLUES = {
        "The first crews walked at dawn, lit a fire at dusk and met the river in the dark.",
        "The barges arrived first. At noon a clerk counted each sack. Only then could the ovens open.",
        "We banked the fire. We crossed the ford. Morning found us on the other side."
    };
    private static final int[][] ORDER = {{1,2,3},{3,1,2},{2,3,1}};
    private static final String[] SYMBOL = {"","Sun","Hearth","Tide"};
    static int era(Block b) {
        return b == Blocks.f_50225_ ? 0 : b == Blocks.f_50282_ ? 1 :
               b == Blocks.f_152593_ ? 2 : -1;
    }
    static int colour(Block b) {
        return b == Blocks.f_50291_ ? 1 : b == Blocks.f_50301_ ? 2 :
               b == Blocks.f_50298_ ? 3 : 0;
    }
    static int advance(int era, int step, int input) {
        if (input == ORDER[era][step]) return step+1;
        return input == ORDER[era][0] ? 1 : 0;
    }
    static boolean post(ServerLevel l, BlockPos cap) {
        for (int i=1;i<=3;i++)
            if (colour(l.m_8055_(cap.m_7918_(0,-i,0)).m_60734_()) != i) return false;
        return true;
    }
    private static void say(ServerPlayer player, String text) {
        player.m_5661_(Component.m_237113_(text),false);
    }
    static boolean read(ServerPlayer p, ServerLevel l, BlockPos pos) {
        var block = l.m_8055_(pos).m_60734_();
        int slot = colour(block);
        if (slot==0 && era(block)<0) return false;
        var cap = pos.m_7918_(0,slot,0);
        int e = era(l.m_8055_(cap).m_60734_());
        if (e<0 || !post(l,cap)) return false;
        var old = READINGS.remove(p);
        if (slot==0) {
            say(p,CLUES[e]);
            say(p,"Brush the three colours in order. Yellow is Sun, red is Hearth, blue is Tide.");
            return true;
        }
        long now = l.m_46467_();
        int step = old!=null && old.era==e && old.realm==l.m_46472_() && old.cap.equals(cap) && now<=old.until ? old.step : 0;
        step = advance(e,step,slot);
        if (step==3) {
            var entry = p.m_20194_().m_129889_().m_136041_(new ResourceLocation("waystone_ruins","survey/"+ERA[e]));
            if (entry!=null && p.m_8960_().m_135988_(entry,"read")) say(p,"The carving yields a page from the survey.");
            else say(p,"You remember this road.");
        } else {
            if (step>0) READINGS.put(p,new Reading(l.m_46472_(),cap,e,step,now+600));
            say(p,step==0 ? "The road falls silent. Read the cap again." : SYMBOL[slot]+"  ("+step+"/3)");
        }
        return true;
    }
    static boolean echo(ServerLevel l, BlockPos pos) {
        // Only the same column, and only authored access features inside a ruin.
        if (!WaystoneProtection.insideRuin(l,pos)) return false;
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
            if (!read(player,l,pos)) {
                if (!player.m_6144_() || !echo(l,pos)) return;
                say(player,"Something wooden rings beneath the stone.");
            }
        } else if (chart(stack) && l.m_8055_(pos).m_60734_() instanceof WaystoneBlockBase &&
                   WaystoneProtection.insideRuin(l,pos)) {
            survey(player,l,pos,stack);
        } else return;
        event.setCanceled(true);
    }
}
