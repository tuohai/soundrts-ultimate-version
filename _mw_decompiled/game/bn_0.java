/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Pointer
 */
package game;

import com.sun.jna.Pointer;
import game.bT;
import game.bl_0;
import game.g_0;

/*
 * Renamed from game.bN
 */
public final class bn_0
implements g_0 {
    @Override
    public final int v(int n2, int n3, int n4, Pointer object) {
        if (!bl_0.e) {
            return 2;
        }
        if (bl_0.e && n3 == 0) {
            short[] sArray = bl_0.h.getShortArray(0L, n4);
            try {
                bT bT2 = new bT();
                int n5 = -1;
                bT bT3 = bT2;
                bT2.a = n5;
                object = (short[])sArray.clone();
                bT3 = bT2;
                bT2.b = (short[])object;
                bl_0.b.put(bT2);
            }
            catch (Exception exception) {}
            if (bl_0.d >= 0) {
                bl_0.c = bl_0.d;
                bl_0.d = -1;
                try {
                    bT bT4 = new bT();
                    int n6 = bl_0.c;
                    bT bT5 = bT4;
                    bT4.a = n6;
                    bl_0.b.put(bT4);
                }
                catch (Exception exception) {}
            }
        } else if (n3 == 2) {
            if (n4 != -3) {
                bl_0.d = n4;
            } else {
                try {
                    bT bT6 = new bT();
                    int n7 = -3;
                    bT bT7 = bT6;
                    bT6.a = n7;
                    bl_0.b.put(bT6);
                }
                catch (Exception exception) {}
                if (bl_0.d >= 0) {
                    bl_0.c = bl_0.d;
                    bl_0.d = -1;
                }
            }
        }
        return 1;
    }
}

