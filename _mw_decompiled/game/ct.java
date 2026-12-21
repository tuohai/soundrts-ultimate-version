/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Event
 *  org.eclipse.swt.widgets.Listener
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.cr;
import org.eclipse.swt.widgets.Event;
import org.eclipse.swt.widgets.Listener;
import org.eclipse.swt.widgets.Text;

final class ct
implements Listener {
    private /* synthetic */ Text a;

    ct(cr cr2, Text text) {
        this.a = text;
    }

    public final void handleEvent(Event event) {
        this.a.selectAll();
    }
}

