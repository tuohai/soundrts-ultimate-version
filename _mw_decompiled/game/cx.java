/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.cw;

final class cx
implements Runnable {
    private /* synthetic */ int a;
    private /* synthetic */ cw b;

    cx(cw cw2, int n2) {
        this.b = cw2;
        this.a = n2;
    }

    @Override
    public final void run() {
        this.b.a.a.setText(Trans.e(this.a + "\u79d2\u540e\u53ef\u91cd\u65b0\u53d1\u9001"));
    }
}

