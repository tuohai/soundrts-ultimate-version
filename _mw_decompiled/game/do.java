/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Win;
import java.util.Date;

final class do
implements Runnable {
    private /* synthetic */ Win a;

    do(Win win) {
        this.a = win;
    }

    @Override
    public final void run() {
        new Date().getTime();
        while (true) {
            long l2 = new Date().getTime();
            Long l3 = (Long)Win.e.get(27);
            if (l3 != null && l3 + 1000L <= l2) {
                this.a.close();
            }
            try {
                Thread.sleep(10L);
                continue;
            }
            catch (Exception exception) {
                continue;
            }
            break;
        }
    }
}

