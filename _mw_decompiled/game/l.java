/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.aa;
import game.ab;
import game.aj_0;
import game.al_0;
import game.am;
import game.ar;
import game.as_0;
import game.at;
import game.az;
import game.e;
import game.h_0;
import game.i;
import game.y_0;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashMap;
import java.util.TimerTask;
import java.util.TreeMap;

public final class l
extends TimerTask {
    private az a = az.a();
    private i b;
    private am c;
    private int d;
    private int e;
    private short f;
    private short g;
    private short h;
    private short i;
    private short j;
    private short k;
    private int l;
    private int m;
    private int n;
    private int o;
    private int p;
    private ArrayList q;
    private HashMap r;
    private e s;
    private int t = 0;
    private int u = 0;
    private int v = 30000;
    private int w = 0;
    private long x = new Date().getTime();

    public l(i object, am am2, int n2, int n3, int n4, short s2, int n5, int n6, int n7, int n8, short s3, short s4, short s5, short s6, short s7, ArrayList arrayList, HashMap hashMap, e e2) {
        this.b = object;
        this.c = am2;
        this.d = n2;
        this.e = n3;
        this.l = n4;
        this.f = s2;
        this.m = n5;
        this.n = n6;
        this.o = n7;
        this.p = n8;
        this.g = s3;
        this.i = s4;
        this.j = s5;
        this.k = s6;
        this.h = s7;
        this.q = arrayList;
        this.r = hashMap;
        this.s = e2;
        if (arrayList == null || arrayList.size() == 0) {
            this.t = 2;
        }
        if (e2 == null) {
            this.u = 1;
            return;
        }
        Object object2 = e2;
        for (am am3 : ((e)object2).a.keySet()) {
            object2 = am3;
            am am4 = am2;
            object2 = am4;
            am am5 = am3;
            object2 = am5;
            object2 = am2;
            n2 = (int)Math.sqrt(Math.pow(am3.i - am4.i, 2.0) + Math.pow(am5.j - ((h_0)object2).j, 2.0));
            if (n2 >= this.v) continue;
            this.v = n2;
        }
        if (this.v < n8 / 4) {
            this.v = n8 / 4;
        }
    }

    /*
     * Unable to fully structure code
     */
    @Override
    public final void run() {
        block94: {
            block95: {
                block91: {
                    block88: {
                        if (this.w++ == 0) {
                            var7_1 = this.c;
                            if (var7_1.q) {
                                if (var7_1.O != null) {
                                    var7_1.O.cancel();
                                }
                                if (var7_1.N != null) {
                                    var7_1.N.cancel();
                                }
                            } else if (var7_1.L >= 8) {
                                ++var7_1.T;
                            } else if (var7_1.L >= 4) {
                                if ((var7_1.L & 1) == 1) {
                                    var7_1.N.cancel();
                                    var7_1.O.cancel();
                                    var7_1.d(0, 3);
                                    var7_1.p.clear();
                                    if ((var7_1.L & 1) == 1) {
                                        --var7_1.L;
                                    }
                                }
                                var7_1.L += 8;
                            } else {
                                if (var7_1.L == 1) {
                                    var7_1.N.cancel();
                                    var7_1.O.cancel();
                                    var7_1.d(0, 3);
                                    var7_1.p.clear();
                                    var7_1.L = 0;
                                } else if (var7_1.L == 2) {
                                    var7_1.N.cancel();
                                    var7_1.O.cancel();
                                    var7_1.e(0, 3);
                                }
                                var7_1.L += 8;
                            }
                            this.b.a.schedule((TimerTask)new ar(this.b, this.c, this.d, this.m, this.n, this.o, this.p, this.g, this.i, this.j, this.k, this.h, this.r), this.l, 25L);
                            return;
                        }
                        var1_8 = new Date().getTime();
                        if (this.w == 2 && this.f > 0) {
                            var3_11 = new at();
                            var9_14 = this.f;
                            var10_18 = var3_11;
                            var3_11.b = var9_14;
                            var10_18 = this.c;
                            var9_15 = var10_18.c;
                            var10_18 = var3_11;
                            var3_11.a = var9_15;
                            az.a((at)var3_11);
                        }
                        if (this.w == 10) {
                            var7_2 = this.c;
                            if (var7_2.q) {
                                if (var7_2.O != null) {
                                    var7_2.O.cancel();
                                }
                                if (var7_2.N != null) {
                                    var7_2.N.cancel();
                                }
                            } else if (var7_2.L >= 8) {
                                if (var7_2.T > 0) {
                                    --var7_2.T;
                                } else {
                                    var7_2.L -= 8;
                                    if (var7_2.L == 2) {
                                        var7_2.d(var7_2.D);
                                        var7_2.M = new Date().getTime();
                                        var7_2.N = new y_0((am)var7_2);
                                        var7_2.O = new ab((am)var7_2);
                                        var7_2.o.scheduleAtFixedRate((TimerTask)var7_2.N, 50L, 50L);
                                        var7_2.n.scheduleAtFixedRate((TimerTask)var7_2.O, 0L, 1L);
                                        var7_2.e(0, -1);
                                    }
                                }
                            }
                        }
                        if (this.t != 0 || var1_8 - this.x < (long)this.l) break block88;
                        for (var3_12 = this.q.size() - 1; var3_12 >= 0; --var3_12) {
                            block90: {
                                block89: {
                                    v0 = this.b;
                                    var10_18 = v0;
                                    var10_18 = (aa)this.q.get(var3_12);
                                    var4_19 = (h_0)v0.h.get(var10_18.a);
                                    if (var4_19 == null) break block89;
                                    var10_18 = var4_19;
                                    if (var10_18.g < 8192) break block90;
                                }
                                this.q.remove(var3_12);
                                continue;
                            }
                            var10_18 = var4_19;
                            var13_24 = var10_18.i;
                            var7_2 = (aa)this.q.get(var3_12);
                            ((aa)this.q.get(var3_12)).f = var13_24;
                            var10_18 = var4_19;
                            var13_24 = var10_18.j;
                            var7_2 = (aa)this.q.get(var3_12);
                            ((aa)this.q.get(var3_12)).g = var13_24;
                            var13_23 = var1_8;
                            var7_2 = (aa)this.q.get(var3_12);
                            ((aa)this.q.get(var3_12)).h = var13_23;
                        }
                        this.t = this.q.size() == 0 ? 2 : 1;
                    }
                    if (this.t != 1 || this.q.size() <= 0) break block91;
                    for (var3_13 = this.q.size() - 1; var3_13 >= 0; --var3_13) {
                        block93: {
                            block92: {
                                v1 = this.b;
                                var10_18 = v1;
                                var10_18 = (aa)this.q.get(var3_13);
                                var4_19 = (h_0)v1.h.get(var10_18.a);
                                if (var4_19 == null) break block92;
                                var10_18 = var4_19;
                                if (var10_18.g < 8192) break block93;
                            }
                            this.q.remove(var3_13);
                            continue;
                        }
                        var5_25 = (am)var4_19;
                        var10_18 = var5_25;
                        if ((var5_25.f & 1) == 1) {
                            v2 = (aa)this.q.get(var3_13);
                            var10_18 = v2;
                            var10_18 = this.b;
                            if (v2.e <= var10_18.r) {
                                this.q.remove(var3_13);
                                continue;
                            }
                        }
                        v3 = (aa)this.q.get(var3_13);
                        var10_18 = v3;
                        var10_18 = (aa)this.q.get(var3_13);
                        if (v3.h + (long)var10_18.d >= var1_8) {
                            v4 = (aa)this.q.get(var3_13);
                            var10_18 = v4;
                            var10_18 = (aa)this.q.get(var3_13);
                            var5_25.a(v4.b, var10_18.c, null);
                            var10_18 = var5_25;
                            if ((var10_18.f & 1) == 1) {
                                var10_18 = (aa)this.q.get(var3_13);
                                this.b.c(var10_18.e);
                            }
                            this.q.remove(var3_13);
                            continue;
                        }
                        v5 = (aa)this.q.get(var3_13);
                        var10_18 = v5;
                        v6 = (aa)this.q.get(var3_13);
                        var10_18 = v6;
                        var7_3 = (aa)this.q.get(var3_13);
                        v7 = (aa)this.q.get(var3_13);
                        var10_18 = v7;
                        var10_18 = (aa)this.q.get(var3_13);
                        var6_26 = (int)((long)v5.b + (long)(v6.b - var7_3.f) * (var1_8 - v7.h) / (long)var10_18.d);
                        v8 = (aa)this.q.get(var3_13);
                        var10_18 = v8;
                        v9 = (aa)this.q.get(var3_13);
                        var10_18 = v9;
                        var7_3 = (aa)this.q.get(var3_13);
                        v10 = (aa)this.q.get(var3_13);
                        var10_18 = v10;
                        var10_18 = (aa)this.q.get(var3_13);
                        var7_4 = (int)((long)v8.c + (long)(v9.c - var7_3.g) * (var1_8 - v10.h) / (long)var10_18.d);
                        var5_25.a(var6_26, var7_4, null);
                    }
                    if (this.q.size() == 0) {
                        this.t = 2;
                    }
                }
                if (this.u != 0 || (this.o > 0 || var1_8 - this.x < (long)this.l) && (this.o <= 0 || var1_8 - this.x < (long)(this.l + this.v * 1000 / this.o))) break block94;
                var10_18 = this.s;
                var3_11 = var10_18.a;
                if (var3_11 == null || var3_11.size() <= 0) break block95;
                var4_19 = new TreeMap<K, V>();
                block2: for (am var6_27 : var3_11.keySet()) {
                    v11 = this.c;
                    var10_18 = v11;
                    v12 = var6_27;
                    var10_18 = v12;
                    v13 = var6_27;
                    var10_18 = v13;
                    var10_18 = this.c;
                    var7_5 = Math.sqrt(Math.pow(v11.i - v12.i, 2.0) + Math.pow(v13.j - var10_18.j, 2.0));
                    while (true) {
                        if (!var4_19.containsKey(var7_5)) {
                            var4_19.put(var7_5, var6_27);
                            continue block2;
                        }
                        var7_5 += 1.0E-4;
                    }
                }
                var5_25 = var4_19.values().iterator();
                while (var5_25.hasNext()) {
                    block99: {
                        block98: {
                            block97: {
                                block96: {
                                    var6_28 = (am)var5_25.next();
                                    var7_6 = (int[])var3_11.get(var6_28);
                                    if ((var7_6[1] & 7) != 1) continue;
                                    var10_18 = this.c;
                                    if (var10_18.g == 1) break block96;
                                    var10_18 = this.c;
                                    if (var10_18.g != 2) break block97;
                                }
                                var10_18 = this.c;
                                if ((var10_18.f & 1) == 1) continue;
                            }
                            var10_18 = var6_28;
                            if (var10_18.g == 3) break block98;
                            var10_18 = var6_28;
                            if (var10_18.g != 4) break block99;
                        }
                        var10_18 = var6_28;
                        if ((var10_18.f & 1) == 1) continue;
                    }
                    var5_25.remove();
                }
                if (var4_19.size() <= 0) break block95;
                var6_29 = new aj_0[var4_19.size()];
                var7_7 = 0;
                for (am var8_31 : var4_19.values()) {
                    block103: {
                        block102: {
                            block101: {
                                block100: {
                                    var10_18 = var8_31;
                                    if (((var8_31.f & 1) == 0 || var8_31 == this.c) && (this.b.o & 64) == 0) break block100;
                                    var10_18 = var8_31;
                                    if ((var10_18.f & 1) != 1 || var8_31 == this.c || (this.b.o & 128) != 0) break block101;
                                }
                                var10_18 = this.c;
                                if ((var10_18.f & 1) != 1 || var8_31 == this.c || (this.b.o & 64) != 0 || ((var1_9 = (int[])var3_11.get(var8_31))[1] & 7) != 5 || (this.b.o & 32768) <= 0) continue;
                                if (al_0.b("BAO_JI") > 0) {
                                    az.a(al_0.b("BAO_JI"));
                                    continue;
                                }
                                az.a(1262);
                                continue;
                            }
                            var1_10 = new aj_0();
                            var10_18 = var8_31;
                            var9_16 = (var10_18.f & 1) == 1 && var8_31 != this.c ? 1 : 0;
                            var10_18 = var1_10;
                            var1_10.a = var9_16;
                            if (var4_19.size() <= 1) ** GOTO lbl-1000
                            var10_18 = var8_31;
                            if ((var10_18.f & 1) == 0) {
                                var9_16 = var7_7 < var4_19.size() - 1 ? 8 : 7;
                                var10_18 = var1_10;
                                var1_10.b = var9_16;
                            } else lbl-1000:
                            // 2 sources

                            {
                                var9_16 = 9;
                                var10_18 = var1_10;
                                var1_10.b = var9_16;
                            }
                            var10_18 = var8_31;
                            var10_18 = var10_18.c;
                            var9_17 = var10_18.a;
                            var10_18 = var1_10;
                            var1_10.c = var9_17;
                            var10_18 = var8_31;
                            var10_18 = var10_18.c;
                            var9_17 = var10_18.b;
                            var10_18 = var1_10;
                            var1_10.d = var9_17;
                            var2_30 = (int[])var3_11.get(var8_31);
                            var9_15 = "";
                            if ((var2_30[1] & 7) != 1) break block102;
                            var10_18 = var8_31;
                            if ((var10_18.f & 1) != 1) ** GOTO lbl-1000
                            var10_18 = var8_31;
                            if (var10_18.g == 3) ** GOTO lbl-1000
                            var10_18 = var8_31;
                            if (var10_18.g == 4) lbl-1000:
                            // 2 sources

                            {
                                var9_15 = Trans.b("\u95ea\u5f00\u653b\u51fb");
                            } else lbl-1000:
                            // 2 sources

                            {
                                var9_15 = Trans.b("\u95ea");
                            }
                            break block103;
                        }
                        if ((var2_30[1] & 7) == 4) {
                            var9_15 = Trans.b("\u7834");
                        } else if ((var2_30[1] & 7) == 5) {
                            var9_15 = Trans.b("\u66b4");
                            var10_18 = this.c;
                            if ((var10_18.f & 1) == 1 && var8_31 != this.c && (this.b.o & 32768) > 0) {
                                if (al_0.b("BAO_JI") > 0) {
                                    az.a(al_0.b("BAO_JI"));
                                } else {
                                    az.a(1262);
                                }
                            }
                        } else if ((var2_30[1] & 7) == 6) {
                            var10_18 = var8_31;
                            if ((var10_18.f & 1) == 1 && var8_31 != this.c) {
                                var9_15 = Trans.b("\u7597");
                            }
                        }
                    }
                    if (var2_30.length > 2 && var2_30[2] > 0) {
                        var9_15 = (String)var9_15 + var2_30[2];
                    }
                    if ((var2_30[1] & 8) == 8) {
                        var9_15 = (String)var9_15 + "dot";
                    } else if ((var2_30[1] & 16) == 16) {
                        var9_15 = (String)var9_15 + "hot";
                    }
                    if (var9_15.equals("")) continue;
                    var10_18 = var1_10;
                    var1_10.e = var9_15;
                    var6_29[var7_7++] = var1_10;
                }
                if (var7_7 > 0) {
                    as_0.a().a(var6_29);
                }
            }
            var10_18 = this.s;
            if (var10_18.b != null) {
                var10_18 = this.s;
                if (var10_18.b.size() > 0) {
                    var4_20 = 0;
                    while (true) {
                        var10_18 = this.s;
                        if (var4_20 >= var10_18.b.size()) break;
                        if ((this.b.o & 4096) == 0) {
                            var10_18 = this.s;
                            as_0.a().a((String)var10_18.b.get(var4_20), 0);
                        } else {
                            var10_18 = this.s;
                            as_0.a().a(1, (String)var10_18.b.get(var4_20), 0);
                        }
                        var10_18 = this.s;
                        this.b.t.a((String)var10_18.b.get(var4_20));
                        ++var4_20;
                    }
                }
            }
            var10_18 = this.s;
            if (var10_18.c != null) {
                var10_18 = this.s;
                if (var10_18.c.size() > 0) {
                    if ((this.b.o & 4096) == 0) {
                        var4_21 = 0;
                        while (true) {
                            var10_18 = this.s;
                            if (var4_21 < var10_18.c.size()) {
                                var10_18 = this.s;
                                as_0.a().a((String)var10_18.c.get(var4_21), 0);
                                var10_18 = this.s;
                                this.b.t.a((String)var10_18.c.get(var4_21));
                                ++var4_21;
                                continue;
                            }
                            break;
                        }
                    } else {
                        var4_22 = 0;
                        while (true) {
                            var10_18 = this.s;
                            if (var4_22 >= var10_18.c.size()) break;
                            var10_18 = this.s;
                            as_0.a().a(1, (String)var10_18.c.get(var4_22), 0);
                            var10_18 = this.s;
                            this.b.t.a((String)var10_18.c.get(var4_22));
                            ++var4_22;
                        }
                    }
                }
            }
            this.b.C.remove(this.e);
            this.u = 1;
        }
        if (this.w >= 10 && this.t == 2 && this.u == 1) {
            this.cancel();
        }
    }
}

