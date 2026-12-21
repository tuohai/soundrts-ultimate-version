/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Event
 *  org.eclipse.swt.widgets.Listener
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.dd_0;
import org.eclipse.swt.widgets.Event;
import org.eclipse.swt.widgets.Listener;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.dG
 */
final class dg_0
implements Listener {
    private /* synthetic */ Text a;

    dg_0(dd_0 dd_02, Text text) {
        this.a = text;
    }

    public final void handleEvent(Event event) {
        this.a.selectAll();
    }
}

