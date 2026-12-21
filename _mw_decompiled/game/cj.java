/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.SelectionEvent
 *  org.eclipse.swt.events.SelectionListener
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.cd;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.widgets.Shell;

final class cj
implements SelectionListener {
    private /* synthetic */ Shell a;

    cj(cd cd2, Shell shell) {
        this.a = shell;
    }

    public final void widgetSelected(SelectionEvent selectionEvent) {
        this.a.setVisible(false);
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

