/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellAdapter
 *  org.eclipse.swt.events.ShellEvent
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.di;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;
import org.eclipse.swt.widgets.Shell;

final class dj
extends ShellAdapter {
    private /* synthetic */ Shell a;
    private /* synthetic */ di b;

    dj(di di2, Shell shell) {
        this.b = di2;
        this.a = shell;
    }

    public final void shellClosed(ShellEvent shellEvent) {
        shellEvent.doit = false;
        this.a.setVisible(false);
        this.b.a.forceActive();
    }
}

