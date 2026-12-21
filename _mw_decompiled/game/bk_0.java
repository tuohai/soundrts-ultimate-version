/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Pointer
 */
package game;

import com.sun.jna.Pointer;
import game.bT;
import game.bi_0;
import game.g_0;

/*
 * Renamed from game.bK
 */
public final class bk_0
implements g_0 {
    @Override
    public final int v(int n2, int n3, int n4, Pointer object) {
        if (!bi_0.f) {
            return 2;
        }
        if (bi_0.f && n3 == 0) {
            short[] sArray = bi_0.i.getShortArray(0L, n4);
            try {
                bT bT2 = new bT();
                int n5 = -1;
                bT bT3 = bT2;
                bT2.a = n5;
                object = (short[])sArray.clone();
                bT3 = bT2;
                bT2.b = (short[])object;
                bi_0.c.put(bT2);
            }
            catch (Exception exception) {}
            if (bi_0.e >= 0) {
                bi_0.d = bi_0.e;
                bi_0.e = -1;
                try {
                    bT bT4 = new bT();
                    int n6 = bi_0.d;
                    bT bT5 = bT4;
                    bT4.a = n6;
                    bi_0.c.put(bT4);
                }
                catch (Exception exception) {}
            }
        } else if (n3 == 2) {
            if (n4 != -3) {
                bi_0.e = n4;
            } else {
                try {
                    bT bT6 = new bT();
                    int n7 = -3;
                    bT bT7 = bT6;
                    bT6.a = n7;
                    bi_0.c.put(bT6);
                }
                catch (Exception exception) {}
                if (bi_0.e >= 0) {
                    bi_0.d = bi_0.e;
                    bi_0.e = -1;
                }
            }
        }
        return 1;
    }
}

