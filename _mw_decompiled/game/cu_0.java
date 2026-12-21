/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Event
 *  org.eclipse.swt.widgets.Listener
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.ct_0;
import org.eclipse.swt.widgets.Event;
import org.eclipse.swt.widgets.Listener;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.cU
 */
final class cu_0
implements Listener {
    private /* synthetic */ Text a;

    cu_0(ct_0 ct_02, Text text) {
        this.a = text;
    }

    public final void handleEvent(Event event) {
        this.a.selectAll();
    }
}

