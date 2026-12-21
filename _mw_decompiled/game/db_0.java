/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellAdapter
 *  org.eclipse.swt.events.ShellEvent
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.dr;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;
import org.eclipse.swt.widgets.Shell;

/*
 * Renamed from game.dB
 */
final class db_0
extends ShellAdapter {
    private /* synthetic */ Shell a;
    private /* synthetic */ Shell b;

    db_0(dr dr2, Shell shell, Shell shell2) {
        this.a = shell;
        this.b = shell2;
    }

    public final void shellClosed(ShellEvent shellEvent) {
        shellEvent.doit = false;
        this.a.setVisible(false);
        this.b.forceActive();
    }
}

