/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.bv;

final class bC
implements Runnable {
    private /* synthetic */ bv a;

    bC(bv bv2) {
        this.a = bv2;
    }

    @Override
    public final void run() {
        this.a.c.setVisible(false);
    }
}

