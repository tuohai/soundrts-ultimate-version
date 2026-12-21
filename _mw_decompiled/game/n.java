/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.am;
import game.i;
import java.util.TimerTask;

public final class n
extends TimerTask {
    private i a;
    private int b;
    private int c;
    private int d;

    public n(i i2, int n2, int n3, int n4) {
        this.a = i2;
        this.b = n2;
        this.c = n3;
        this.d = n4;
    }

    @Override
    public final void run() {
        int n2 = this.d;
        int n3 = this.c;
        int n4 = this.b;
        i i2 = this.a;
        am am2 = i2.q;
        if (am2 != null) {
            i2.r = n4;
            am2.a(n3, n2, null);
        }
    }
}

