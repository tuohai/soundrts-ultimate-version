/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.cw;

final class cy
implements Runnable {
    private /* synthetic */ cw a;

    cy(cw cw2) {
        this.a = cw2;
    }

    @Override
    public final void run() {
        this.a.a.a.setText(Trans.b("\u91cd\u65b0\u53d1\u9001\u9a8c\u8bc1\u7801"));
    }
}

