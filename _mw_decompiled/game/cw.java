/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Display
 */
package game;

import game.cu;
import game.cx;
import game.cy;
import java.util.Date;
import org.eclipse.swt.widgets.Display;

final class cw
extends Thread {
    final /* synthetic */ cu a;

    cw(cu cu2) {
        this.a = cu2;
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
                if (!this.a.c.c.y) break block4;
                int n3 = --n2;
                Display.getDefault().syncExec((Runnable)new cx(this, n3));
            } while (n2 != 0);
            if (this.a.c.c.y) {
                Display.getDefault().syncExec((Runnable)new cy(this));
                return;
            }
        }
    }
}

