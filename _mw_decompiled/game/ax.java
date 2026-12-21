/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.aw;

final class ax
extends Thread {
    private /* synthetic */ aw a;

    ax(aw aw2) {
        this.a = aw2;
    }

    @Override
    public final void run() {
        while (true) {
            try {
                while (true) {
                    this.a.a();
                    Thread.sleep(1000L);
                }
            }
            catch (Exception exception) {
                continue;
            }
            break;
        }
    }
}

