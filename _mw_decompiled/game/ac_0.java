/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.at;
import game.az;

/*
 * Renamed from game.aC
 */
final class ac_0
implements Runnable {
    private /* synthetic */ at a;
    private /* synthetic */ float b;

    ac_0(az az2, at at2, float f2) {
        this.a = at2;
        this.b = f2;
    }

    @Override
    public final void run() {
        at at2;
        float f2;
        for (int i2 = 1; i2 < 10; ++i2) {
            f2 = this.b * (float)i2 * (float)i2 / 100.0f;
            at2 = this.a;
            this.a.f = f2;
            try {
                Thread.sleep(100L);
                continue;
            }
            catch (Exception exception) {}
        }
        f2 = this.b;
        at2 = this.a;
        this.a.f = f2;
    }
}

