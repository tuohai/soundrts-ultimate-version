/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellAdapter
 *  org.eclipse.swt.events.ShellEvent
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.du_0;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;
import org.eclipse.swt.widgets.Shell;

/*
 * Renamed from game.dV
 */
final class dv_0
extends ShellAdapter {
    private /* synthetic */ Shell a;
    private /* synthetic */ du_0 b;

    dv_0(du_0 du_02, Shell shell) {
        this.b = du_02;
        this.a = shell;
    }

    public final void shellClosed(ShellEvent shellEvent) {
        shellEvent.doit = false;
        this.a.setVisible(false);
        this.b.b.u = false;
        this.b.b.v = false;
        this.b.b.i.forceActive();
    }
}

