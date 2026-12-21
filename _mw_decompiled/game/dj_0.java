/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Display
 */
package game;

import game.dh_0;
import game.dk_0;
import game.dl_0;
import java.util.Date;
import org.eclipse.swt.widgets.Display;

/*
 * Renamed from game.dJ
 */
final class dj_0
extends Thread {
    final /* synthetic */ dh_0 a;

    dj_0(dh_0 dh_02) {
        this.a = dh_02;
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
                if (!this.a.c.a.t) break block4;
                int n3 = --n2;
                Display.getDefault().syncExec((Runnable)new dk_0(this, n3));
            } while (n2 != 0);
            if (this.a.c.a.t) {
                Display.getDefault().syncExec((Runnable)new dl_0(this));
                return;
            }
        }
    }
}

