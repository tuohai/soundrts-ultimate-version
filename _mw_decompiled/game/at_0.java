/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.WString
 */
package game;

import com.sun.jna.WString;
import game.Trans;
import game.Vv3;
import game.Vv4;
import game.Win;
import game.a;
import game.aj_0;
import game.al;
import game.as_0;
import game.ay_0;
import game.az_0;
import game.bd;
import game.bd_0;
import game.bf_0;
import game.bh_0;
import game.bi_0;
import game.bj;
import game.bl_0;
import java.util.Date;

/*
 * Renamed from game.aT
 */
final class at_0
extends Thread {
    private /* synthetic */ as_0 a;

    at_0(as_0 as_02) {
        this.a = as_02;
    }

    @Override
    public final void run() {
        while (!this.a.w) {
            try {
                float f2;
                Object object;
                Object object2 = object = (aj_0)this.a.q.take();
                if (((aj_0)object).b == -1) {
                    return;
                }
                object2 = object;
                if (((aj_0)object2).b == -2) {
                    if (this.a.h != null) {
                        bd_0.c();
                    }
                    if (this.a.j != null) {
                        bi_0.a();
                    }
                    if (this.a.l != null) {
                        Vv3.c();
                    }
                    if (this.a.p == 1) {
                        if (this.a.i != null) {
                            bf_0.c();
                        }
                        if (this.a.k != null) {
                            bl_0.a();
                        }
                        if (this.a.m != null) {
                            Vv4.b();
                        }
                    }
                }
                object2 = object;
                if (((aj_0)object2).e != null) {
                    String string;
                    object2 = object;
                    if (((aj_0)object2).e.endsWith(";")) {
                        aj_0 aj_02 = object;
                        object2 = aj_02;
                        object2 = object;
                        string = aj_02.e.substring(0, ((aj_0)object2).e.length() - 1);
                        object2 = object;
                        ((aj_0)object).e = string;
                    }
                    object2 = object;
                    string = ((aj_0)object2).e.replace(";;", ";").replaceAll("(\\d+)-(\\d+)", Trans.b("$1\u5230$2"));
                    object2 = object;
                    ((aj_0)object).e = string;
                    if (((aj_0)object).f == 0 || Win.a.indexOf("zh_") == -1) {
                        object2 = object;
                        this.a.u = ((aj_0)object2).e.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "");
                        if ((this.a.v & 1) == 1) {
                            game.a.a(this.a.u);
                        }
                    }
                }
                object2 = object;
                float f3 = ((aj_0)object2).c;
                object2 = object;
                float f4 = ((aj_0)object2).d;
                if (!(f3 >= -100.0f) || !(f3 <= 100.0f) || !(f4 >= -100.0f) || !(f4 <= 100.0f)) continue;
                float f5 = f4 >= -5.0f && f4 <= 5.0f ? 1.0f : (float)((Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)((Math.abs(f4) - 5.0f) / 95.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) * 0.5 + 0.5);
                float f6 = (f2 > 0.0f ? (float)(Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)(Math.abs(f3 *= (200.0f - Math.abs(f4)) / 200.0f) / 100.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f5;
                f3 = (f3 < 0.0f ? (float)(Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)(Math.abs(f3) / 100.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f5;
                object2 = object;
                bh_0 bh_02 = ((aj_0)object2).a == 0 ? (bh_0)this.a.d.get(this.a.f) : (bh_0)this.a.e.get(this.a.g);
                object2 = object;
                this.a.s = ((aj_0)object2).b;
                if (this.a.o != null) {
                    object2 = object;
                    if (((aj_0)object2).a == 0 && (this.a.a.o & 0x10000) > 0) {
                        object2 = object;
                        this.a.o.a(((aj_0)object2).e.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", ""));
                        continue;
                    }
                    object2 = object;
                    if (((aj_0)object2).a != 0 && (this.a.a.o & 0x20000) > 0) {
                        object2 = object;
                        this.a.o.a(((aj_0)object2).e.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", ""));
                        continue;
                    }
                }
                object2 = bh_02;
                if (((bh_0)object2).a == 0) {
                    object2 = bh_02;
                    int n2 = (int)Math.round((double)((bh_0)object2).d - (double)f4 * 0.3);
                    n2 = n2 > 100 ? 100 : (n2 < 0 ? 0 : n2);
                    object2 = object;
                    if (((aj_0)object2).a == 0 || this.a.p == 0) {
                        Object object3;
                        float f7;
                        float f8;
                        String string;
                        int n3;
                        float f9;
                        float f10;
                        block34: {
                            Object object4;
                            Object object5;
                            String string2;
                            bh_0 bh_03 = bh_02;
                            object2 = bh_03;
                            bh_0 bh_04 = bh_02;
                            object2 = bh_04;
                            bh_0 bh_05 = bh_02;
                            object2 = bh_05;
                            aj_0 aj_03 = object;
                            object2 = aj_03;
                            aj_0 aj_04 = object;
                            object2 = aj_04;
                            aj_0 aj_05 = object;
                            object2 = aj_05;
                            object2 = object;
                            f10 = ((aj_0)object2).d;
                            f9 = aj_05.c;
                            n3 = aj_04.b;
                            string = aj_03.e;
                            f8 = f3;
                            f7 = f6;
                            int n4 = n2;
                            int n5 = bh_05.c;
                            n2 = bh_04.b;
                            object3 = bh_03.e;
                            object = this.a.h;
                            if (n3 == 8 && al.g(string)) {
                                string = string + ";h";
                            }
                            try {
                                az_0 az_02;
                                string2 = object3;
                                object5 = object;
                                if (((bd_0)object5).l.containsKey(string2)) {
                                    az_02 = (az_0)((Object)((bd_0)object5).l.get(string2));
                                } else {
                                    object4 = new ay_0();
                                    az_0 az_03 = new az_0();
                                    new az_0().pHandleData = ((bd_0)object5).j.pHandleData;
                                    az_03.u32Check = ((bd_0)object5).j.u32Check;
                                    int n6 = ((bd_0)object5).h.ve_ttsOpen(az_03, ((bd_0)object5).k.hHeap, ((bd_0)object5).k.hLog, (ay_0)((Object)object4), null);
                                    if (n6 != 0) {
                                        throw new Exception("open err\uff1a " + Integer.toHexString(n6));
                                    }
                                    az_0 az_04 = new az_0();
                                    new az_0().pHandleData = object4.pHandleData;
                                    az_04.u32Check = object4.u32Check;
                                    object4 = new int[][]{{12, 1}, {13, 12}, {5, 1}, {14, 1}, {11, 1}};
                                    ((bd_0)object5).a(az_04, string2, (int[][])object4);
                                    object4 = new bj();
                                    new bj().pfOutNotify = ((bd_0)object5).r;
                                    n6 = ((bd_0)object5).h.ve_ttsSetOutDevice(az_04, (bj)((Object)object4));
                                    if (n6 != 0) {
                                        throw new Exception("set outDevice err\uff1a " + Integer.toHexString(n6));
                                    }
                                    ((bd_0)object5).l.put(string2, az_04);
                                    az_02 = az_04;
                                }
                                bd_0.e = az_02;
                            }
                            catch (Exception exception) {
                                continue;
                            }
                            try {
                                int[][] nArrayArray = new int[][]{{2, n2}, {3, n5 <= 50 ? n5 + 50 : (n5 - 50) * 6 + 100}, {4, n4 <= 50 ? n4 + 50 : (n4 - 50 << 1) + 100}};
                                object4 = nArrayArray;
                                string2 = object3;
                                object5 = object;
                                if (!((bd_0)object5).l.containsKey(string2)) break block34;
                                ((bd_0)object5).a((az_0)((Object)((bd_0)object5).l.get(string2)), null, (int[][])object4);
                            }
                            catch (Exception exception) {
                                continue;
                            }
                        }
                        ((bd_0)object).n = f7;
                        ((bd_0)object).o = f8;
                        ((bd_0)object).m = n3;
                        ((bd_0)object).p = f9;
                        ((bd_0)object).q = f10;
                        string = string.replace("\u001b", "").replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "\u001b\\\\mrk=$1\\\\") + "\u001b\\mrk=-3\\";
                        new WString(string);
                        object3 = new bd();
                        new bd().eTextFormat = 0;
                        ((bd)((Object)object3)).ulTextLength = string.length() << 1;
                        ((bd)((Object)object3)).szInText = new WString(string);
                        bd_0.g = false;
                        bd_0.d.start();
                        ((bd_0)object).h.ve_ttsProcessText2Speech(bd_0.e, (bd)((Object)object3));
                        bd_0.e = null;
                        bd_0.f = new Date().getTime();
                        continue;
                    }
                    bh_0 bh_06 = bh_02;
                    object2 = bh_06;
                    bh_0 bh_07 = bh_02;
                    object2 = bh_07;
                    bh_0 bh_08 = bh_02;
                    object2 = bh_08;
                    aj_0 aj_06 = object;
                    object2 = aj_06;
                    aj_0 aj_07 = object;
                    object2 = aj_07;
                    aj_0 aj_08 = object;
                    object2 = aj_08;
                    object2 = object;
                    this.a.i.a(bh_06.e, bh_07.b, bh_08.c, n2, f6, f3, aj_06.e, aj_07.b, aj_08.c, ((aj_0)object2).d);
                    continue;
                }
                object2 = bh_02;
                if (((bh_0)object2).a == 1) {
                    object2 = bh_02;
                    int n7 = (int)Math.round((double)((bh_0)object2).d - (double)f4 * 0.2);
                    n7 = n7 > 100 ? 100 : (n7 < 0 ? 0 : n7);
                    object2 = object;
                    if (((aj_0)object2).a == 0 || this.a.p == 0) {
                        bh_0 bh_09 = bh_02;
                        object2 = bh_09;
                        bh_0 bh_010 = bh_02;
                        object2 = bh_010;
                        bh_0 bh_011 = bh_02;
                        object2 = bh_011;
                        aj_0 aj_09 = object;
                        object2 = aj_09;
                        aj_0 aj_010 = object;
                        object2 = aj_010;
                        aj_0 aj_011 = object;
                        object2 = aj_011;
                        object2 = object;
                        this.a.j.a((Integer)this.a.b.get(bh_09.e), bh_010.b, bh_011.c, n7, f6, f3, aj_09.e, aj_010.b, aj_011.c, ((aj_0)object2).d);
                        continue;
                    }
                    bh_0 bh_012 = bh_02;
                    object2 = bh_012;
                    bh_0 bh_013 = bh_02;
                    object2 = bh_013;
                    bh_0 bh_014 = bh_02;
                    object2 = bh_014;
                    aj_0 aj_012 = object;
                    object2 = aj_012;
                    aj_0 aj_013 = object;
                    object2 = aj_013;
                    aj_0 aj_014 = object;
                    object2 = aj_014;
                    object2 = object;
                    this.a.k.a((Integer)this.a.b.get(bh_012.e), bh_013.b, bh_014.c, n7, f6, f3, aj_012.e, aj_013.b, aj_014.c, ((aj_0)object2).d);
                    continue;
                }
                object2 = bh_02;
                if (((bh_0)object2).a == 3) {
                    object2 = bh_02;
                    int n8 = (int)Math.round((double)((bh_0)object2).d - (double)f4 * 0.2);
                    n8 = n8 > 100 ? 100 : (n8 < 0 ? 0 : n8);
                    object2 = object;
                    if (((aj_0)object2).a == 0 || this.a.p == 0) {
                        bh_0 bh_015 = bh_02;
                        object2 = bh_015;
                        bh_0 bh_016 = bh_02;
                        object2 = bh_016;
                        bh_0 bh_017 = bh_02;
                        object2 = bh_017;
                        aj_0 aj_015 = object;
                        object2 = aj_015;
                        aj_0 aj_016 = object;
                        object2 = aj_016;
                        object2 = object;
                        this.a.l.a((Integer)this.a.c.get(bh_015.e), bh_016.b, bh_017.c, n8, f6, f3, aj_015.e, aj_016.c, ((aj_0)object2).d);
                        continue;
                    }
                    bh_0 bh_018 = bh_02;
                    object2 = bh_018;
                    bh_0 bh_019 = bh_02;
                    object2 = bh_019;
                    bh_0 bh_020 = bh_02;
                    object2 = bh_020;
                    aj_0 aj_017 = object;
                    object2 = aj_017;
                    Object object6 = object;
                    object2 = object6;
                    object2 = object;
                    this.a.m.a((Integer)this.a.c.get(bh_018.e), bh_019.b, bh_020.c, n8, f6, f3, aj_017.e, ((aj_0)object6).c, ((aj_0)object2).d);
                    continue;
                }
                object2 = bh_02;
                int n9 = (int)Math.round(((double)((bh_0)object2).d - (double)f4 * 0.3) / 5.0);
                n9 = (n9 > 20 ? 20 : (n9 < 0 ? 0 : n9)) * 5;
                bh_0 bh_021 = bh_02;
                object2 = bh_021;
                bh_0 bh_022 = bh_02;
                object2 = bh_022;
                bh_0 bh_023 = bh_02;
                object2 = bh_023;
                aj_0 aj_018 = object;
                object2 = aj_018;
                aj_0 aj_019 = object;
                object2 = aj_019;
                object2 = object;
                this.a.n.a(bh_021.e, bh_022.b, bh_023.c, n9, aj_018.e, aj_019.c, ((aj_0)object2).d);
            }
            catch (Exception exception) {}
        }
    }
}

