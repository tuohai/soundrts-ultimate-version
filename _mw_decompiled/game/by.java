/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.bv;

final class by
implements Runnable {
    private /* synthetic */ int a;
    private /* synthetic */ bv b;

    by(bv bv2, int n2) {
        this.b = bv2;
        this.a = n2;
    }

    @Override
    public final void run() {
        if (this.a <= this.b.e) {
            return;
        }
        this.b.e = this.a;
        this.b.d.setText("\u66f4\u65b0\u8fdb\u5ea6\uff1a " + this.a + "%");
    }
}

