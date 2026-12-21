/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.am;
import java.util.TimerTask;

public final class an
extends TimerTask {
    private am a;

    public an(am am2) {
        this.a = am2;
    }

    @Override
    public final void run() {
        this.a.m();
    }
}

