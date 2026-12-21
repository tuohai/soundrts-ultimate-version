/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.bT;
import game.bi_0;
import game.br;
import java.util.Date;

/*
 * Renamed from game.bJ
 */
final class bj_0
extends Thread {
    private /* synthetic */ bi_0 a;

    bj_0(bi_0 bi_02) {
        this.a = bi_02;
    }

    @Override
    public final void run() {
        bi_0 bi_02 = this.a;
        while (true) {
            try {
                while (true) {
                    Object object;
                    Object object2 = object = (bT)bi_0.c.take();
                    if (((bT)object).a == -3) {
                        bi_0.f = false;
                        bi_0.g = new Date().getTime();
                        continue;
                    }
                    object2 = object;
                    if (((bT)object2).a == -2) {
                        return;
                    }
                    object2 = object;
                    if (((bT)object2).a >= 0) {
                        object2 = object;
                        br.a(((bT)object2).a % 100000, bi_02.o, bi_02.p);
                        continue;
                    }
                    object2 = object;
                    object = ((bT)object2).b;
                    object2 = new byte[((bT)object2).b.length << 2];
                    for (int i2 = 0; i2 < ((Object)object).length; ++i2) {
                        short s2 = (short)((float)object[i2] * bi_02.m);
                        short s3 = (short)((float)object[i2] * bi_02.n);
                        object2[i2 << 2] = (byte)s2;
                        object2[(i2 << 2) + 1] = (byte)(s2 >= 0 ? s2 / 256 : (s2 - 255) / 256);
                        object2[(i2 << 2) + 2] = (byte)s3;
                        object2[(i2 << 2) + 3] = (byte)(s3 >= 0 ? s3 / 256 : (s3 - 255) / 256);
                    }
                    bi_0.b.write((byte[])object2, 0, ((Object)object2).length);
                }
            }
            catch (Exception exception) {
                continue;
            }
            break;
        }
    }
}

