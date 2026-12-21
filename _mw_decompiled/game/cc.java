/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.SelectionEvent
 *  org.eclipse.swt.events.SelectionListener
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.bx_0;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.widgets.Shell;

final class cc
implements SelectionListener {
    private /* synthetic */ Shell a;

    cc(bx_0 bx_02, Shell shell) {
        this.a = shell;
    }

    public final void widgetSelected(SelectionEvent selectionEvent) {
        this.a.setVisible(false);
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

