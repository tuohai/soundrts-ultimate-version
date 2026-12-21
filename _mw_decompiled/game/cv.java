/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.SelectionEvent
 *  org.eclipse.swt.events.SelectionListener
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.cu;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.widgets.Shell;

final class cv
implements SelectionListener {
    private /* synthetic */ Shell a;
    private /* synthetic */ cu b;

    cv(cu cu2, Shell shell) {
        this.b = cu2;
        this.a = shell;
    }

    public final void widgetSelected(SelectionEvent selectionEvent) {
        this.a.setVisible(false);
        this.b.b.forceFocus();
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

