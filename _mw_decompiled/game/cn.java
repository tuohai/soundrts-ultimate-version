/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Display
 */
package game;

import game.cm;
import game.co;
import game.cp;
import java.util.Date;
import org.eclipse.swt.widgets.Display;

final class cn
extends Thread {
    final /* synthetic */ cm a;

    cn(cm cm2) {
        this.a = cm2;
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
                if (!this.a.b.b.y) break block4;
                int n3 = --n2;
                Display.getDefault().syncExec((Runnable)new co(this, n3));
            } while (n2 != 0);
            if (this.a.b.b.y) {
                Display.getDefault().syncExec((Runnable)new cp(this));
                return;
            }
        }
    }
}

