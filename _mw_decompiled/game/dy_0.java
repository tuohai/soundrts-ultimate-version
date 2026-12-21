/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.dx_0;

/*
 * Renamed from game.dY
 */
final class dy_0
implements Runnable {
    private /* synthetic */ int a;
    private /* synthetic */ dx_0 b;

    dy_0(dx_0 dx_02, int n2) {
        this.b = dx_02;
        this.a = n2;
    }

    @Override
    public final void run() {
        this.b.a.a.setText(Trans.e(this.a + "\u79d2\u540e\u53ef\u91cd\u65b0\u53d1\u9001"));
    }
}

