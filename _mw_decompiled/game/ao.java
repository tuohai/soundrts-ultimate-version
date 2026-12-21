/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.ab;
import game.am;
import game.y_0;
import java.util.Date;
import java.util.List;
import java.util.TimerTask;

public final class ao
extends TimerTask {
    private am a;
    private int b;
    private int c;
    private int d;
    private int e;
    private List f;

    public ao(am am2, int n2, int n3, int n4, int n5, List list) {
        this.a = am2;
        this.b = n2;
        this.c = n3;
        this.d = n4;
        this.e = n5;
        this.f = list;
    }

    /*
     * Enabled aggressive block sorting
     */
    @Override
    public final void run() {
        if (this.b == 1) {
            this.a.a(this.f, (short)0, 0, 0);
            return;
        }
        if (this.b == 3) {
            this.a.a(this.c, this.d, this.f);
            return;
        }
        if (this.b == 4) {
            int n2 = this.e;
            am am2 = this.a;
            if (am2.q) {
                if (am2.O != null) {
                    am2.O.cancel();
                }
                if (am2.N == null) return;
                am2.N.cancel();
                return;
            }
            if ((am2.f & 1) != 1) return;
            if (am2.L >= 4) {
                am2.D = n2;
                am2.L |= 2;
                return;
            }
            if (am2.L == 1) {
                am2.N.cancel();
                am2.O.cancel();
                am2.d(0, 2);
                am2.p.clear();
            } else if (am2.L == 2) {
                am2.N.cancel();
                am2.O.cancel();
                am2.e(0, 1);
            }
            am2.D = n2;
            am2.d(n2);
            am2.L = 2;
            am2.M = new Date().getTime();
            am2.N = new y_0(am2);
            am2.O = new ab(am2);
            am2.o.scheduleAtFixedRate((TimerTask)am2.N, 50L, 50L);
            am2.n.scheduleAtFixedRate((TimerTask)am2.O, 0L, 1L);
            am2.e(0, -1);
            return;
        }
        if (this.b == 5) {
            this.a.l();
            return;
        }
        if (this.b != 6) return;
        this.a.l();
        this.a.k();
    }
}

