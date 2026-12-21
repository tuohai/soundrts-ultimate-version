/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.am;
import game.i;
import java.util.TimerTask;

/*
 * Renamed from game.N
 */
public final class n_0
extends TimerTask {
    private i a;

    public n_0(i i2) {
        this.a = i2;
    }

    @Override
    public final void run() {
        am am2;
        if (this.a.b != 0 && (am2 = this.a.q) != null && !this.a.c) {
            if (!this.a.d) {
                this.a.a(this.a.b, (short)0, 0, false);
                return;
            }
            this.a.E();
        }
    }
}

