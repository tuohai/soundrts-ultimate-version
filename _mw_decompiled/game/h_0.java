/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.ah_0;
import game.al_0;
import game.am;
import game.as_0;
import game.at;
import game.az;
import game.i;
import game.r_0;

/*
 * Renamed from game.H
 */
public class h_0 {
    az a;
    as_0 b;
    ah_0 c = new ah_0(0.0f, 0.0f);
    private at m = null;
    private at n = null;
    private at o = null;
    private at p = null;
    i d;
    int e;
    int f = 8;
    short g;
    String h;
    int i;
    int j;
    int k = 30;
    int l = 30;
    private int q = 0;

    public h_0(int n2, short s2, String string) {
        this.a = az.a();
        this.b = as_0.a();
        r_0 r_02 = r_0.a();
        this.d = r_02.h;
        this.e = n2;
        this.g = s2;
        this.h = string;
    }

    public final void a(int n2, int n3, int n4) {
        if (this.g < 8192) {
            ((am)this).a(n2, n3);
        } else {
            this.a(n2, n3);
        }
        this.d.a(this);
        if (n4 > 0) {
            at at2;
            at at3 = at2 = new at();
            at2.b = n4;
            ah_0 ah_02 = this.c;
            at3 = at2;
            at2.a = ah_02;
            az.a(at2);
        }
    }

    public void a(int n2, int n3) {
        this.i = n2;
        this.j = n3;
        this.a();
    }

    /*
     * Unable to fully structure code
     */
    public final void a() {
        block8: {
            var5_1 = this.d;
            if (var5_1.f == 0) {
                var1_2 = 101.0f;
                var2_3 = 101.0f;
            } else {
                var5_1 = this.d;
                var1_2 = (float)(this.i - var5_1.f) * 0.1f / (float)this.k;
                var5_1 = this.d;
                var2_3 = (float)(this.j - var5_1.g) * 0.1f / (float)this.l;
            }
            var6_4 = var1_2;
            var5_1 = this.c;
            this.c.a = var6_4;
            var6_4 = var2_3;
            var5_1 = this.c;
            this.c.b = var6_4;
            var3_9 = Math.sqrt(Math.pow(var1_2, 2.0) + Math.pow(var2_3, 2.0));
            if (this.o == null) break block8;
            if (var3_9 * 3.0 > 200.0) ** GOTO lbl-1000
            v0 = this.d;
            var5_1 = v0;
            var5_1 = this.d;
            if (!this.d.a((double)((v0.f + 500) / 1000), (double)((var5_1.g + 500) / 1000), (double)((this.i + 500) / 1000), (double)((this.j + 500) / 1000))) lbl-1000:
            // 2 sources

            {
                var6_4 = 100.0f;
                var5_1 = this.o;
                this.o.f = var6_4;
            } else {
                var6_4 = (float)((int)var3_9 * 10) + 51.2f;
                var5_1 = this.o;
                this.o.f = var6_4;
            }
        }
        if ((this.f & 64) != 64 || !(var3_9 * 3.0 <= 200.0)) ** GOTO lbl-1000
        var5_1 = this.d;
        var5_1 = this.d;
        if (this.d.a((double)((v1.f + 500) / 1000), (double)((var5_1.g + 500) / 1000), (double)((this.i + 500) / 1000), (double)((this.j + 500) / 1000))) {
            if (this.p == null) {
                this.p = new at();
                var6_5 = al_0.b("SQSD");
                var5_1 = this.p;
                this.p.b = var6_5;
                var6_5 = 1;
                var5_1 = this.p;
                this.p.d = var6_5;
                var6_6 = this.c;
                var5_1 = this.p;
                this.p.a = var6_6;
                var6_7 = 2001.0f;
                var5_1 = this.p;
                this.p.f = var6_7;
                az.a(this.p);
                return;
            }
        } else if (this.p != null) {
            var6_8 = 4;
            var5_1 = this.p;
            this.p.d = var6_8;
            this.p = null;
        }
    }

    public final synchronized void a(int n2) {
        this.q = 0;
        this.c(n2, 0);
    }

    public final synchronized void b(int n2, int n3) {
        if (n2 < this.q && this.m != null) {
            at at2 = this.m;
            if (at2.d < 4) {
                return;
            }
        }
        this.q = n2;
        this.c(n3, 0);
    }

    public final synchronized void b(int n2, int n3, int n4) {
        if (n2 < this.q && this.m != null) {
            at at2 = this.m;
            if (at2.d < 4) {
                return;
            }
        }
        this.q = n2;
        this.c(n3, n4);
    }

    public final synchronized void b(int n2) {
        if (this.m != null) {
            at at2 = this.m;
            if (at2.d < 4) {
                return;
            }
        }
        this.q = 0;
        this.c(n2, 0);
    }

    public final synchronized void c(int n2, int n3) {
        at at2;
        int n4;
        if (this.m != null) {
            n4 = 4;
            at2 = this.m;
            this.m.d = n4;
        }
        if (this.n != null) {
            n4 = 4;
            at2 = this.n;
            this.n.d = n4;
        }
        if (n2 > 0) {
            this.m = new at();
            n4 = n2;
            at2 = this.m;
            this.m.b = n4;
            ah_0 ah_02 = this.c;
            at2 = this.m;
            this.m.a = ah_02;
            az.a(this.m);
        }
        if (n3 > 0) {
            this.n = new at();
            int n5 = n3;
            at2 = this.n;
            this.n.b = n5;
            ah_0 ah_03 = this.c;
            at2 = this.n;
            this.n.a = ah_03;
            az.a(this.n);
        }
    }

    public final void b() {
        at at2;
        int n2;
        if (this.m != null) {
            n2 = 4;
            at2 = this.m;
            this.m.d = n2;
        }
        if (this.n != null) {
            n2 = 4;
            at2 = this.n;
            this.n.d = n2;
        }
    }

    public final synchronized void c() {
        this.o = new at();
        int n2 = al_0.b("TNSD");
        at at2 = this.o;
        this.o.b = n2;
        n2 = 1;
        at2 = this.o;
        this.o.d = n2;
        ah_0 ah_02 = this.c;
        at2 = this.o;
        this.o.a = ah_02;
        float f2 = 100.0f;
        at2 = this.o;
        this.o.f = f2;
        az.a(this.o);
        this.a();
    }

    public final synchronized void d() {
        if (this.o != null) {
            int n2 = 4;
            at at2 = this.o;
            this.o.d = n2;
        }
    }

    public synchronized void e() {
        at at2;
        int n2;
        this.d();
        if (this.p != null) {
            n2 = 4;
            at2 = this.p;
            this.p.d = n2;
        }
        if (this.m != null) {
            n2 = 4;
            at2 = this.m;
            this.m.d = n2;
        }
    }

    public final void c(int n2) {
        this.f = n2;
        if ((n2 & 4) == 4) {
            float f2 = 0.0f;
            ah_0 ah_02 = this.c;
            this.c.a = f2;
            f2 = 0.0f;
            ah_02 = this.c;
            this.c.b = f2;
            this.d.l(this.i, this.j);
        }
    }

    public final int f() {
        return this.i;
    }

    public final int g() {
        return this.j;
    }

    public String h() {
        return "";
    }
}

