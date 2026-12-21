/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.SWT
 *  org.eclipse.swt.events.TraverseEvent
 *  org.eclipse.swt.events.TraverseListener
 */
package game;

import game.dc;
import org.eclipse.swt.SWT;
import org.eclipse.swt.events.TraverseEvent;
import org.eclipse.swt.events.TraverseListener;

final class dh
implements TraverseListener {
    private /* synthetic */ dc a;

    dh(dc dc2) {
        this.a = dc2;
    }

    public final void keyTraversed(TraverseEvent traverseEvent) {
        if (traverseEvent.detail == 16) {
            if ((traverseEvent.stateMask & SWT.MODIFIER_MASK) == 262144) {
                traverseEvent.doit = false;
                this.a.b.i.forceActive();
                this.a.a.a(this.a.b.af, this.a.b.ac, this.a.b.ae, this.a.b.aa);
                this.a.b.aa.setVisible(false);
                this.a.b.ad.forceFocus();
                this.a.b.aa.setVisible(true);
                this.a.b.aa.forceActive();
                return;
            }
            traverseEvent.doit = true;
        }
    }
}

