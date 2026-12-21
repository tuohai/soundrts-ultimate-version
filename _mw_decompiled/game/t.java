/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.s;

final class t
implements Runnable {
    private /* synthetic */ int a;
    private /* synthetic */ int b;
    private /* synthetic */ String c;
    private /* synthetic */ String d;
    private /* synthetic */ short e;
    private /* synthetic */ s f;

    t(s s2, int n2, int n3, String string, String string2, short s3) {
        this.f = s2;
        this.a = n2;
        this.b = n3;
        this.c = string;
        this.d = string2;
        this.e = s3;
    }

    @Override
    public final void run() {
        this.f.b(this.a, this.b, this.c, this.d, this.e);
    }
}

