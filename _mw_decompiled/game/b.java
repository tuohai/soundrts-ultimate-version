/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.i;
import java.util.TimerTask;

public final class b
extends TimerTask {
    private i a;
    private int b;
    private short c;
    private int d;
    private boolean e;

    public b(i i2, int n2, short s2, int n3, boolean bl2) {
        this.a = i2;
        this.b = n2;
        this.c = s2;
        this.d = n3;
        this.e = bl2;
    }

    @Override
    public final void run() {
        this.a.a(this.b, this.c, this.d, this.e);
    }
}

