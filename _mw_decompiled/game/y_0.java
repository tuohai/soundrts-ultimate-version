/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.am;
import java.util.TimerTask;

/*
 * Renamed from game.Y
 */
public final class y_0
extends TimerTask {
    private am a;

    public y_0(am am2) {
        this.a = am2;
    }

    @Override
    public final void run() {
        if ((this.a.L & 1) == 1) {
            this.a.d(0, 0);
            return;
        }
        if (this.a.L == 2) {
            this.a.e(0, 0);
        }
    }
}

