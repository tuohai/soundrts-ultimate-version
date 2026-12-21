/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Vv3;
import game.bT;
import game.br;
import java.util.Date;

/*
 * Renamed from game.bO
 */
final class bo_0
extends Thread {
    private /* synthetic */ Vv3 a;

    bo_0(Vv3 vv3) {
        this.a = vv3;
    }

    @Override
    public final void run() {
        Vv3 vv3 = this.a;
        while (true) {
            try {
                while (true) {
                    Object object;
                    Object object2 = object = (bT)Vv3.b.take();
                    if (((bT)object).a == -3) {
                        Vv3.e = false;
                        Vv3.f = new Date().getTime();
                        continue;
                    }
                    object2 = object;
                    if (((bT)object2).a == -2) {
                        return;
                    }
                    object2 = object;
                    if (((bT)object2).a >= 0) {
                        object2 = object;
                        br.a(((bT)object2).a % 100000, vv3.j, vv3.k);
                        continue;
                    }
                    object2 = object;
                    object = ((bT)object2).b;
                    object2 = new byte[((bT)object2).b.length << 2];
                    for (int i2 = 0; i2 < ((Object)object).length; ++i2) {
                        short s2 = (short)((float)object[i2] * vv3.h);
                        short s3 = (short)((float)object[i2] * vv3.i);
                        object2[i2 << 2] = (byte)s2;
                        object2[(i2 << 2) + 1] = (byte)(s2 >= 0 ? s2 / 256 : (s2 - 255) / 256);
                        object2[(i2 << 2) + 2] = (byte)s3;
                        object2[(i2 << 2) + 3] = (byte)(s3 >= 0 ? s3 / 256 : (s3 - 255) / 256);
                    }
                    Vv3.a.write((byte[])object2, 0, ((Object)object2).length);
                }
            }
            catch (Exception exception) {
                continue;
            }
            break;
        }
    }
}

