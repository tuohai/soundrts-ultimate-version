/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Display
 */
package game;

import game.dw_0;
import game.dy_0;
import game.dz_0;
import java.util.Date;
import org.eclipse.swt.widgets.Display;

/*
 * Renamed from game.dX
 */
final class dx_0
extends Thread {
    final /* synthetic */ dw_0 a;

    dx_0(dw_0 dw_02) {
        this.a = dw_02;
    }

    @Override
    public final void run() {
        block4: {
            new Date().getTime();
            int n2 = 60;
            do {
                try {
                    Thread.sleep(1000L);
                }
                catch (Exception exception) {}
                if (!this.a.b.b.u) break block4;
                int n3 = --n2;
                Display.getDefault().syncExec((Runnable)new dy_0(this, n3));
            } while (n2 != 0);
            if (this.a.b.b.u) {
                Display.getDefault().syncExec((Runnable)new dz_0(this));
                return;
            }
        }
    }
}

