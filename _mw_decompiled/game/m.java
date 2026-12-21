/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.i;
import java.util.TimerTask;

public final class m
extends TimerTask {
    private i a;
    private int b;

    public m(i i2, int n2) {
        this.a = i2;
        this.b = n2;
    }

    @Override
    public final void run() {
        this.a.l(this.b);
    }
}

