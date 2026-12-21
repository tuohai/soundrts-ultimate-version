/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.ah_0;
import game.am;
import game.at;
import game.az;
import game.h_0;
import game.i;
import game.z_0;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.TimerTask;
import java.util.TreeMap;

public final class ar
extends TimerTask {
    private az a = az.a();
    private i b;
    private am c;
    private int d;
    private int e;
    private int f;
    private short g;
    private short h;
    private short i;
    private short j;
    private short k;
    private int l;
    private int m;
    private int n;
    private int o;
    private HashMap p;
    private long q = 0L;
    private int r = 0;
    private am s = null;
    private am t = null;
    private am u = null;
    private am v = null;
    private HashMap w = new HashMap();
    private TreeMap x = new TreeMap();

    public ar(i iterator, am object, int n2, int n3, int n4, int n5, int n6, short s2, short s3, short s4, short s5, short s6, HashMap hashMap) {
        this.b = iterator;
        this.c = object;
        this.d = n2;
        iterator = object;
        this.e = ((h_0)((Object)iterator)).i;
        iterator = object;
        this.f = ((h_0)((Object)iterator)).j;
        this.l = n3;
        this.m = n4;
        this.n = n5;
        this.o = n6;
        this.g = s2;
        this.i = s3;
        this.j = s4;
        this.k = s5;
        this.h = s6;
        this.p = hashMap;
        iterator = hashMap.values().iterator();
        while (iterator.hasNext()) {
            object = (int[])iterator.next();
            if (n3 == -1) {
                object[0] = 2;
                continue;
            }
            if (n3 == 0) {
                object[0] = true;
                continue;
            }
            object[0] = false;
        }
    }

    @Override
    public final void run() {
        ArrayList<Object> arrayList7;
        Object object;
        int n2;
        Object object2;
        if (this.r++ == 0) {
            this.q = new Date().getTime();
            if (this.l == 0 || this.p == null || this.p.size() == 0) {
                this.s = new am(this.e, this.f, 48);
                if (this.g > 0) {
                    if (this.h > 0) {
                        this.s.c(this.g, this.h);
                    } else {
                        this.s.a(this.g);
                    }
                } else {
                    this.s.a(this.h);
                }
                if (this.m == 1 || this.m == 2 || this.m == 3 || this.m == 4 || this.m == 6 || this.m == 8 || this.m == 9 || this.m == 12) {
                    if (this.i <= 0) {
                        int n3 = this.e;
                        int n4 = this.f;
                        if (this.m == 1) {
                            n3 -= this.o;
                        } else if (this.m == 2) {
                            n4 -= this.o;
                        } else if (this.m == 4) {
                            n3 += this.o;
                        } else if (this.m == 8) {
                            n4 += this.o;
                        } else if (this.m == 3) {
                            n3 -= this.o * 71 / 100;
                            n4 -= this.o * 71 / 100;
                        } else if (this.m == 6) {
                            n3 += this.o * 71 / 100;
                            n4 -= this.o * 71 / 100;
                        } else if (this.m == 12) {
                            n3 += this.o * 71 / 100;
                            n4 += this.o * 71 / 100;
                        } else {
                            n3 -= this.o * 71 / 100;
                            n4 += this.o * 71 / 100;
                        }
                        if (n3 < 100) {
                            n3 = 100;
                        }
                        if (n4 < 100) {
                            n4 = 100;
                        }
                        object2 = new z_0();
                        n2 = n3;
                        object = object2;
                        ((z_0)object2).a = n2;
                        n2 = n4;
                        object = object2;
                        ((z_0)object2).b = n2;
                        n2 = this.n;
                        object = object2;
                        ((z_0)object2).c = n2;
                        arrayList7 = new ArrayList<Object>();
                        arrayList7.add(object2);
                        this.s.a(arrayList7, (short)0, 0, 0);
                    } else {
                        int n5 = this.e;
                        int n6 = this.f;
                        if (this.m == 1) {
                            n5 -= this.o * 299 / 200;
                        } else if (this.m == 2) {
                            n5 -= this.o * 71 / 100;
                            n6 -= this.o * 71 / 100;
                        } else if (this.m == 4) {
                            n5 += this.o / 2;
                        } else if (this.m == 8) {
                            n5 -= this.o * 71 / 100;
                            n6 += this.o * 71 / 100;
                        } else if (this.m == 3) {
                            n5 -= this.o * 121 / 100;
                            n6 -= this.o * 71 / 100;
                        } else if (this.m == 6) {
                            n5 += this.o * 21 / 100;
                            n6 -= this.o * 71 / 100;
                        } else if (this.m == 12) {
                            n5 += this.o * 21 / 100;
                            n6 += this.o * 71 / 100;
                        } else {
                            n5 -= this.o * 121 / 100;
                            n6 += this.o * 71 / 100;
                        }
                        if (n5 < 100) {
                            n5 = 100;
                        }
                        if (n6 < 100) {
                            n6 = 100;
                        }
                        object2 = new z_0();
                        n2 = n5;
                        object = object2;
                        ((z_0)object2).a = n2;
                        n2 = n6;
                        object = object2;
                        ((z_0)object2).b = n2;
                        n2 = this.n;
                        object = object2;
                        ((z_0)object2).c = n2;
                        ArrayList<Object> arrayList2 = new ArrayList<Object>();
                        arrayList2.add(object2);
                        this.s.a(arrayList2, (short)0, 0, 0);
                        this.t = new am(this.e, this.f, 48);
                        if (this.i > 0) {
                            if (this.h > 0) {
                                this.t.c(this.i, this.h);
                            } else {
                                this.t.a(this.i);
                            }
                        } else {
                            this.t.a(this.h);
                        }
                        n5 = this.e;
                        n6 = this.f;
                        if (this.m == 1) {
                            n5 -= this.o / 2;
                        } else if (this.m == 2) {
                            n5 += this.o * 71 / 100;
                            n6 -= this.o * 71 / 100;
                        } else if (this.m == 4) {
                            n5 += this.o * 299 / 200;
                        } else if (this.m == 8) {
                            n5 += this.o * 71 / 100;
                            n6 += this.o * 71 / 100;
                        } else if (this.m == 3) {
                            n5 -= this.o * 21 / 100;
                            n6 -= this.o * 71 / 100;
                        } else if (this.m == 6) {
                            n5 += this.o * 121 / 100;
                            n6 -= this.o * 71 / 100;
                        } else if (this.m == 12) {
                            n5 += this.o * 121 / 100;
                            n6 += this.o * 71 / 100;
                        } else {
                            n5 -= this.o * 21 / 100;
                            n6 += this.o * 71 / 100;
                        }
                        if (n5 < 100) {
                            n5 = 100;
                        }
                        if (n6 < 100) {
                            n6 = 100;
                        }
                        object2 = new z_0();
                        n2 = n5;
                        object = object2;
                        ((z_0)object2).a = n2;
                        n2 = n6;
                        object = object2;
                        ((z_0)object2).b = n2;
                        n2 = this.n;
                        object = object2;
                        ((z_0)object2).c = n2;
                        arrayList2 = new ArrayList<Object>();
                        arrayList2.add(object2);
                        this.t.a(arrayList2, (short)0, 0, 0);
                    }
                } else if (this.i > 0) {
                    int n7 = this.e - this.o;
                    int n8 = this.f;
                    if (n7 < 100) {
                        n7 = 100;
                    }
                    object2 = new z_0();
                    n2 = n7;
                    object = object2;
                    ((z_0)object2).a = n2;
                    n2 = n8;
                    object = object2;
                    ((z_0)object2).b = n2;
                    n2 = this.n;
                    object = object2;
                    ((z_0)object2).c = n2;
                    ArrayList<Object> arrayList3 = new ArrayList<Object>();
                    arrayList3.add(object2);
                    this.s.a(arrayList3, (short)0, 0, 0);
                    this.t = new am(this.e, this.f, 48);
                    if (this.i > 0) {
                        if (this.h > 0) {
                            this.t.c(this.i, this.h);
                        } else {
                            this.t.a(this.i);
                        }
                    } else {
                        this.t.a(this.h);
                    }
                    n7 = this.e + this.o;
                    object2 = new z_0();
                    n2 = n7;
                    object = object2;
                    ((z_0)object2).a = n2;
                    n2 = n8;
                    object = object2;
                    ((z_0)object2).b = n2;
                    n2 = this.n;
                    object = object2;
                    ((z_0)object2).c = n2;
                    arrayList3 = new ArrayList<Object>();
                    arrayList3.add(object2);
                    this.t.a(arrayList3, (short)0, 0, 0);
                    if (this.j > 0) {
                        this.u = new am(this.e, this.f, 48);
                        if (this.j > 0) {
                            if (this.h > 0) {
                                this.u.c(this.j, this.h);
                            } else {
                                this.u.a(this.j);
                            }
                        } else {
                            this.u.a(this.h);
                        }
                        n7 = this.e;
                        n8 = this.f - this.o;
                        if (n8 < 100) {
                            n8 = 100;
                        }
                        object2 = new z_0();
                        n2 = n7;
                        object = object2;
                        ((z_0)object2).a = n2;
                        n2 = n8;
                        object = object2;
                        ((z_0)object2).b = n2;
                        n2 = this.n;
                        object = object2;
                        ((z_0)object2).c = n2;
                        arrayList3 = new ArrayList<Object>();
                        arrayList3.add(object2);
                        this.u.a(arrayList3, (short)0, 0, 0);
                        if (this.k > 0) {
                            this.v = new am(this.e, this.f, 48);
                            if (this.k > 0) {
                                if (this.h > 0) {
                                    this.v.c(this.k, this.h);
                                } else {
                                    this.v.a(this.k);
                                }
                            } else {
                                this.v.a(this.h);
                            }
                            n8 = this.f + this.o;
                            object2 = new z_0();
                            n2 = n7;
                            object = object2;
                            ((z_0)object2).a = n2;
                            n2 = n8;
                            object = object2;
                            ((z_0)object2).b = n2;
                            n2 = this.n;
                            object = object2;
                            ((z_0)object2).c = n2;
                            arrayList3 = new ArrayList<Object>();
                            arrayList3.add(object2);
                            this.v.a(arrayList3, (short)0, 0, 0);
                        }
                    }
                }
            } else if (this.l == 1) {
                Iterator iterator = this.p.keySet().iterator();
                block0: while (iterator.hasNext()) {
                    am am2 = (am)iterator.next();
                    object = am2;
                    if (am2.q) {
                        iterator.remove();
                        continue;
                    }
                    object2 = new am(this.e, this.f, 48);
                    this.w.put(am2, object2);
                    am am3 = am2;
                    object = am3;
                    object = am2;
                    double d2 = Math.pow(am3.i - this.e, 2.0) + Math.pow(((h_0)object).j - this.f, 2.0);
                    while (true) {
                        if (!this.x.containsKey(d2)) {
                            this.x.put(d2, am2);
                            continue block0;
                        }
                        d2 += 0.1;
                    }
                }
            }
        }
        if (this.x.size() > 0) {
            am am4 = (am)this.x.remove(this.x.firstKey());
            object = am4;
            if (am4.q) {
                object = (am)this.w.remove(am4);
                this.b.l(((h_0)object).e);
            } else {
                am am5 = (am)this.w.get(am4);
                if (this.g > 0) {
                    if (this.h > 0) {
                        am5.c(this.g, this.h);
                    } else {
                        am5.a(this.g);
                    }
                } else {
                    am5.a(this.h);
                }
                object2 = new z_0();
                object = am4;
                n2 = ((h_0)object).i;
                object = object2;
                ((z_0)object2).a = n2;
                object = am4;
                n2 = ((h_0)object).j;
                object = object2;
                ((z_0)object2).b = n2;
                n2 = this.n;
                object = object2;
                ((z_0)object2).c = n2;
                arrayList7 = new ArrayList<Object>();
                arrayList7.add(object2);
                am5.a(arrayList7, (short)0, 0, 0);
                ((int[])this.p.get((Object)am4))[0] = 1;
            }
        }
        int n9 = 0;
        Iterator iterator = this.p.entrySet().iterator();
        while (iterator.hasNext()) {
            object2 = iterator.next();
            arrayList7 = (am)object2.getKey();
            int[] nArray = (int[])object2.getValue();
            object = arrayList7;
            if (((am)object).q) {
                object2 = (am)this.w.remove(arrayList7);
                if (object2 != null) {
                    object = object2;
                    this.b.l(((h_0)object).e);
                }
                iterator.remove();
                continue;
            }
            if (nArray[0] == 0) continue;
            if (nArray[0] == 1) {
                if (this.l != 1) {
                    ArrayList<Object> arrayList4;
                    am am6;
                    Date date = new Date();
                    object = arrayList7;
                    object = arrayList7;
                    if ((double)((date.getTime() - this.q) * (long)this.n) >= Math.sqrt(Math.pow(am6.i - this.e, 2.0) + Math.pow(((h_0)((Object)arrayList4)).j - this.f, 2.0)) * 1000.0) {
                        nArray[0] = 2;
                    }
                } else {
                    Object object3;
                    Object object4;
                    am am7;
                    Object object5;
                    am am8;
                    object2 = (am)this.w.get(arrayList7);
                    object = arrayList7;
                    object = object2;
                    object = arrayList7;
                    object = object2;
                    if (Math.sqrt(Math.pow(am8.i - ((h_0)object5).i, 2.0) + Math.pow(am7.j - ((h_0)object4).j, 2.0)) < 600.0) {
                        if (nArray.length > 2 && nArray[1] > 50000) {
                            ArrayList<Object> arrayList5 = arrayList7;
                            object = arrayList5;
                            object = arrayList7;
                            double d3 = (double)this.o / Math.sqrt(Math.pow(((h_0)((Object)arrayList5)).i - this.e, 2.0) + Math.pow(((h_0)object).j - this.f, 2.0));
                            object = arrayList7;
                            n2 = (int)((double)this.e + (double)(((h_0)object).i - this.e) * d3);
                            object = arrayList7;
                            int n10 = (int)((double)this.f + (double)(((h_0)object).j - this.f) * d3);
                            if (n2 < 100) {
                                n2 = 100;
                            }
                            if (n10 < 100) {
                                n10 = 100;
                            }
                            object = object3 = new z_0();
                            ((z_0)object3).a = n2;
                            n2 = n10;
                            object = object3;
                            ((z_0)object3).b = n2;
                            n2 = this.n;
                            object = object3;
                            ((z_0)object3).c = n2;
                            ArrayList<Object> arrayList6 = new ArrayList<Object>();
                            arrayList6.add(object3);
                            ((am)object2).a(arrayList6, (short)0, 0, 0);
                        } else {
                            ((h_0)object2).b();
                            object = object2;
                            this.b.l(((h_0)object).e);
                            this.w.remove(arrayList7);
                        }
                        nArray[0] = 2;
                    } else {
                        z_0 z_02 = new z_0();
                        object = arrayList7;
                        n2 = ((h_0)object).i;
                        object = z_02;
                        z_02.a = n2;
                        object = arrayList7;
                        n2 = ((h_0)object).j;
                        object = z_02;
                        z_02.b = n2;
                        n2 = this.n;
                        object = z_02;
                        z_02.c = n2;
                        object3 = new ArrayList<z_0>();
                        ((ArrayList)object3).add(z_02);
                        ((am)object2).a((List)object3, (short)0, 0, 0);
                    }
                }
            }
            if (nArray[0] == 2 && n9++ == 0) {
                if (nArray.length > 2 && nArray[1] > 0) {
                    object2 = new at();
                    int n11 = nArray[1] % 50000;
                    object = object2;
                    ((at)object2).b = n11;
                    object = arrayList7;
                    ah_0 ah_02 = ((h_0)object).c;
                    object = object2;
                    ((at)object2).a = ah_02;
                    az.a((at)object2);
                }
                if (nArray.length > 3 && nArray[2] > 0) {
                    object2 = new at();
                    int n12 = nArray[2];
                    object = object2;
                    ((at)object2).b = n12;
                    object = arrayList7;
                    ah_0 ah_03 = ((h_0)object).c;
                    object = object2;
                    ((at)object2).a = ah_03;
                    az.a((at)object2);
                }
                if (nArray.length > 4 && nArray[3] > 0) {
                    object2 = new at();
                    int n13 = nArray[3];
                    object = object2;
                    ((at)object2).b = n13;
                    object = arrayList7;
                    ah_0 ah_04 = ((h_0)object).c;
                    object = object2;
                    ((at)object2).a = ah_04;
                    az.a((at)object2);
                }
                if (nArray.length > 5) {
                    nArray[0] = 3;
                } else {
                    iterator.remove();
                    continue;
                }
            }
            if (nArray[0] < 3) continue;
            if (nArray[0] == 5) {
                if (nArray.length > 5 && nArray[4] > 0) {
                    ((h_0)((Object)arrayList7)).b(this.d, nArray[4]);
                }
                if (nArray.length > 6 && nArray[5] > 0) {
                    if (nArray[4] == 0) {
                        ((h_0)((Object)arrayList7)).b();
                    }
                    object2 = new at();
                    int n14 = nArray[5];
                    object = object2;
                    ((at)object2).b = n14;
                    object = arrayList7;
                    ah_0 ah_05 = ((h_0)object).c;
                    object = object2;
                    ((at)object2).a = ah_05;
                    az.a((at)object2);
                }
                if (nArray.length > 7 && nArray[6] > 0) {
                    object2 = new at();
                    int n15 = nArray[6];
                    object = object2;
                    ((at)object2).b = n15;
                    object = arrayList7;
                    ah_0 ah_06 = ((h_0)object).c;
                    object = object2;
                    ((at)object2).a = ah_06;
                    az.a((at)object2);
                }
                if (nArray.length > 8 && nArray[7] > 0) {
                    object = this.c;
                    if (!((am)object).q) {
                        object2 = new at();
                        int n16 = nArray[7];
                        object = object2;
                        ((at)object2).b = n16;
                        object = this.c;
                        ah_0 ah_07 = ((h_0)object).c;
                        object = object2;
                        ((at)object2).a = ah_07;
                        az.a((at)object2);
                    }
                }
                if (nArray[nArray.length - 1] == 1) {
                    ((am)((Object)arrayList7)).n();
                }
                iterator.remove();
                continue;
            }
            nArray[0] = nArray[0] + 1;
        }
        if (this.p.size() == 0) {
            if (this.s == null && this.t == null && this.u == null && this.v == null && this.w.size() == 0) {
                this.cancel();
                return;
            }
            if (this.r > 200) {
                if (this.s != null) {
                    object = this.s;
                    this.b.l(((h_0)object).e);
                }
                if (this.t != null) {
                    object = this.t;
                    this.b.l(((h_0)object).e);
                }
                if (this.u != null) {
                    object = this.u;
                    this.b.l(((h_0)object).e);
                }
                if (this.v != null) {
                    object = this.v;
                    this.b.l(((h_0)object).e);
                }
                for (ArrayList<Object> arrayList7 : this.w.values()) {
                    object = arrayList7;
                    this.b.l(((h_0)object).e);
                }
                this.cancel();
            }
        }
    }
}

