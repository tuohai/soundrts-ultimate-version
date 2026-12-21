/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellAdapter
 *  org.eclipse.swt.events.ShellEvent
 */
package game;

import game.dn_0;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;

/*
 * Renamed from game.dS
 */
final class ds_0
extends ShellAdapter {
    private /* synthetic */ dn_0 a;

    ds_0(dn_0 dn_02) {
        this.a = dn_02;
    }

    public final void shellClosed(ShellEvent shellEvent) {
        shellEvent.doit = false;
        this.a.a.close();
    }
}

