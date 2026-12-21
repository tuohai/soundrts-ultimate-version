/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellAdapter
 *  org.eclipse.swt.events.ShellEvent
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.dd_0;
import game.r_0;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;
import org.eclipse.swt.widgets.Shell;

/*
 * Renamed from game.dE
 */
final class de_0
extends ShellAdapter {
    private /* synthetic */ Shell a;
    private /* synthetic */ dd_0 b;

    de_0(dd_0 dd_02, Shell shell) {
        this.b = dd_02;
        this.a = shell;
    }

    public final void shellClosed(ShellEvent object) {
        object.doit = false;
        this.a.setVisible(false);
        this.b.a.t = false;
        if (r_0.a() != null) {
            object = r_0.a();
            if (object.c != null) {
                object = r_0.a();
                object.c.close();
            }
            r_0.a(null);
        }
        this.b.a.i.forceActive();
    }
}

