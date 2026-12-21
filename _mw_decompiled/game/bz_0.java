/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Display
 */
package game;

import game.bx_0;
import game.ca;
import game.cb;
import java.util.Date;
import org.eclipse.swt.widgets.Display;

/*
 * Renamed from game.bZ
 */
final class bz_0
extends Thread {
    final /* synthetic */ bx_0 a;

    bz_0(bx_0 bx_02) {
        this.a = bx_02;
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
                if (!this.a.c.a.x) break block4;
                int n3 = --n2;
                Display.getDefault().syncExec((Runnable)new ca(this, n3));
            } while (n2 != 0);
            if (this.a.c.a.x) {
                Display.getDefault().syncExec((Runnable)new cb(this));
                return;
            }
        }
    }
}

