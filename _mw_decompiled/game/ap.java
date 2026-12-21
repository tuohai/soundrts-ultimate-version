/*
 * Decompiled with CFR 0.152.
 */
package game;

import java.util.ArrayList;

public final class ap {
    int a;
    String b;
    ArrayList c;

    private ap(int n2, String string, String string2) {
        this.a = n2;
        this.b = string;
        this.c = new ArrayList();
    }

    public ap(int n2, String string) {
        this(n2, string, "");
    }

    public final ap a(int n2, String string) {
        ap ap2 = new ap(n2, string);
        this.c.add(ap2);
        return ap2;
    }

    public final ap a(int n2) {
        return (ap)this.c.get(n2);
    }
}

