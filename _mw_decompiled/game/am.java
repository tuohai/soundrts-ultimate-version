/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.ab;
import game.ah;
import game.ah_0;
import game.al_0;
import game.am_0;
import game.an;
import game.an_0;
import game.ao;
import game.at;
import game.az;
import game.h;
import game.h_0;
import game.i;
import game.p_0;
import game.r_0;
import game.y_0;
import game.z_0;
import java.util.Date;
import java.util.HashMap;
import java.util.List;
import java.util.Random;
import java.util.Timer;
import java.util.TimerTask;
import java.util.concurrent.LinkedBlockingQueue;

public final class am
extends h_0 {
    public static HashMap m = new HashMap<Integer, String>();
    Timer n;
    Timer o;
    LinkedBlockingQueue p;
    boolean q;
    int r;
    int s;
    int t;
    int u;
    int v;
    int w;
    short x;
    short y;
    short z;
    short A;
    float B;
    int C;
    int D;
    private boolean U;
    Random E;
    String F;
    String G;
    String H;
    String I;
    long J;
    p_0 K;
    int L;
    long M;
    y_0 N;
    ab O;
    boolean P;
    private static volatile int V;
    private String W;
    private String X;
    int Q;
    int R;
    int S;
    private boolean Y;
    int T;

    public am(int n2, short s2, int n3, String string, int n4, int n5, int n6, short s3, short s4, int n7, int n8, short s5, short s6, short s7, int n9, int n10, int n11) {
        super(n2, s2, string);
        this.n = this.d.a;
        this.o = this.d.a;
        this.p = new LinkedBlockingQueue();
        this.q = false;
        this.C = 2;
        this.U = true;
        this.E = new Random();
        this.L = 0;
        this.M = -1L;
        this.P = false;
        this.W = "";
        this.X = "";
        this.Q = -1;
        this.R = 0;
        this.S = 0;
        this.Y = false;
        this.T = 0;
        this.f = n3;
        this.r = n4;
        this.s = n5;
        this.t = n6;
        this.x = s3;
        this.B = 0.75f;
        this.y = s4;
        this.u = n7;
        this.v = n8;
        this.A = s5;
        this.z = s6;
        this.w = n9;
        this.N = new y_0(this);
        if (s2 <= 20) {
            this.o.scheduleAtFixedRate((TimerTask)new h(this), 200L, 200L);
        }
        this.a(n10, n11, s7);
    }

    public am(int n2, int n3, int n4) {
        this(am.o(), -1, 48, "", 1, 1, -1, -1, 0, 0, 0, 0, 0, 0, 0, n2, n3);
    }

    private static synchronized int o() {
        return V++;
    }

    public final String i() {
        return this.W;
    }

    public final String j() {
        return this.X;
    }

    /*
     * Unable to fully structure code
     */
    @Override
    public final void a(int var1_1, int var2_4) {
        block23: {
            block24: {
                block27: {
                    block26: {
                        block25: {
                            var3_7 = this.i;
                            var4_8 = this.j;
                            this.i = var1_1;
                            this.j = var2_4;
                            if ((this.f & 4) == 4) {
                                this.d.l(var1_1, var2_4);
                            } else {
                                this.a();
                            }
                            if ((this.f & 32) == 32) {
                                return;
                            }
                            if ((var1_1 + 500) / 1000 == (var3_7 + 500) / 1000 && (var2_4 + 500) / 1000 == (var4_8 + 500) / 1000) break block23;
                            var5_9 = "";
                            var8_10 = this.d;
                            var6_11 = (p_0)((HashMap)var8_10.k.get((var2_4 + 500) / 1000)).get((var1_1 + 500) / 1000);
                            if (var3_7 == 0 || var6_11 == null) break block24;
                            var8_10 = var6_11;
                            if (var8_10.g[0] <= 0) break block24;
                            var8_10 = var6_11;
                            var7_12 = this.d.r(var8_10.g[1]);
                            var8_10 = var6_11;
                            var11_13 = new Date().getTime();
                            if (var11_13 > var8_10.j + 500L) {
                                var8_10.j = var11_13;
                                v0 = true;
                            } else {
                                v0 = false;
                            }
                            if (!v0) break block25;
                            var8_10 = var7_12;
                            if (var8_10.b == 2) break block26;
                        }
                        var8_10 = var7_12;
                        if (var8_10.b != 3) break block24;
                    }
                    var8_10 = var6_11;
                    if ((var8_10.g[0] & 1) == 1 && (var1_1 + 500) / 1000 > (var3_7 + 500) / 1000) break block27;
                    var8_10 = var6_11;
                    if ((var8_10.g[0] & 2) == 2 && (var2_4 + 500) / 1000 > (var4_8 + 500) / 1000) break block27;
                    var8_10 = var6_11;
                    if ((var8_10.g[0] & 4) == 4 && (var1_1 + 500) / 1000 < (var3_7 + 500) / 1000) break block27;
                    var8_10 = var6_11;
                    if ((var8_10.g[0] & 8) != 8 || (var2_4 + 500) / 1000 >= (var4_8 + 500) / 1000) break block24;
                }
                var1_2 = new at();
                var8_10 = var7_12;
                var2_4 = ((int[])var8_10.d.get(0))[0];
                var8_10 = var1_2;
                var1_2.b = var2_4;
                var2_5 = this.c;
                var8_10 = var1_2;
                var1_2.a = var2_5;
                az.a(var1_2);
                if ((this.f & 1) == 1) {
                    var8_10 = var6_11;
                    if (var8_10.h != null) {
                        var8_10 = var6_11;
                        if (!var8_10.h.equals("")) {
                            var8_10 = var6_11;
                            var5_9 = var8_10.h;
                        }
                    }
                }
            }
            if (var6_11 == null) break block23;
            var8_10 = var6_11;
            var7_12 = this.d.r(var8_10.a);
            var8_10 = var6_11;
            if (var8_10.b == null) ** GOTO lbl-1000
            var8_10 = var6_11;
            if (!var8_10.b.equals("")) {
                var8_10 = var6_11;
                v1 = var8_10.b;
            } else lbl-1000:
            // 2 sources

            {
                var8_10 = var7_12;
                v1 = var8_10.c;
            }
            var1_3 = v1;
            var8_10 = var6_11;
            if (var8_10.c != null) {
                var8_10 = var6_11;
                v2 = var8_10.c;
            } else {
                v2 = var2_6 = "";
            }
            if ((this.f & 1) == 1) {
                if (var3_7 == 0) {
                    var8_10 = this.d;
                    var5_9 = var8_10.j;
                    if (!var2_6.equals("")) {
                        var5_9 = var5_9 + ";" + var2_6;
                    }
                    var5_9 = var5_9 + ";" + var1_3;
                } else {
                    if (!var2_6.equals(this.X)) {
                        var5_9 = var5_9 + ";" + var2_6;
                    }
                    if (!var1_3.equals(this.W)) {
                        var5_9 = var5_9 + ";" + var1_3;
                    }
                }
            }
            if ((this.f & 1) == 1 && !var5_9.equals("")) {
                v3 = this.c;
                var8_10 = v3;
                var8_10 = this.c;
                this.b.a(0, var5_9.replace(";;", ";"), 9, v3.a, var8_10.b);
            }
            this.W = var1_3;
            this.X = var2_6;
            this.U = true;
            if ((this.f & 8) == 0 && this.r > 0) {
                this.p();
                this.a(var6_11);
            }
        }
    }

    public final void d(int n2) {
        if ((this.f & 1) == 1 && this.C != n2 && this.r > 0) {
            at at2 = new at();
            int n3 = al_0.b("ROLETURN");
            at at3 = at2;
            at2.b = n3;
            az.a(at2);
        }
        this.C = n2;
    }

    /*
     * Unable to fully structure code
     * Could not resolve type clashes
     */
    public final boolean a(int var1_1, int var2_5, boolean var3_7) {
        block22: {
            block23: {
                block20: {
                    block21: {
                        block17: {
                            block19: {
                                block18: {
                                    block16: {
                                        block15: {
                                            var6_13 = this.d;
                                            if (!var6_13.k.containsKey((var2_5 + 500) / 1000)) break block15;
                                            var6_13 = this.d;
                                            if (((HashMap)var6_13.k.get((var2_5 + 500) / 1000)).containsKey((var1_1 + 500) / 1000)) break block16;
                                        }
                                        if ((this.f & 1) == 1 && this.U && var3_7) {
                                            this.U = false;
                                            v0 = this.c;
                                            var6_13 = v0;
                                            var6_13 = this.c;
                                            this.b.a(0, Trans.b("\u8fb9\u7f18"), 9, v0.a, var6_13.b);
                                        }
                                        return false;
                                    }
                                    var6_13 = this.d;
                                    var4_14 = (p_0)((HashMap)var6_13.k.get((var2_5 + 500) / 1000)).get((var1_1 + 500) / 1000);
                                    var6_13 = var4_14;
                                    if (var4_14.g[0] <= 0) break block17;
                                    var6_13 = var4_14;
                                    var5_15 = this.d.r(var6_13.g[1]);
                                    var6_13 = var5_15;
                                    if (var5_15.b != 1) break block17;
                                    var6_13 = var4_14;
                                    if ((var6_13.g[0] & 1) == 1 && (var1_1 + 500) / 1000 > (this.i + 500) / 1000) break block18;
                                    var6_13 = var4_14;
                                    if ((var6_13.g[0] & 2) == 2 && (var2_5 + 500) / 1000 > (this.j + 500) / 1000) break block18;
                                    var6_13 = var4_14;
                                    if ((var6_13.g[0] & 4) == 4 && (var1_1 + 500) / 1000 < (this.i + 500) / 1000) break block18;
                                    var6_13 = var4_14;
                                    if ((var6_13.g[0] & 8) != 8 || (var2_5 + 500) / 1000 >= (this.j + 500) / 1000) break block17;
                                }
                                if ((this.f & 1) != 1 || !this.U || !var3_7) break block19;
                                this.U = false;
                                var1_2 = new at();
                                var6_13 = var5_15;
                                var3_7 = ((int[])var6_13.d.get(0))[0];
                                var6_13 = var1_2;
                                var1_2.b = (int)var3_7;
                                var3_8 = this.c;
                                var6_13 = var1_2;
                                var1_2.a = var3_8;
                                az.a(var1_2);
                                var6_13 = var4_14;
                                if (var6_13.h == null) ** GOTO lbl-1000
                                var6_13 = var4_14;
                                if (!var6_13.h.equals("")) {
                                    var6_13 = var4_14;
                                    v1 = var6_13.h;
                                } else lbl-1000:
                                // 2 sources

                                {
                                    var6_13 = var5_15;
                                    v1 = var6_13.c;
                                }
                                v2 = this.c;
                                var6_13 = v2;
                                var6_13 = this.c;
                                this.b.a(0, v1, 9, v2.a, var6_13.b);
                            }
                            return false;
                        }
                        var6_13 = var4_14;
                        var5_15 = this.d.r(var6_13.a);
                        var6_13 = var5_15;
                        if (var5_15.b != 1) break block20;
                        if ((this.f & 1) != 1 || !this.U || !var3_7) break block21;
                        this.U = false;
                        var1_3 = new at();
                        var6_13 = var5_15;
                        var3_7 = ((int[])var6_13.d.get(0))[0];
                        var6_13 = var1_3;
                        var1_3.b = (int)var3_7;
                        var3_9 = this.c;
                        var6_13 = var1_3;
                        var1_3.a = var3_9;
                        az.a(var1_3);
                        var6_13 = var4_14;
                        if (var6_13.b == null) ** GOTO lbl-1000
                        var6_13 = var4_14;
                        if (!var6_13.b.equals("")) {
                            var6_13 = var4_14;
                            v3 = var6_13.b;
                        } else lbl-1000:
                        // 2 sources

                        {
                            var6_13 = var5_15;
                            v3 = var6_13.c;
                        }
                        v4 = this.c;
                        var6_13 = v4;
                        var6_13 = this.c;
                        this.b.a(0, v3, 9, v4.a, var6_13.b);
                    }
                    return false;
                }
                var6_13 = var4_14;
                if (var6_13.g[0] <= 0) break block22;
                var6_13 = var4_14;
                var5_15 = this.d.r(var6_13.g[1]);
                var6_13 = var5_15;
                if (var5_15.b == 1) break block22;
                var6_13 = var4_14;
                if ((var6_13.g[0] & 1) == 1 && (var1_1 + 500) / 1000 > (this.i + 500) / 1000) break block23;
                var6_13 = var4_14;
                if ((var6_13.g[0] & 2) == 2 && (var2_5 + 500) / 1000 > (this.j + 500) / 1000) break block23;
                var6_13 = var4_14;
                if ((var6_13.g[0] & 4) == 4 && (var1_1 + 500) / 1000 < (this.i + 500) / 1000) break block23;
                var6_13 = var4_14;
                if ((var6_13.g[0] & 8) != 8 || (var2_5 + 500) / 1000 >= (this.j + 500) / 1000) break block22;
            }
            return true;
        }
        var6_13 = var4_14;
        var1_4 = var6_13.e.iterator();
        while (var1_4.hasNext()) {
            var2_6 = (am)var1_4.next();
            if (var2_6 == this) continue;
            var6_13 = var4_14;
            if (var6_13.i != 0) {
                var6_13 = var2_6;
                if (var6_13.g <= 200) continue;
            }
            if ((this.f & 1) == 1 && this.U && var3_7) {
                this.U = false;
                var6_13 = var2_6;
                if (var6_13.g < 8192) {
                    var1_4 = new at();
                    var3_10 = var2_6;
                    var3_11 = var3_10.z;
                    var6_13 = var1_4;
                    var1_4.b = var3_11;
                    var3_12 = this.c;
                    var6_13 = var1_4;
                    var1_4.a = var3_12;
                    az.a((at)var1_4);
                }
                v5 = this.c;
                var6_13 = v5;
                var6_13 = this.c;
                this.b.a(0, var2_6.h(), 9, v5.a, var6_13.b);
            }
            return false;
        }
        return true;
    }

    private boolean f(int n2, int n3) {
        return this.a(n2, n3, true);
    }

    public final void a(List list, short n2, int n3, int n4) {
        if (this.q) {
            if (this.O != null) {
                this.O.cancel();
            }
            if (this.N != null) {
                this.N.cancel();
            }
            return;
        }
        if ((this.L & 8) == 8) {
            return;
        }
        if ((this.L & 1) == 1) {
            this.N.cancel();
            this.O.cancel();
            this.d(0, 1);
            this.p.clear();
            if ((this.L & 1) == 1) {
                --this.L;
            }
        }
        this.L |= 1;
        for (int i2 = 0; i2 < list.size(); ++i2) {
            try {
                if ((this.f & 1) == 1 && n2 > 0) {
                    int n5 = n2;
                    z_0 z_02 = (z_0)list.get(i2);
                    ((z_0)list.get(i2)).d = n5;
                    n5 = n4;
                    z_02 = (z_0)list.get(i2);
                    ((z_0)list.get(i2)).e = n5;
                    n5 = n3;
                    z_02 = (z_0)list.get(i2);
                    ((z_0)list.get(i2)).f = n5;
                }
                this.p.put(list.get(i2));
                continue;
            }
            catch (Exception exception) {}
        }
        this.Y = true;
        this.P = true;
        this.M = new Date().getTime();
        this.N = new y_0(this);
        this.O = new ab(this);
        this.o.scheduleAtFixedRate((TimerTask)this.N, 50L, 50L);
        this.n.scheduleAtFixedRate((TimerTask)this.O, 0L, 1L);
        this.d(0, -1);
    }

    public final void k() {
        if (this.q) {
            if (this.O != null) {
                this.O.cancel();
            }
            if (this.N != null) {
                this.N.cancel();
            }
            return;
        }
        if ((this.L & 1) == 1) {
            this.N.cancel();
            this.O.cancel();
            this.d(0, 3);
            this.p.clear();
            if ((this.L & 1) == 1) {
                --this.L;
            }
            this.P = false;
        }
    }

    public final void a(int n2, int n3, List list) {
        if (this.q) {
            if (this.O != null) {
                this.O.cancel();
            }
            if (this.N != null) {
                this.N.cancel();
            }
            return;
        }
        if ((this.L & 1) == 1) {
            this.N.cancel();
            this.O.cancel();
            this.p.clear();
            if ((this.L & 1) == 1) {
                --this.L;
            }
            this.P = false;
        }
        this.a(n2, n3);
        if (list != null) {
            this.a(list, (short)0, 0, 0);
        }
    }

    public final void a(int n2, int n3, List list, long l2) {
        ao ao2 = new ao(this, 3, n2, n3, this.C, list);
        this.o.schedule((TimerTask)ao2, 0L);
    }

    public final void l() {
        if (this.q) {
            if (this.O != null) {
                this.O.cancel();
            }
            if (this.N != null) {
                this.N.cancel();
            }
            return;
        }
        if (this.L >= 4) {
            if ((this.L & 2) == 2) {
                this.L -= 2;
                this.U = true;
                return;
            }
        } else if (this.L == 2) {
            this.N.cancel();
            this.O.cancel();
            this.e(0, 3);
            this.L = 0;
            this.U = true;
            this.P = false;
        }
    }

    public final void a(long l2) {
        ao ao2 = new ao(this, 6, this.i, this.j, this.C, null);
        this.o.schedule((TimerTask)ao2, 0L);
    }

    public final void d(int n2, int n3) {
        while (true) {
            if (this.q) {
                if (this.O != null) {
                    this.O.cancel();
                }
                if (this.N != null) {
                    this.N.cancel();
                }
                return;
            }
            long l2 = new Date().getTime();
            if (l2 < this.M) {
                return;
            }
            z_0 z_02 = (z_0)this.p.peek();
            if (z_02 == null) {
                return;
            }
            Object object = z_02;
            if (((z_0)object).a < -1) {
                object = z_02;
                n2 = ((z_0)object).a + 1;
                object = z_02;
                z_02.a = n2;
                return;
            }
            object = z_02;
            if (((z_0)object).a <= 0) {
                this.N.cancel();
                this.O.cancel();
                this.p.clear();
                this.L = 0;
                this.P = false;
                return;
            }
            int n4 = 0;
            int n5 = 0;
            if ((this.f & 1) == 1) {
                int[] nArray = this.d.o();
                n4 = nArray[0];
                n5 = nArray[1] * 7 / 10;
                if (n5 == 0) {
                    this.N.cancel();
                    this.O.cancel();
                    this.p.clear();
                    if ((this.L & 1) == 1) {
                        --this.L;
                    }
                    this.P = false;
                    if (n3 != -1) {
                        object = z_02;
                        if (((z_0)object).d > 0) {
                            z_0 z_03 = z_02;
                            object = z_03;
                            z_0 z_04 = z_02;
                            object = z_04;
                            object = z_02;
                            r_0.a(z_03.d, z_04.f, -1, ((z_0)object).e, false);
                        }
                    }
                    object = this.d;
                    r_0.a(this.M, this.i, this.j, null, ((i)object).r, n4, 0);
                    return;
                }
            }
            object = z_02;
            int n6 = ((z_0)object).a;
            object = z_02;
            int n7 = ((z_0)object).b;
            int n8 = n6 - this.i;
            int n9 = n7 - this.j;
            if (this.Y) {
                if (n8 < 0 && Math.abs(n8) > Math.abs(n9)) {
                    this.d(1);
                } else if (n8 < 0 && n8 == n9) {
                    this.d(3);
                } else if (n8 < 0 && n8 == -n9) {
                    this.d(9);
                } else if (n8 > 0 && Math.abs(n8) > Math.abs(n9)) {
                    this.d(4);
                } else if (n8 > 0 && n8 == n9) {
                    this.d(12);
                } else if (n8 > 0 && n8 == -n9) {
                    this.d(6);
                } else if (n9 < 0) {
                    this.d(2);
                } else {
                    this.d(8);
                }
                this.Y = false;
            }
            if ((this.f & 1) == 1 && !this.f(n6, n7)) {
                this.p.clear();
                if (n3 != -1) {
                    object = z_02;
                    if (((z_0)object).d > 0) {
                        z_0 z_05 = z_02;
                        object = z_05;
                        z_0 z_06 = z_02;
                        object = z_06;
                        object = z_02;
                        r_0.a(z_05.d, z_06.f, -1, ((z_0)object).e, false);
                    }
                    object = this.d;
                    r_0.a(this.M, this.i, this.j, null, ((i)object).r, n4, 0);
                }
                if ((this.L & 1) == 1) {
                    --this.L;
                }
                this.N.cancel();
                this.O.cancel();
                this.P = false;
                return;
            }
            if (n2 <= 0) {
                object = z_02;
                if (((z_0)object).c <= 0) {
                    n2 = (int)(l2 - this.M) * n5 / 1000;
                } else {
                    object = z_02;
                    n2 = (int)(l2 - this.M) * ((z_0)object).c / 1000;
                }
            }
            this.M = l2;
            int n10 = (int)Math.ceil(Math.sqrt(Math.pow(n8, 2.0) + Math.pow(n9, 2.0)));
            if (n2 == n10) {
                this.a(n6, n7);
                this.p.poll();
                this.Y = false;
                if ((this.f & 1) == 1 && n3 != 1) {
                    if (n3 != -1) {
                        object = z_02;
                        if (((z_0)object).d > 0) {
                            z_0 z_07 = z_02;
                            object = z_07;
                            z_0 z_08 = z_02;
                            object = z_08;
                            object = z_02;
                            r_0.a(z_07.d, z_08.f, -1, ((z_0)object).e, false);
                        }
                    }
                    if (n3 <= 0) {
                        object = this.d;
                        r_0.a(this.M, n6, n7, this.p.toArray(), ((i)object).r, n4, n5);
                    } else if (n3 == 2) {
                        object = this.d;
                        r_0.a(this.M, n6, n7, null, ((i)object).r, n4, n5);
                    } else {
                        object = this.d;
                        r_0.a(this.M, n6, n7, null, ((i)object).r, n4, 0);
                    }
                }
                if (this.p.size() != 0) break;
                if ((this.L & 1) == 1) {
                    --this.L;
                }
                this.N.cancel();
                this.O.cancel();
                this.P = false;
                return;
            }
            if (n2 < n10) {
                int n11 = this.i + (n6 - this.i) * n2 / n10;
                n2 = this.j + (n7 - this.j) * n2 / n10;
                this.a(n11, n2);
                if ((this.f & 1) == 1 && n3 != 1) {
                    if (n3 != -1) {
                        object = z_02;
                        if (((z_0)object).d > 0) {
                            z_0 z_09 = z_02;
                            object = z_09;
                            z_0 z_010 = z_02;
                            object = z_010;
                            object = z_02;
                            r_0.a(z_09.d, z_010.f, -1, ((z_0)object).e, false);
                        }
                    }
                    if (n3 <= 0) {
                        object = this.d;
                        r_0.a(this.M, n11, n2, this.p.toArray(), ((i)object).r, n4, n5);
                        break;
                    }
                    if (n3 == 2) {
                        object = this.d;
                        r_0.a(this.M, n11, n2, null, ((i)object).r, n4, n5);
                        break;
                    }
                    object = this.d;
                    r_0.a(this.M, n11, n2, null, ((i)object).r, n4, 0);
                }
                return;
            }
            this.a(n6, n7);
            this.p.poll();
            if (this.p.size() == 0) {
                if ((this.f & 1) == 1 && n3 != 1) {
                    if (n3 != -1) {
                        object = z_02;
                        if (((z_0)object).d > 0) {
                            z_0 z_011 = z_02;
                            object = z_011;
                            z_0 z_012 = z_02;
                            object = z_012;
                            object = z_02;
                            r_0.a(z_011.d, z_012.f, -1, ((z_0)object).e, false);
                        }
                    }
                    if (n3 == 2) {
                        object = this.d;
                        r_0.a(this.M, n6, n7, null, ((i)object).r, n4, n5);
                    } else {
                        object = this.d;
                        r_0.a(this.M, n6, n7, null, ((i)object).r, n4, 0);
                    }
                }
                if ((this.L & 1) == 1) {
                    --this.L;
                }
                this.N.cancel();
                this.O.cancel();
                this.P = false;
                return;
            }
            this.Y = false;
            n2 -= n10;
        }
    }

    public final void e(int n2, int n3) {
        while (true) {
            if (this.q) {
                if (this.O != null) {
                    this.O.cancel();
                }
                if (this.N != null) {
                    this.N.cancel();
                }
                return;
            }
            long l2 = new Date().getTime();
            int n4 = (int)(l2 - this.M);
            if (n4 < 0) {
                return;
            }
            int n5 = 0;
            int n6 = 0;
            if ((this.f & 1) == 1) {
                int[] nArray = this.d.o();
                n5 = nArray[0];
                n6 = nArray[1];
                if (n6 == 0) {
                    if (n3 == 0 || n3 == 2) {
                        i i2 = this.d;
                        r_0.a(l2, this.i, this.j, 0, i2.r, n5, 0);
                    } else if (n3 == 3) {
                        i i3 = this.d;
                        r_0.a(l2, this.i, this.j, -1, i3.r, n5, 0);
                    }
                    this.P = false;
                    this.M = l2;
                    return;
                }
            }
            int n7 = this.i;
            int n8 = this.j;
            if (this.D == 1) {
                n7 = (this.i - 1) / 1000 * 1000;
            } else if (this.D == 2) {
                n8 = (this.j - 1) / 1000 * 1000;
            } else if (this.D == 4) {
                n7 = (this.i + 1000) / 1000 * 1000;
            } else if (this.D == 8) {
                n8 = (this.j + 1000) / 1000 * 1000;
            } else {
                if (this.D == 3) {
                    n7 = (this.i - 1) / 1000 * 1000;
                    n8 = (this.j - 1) / 1000 * 1000;
                } else if (this.D == 9) {
                    n7 = (this.i - 1) / 1000 * 1000;
                    n8 = (this.j / 1000 + 1) * 1000;
                } else if (this.D == 12) {
                    n7 = (this.i / 1000 + 1) * 1000;
                    n8 = (this.j / 1000 + 1) * 1000;
                } else {
                    n7 = (this.i / 1000 + 1) * 1000;
                    n8 = (this.j - 1) / 1000 * 1000;
                }
                if (!this.f(n7, n8)) {
                    if (this.a(n7, this.j, false) && this.a(this.i, n8, false) || !this.a(n7, this.j, false) && !this.a(this.i, n8, false)) {
                        if (n3 == 0 || n3 == 2) {
                            i i4 = this.d;
                            r_0.a(l2, this.i, this.j, 0, i4.r, n5, 0);
                        } else if (n3 == 3) {
                            i i5 = this.d;
                            r_0.a(l2, this.i, this.j, -1, i5.r, n5, 0);
                        }
                        this.P = false;
                        this.M = l2;
                        return;
                    }
                    if (this.a(n7, this.j, false)) {
                        n8 = this.j;
                    } else {
                        n7 = this.i;
                    }
                }
            }
            if (!this.f(n7, n8)) {
                if (n3 == 0 || n3 == 2) {
                    i i6 = this.d;
                    r_0.a(l2, this.i, this.j, 0, i6.r, n5, 0);
                } else if (n3 == 3) {
                    i i7 = this.d;
                    r_0.a(l2, this.i, this.j, -1, i7.r, n5, 0);
                }
                this.P = false;
                this.M = l2;
                return;
            }
            this.P = true;
            if (n2 <= 0) {
                n2 = n4 * n6 / 1000;
            }
            n4 = n7 - this.i;
            int n9 = n8 - this.j;
            if (n2 == (n4 = (int)Math.ceil(Math.sqrt(Math.pow(n4, 2.0) + Math.pow(n9, 2.0))))) {
                this.M = l2;
                if (n3 <= 0) {
                    i i8 = this.d;
                    r_0.a(l2, n7, n8, this.D, i8.r, n5, n6);
                } else if (n3 == 2) {
                    i i9 = this.d;
                    r_0.a(l2, n7, n8, 0, i9.r, n5, 0);
                } else if (n3 == 3) {
                    i i10 = this.d;
                    r_0.a(l2, n7, n8, -1, i10.r, n5, 0);
                }
                this.a(n7, n8);
                return;
            }
            if (n2 < n4) {
                this.M = l2;
                n7 = this.i + (n7 - this.i) * n2 / n4;
                n2 = this.j + (n8 - this.j) * n2 / n4;
                if (n3 <= 0) {
                    i i11 = this.d;
                    r_0.a(l2, n7, n2, this.D, i11.r, n5, n6);
                } else if (n3 == 2) {
                    i i12 = this.d;
                    r_0.a(l2, n7, n2, 0, i12.r, n5, 0);
                } else if (n3 == 3) {
                    i i13 = this.d;
                    r_0.a(l2, n7, n2, -1, i13.r, n5, 0);
                }
                this.a(n7, n2);
                return;
            }
            this.a(n7, n8);
            if (n3 == 3) {
                i i14 = this.d;
                r_0.a(l2, n7, n8, -1, i14.r, n5, 0);
                return;
            }
            n2 -= n4;
        }
    }

    @Override
    public final void e() {
        this.p();
        this.q = true;
        super.e();
    }

    public final void m() {
        Object object;
        if (this.g <= 20 && (object = this.d.s(0)) != null) {
            Object object2 = this.d;
            object2 = (p_0)((HashMap)((i)object2).k.get((this.j + 500) / 1000)).get((this.i + 500) / 1000);
            Object object3 = this.d.r(((p_0)object2).a);
            am_0 am_02 = object;
            object2 = am_02;
            object2 = object3;
            int[] nArray = (int[])am_02.a.get(((an_0)object2).a);
            object = nArray;
            if (nArray != null) {
                object3 = new at();
                Object object4 = object[(int)((double)(((Object)object).length - 1) * this.E.nextDouble()) + 1];
                object2 = object3;
                ((at)object3).b = (int)object4;
                ah_0 ah_02 = this.c;
                object2 = object3;
                ((at)object3).a = ah_02;
                az.a((at)object3);
            }
        }
    }

    public final void n() {
        if (this.e == this.d.n && !this.d.m) {
            this.d();
            this.d.l = false;
            this.d.n = 0;
        }
        this.o.schedule((TimerTask)new an(this), 1300L);
    }

    public final void e(int n2) {
        Object object;
        if (n2 <= 0) {
            this.p();
        } else if ((this.f & 8) == 0 && this.r <= 0) {
            this.p();
            object = this.d;
            p_0 p_02 = (p_0)((HashMap)((i)object).k.get((this.j + 500) / 1000)).get((this.i + 500) / 1000);
            this.a(p_02);
        }
        if (this.r > 0 && n2 <= 0) {
            if ((this.f & 1) == 1) {
                for (int i2 = 0; i2 < this.d.s.size(); ++i2) {
                    int n3 = 0;
                    object = (ah)this.d.s.get(i2);
                    ((ah)this.d.s.get(i2)).b = n3;
                }
            }
        } else if (this.r <= 0 && n2 > 0 && (this.f & 1) == 1) {
            this.d.b();
        }
        this.r = n2;
    }

    @Override
    public final String h() {
        i i2 = this.d;
        int n2 = i2.o;
        String string = "";
        if ((n2 & 4) == 4 && this.g <= 16) {
            string = (String)m.get((this.g - 1) / 2);
        }
        if (this.g <= 20) {
            if ((this.w & 4) == 4) {
                string = string + Trans.b("\u9ed1\u540d");
            } else if ((this.w & 8) == 8) {
                string = string + Trans.b("\u7ea2\u540d");
            } else if ((this.w & 0x10) == 16) {
                string = string + Trans.b("\u9ec4\u540d");
            }
        }
        string = string + this.h;
        if (this.r <= 0) {
            String string2 = this.g <= 7000 ? (this.r == 0 ? Trans.b("\u5c38\u4f53") : (this.r == -1 ? Trans.b("\u5e72\u5c38") : (this.r == -2 ? Trans.b("\u8150\u5c38") : Trans.b("\u67af\u9aa8")))) : Trans.b("\u788e\u5c51");
            string = (n2 & 0x20) == 0 ? Trans.a("corpse1").replace("{corpse}", string2).replace("{name}", string) : Trans.a("corpse2").replace("{corpse}", string2).replace("{name}", string);
        } else if (this.A != -1) {
            if ((n2 & 0x18) == 8) {
                string = string + (this.r == this.s ? "" : (this.r * 10 > this.s << 3 ? Trans.b("\u8f7b\u4f24") : (this.r * 10 > this.s * 6 ? Trans.b("\u6d41\u8840") : (this.r * 10 >= this.s << 2 ? Trans.b("\u4f24\u6b8b") : (this.r * 10 >= this.s << 1 ? Trans.b("\u5410\u8840") : Trans.b("\u91cd\u4f24"))))));
            } else if ((n2 & 0x18) == 16) {
                string = string + Trans.e(this.r + "\u8840\u91cf");
            } else if ((n2 & 0x18) == 24) {
                string = string + Trans.e(this.r * 100 / this.s + "\u8840\u7387");
            }
        }
        return string;
    }

    private void a(p_0 p_02) {
        p_0 p_03 = p_02;
        p_03.e.add(this);
        this.K = p_02;
    }

    private void p() {
        if (this.K != null) {
            p_0 p_02 = this.K;
            p_02.e.remove(this);
            this.K = null;
        }
    }

    static {
        m.put(0, Trans.b("\u6218\u58eb"));
        m.put(1, Trans.b("\u517d\u4eba"));
        m.put(2, Trans.b("\u523a\u5ba2"));
        m.put(3, Trans.b("\u730e\u4eba"));
        m.put(4, Trans.b("\u6cd5\u5e08"));
        m.put(5, Trans.b("\u7cbe\u7075"));
        m.put(6, Trans.b("\u7267\u5e08"));
        m.put(7, Trans.b("\u5deb\u5e08"));
        V = Integer.MIN_VALUE;
    }
}

