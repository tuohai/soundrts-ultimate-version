/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.cn;

final class cp
implements Runnable {
    private /* synthetic */ cn a;

    cp(cn cn2) {
        this.a = cn2;
    }

    @Override
    public final void run() {
        this.a.a.a.setText(Trans.b("\u91cd\u65b0\u53d1\u9001\u9a8c\u8bc1\u7801"));
    }
}

