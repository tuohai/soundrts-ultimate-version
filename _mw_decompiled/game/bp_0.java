/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Vv3;

/*
 * Renamed from game.bP
 */
final class bp_0
extends Thread {
    private /* synthetic */ Vv3 a;

    bp_0(Vv3 vv3) {
        this.a = vv3;
    }

    @Override
    public final void run() {
        try {
            Thread.sleep(4L);
        }
        catch (Exception exception) {}
        this.a.a();
        this.a.a(1, 100, 40, 69, 1.0f, 1.0f, "\u5927\uff0c\u8349\uff0c\u5e15\uff0c\u624b", 0.0f, 0.0f);
        this.a.b();
    }
}

