/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.ae_0;
import javax.sound.sampled.FloatControl;

/*
 * Renamed from game.aG
 */
final class ag_0
implements Runnable {
    private /* synthetic */ int a;
    private /* synthetic */ ae_0 b;

    ag_0(ae_0 ae_02, int n2) {
        this.b = ae_02;
        this.a = n2;
    }

    @Override
    public final void run() {
        ae_0.a(this.b, false);
        if (this.a > 0) {
            FloatControl floatControl = (FloatControl)this.b.a.getControl(FloatControl.Type.MASTER_GAIN);
            while (true) {
                floatControl.setValue(floatControl.getValue() - 0.1f);
                if (floatControl.getValue() < -50.0f) break;
                try {
                    Thread.sleep(this.a);
                }
                catch (Exception exception) {}
            }
        }
        ae_0.a(this.b, 4);
    }
}

