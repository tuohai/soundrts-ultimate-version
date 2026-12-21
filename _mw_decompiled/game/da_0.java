/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.SelectionEvent
 *  org.eclipse.swt.events.SelectionListener
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.dy;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.widgets.Shell;

/*
 * Renamed from game.dA
 */
final class da_0
implements SelectionListener {
    private /* synthetic */ Shell a;

    da_0(dy dy2, Shell shell) {
        this.a = shell;
    }

    public final void widgetSelected(SelectionEvent selectionEvent) {
        this.a.close();
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

