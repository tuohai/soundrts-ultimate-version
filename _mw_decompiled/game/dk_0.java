/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.dj_0;

/*
 * Renamed from game.dK
 */
final class dk_0
implements Runnable {
    private /* synthetic */ int a;
    private /* synthetic */ dj_0 b;

    dk_0(dj_0 dj_02, int n2) {
        this.b = dj_02;
        this.a = n2;
    }

    @Override
    public final void run() {
        this.b.a.a.setText(Trans.e(this.a + "\u79d2\u540e\u53ef\u91cd\u65b0\u53d1\u9001"));
    }
}

