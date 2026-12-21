/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellAdapter
 *  org.eclipse.swt.events.ShellEvent
 */
package game;

import game.bw;
import org.eclipse.swt.events.ShellAdapter;
import org.eclipse.swt.events.ShellEvent;

final class bx
extends ShellAdapter {
    bx(bw bw2) {
    }

    public final void shellClosed(ShellEvent shellEvent) {
        shellEvent.doit = false;
    }
}

