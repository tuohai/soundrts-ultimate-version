/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.bz_0;

final class ca
implements Runnable {
    private /* synthetic */ int a;
    private /* synthetic */ bz_0 b;

    ca(bz_0 bz_02, int n2) {
        this.b = bz_02;
        this.a = n2;
    }

    @Override
    public final void run() {
        this.b.a.a.setText(Trans.e(this.a + "\u79d2\u540e\u53ef\u91cd\u65b0\u53d1\u9001"));
    }
}

