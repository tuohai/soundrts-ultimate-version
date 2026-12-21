/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Pointer
 */
package game;

import com.sun.jna.Pointer;
import game.Vv3;
import game.bT;
import game.g_0;

/*
 * Renamed from game.bQ
 */
public final class bq_0
implements g_0 {
    @Override
    public final int v(int n2, int n3, int n4, Pointer object) {
        if (!Vv3.e) {
            return 1;
        }
        if (Vv3.e && n3 == 0) {
            short[] sArray = Vv3.g.getShortArray(0L, n4);
            try {
                bT bT2 = new bT();
                int n5 = -1;
                bT bT3 = bT2;
                bT2.a = n5;
                object = (short[])sArray.clone();
                bT3 = bT2;
                bT2.b = (short[])object;
                Vv3.b.put(bT2);
            }
            catch (Exception exception) {}
            if (Vv3.d >= 0) {
                Vv3.c = Vv3.d;
                Vv3.d = -1;
                try {
                    bT bT4 = new bT();
                    int n6 = Vv3.c;
                    bT bT5 = bT4;
                    bT4.a = n6;
                    Vv3.b.put(bT4);
                }
                catch (Exception exception) {}
            }
        } else if (n3 == 2) {
            if (n4 != -3) {
                Vv3.d = n4;
            } else {
                try {
                    bT bT6 = new bT();
                    int n7 = -3;
                    bT bT7 = bT6;
                    bT6.a = n7;
                    Vv3.b.put(bT6);
                }
                catch (Exception exception) {}
                if (Vv3.d >= 0) {
                    Vv3.c = Vv3.d;
                    Vv3.d = -1;
                }
            }
        }
        return 1;
    }
}

