/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.bz_0;

final class cb
implements Runnable {
    private /* synthetic */ bz_0 a;

    cb(bz_0 bz_02) {
        this.a = bz_02;
    }

    @Override
    public final void run() {
        this.a.a.a.setText(Trans.b("\u91cd\u65b0\u53d1\u9001\u90ae\u7bb1\u9a8c\u8bc1\u7801"));
    }
}

