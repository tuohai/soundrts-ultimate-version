/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.al_0;
import game.am;
import java.util.TimerTask;

public final class h
extends TimerTask {
    private am a;

    public h(am am2) {
        this.a = am2;
    }

    @Override
    public final void run() {
        if (this.a.q) {
            this.cancel();
            return;
        }
        am am2 = this.a;
        if (am2.r > 0) {
            am am3 = this.a;
            am2 = am3;
            am2 = this.a;
            if (am3.r * 5 < am2.s) {
                am2 = this.a;
                int n2 = al_0.a(am2.g);
                if (n2 > 0) {
                    this.a.b(n2);
                }
            }
        }
    }
}

