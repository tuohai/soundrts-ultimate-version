/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Win;
import game.ah_0;
import game.at;
import game.az;
import java.util.Date;
import java.util.Random;
import java.util.TimerTask;

public final class aj
extends TimerTask {
    private static Random a = new Random();
    private at b;
    private at[] c = new at[8];
    private int d = 0;
    private long e;

    public aj(at at2, int n2) {
        this.b = at2;
        this.e = new Date().getTime() + (long)n2;
    }

    @Override
    public final void run() {
        at at2 = this.b;
        if (at2.d != 1) {
            for (int i2 = 0; i2 < this.c.length; ++i2) {
                if (this.c[i2] == null) continue;
                int n2 = 4;
                at2 = this.c[i2];
                this.c[i2].d = n2;
            }
            this.cancel();
            return;
        }
        if (new Date().getTime() < this.e) {
            return;
        }
        this.cancel();
        at2 = this.b;
        int n3 = (int)at2.f / 10000;
        at2 = this.b;
        int n4 = ((int)at2.f - n3 * 10000) / 10;
        at2 = this.b;
        float f2 = at2.f % 10.0f;
        at at3 = new at();
        at2 = this.b;
        int n5 = at2.b;
        at2 = at3;
        at3.b = n5;
        float f3 = f2;
        at2 = at3;
        at3.f = f3;
        at2 = this.b;
        if (at2.a == null) {
            ah_0 ah_02 = new ah_0((float)(60.0 * a.nextDouble() - 30.0), (float)(60.0 * a.nextDouble() - 30.0));
            at2 = at3;
            at3.a = ah_02;
        } else {
            at2 = this.b;
            ah_0 ah_03 = at2.a;
            at2 = at3;
            at3.a = ah_03;
        }
        az.a(at3);
        this.c[this.d++ % 8] = at3;
        if (n3 == 0) {
            n3 = n4 * 10;
        } else {
            n3 = (int)((double)n3 * a.nextDouble());
            n3 = (n4 + n3) * 10;
        }
        Win.b.schedule((TimerTask)new aj(this.b, n3), 1L, 1L);
    }
}

