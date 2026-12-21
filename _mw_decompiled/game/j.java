/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Win;
import game.c_0;
import game.d_0;
import game.i;

final class j
implements Runnable {
    private /* synthetic */ Win a;
    private /* synthetic */ c_0 b;
    private /* synthetic */ d_0 c;
    private /* synthetic */ i d;

    j(i i2, Win win, c_0 c_02, d_0 d_02) {
        this.d = i2;
        this.a = win;
        this.b = c_02;
        this.c = d_02;
    }

    @Override
    public final void run() {
        this.a.a(this.b, this.d.a(this.c.a()), 1);
    }
}

