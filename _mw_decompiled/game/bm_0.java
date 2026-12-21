/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.bT;
import game.bl_0;
import game.br;
import java.util.Date;

/*
 * Renamed from game.bM
 */
final class bm_0
extends Thread {
    private /* synthetic */ bl_0 a;

    bm_0(bl_0 bl_02) {
        this.a = bl_02;
    }

    @Override
    public final void run() {
        bl_0 bl_02 = this.a;
        while (true) {
            try {
                while (true) {
                    Object object;
                    Object object2 = object = (bT)bl_0.b.take();
                    if (((bT)object).a == -3) {
                        bl_0.e = false;
                        bl_0.f = new Date().getTime();
                        continue;
                    }
                    object2 = object;
                    if (((bT)object2).a == -2) {
                        return;
                    }
                    object2 = object;
                    if (((bT)object2).a >= 0) {
                        object2 = object;
                        br.a(((bT)object2).a % 100000, bl_02.n, bl_02.o);
                        continue;
                    }
                    object2 = object;
                    object = ((bT)object2).b;
                    object2 = new byte[((bT)object2).b.length << 2];
                    for (int i2 = 0; i2 < ((Object)object).length; ++i2) {
                        short s2 = (short)((float)object[i2] * bl_02.l);
                        short s3 = (short)((float)object[i2] * bl_02.m);
                        object2[i2 << 2] = (byte)s2;
                        object2[(i2 << 2) + 1] = (byte)(s2 >= 0 ? s2 / 256 : (s2 - 255) / 256);
                        object2[(i2 << 2) + 2] = (byte)s3;
                        object2[(i2 << 2) + 3] = (byte)(s3 >= 0 ? s3 / 256 : (s3 - 255) / 256);
                    }
                    bl_0.a.write((byte[])object2, 0, ((Object)object2).length);
                }
            }
            catch (Exception exception) {
                continue;
            }
            break;
        }
    }
}

