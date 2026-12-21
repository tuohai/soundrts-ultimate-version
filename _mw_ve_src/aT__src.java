/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.WString
 *  game.Trans
 *  game.Vv3
 *  game.Vv4
 *  game.Win
 *  game.a
 *  game.aJ
 *  game.aS
 *  game.aY
 *  game.aZ
 *  game.al
 *  game.bD
 *  game.bF
 *  game.bH
 *  game.bI
 *  game.bL
 *  game.bd
 *  game.bj
 */
package game;

import com.sun.jna.WString;
import game.Trans;
import game.Vv3;
import game.Vv4;
import game.Win;
import game.a;
import game.aJ;
import game.aS;
import game.aY;
import game.aZ;
import game.al;
import game.bD;
import game.bF;
import game.bH;
import game.bI;
import game.bL;
import game.bd;
import game.bj;
import java.util.Date;

final class aT
extends Thread {
    private /* synthetic */ aS a;

    aT(aS aS2) {
        this.a = aS2;
    }

    @Override
    public final void run() {
        while (!this.a.w) {
            try {
                float f;
                aJ aJ2;
                aJ aJ3 = aJ2 = (aJ)this.a.q.take();
                if (aJ2.b == -1) {
                    return;
                }
                aJ3 = aJ2;
                if (aJ3.b == -2) {
                    if (this.a.h != null) {
                        bD.c();
                    }
                    if (this.a.j != null) {
                        bI.a();
                    }
                    if (this.a.l != null) {
                        Vv3.c();
                    }
                    if (this.a.p == 1) {
                        if (this.a.i != null) {
                            bF.c();
                        }
                        if (this.a.k != null) {
                            bL.a();
                        }
                        if (this.a.m != null) {
                            Vv4.b();
                        }
                    }
                }
                aJ3 = aJ2;
                if (aJ3.e != null) {
                    String string;
                    aJ3 = aJ2;
                    if (aJ3.e.endsWith(";")) {
                        aJ aJ4 = aJ2;
                        aJ3 = aJ4;
                        aJ3 = aJ2;
                        string = aJ4.e.substring(0, aJ3.e.length() - 1);
                        aJ3 = aJ2;
                        aJ2.e = string;
                    }
                    aJ3 = aJ2;
                    string = aJ3.e.replace(";;", ";").replaceAll("(\\d+)-(\\d+)", Trans.b((String)"$1\u5230$2"));
                    aJ3 = aJ2;
                    aJ2.e = string;
                    if (aJ2.f == 0 || Win.a.indexOf("zh_") == -1) {
                        aJ3 = aJ2;
                        this.a.u = aJ3.e.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "");
                        if ((this.a.v & 1) == 1) {
                            game.a.a((String)this.a.u);
                        }
                    }
                }
                aJ3 = aJ2;
                float f2 = aJ3.c;
                aJ3 = aJ2;
                float f3 = aJ3.d;
                if (!(f2 >= -100.0f) || !(f2 <= 100.0f) || !(f3 >= -100.0f) || !(f3 <= 100.0f)) continue;
                float f4 = f3 >= -5.0f && f3 <= 5.0f ? 1.0f : (float)((Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)((Math.abs(f3) - 5.0f) / 95.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) * 0.5 + 0.5);
                float f5 = (f > 0.0f ? (float)(Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)(Math.abs(f2 *= (200.0f - Math.abs(f3)) / 200.0f) / 100.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f4;
                f2 = (f2 < 0.0f ? (float)(Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)(Math.abs(f2) / 100.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f4;
                aJ3 = aJ2;
                bH bH2 = aJ3.a == 0 ? (bH)this.a.d.get(this.a.f) : (bH)this.a.e.get(this.a.g);
                aJ3 = aJ2;
                this.a.s = aJ3.b;
                if (this.a.o != null) {
                    aJ3 = aJ2;
                    if (aJ3.a == 0 && (this.a.a.o & 0x10000) > 0) {
                        aJ3 = aJ2;
                        this.a.o.a(aJ3.e.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", ""));
                        continue;
                    }
                    aJ3 = aJ2;
                    if (aJ3.a != 0 && (this.a.a.o & 0x20000) > 0) {
                        aJ3 = aJ2;
                        this.a.o.a(aJ3.e.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", ""));
                        continue;
                    }
                }
                aJ3 = bH2;
                if (aJ3.a == 0) {
                    aJ3 = bH2;
                    int n = (int)Math.round((double)aJ3.d - (double)f3 * 0.3);
                    n = n > 100 ? 100 : (n < 0 ? 0 : n);
                    aJ3 = aJ2;
                    if (aJ3.a == 0 || this.a.p == 0) {
                        String string;
                        float f6;
                        float f7;
                        String string2;
                        int n2;
                        float f8;
                        float f9;
                        block34: {
                            Object object;
                            aJ aJ5;
                            String string3;
                            bH bH3 = bH2;
                            aJ3 = bH3;
                            bH bH4 = bH2;
                            aJ3 = bH4;
                            bH bH5 = bH2;
                            aJ3 = bH5;
                            aJ aJ6 = aJ2;
                            aJ3 = aJ6;
                            aJ aJ7 = aJ2;
                            aJ3 = aJ7;
                            aJ aJ8 = aJ2;
                            aJ3 = aJ8;
                            aJ3 = aJ2;
                            f9 = aJ3.d;
                            f8 = aJ8.c;
                            n2 = aJ7.b;
                            string2 = aJ6.e;
                            f7 = f2;
                            f6 = f5;
                            int n3 = n;
                            int n4 = bH5.c;
                            n = bH4.b;
                            string = bH3.e;
                            aJ2 = this.a.h;
                            if (n2 == 8 && al.g((String)string2)) {
                                string2 = string2 + ";h";
                            }
                            try {
                                aZ aZ2;
                                string3 = string;
                                aJ5 = aJ2;
                                if (aJ5.l.containsKey(string3)) {
                                    aZ2 = (aZ)aJ5.l.get(string3);
                                } else {
                                    object = new aY();
                                    aZ aZ3 = new aZ();
                                    new aZ().pHandleData = aJ5.j.pHandleData;
                                    aZ3.u32Check = aJ5.j.u32Check;
                                    int n5 = aJ5.h.ve_ttsOpen(aZ3, aJ5.k.hHeap, aJ5.k.hLog, object, null);
                                    if (n5 != 0) {
                                        throw new Exception("open err\uff1a " + Integer.toHexString(n5));
                                    }
                                    aZ aZ4 = new aZ();
                                    new aZ().pHandleData = object.pHandleData;
                                    aZ4.u32Check = object.u32Check;
                                    object = new int[][]{{12, 1}, {13, 12}, {5, 1}, {14, 1}, {11, 1}};
                                    aJ5.a(aZ4, string3, (int[][])object);
                                    object = new bj();
                                    new bj().pfOutNotify = aJ5.r;
                                    n5 = aJ5.h.ve_ttsSetOutDevice(aZ4, (bj)object);
                                    if (n5 != 0) {
                                        throw new Exception("set outDevice err\uff1a " + Integer.toHexString(n5));
                                    }
                                    aJ5.l.put(string3, aZ4);
                                    aZ2 = aZ4;
                                }
                                bD.e = aZ2;
                            }
                            catch (Exception exception) {
                                continue;
                            }
                            try {
                                int[][] nArrayArray = new int[][]{{2, n}, {3, n4 <= 50 ? n4 + 50 : (n4 - 50) * 6 + 100}, {4, n3 <= 50 ? n3 + 50 : (n3 - 50 << 1) + 100}};
                                object = nArrayArray;
                                string3 = string;
                                aJ5 = aJ2;
                                if (!aJ5.l.containsKey(string3)) break block34;
                                aJ5.a((aZ)aJ5.l.get(string3), null, (int[][])object);
                            }
                            catch (Exception exception) {
                                continue;
                            }
                        }
                        aJ2.n = f6;
                        aJ2.o = f7;
                        aJ2.m = n2;
                        aJ2.p = f8;
                        aJ2.q = f9;
                        string2 = string2.replace("\u001b", "").replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "\u001b\\\\mrk=$1\\\\") + "\u001b\\mrk=-3\\";
                        new WString(string2);
                        string = new bd();
                        new bd().eTextFormat = 0;
                        ((bd)string).ulTextLength = string2.length() << 1;
                        ((bd)string).szInText = new WString(string2);
                        bD.g = false;
                        bD.d.start();
                        aJ2.h.ve_ttsProcessText2Speech(bD.e, (bd)string);
                        bD.e = null;
                        bD.f = new Date().getTime();
                        continue;
                    }
                    bH bH6 = bH2;
                    aJ3 = bH6;
                    bH bH7 = bH2;
                    aJ3 = bH7;
                    bH bH8 = bH2;
                    aJ3 = bH8;
                    aJ aJ9 = aJ2;
                    aJ3 = aJ9;
                    aJ aJ10 = aJ2;
                    aJ3 = aJ10;
                    aJ aJ11 = aJ2;
                    aJ3 = aJ11;
                    aJ3 = aJ2;
                    this.a.i.a(bH6.e, bH7.b, bH8.c, n, f5, f2, aJ9.e, aJ10.b, aJ11.c, aJ3.d);
                    continue;
                }
                aJ3 = bH2;
                if (aJ3.a == 1) {
                    aJ3 = bH2;
                    int n = (int)Math.round((double)aJ3.d - (double)f3 * 0.2);
                    n = n > 100 ? 100 : (n < 0 ? 0 : n);
                    aJ3 = aJ2;
                    if (aJ3.a == 0 || this.a.p == 0) {
                        bH bH9 = bH2;
                        aJ3 = bH9;
                        bH bH10 = bH2;
                        aJ3 = bH10;
                        bH bH11 = bH2;
                        aJ3 = bH11;
                        aJ aJ12 = aJ2;
                        aJ3 = aJ12;
                        aJ aJ13 = aJ2;
                        aJ3 = aJ13;
                        aJ aJ14 = aJ2;
                        aJ3 = aJ14;
                        aJ3 = aJ2;
                        this.a.j.a(((Integer)this.a.b.get(bH9.e)).intValue(), bH10.b, bH11.c, n, f5, f2, aJ12.e, aJ13.b, aJ14.c, aJ3.d);
                        continue;
                    }
                    bH bH12 = bH2;
                    aJ3 = bH12;
                    bH bH13 = bH2;
                    aJ3 = bH13;
                    bH bH14 = bH2;
                    aJ3 = bH14;
                    aJ aJ15 = aJ2;
                    aJ3 = aJ15;
                    aJ aJ16 = aJ2;
                    aJ3 = aJ16;
                    aJ aJ17 = aJ2;
                    aJ3 = aJ17;
                    aJ3 = aJ2;
                    this.a.k.a(((Integer)this.a.b.get(bH12.e)).intValue(), bH13.b, bH14.c, n, f5, f2, aJ15.e, aJ16.b, aJ17.c, aJ3.d);
                    continue;
                }
                aJ3 = bH2;
                if (aJ3.a == 3) {
                    aJ3 = bH2;
                    int n = (int)Math.round((double)aJ3.d - (double)f3 * 0.2);
                    n = n > 100 ? 100 : (n < 0 ? 0 : n);
                    aJ3 = aJ2;
                    if (aJ3.a == 0 || this.a.p == 0) {
                        bH bH15 = bH2;
                        aJ3 = bH15;
                        bH bH16 = bH2;
                        aJ3 = bH16;
                        bH bH17 = bH2;
                        aJ3 = bH17;
                        aJ aJ18 = aJ2;
                        aJ3 = aJ18;
                        aJ aJ19 = aJ2;
                        aJ3 = aJ19;
                        aJ3 = aJ2;
                        this.a.l.a(((Integer)this.a.c.get(bH15.e)).intValue(), bH16.b, bH17.c, n, f5, f2, aJ18.e, aJ19.c, aJ3.d);
                        continue;
                    }
                    bH bH18 = bH2;
                    aJ3 = bH18;
                    bH bH19 = bH2;
                    aJ3 = bH19;
                    bH bH20 = bH2;
                    aJ3 = bH20;
                    aJ aJ20 = aJ2;
                    aJ3 = aJ20;
                    aJ aJ21 = aJ2;
                    aJ3 = aJ21;
                    aJ3 = aJ2;
                    this.a.m.a(((Integer)this.a.c.get(bH18.e)).intValue(), bH19.b, bH20.c, n, f5, f2, aJ20.e, aJ21.c, aJ3.d);
                    continue;
                }
                aJ3 = bH2;
                int n = (int)Math.round(((double)aJ3.d - (double)f3 * 0.3) / 5.0);
                n = (n > 20 ? 20 : (n < 0 ? 0 : n)) * 5;
                bH bH21 = bH2;
                aJ3 = bH21;
                bH bH22 = bH2;
                aJ3 = bH22;
                bH bH23 = bH2;
                aJ3 = bH23;
                aJ aJ22 = aJ2;
                aJ3 = aJ22;
                aJ aJ23 = aJ2;
                aJ3 = aJ23;
                aJ3 = aJ2;
                this.a.n.a(bH21.e, bH22.b, bH23.c, n, aJ22.e, aJ23.c, aJ3.d);
            }
            catch (Exception exception) {}
        }
    }
}

