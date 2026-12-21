/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.al;
import game.dx_0;
import game.r_0;

/*
 * Renamed from game.dZ
 */
final class dz_0
implements Runnable {
    private /* synthetic */ dx_0 a;

    dz_0(dx_0 dx_02) {
        this.a = dx_02;
    }

    @Override
    public final void run() {
        r_0 r_02 = this.a.a.b.a;
        if (al.b(r_02.f)) {
            this.a.a.a.setText(Trans.b("\u91cd\u65b0\u53d1\u9001\u90ae\u7bb1\u9a8c\u8bc1\u7801"));
            return;
        }
        this.a.a.a.setText(Trans.b("\u91cd\u65b0\u53d1\u9001\u624b\u673a\u9a8c\u8bc1\u7801"));
    }
}

