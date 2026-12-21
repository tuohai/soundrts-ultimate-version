/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.i;
import java.util.TimerTask;

public final class k
extends TimerTask {
    private i a;
    private int b;
    private boolean c;
    private boolean d;

    public k(i i2, int n2, boolean bl2, boolean bl3) {
        this.a = i2;
        this.b = n2;
        this.c = bl2;
        this.d = bl3;
    }

    @Override
    public final void run() {
        if (this.b != -1) {
            this.a.a(this.b, this.c, this.d);
            return;
        }
        this.a.E();
    }
}

