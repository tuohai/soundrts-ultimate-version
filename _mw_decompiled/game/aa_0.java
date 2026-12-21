/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.at;
import game.az;

/*
 * Renamed from game.aA
 */
final class aa_0
implements Runnable {
    private /* synthetic */ at a;

    aa_0(at at2) {
        this.a = at2;
    }

    @Override
    public final void run() {
        at at2 = this.a;
        if (at2.a != null) {
            az.a(az.a, this.a);
            return;
        }
        az.b(az.a, this.a);
    }
}

