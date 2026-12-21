/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.at;
import game.az;

/*
 * Renamed from game.aD
 */
final class ad_0
implements Runnable {
    private /* synthetic */ at a;

    ad_0(az az2, at at2) {
        this.a = at2;
    }

    @Override
    public final void run() {
        at at2 = this.a;
        float f2 = at2.f;
        for (int i2 = 9; i2 > 0; --i2) {
            float f3 = f2 * (float)i2 * (float)i2 / 100.0f;
            at2 = this.a;
            this.a.f = f3;
            try {
                Thread.sleep(80L);
                continue;
            }
            catch (Exception exception) {}
        }
        int n2 = 4;
        at2 = this.a;
        this.a.d = n2;
    }
}

