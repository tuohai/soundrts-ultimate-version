/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Event
 *  org.eclipse.swt.widgets.Listener
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.dc;
import org.eclipse.swt.widgets.Event;
import org.eclipse.swt.widgets.Listener;
import org.eclipse.swt.widgets.Text;

final class de
implements Listener {
    private /* synthetic */ Text a;

    de(dc dc2, Text text) {
        this.a = text;
    }

    public final void handleEvent(Event event) {
        this.a.selectAll();
    }
}

