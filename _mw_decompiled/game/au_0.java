/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.Vv4;
import game.Win;
import game.a;
import game.aj_0;
import game.as_0;
import game.bf_0;
import game.bh_0;
import game.bl_0;

/*
 * Renamed from game.aU
 */
final class au_0
extends Thread {
    private /* synthetic */ as_0 a;

    au_0(as_0 as_02) {
        this.a = as_02;
    }

    @Override
    public final void run() {
        while (!this.a.w) {
            try {
                float f2;
                aj_0 aj_02 = (aj_0)this.a.r.take();
                Object object = aj_02;
                if (aj_02.b == -1) {
                    return;
                }
                object = aj_02;
                if (((aj_0)object).b == -2) {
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
                object = aj_02;
                if (((aj_0)object).e != null) {
                    String string;
                    object = aj_02;
                    if (((aj_0)object).e.endsWith(";")) {
                        aj_0 aj_03 = aj_02;
                        object = aj_03;
                        object = aj_02;
                        string = aj_03.e.substring(0, ((aj_0)object).e.length() - 1);
                        object = aj_02;
                        aj_02.e = string;
                    }
                    object = aj_02;
                    string = ((aj_0)object).e.replace(";;", ";").replaceAll("(\\d+)-(\\d+)", Trans.b("$1\u5230$2"));
                    object = aj_02;
                    aj_02.e = string;
                    if (aj_02.f == 0 || Win.a.indexOf("zh_") == -1) {
                        object = aj_02;
                        this.a.u = ((aj_0)object).e.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "");
                        if ((this.a.v & 1) == 1) {
                            game.a.a(this.a.u);
                        }
                    }
                }
                object = aj_02;
                float f3 = ((aj_0)object).c;
                object = aj_02;
                float f4 = ((aj_0)object).d;
                if (!(f3 >= -100.0f) || !(f3 <= 100.0f) || !(f4 >= -100.0f) || !(f4 <= 100.0f)) continue;
                float f5 = f4 >= -5.0f && f4 <= 5.0f ? 1.0f : (float)((Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)((Math.abs(f4) - 5.0f) / 95.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) * 0.5 + 0.5);
                float f6 = (f2 > 0.0f ? (float)(Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)(Math.abs(f3 *= (200.0f - Math.abs(f4)) / 200.0f) / 100.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f5;
                f3 = (f3 < 0.0f ? (float)(Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)(Math.abs(f3) / 100.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f5;
                bh_0 bh_02 = (bh_0)this.a.e.get(this.a.g);
                object = aj_02;
                this.a.t = ((aj_0)object).b;
                if (this.a.o != null && (this.a.a.o & 0x20000) > 0) {
                    object = aj_02;
                    this.a.o.a(((aj_0)object).e.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", ""));
                    continue;
                }
                object = bh_02;
                if (((bh_0)object).a == 0) {
                    object = bh_02;
                    int n2 = (int)Math.round((double)((bh_0)object).d - (double)f4 * 0.3);
                    n2 = n2 > 100 ? 100 : (n2 < 0 ? 0 : n2);
                    bh_0 bh_03 = bh_02;
                    object = bh_03;
                    bh_0 bh_04 = bh_02;
                    object = bh_04;
                    bh_0 bh_05 = bh_02;
                    object = bh_05;
                    aj_0 aj_04 = aj_02;
                    object = aj_04;
                    aj_0 aj_05 = aj_02;
                    object = aj_05;
                    aj_0 aj_06 = aj_02;
                    object = aj_06;
                    object = aj_02;
                    this.a.i.a(bh_03.e, bh_04.b, bh_05.c, n2, f6, f3, aj_04.e, aj_05.b, aj_06.c, ((aj_0)object).d);
                    continue;
                }
                object = bh_02;
                if (((bh_0)object).a == 1) {
                    object = bh_02;
                    int n3 = (int)Math.round((double)((bh_0)object).d - (double)f4 * 0.2);
                    n3 = n3 > 100 ? 100 : (n3 < 0 ? 0 : n3);
                    bh_0 bh_06 = bh_02;
                    object = bh_06;
                    bh_0 bh_07 = bh_02;
                    object = bh_07;
                    bh_0 bh_08 = bh_02;
                    object = bh_08;
                    aj_0 aj_07 = aj_02;
                    object = aj_07;
                    aj_0 aj_08 = aj_02;
                    object = aj_08;
                    aj_0 aj_09 = aj_02;
                    object = aj_09;
                    object = aj_02;
                    this.a.k.a((Integer)this.a.b.get(bh_06.e), bh_07.b, bh_08.c, n3, f6, f3, aj_07.e, aj_08.b, aj_09.c, ((aj_0)object).d);
                    continue;
                }
                object = bh_02;
                if (((bh_0)object).a == 3) {
                    object = bh_02;
                    int n4 = (int)Math.round((double)((bh_0)object).d - (double)f4 * 0.2);
                    n4 = n4 > 100 ? 100 : (n4 < 0 ? 0 : n4);
                    bh_0 bh_09 = bh_02;
                    object = bh_09;
                    bh_0 bh_010 = bh_02;
                    object = bh_010;
                    bh_0 bh_011 = bh_02;
                    object = bh_011;
                    aj_0 aj_010 = aj_02;
                    object = aj_010;
                    aj_0 aj_011 = aj_02;
                    object = aj_011;
                    object = aj_02;
                    this.a.m.a((Integer)this.a.c.get(bh_09.e), bh_010.b, bh_011.c, n4, f6, f3, aj_010.e, aj_011.c, ((aj_0)object).d);
                    continue;
                }
                object = bh_02;
                int n5 = (int)Math.round(((double)((bh_0)object).d - (double)f4 * 0.3) / 5.0);
                n5 = (n5 > 20 ? 20 : (n5 < 0 ? 0 : n5)) * 5;
                bh_0 bh_012 = bh_02;
                object = bh_012;
                bh_0 bh_013 = bh_02;
                object = bh_013;
                bh_0 bh_014 = bh_02;
                object = bh_014;
                aj_0 aj_012 = aj_02;
                object = aj_012;
                aj_0 aj_013 = aj_02;
                object = aj_013;
                object = aj_02;
                this.a.n.a(bh_012.e, bh_013.b, bh_014.c, n5, aj_012.e, aj_013.c, ((aj_0)object).d);
            }
            catch (Exception exception) {}
        }
    }
}

