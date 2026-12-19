package dev.agentcraft.waystoneruins;

import java.util.Set;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

/** Validate the actual arrival after Waystones has loaded the destination.
 * Never excavate, move mounts or request distant chunks. */
final class Landing {
    private static final Set<Block> UNSAFE = Set.of(Blocks.f_50450_,Blocks.f_50128_,Blocks.f_50683_,
        Blocks.f_50684_,Blocks.f_50083_,Blocks.f_50084_,Blocks.f_50685_,Blocks.f_152499_,
        Blocks.f_50070_,Blocks.f_50033_,Blocks.f_152588_);
    private static final int[][] SIDES = {{0,1},{1,0},{0,-1},{-1,0},{1,1},{-1,1},{1,-1},{-1,-1}};
    private static boolean hazard(BlockState b) {
        return !b.m_60819_().m_76178_() || UNSAFE.contains(b.m_60734_());
    }
    private static boolean clear(ServerLevel l,BlockPos p) {
        var b=l.m_8055_(p);
        return !hazard(b) && b.m_60812_(l,p).m_83281_();
    }
    static boolean safe(ServerLevel l,BlockPos feet,int height) {
        if (!l.m_46805_(feet) || !l.m_6857_().m_61937_(feet)) return false;
        var below=feet.m_7918_(0,-1,0);
        var floor=l.m_8055_(below);
        // Bottom stairs have a full lower tread and a partial upper face.
        // The Ziggurat entrance uses this shape. Spawn at the top of the upper tread.
        if (hazard(floor) || !(floor.m_60783_(l,below,Direction.UP) ||
                floor.m_60734_() instanceof net.minecraft.world.level.block.StairBlock)) return false;
        for (int i=0;i<height;i++) if (!clear(l,feet.m_7918_(0,i,0))) return false;
        return true;
    }
    static BlockPos choose(ServerLevel l,BlockPos stone,BlockPos from,int height) {
        BlockPos best=null;
        double score=Double.MAX_VALUE;
        for (int y:new int[]{0,1,-1}) for (int[] side:SIDES) {
            var p=stone.m_7918_(side[0],y,side[1]);
            double s=p.m_123331_(from)+2*Math.abs(y);
            if (s>=score || !safe(l,p,height)) continue;
            if (side[0]!=0 && side[1]!=0) {
                var a=p.m_7918_(-side[0],0,0);
                var b=p.m_7918_(0,0,-side[1]);
                if (!(l.m_46805_(a)&&clear(l,a)&&clear(l,a.m_7918_(0,1,0))) &&
                    !(l.m_46805_(b)&&clear(l,b)&&clear(l,b.m_7918_(0,1,0)))) continue;
            }
            score=s;best=p;
        }
        return best;
    }
    static void check(ServerPlayer p,BlockPos stone) {
        if (p.m_20159_() || p.m_20160_() || p.m_5833_() || p.m_20205_()>0.98f) return;
        ServerLevel l=p.m_284548_();
        var feet=p.m_20183_();
        int h=Math.max(2,(int)Math.ceil(p.m_20206_()));
        if (h>4) return;
        double x=p.m_20185_(), y=p.m_20186_(), z=p.m_20189_(), w=p.m_20205_()/2.0;
        var box=new AABB(x-w,y,z-w,x+w,y+p.m_20206_(),z+w);
        if (l.m_45756_(p,box) && !hazard(l.m_8055_(feet)) && !hazard(l.m_8055_(feet.m_7918_(0,1,0)))) {
            // Accept steps, slabs and normal short drops in front of the stone.
            for (int i=0;i<=2;i++) {
                var q=feet.m_7918_(0,-i,0);
                if (hazard(l.m_8055_(q))) break;
                if (!l.m_8055_(q).m_60812_(l,q).m_83281_()) return;
            }
        }
        var dest=choose(l,stone,feet,h);
        if (dest!=null) p.m_6021_(dest.m_123341_()+0.5,dest.m_123342_(),dest.m_123343_()+0.5);
    }
}
