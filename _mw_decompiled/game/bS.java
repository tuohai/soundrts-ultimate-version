/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Pointer
 */
package game;

import com.sun.jna.Pointer;
import game.Vv4;
import game.bT;
import game.g_0;

public final class bS
implements g_0 {
    @Override
    public final int v(int n2, int n3, int n4, Pointer object) {
        if (!Vv4.e) {
            return 1;
        }
        if (Vv4.e && n3 == 0) {
            short[] sArray = Vv4.g.getShortArray(0L, n4);
            try {
                bT bT2 = new bT();
                int n5 = -1;
                bT bT3 = bT2;
                bT2.a = n5;
                object = (short[])sArray.clone();
                bT3 = bT2;
                bT2.b = (short[])object;
                Vv4.b.put(bT2);
            }
            catch (Exception exception) {}
            if (Vv4.d >= 0) {
                Vv4.c = Vv4.d;
                Vv4.d = -1;
                try {
                    bT bT4 = new bT();
                    int n6 = Vv4.c;
                    bT bT5 = bT4;
                    bT4.a = n6;
                    Vv4.b.put(bT4);
                }
                catch (Exception exception) {}
            }
        } else if (n3 == 2) {
            if (n4 != -3) {
                Vv4.d = n4;
            } else {
                try {
                    bT bT6 = new bT();
                    int n7 = -3;
                    bT bT7 = bT6;
                    bT6.a = n7;
                    Vv4.b.put(bT6);
                }
                catch (Exception exception) {}
                if (Vv4.d >= 0) {
                    Vv4.c = Vv4.d;
                    Vv4.d = -1;
                }
            }
        }
        return 1;
    }
}

