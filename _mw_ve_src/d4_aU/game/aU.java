/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  game.Trans
 *  game.Vv4
 *  game.Win
 *  game.a
 *  game.aJ
 *  game.aS
 *  game.bF
 *  game.bH
 *  game.bL
 */
package game;

import game.Trans;
import game.Vv4;
import game.Win;
import game.a;
import game.aJ;
import game.aS;
import game.bF;
import game.bH;
import game.bL;

final class aU
extends Thread {
    private /* synthetic */ aS a;

    aU(aS aS2) {
        this.a = aS2;
    }

    @Override
    public final void run() {
        while (!this.a.w) {
            try {
                float f;
                aJ aJ2;
                aJ aJ3 = aJ2 = (aJ)this.a.r.take();
                if (aJ2.b == -1) {
                    return;
                }
                aJ3 = aJ2;
                if (aJ3.b == -2) {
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
                bH bH2 = (bH)this.a.e.get(this.a.g);
                aJ3 = aJ2;
                this.a.t = aJ3.b;
                if (this.a.o != null && (this.a.a.o & 0x20000) > 0) {
                    aJ3 = aJ2;
                    this.a.o.a(aJ3.e.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", ""));
                    continue;
                }
                aJ3 = bH2;
                if (aJ3.a == 0) {
                    aJ3 = bH2;
                    int n = (int)Math.round((double)aJ3.d - (double)f3 * 0.3);
                    n = n > 100 ? 100 : (n < 0 ? 0 : n);
                    bH bH3 = bH2;
                    aJ3 = bH3;
                    bH bH4 = bH2;
                    aJ3 = bH4;
                    bH bH5 = bH2;
                    aJ3 = bH5;
                    aJ aJ5 = aJ2;
                    aJ3 = aJ5;
                    aJ aJ6 = aJ2;
                    aJ3 = aJ6;
                    aJ aJ7 = aJ2;
                    aJ3 = aJ7;
                    aJ3 = aJ2;
                    this.a.i.a(bH3.e, bH4.b, bH5.c, n, f5, f2, aJ5.e, aJ6.b, aJ7.c, aJ3.d);
                    continue;
                }
                aJ3 = bH2;
                if (aJ3.a == 1) {
                    aJ3 = bH2;
                    int n = (int)Math.round((double)aJ3.d - (double)f3 * 0.2);
                    n = n > 100 ? 100 : (n < 0 ? 0 : n);
                    bH bH6 = bH2;
                    aJ3 = bH6;
                    bH bH7 = bH2;
                    aJ3 = bH7;
                    bH bH8 = bH2;
                    aJ3 = bH8;
                    aJ aJ8 = aJ2;
                    aJ3 = aJ8;
                    aJ aJ9 = aJ2;
                    aJ3 = aJ9;
                    aJ aJ10 = aJ2;
                    aJ3 = aJ10;
                    aJ3 = aJ2;
                    this.a.k.a(((Integer)this.a.b.get(bH6.e)).intValue(), bH7.b, bH8.c, n, f5, f2, aJ8.e, aJ9.b, aJ10.c, aJ3.d);
                    continue;
                }
                aJ3 = bH2;
                if (aJ3.a == 3) {
                    aJ3 = bH2;
                    int n = (int)Math.round((double)aJ3.d - (double)f3 * 0.2);
                    n = n > 100 ? 100 : (n < 0 ? 0 : n);
                    bH bH9 = bH2;
                    aJ3 = bH9;
                    bH bH10 = bH2;
                    aJ3 = bH10;
                    bH bH11 = bH2;
                    aJ3 = bH11;
                    aJ aJ11 = aJ2;
                    aJ3 = aJ11;
                    aJ aJ12 = aJ2;
                    aJ3 = aJ12;
                    aJ3 = aJ2;
                    this.a.m.a(((Integer)this.a.c.get(bH9.e)).intValue(), bH10.b, bH11.c, n, f5, f2, aJ11.e, aJ12.c, aJ3.d);
                    continue;
                }
                aJ3 = bH2;
                int n = (int)Math.round(((double)aJ3.d - (double)f3 * 0.3) / 5.0);
                n = (n > 20 ? 20 : (n < 0 ? 0 : n)) * 5;
                bH bH12 = bH2;
                aJ3 = bH12;
                bH bH13 = bH2;
                aJ3 = bH13;
                bH bH14 = bH2;
                aJ3 = bH14;
                aJ aJ13 = aJ2;
                aJ3 = aJ13;
                aJ aJ14 = aJ2;
                aJ3 = aJ14;
                aJ3 = aJ2;
                this.a.n.a(bH12.e, bH13.b, bH14.c, n, aJ13.e, aJ14.c, aJ3.d);
            }
            catch (Exception exception) {}
        }
    }
}

