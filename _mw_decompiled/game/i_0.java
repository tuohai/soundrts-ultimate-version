/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.ah_0;
import game.al_0;
import game.at;
import game.az;
import game.i;
import game.v_0;
import java.util.ArrayList;

/*
 * Renamed from game.I
 */
public final class i_0 {
    ah_0 a = new ah_0(0.0f, 0.0f);
    private az h;
    private i i;
    int b;
    String c;
    ArrayList d;
    ArrayList e;
    boolean f = false;
    at g = null;

    public i_0(az az2, i object, int n2, String string, ArrayList arrayList, ArrayList arrayList2) {
        this.h = az2;
        this.i = object;
        this.b = n2;
        this.c = string;
        this.d = arrayList;
        this.e = arrayList2;
        for (int i2 = 0; i2 < arrayList2.size(); ++i2) {
            ah_0 ah_02 = this.a;
            object = (at)arrayList2.get(i2);
            ((at)arrayList2.get(i2)).a = ah_02;
        }
    }

    public final void a() {
        this.c();
        for (int i2 = 0; i2 < this.e.size(); ++i2) {
            int n2 = 1;
            at at2 = (at)this.e.get(i2);
            ((at)this.e.get(i2)).d = n2;
            az.a((at)this.e.get(i2));
        }
    }

    public final void b() {
        at at2;
        int n2;
        for (int i2 = 0; i2 < this.e.size(); ++i2) {
            n2 = 4;
            at2 = (at)this.e.get(i2);
            ((at)this.e.get(i2)).d = n2;
        }
        if (this.g != null) {
            n2 = 4;
            at2 = this.g;
            this.g.d = n2;
            this.g = null;
        }
    }

    public final void c() {
        float f2 = 0.0f;
        float f3 = 0.0f;
        float f4 = 0.0f;
        for (int i2 = 0; i2 < this.d.size(); ++i2) {
            v_0 v_02 = (v_0)this.d.get(i2);
            Object object = v_02;
            object = this.i;
            float f5 = (float)(v_02.a * 1000 - ((i)object).f) / 500.0f;
            v_0 v_03 = (v_0)this.d.get(i2);
            object = v_03;
            object = this.i;
            float f6 = (float)(v_03.b * 1000 - ((i)object).g) / 500.0f;
            if (!(f5 >= -100.0f) || !(f5 <= 100.0f) || !(f6 >= -100.0f) || !(f6 <= 100.0f)) continue;
            float f7 = (float)(1.0 / (Math.pow(f5, 2.0) + Math.pow(f6, 2.0) + 1.0));
            f2 += f5 * f7;
            f3 += f6 * f7;
            f4 += f7;
        }
        if (f4 == 0.0f) {
            f2 = 101.0f;
            f3 = 101.0f;
        } else {
            f2 /= f4;
            f3 /= f4;
        }
        f4 = f2;
        Object object = this.a;
        this.a.a = f4;
        f4 = f3;
        object = this.a;
        this.a.b = f4;
        if (this.f) {
            if (this.g == null) {
                this.g = new at();
                int n2 = al_0.b("TNSD_E");
                object = this.g;
                this.g.b = n2;
                n2 = 1;
                object = this.g;
                this.g.d = n2;
                ah_0 ah_02 = this.a;
                object = this.g;
                this.g.a = ah_02;
                f4 = 100.0f;
                object = this.g;
                this.g.f = f4;
                az.a(this.g);
            }
            double d2 = Math.sqrt(f2 * f2 + f3 * f3) / 2.0;
            f4 = (float)((int)d2 * 10) + 41.2f;
            object = this.g;
            this.g.f = f4;
        }
    }

    public final boolean d() {
        if (!this.f) {
            return false;
        }
        if (this.g != null) {
            int n2 = 4;
            at at2 = this.g;
            this.g.d = n2;
            this.g = null;
        }
        this.f = false;
        return true;
    }
}

