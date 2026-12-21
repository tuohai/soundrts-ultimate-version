/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellAdapter
 *  org.eclipse.swt.events.ShellEvent
 */
package game;

import game.Win;
import game.dn_0;
import game.r_0;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;

/*
 * Renamed from game.dO
 */
final class do_0
extends ShellAdapter {
    private /* synthetic */ dn_0 a;

    do_0(dn_0 dn_02) {
        this.a = dn_02;
    }

    public final void shellClosed(ShellEvent object) {
        object.doit = false;
        r_0 r_02 = r_0.a();
        object = r_02.f;
        this.a.a.setVisible(false);
        if (r_0.a() != null) {
            r_02 = r_0.a();
            if (r_02.c != null) {
                r_02 = r_0.a();
                r_02.c.close();
            }
            r_0.a(null);
        }
        try {
            Win.g[0] = 0;
            this.a.b.a(false, (String)object);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }
}

