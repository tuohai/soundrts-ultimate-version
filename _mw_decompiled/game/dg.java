/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Event
 *  org.eclipse.swt.widgets.Listener
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.al;
import game.dc;
import org.eclipse.swt.widgets.Event;
import org.eclipse.swt.widgets.Listener;
import org.eclipse.swt.widgets.Text;

final class dg
implements Listener {
    private /* synthetic */ Text a;
    private /* synthetic */ dc b;

    dg(dc dc2, Text text) {
        this.b = dc2;
        this.a = text;
    }

    public final void handleEvent(Event object) {
        object = this.a.getText().trim();
        if (al.a((String)object)) {
            this.b.a.a(this.b.b.af, this.b.b.ac, this.b.b.ae, -1, this.b.b.aa, Integer.parseInt((String)object));
        }
    }
}

