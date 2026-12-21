/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellListener
 *  org.eclipse.swt.widgets.Composite
 *  org.eclipse.swt.widgets.Label
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.bv;
import game.bx;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;

final class bw
implements Runnable {
    private /* synthetic */ bv a;

    bw(bv bv2) {
        this.a = bv2;
    }

    @Override
    public final void run() {
        if (this.a.c != null) {
            this.a.d.setText("\u66f4\u65b0\u8fdb\u5ea6\uff1a 0%");
            this.a.c.setVisible(true);
            this.a.c.forceActive();
            return;
        }
        this.a.c = new Shell((Shell)this.a.b, 34912);
        this.a.c.setText("\u7248\u672c\u5347\u7ea7");
        this.a.c.addShellListener((ShellListener)this.a.b);
        this.a.c.addShellListener((ShellListener)new bx(this));
        this.a.d = new Label((Composite)this.a.c, 0x1000000);
        this.a.d.setText("\u66f4\u65b0\u8fdb\u5ea6\uff1a 0%");
        this.a.d.setBounds(this.a.c.getClientArea());
        this.a.c.open();
        this.a.c.forceActive();
    }
}

