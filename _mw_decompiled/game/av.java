/*
 * Decompiled with CFR 0.152.
 */
package game;

import java.util.HashMap;

public final class av {
    private HashMap a = new HashMap();

    public av(int n2) {
        for (n2 = 0; n2 < 9; ++n2) {
            this.a.put(n2, 0);
        }
    }

    public final synchronized void a(int n2) {
        this.a.put(n2, (Integer)this.a.get(n2) + 1);
    }

    public final synchronized void b(int n2) {
        this.a.put(n2, (Integer)this.a.get(n2) - 1);
    }
}

