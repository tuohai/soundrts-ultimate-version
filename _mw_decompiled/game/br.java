/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.ah_0;
import game.at;
import game.az;

public final class br {
    private static at a = null;

    public static synchronized void a(int n2, float f2, float f3) {
        at at2;
        int n3;
        if (a != null) {
            n3 = 4;
            at2 = a;
            a.d = n3;
        }
        a = new at();
        n3 = n2;
        at2 = a;
        a.b = n3;
        ah_0 ah_02 = new ah_0(f2, f3);
        at2 = a;
        a.a = ah_02;
        az.a(a);
    }
}

