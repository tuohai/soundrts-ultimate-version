/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellAdapter
 *  org.eclipse.swt.events.ShellEvent
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.ee;
import game.r_0;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;
import org.eclipse.swt.widgets.Shell;

final class ef
extends ShellAdapter {
    private /* synthetic */ Shell a;
    private /* synthetic */ ee b;

    ef(ee ee2, Shell shell) {
        this.b = ee2;
        this.a = shell;
    }

    public final void shellClosed(ShellEvent object) {
        object.doit = false;
        this.a.setVisible(false);
        this.b.a.x = false;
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

