/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.ae_0;

/*
 * Renamed from game.aF
 */
final class af_0
implements Runnable {
    private /* synthetic */ float a;
    private /* synthetic */ int b;
    private /* synthetic */ ae_0 c;

    af_0(ae_0 ae_02, float f2, int n2) {
        this.c = ae_02;
        this.a = f2;
        this.b = n2;
    }

    @Override
    public final void run() {
        this.c.a(this.a, this.b);
    }
}

