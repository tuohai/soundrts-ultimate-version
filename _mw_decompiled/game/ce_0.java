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

import game.cd_0;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.cE
 */
final class ce_0
extends ShellAdapter {
    private /* synthetic */ Shell a;
    private /* synthetic */ Text b;
    private /* synthetic */ cd_0 c;

    ce_0(cd_0 cd_02, Shell shell, Text text) {
        this.c = cd_02;
        this.a = shell;
        this.b = text;
    }

    public final void shellClosed(ShellEvent shellEvent) {
        shellEvent.doit = false;
        this.a.setVisible(false);
        this.b.setText("");
        this.b.forceFocus();
        this.c.a.i.forceActive();
    }
}

