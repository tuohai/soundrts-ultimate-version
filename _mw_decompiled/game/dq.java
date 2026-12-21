/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.dp;

final class dq
implements Runnable {
    private /* synthetic */ dp a;

    dq(dp dp2) {
        this.a = dp2;
    }

    @Override
    public final void run() {
        this.a.a.i.setMinimized(true);
    }
}

