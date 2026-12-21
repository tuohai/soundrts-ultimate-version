/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellAdapter
 *  org.eclipse.swt.events.ShellEvent
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.ct_0;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;
import org.eclipse.swt.widgets.Shell;

/*
 * Renamed from game.cV
 */
final class cv_0
extends ShellAdapter {
    private /* synthetic */ Shell a;
    private /* synthetic */ ct_0 b;

    cv_0(ct_0 ct_02, Shell shell) {
        this.b = ct_02;
        this.a = shell;
    }

    public final void shellClosed(ShellEvent shellEvent) {
        shellEvent.doit = false;
        this.a.setVisible(false);
        this.b.a.Z.e();
    }
}

