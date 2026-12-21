/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Win;

/*
 * Renamed from game.bU
 */
final class bu_0
implements Runnable {
    private /* synthetic */ Win a;

    bu_0(Win win) {
        this.a = win;
    }

    @Override
    public final void run() {
        while (true) {
            try {
                while (true) {
                    this.a.n.accept();
                }
            }
            catch (Exception exception) {
                continue;
            }
            break;
        }
    }
}

