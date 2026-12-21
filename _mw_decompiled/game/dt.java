/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellAdapter
 *  org.eclipse.swt.events.ShellEvent
 *  org.eclipse.swt.widgets.Shell
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.dr;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class dt
extends ShellAdapter {
    private /* synthetic */ Shell a;
    private /* synthetic */ Text b;
    private /* synthetic */ dr c;

    dt(dr dr2, Shell shell, Text text) {
        this.c = dr2;
        this.a = shell;
        this.b = text;
    }

    public final void shellClosed(ShellEvent shellEvent) {
        shellEvent.doit = false;
        this.a.setVisible(false);
        this.b.setFocus();
        this.c.c.i.forceActive();
    }
}

