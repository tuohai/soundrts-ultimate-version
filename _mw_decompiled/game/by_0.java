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

/*
 * Renamed from game.bY
 */
final class by_0
implements SelectionListener {
    private /* synthetic */ Shell a;
    private /* synthetic */ bx_0 b;

    by_0(bx_0 bx_02, Shell shell) {
        this.b = bx_02;
        this.a = shell;
    }

    public final void widgetSelected(SelectionEvent selectionEvent) {
        this.a.setVisible(false);
        this.b.b.forceFocus();
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

