/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellAdapter
 *  org.eclipse.swt.events.ShellEvent
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.cw_0;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;
import org.eclipse.swt.widgets.Shell;

/*
 * Renamed from game.cX
 */
final class cx_0
extends ShellAdapter {
    private /* synthetic */ Shell a;
    private /* synthetic */ cw_0 b;

    cx_0(cw_0 cw_02, Shell shell) {
        this.b = cw_02;
        this.a = shell;
    }

    public final void shellClosed(ShellEvent shellEvent) {
        shellEvent.doit = false;
        this.a.setVisible(false);
        this.b.a.forceActive();
    }
}

