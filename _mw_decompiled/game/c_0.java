/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.d_0;
import java.util.ArrayList;

/*
 * Renamed from game.C
 */
public final class c_0 {
    int a;
    int b;
    int c;
    int d;
    int e;
    int f;
    ArrayList g = new ArrayList();

    public final void a(int n2) {
        this.b = n2;
    }

    public final void b(int n2) {
        this.c = n2;
    }

    public final ArrayList a() {
        return this.g;
    }

    public final String b() {
        StringBuilder stringBuilder = new StringBuilder();
        for (int i2 = 0; i2 < ((ArrayList)this.g.get(this.d)).size(); ++i2) {
            if (((d_0)((ArrayList)this.g.get(this.d)).get(i2)).d() != null) {
                stringBuilder.append(((d_0)((ArrayList)this.g.get(this.d)).get(i2)).d());
            }
            d_0 d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(i2);
            if ((d_02.a & 0x800) == 2048) {
                d_0 d_03 = (d_0)((ArrayList)this.g.get(this.d)).get(i2);
                d_02 = d_03;
                d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(i2);
                if (d_03.d[d_02.d.length - 1] >= 0) {
                    d_0 d_04 = (d_0)((ArrayList)this.g.get(this.d)).get(i2);
                    d_02 = d_04;
                    d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(i2);
                    stringBuilder.append(((d_0)((ArrayList)this.g.get(this.d)).get(i2)).b(d_04.d[d_02.d.length - 1]));
                    stringBuilder.append(Trans.b(";\u6709\u83dc\u5355")).append(";");
                }
                stringBuilder.append(";");
                continue;
            }
            int n2 = 0;
            while (true) {
                d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(i2);
                if (n2 >= d_02.j.length) break;
                stringBuilder.append(((d_0)((ArrayList)this.g.get(this.d)).get(i2)).b(n2)).append(";");
                ++n2;
            }
            d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(i2);
            if ((d_02.a & 0x20) != 32) continue;
            d_0 d_05 = (d_0)((ArrayList)this.g.get(this.d)).get(i2);
            d_02 = d_05;
            d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(i2);
            if (d_05.d[d_02.d.length - 1] == 0) {
                stringBuilder.append(Trans.b("\u672a\u9009\u4e2d")).append(";");
                continue;
            }
            stringBuilder.append(Trans.b("\u5df2\u9009\u4e2d")).append(";");
        }
        return this.a(stringBuilder.toString());
    }

    public final d_0 c() {
        return (d_0)((ArrayList)this.g.get(this.d)).get(this.e);
    }

    public final String[] d() {
        d_0 d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(this.e);
        return d_02.j;
    }

    public final String e() {
        StringBuilder stringBuilder = new StringBuilder();
        if (((d_0)((ArrayList)this.g.get(this.d)).get(this.e)).d() != null) {
            stringBuilder.append(((d_0)((ArrayList)this.g.get(this.d)).get(this.e)).d());
        }
        d_0 d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(this.e);
        if ((d_02.a & 0x800) == 2048) {
            d_0 d_03 = (d_0)((ArrayList)this.g.get(this.d)).get(this.e);
            d_02 = d_03;
            d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(this.e);
            if (d_03.d[d_02.d.length - 1] >= 0) {
                d_0 d_04 = (d_0)((ArrayList)this.g.get(this.d)).get(this.e);
                d_02 = d_04;
                d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(this.e);
                stringBuilder.append(((d_0)((ArrayList)this.g.get(this.d)).get(this.e)).b(d_04.d[d_02.d.length - 1]));
                stringBuilder.append(Trans.b(";\u6709\u83dc\u5355"));
            }
            stringBuilder.append(";");
        } else {
            stringBuilder.append(((d_0)((ArrayList)this.g.get(this.d)).get(this.e)).b(this.f));
            d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(this.e);
            if ((d_02.a & 0x20) == 32) {
                d_0 d_05 = (d_0)((ArrayList)this.g.get(this.d)).get(this.e);
                d_02 = d_05;
                d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(this.e);
                if (d_05.d[d_02.d.length - 1] == 0) {
                    stringBuilder.append(";").append(Trans.b("\u672a\u9009\u4e2d"));
                } else {
                    stringBuilder.append(";").append(Trans.b("\u5df2\u9009\u4e2d"));
                }
            }
        }
        return this.a(stringBuilder.toString());
    }

    public final short f() {
        d_0 d_02 = (d_0)((ArrayList)this.g.get(this.d)).get(this.e);
        return d_02.k;
    }

    private String a(String string) {
        int n2;
        d_0 d_02;
        int n3;
        int n4;
        int n5;
        int n6;
        int n7;
        if (string == null) {
            return null;
        }
        int n8 = string.indexOf("{2,");
        if (n8 != -1) {
            n7 = string.indexOf("}", n8);
            n6 = Integer.parseInt(string.substring(n8 + 3, n7));
            n5 = 0;
            block0: for (n4 = 0; n4 < this.g.size(); ++n4) {
                block1: for (n3 = 0; n3 < ((ArrayList)this.g.get(n4)).size(); ++n3) {
                    d_02 = (d_0)((ArrayList)this.g.get(n4)).get(n3);
                    if ((d_02.a & 0x10) != 16) continue;
                    n2 = 0;
                    while (true) {
                        d_02 = (d_0)((ArrayList)this.g.get(n4)).get(n3);
                        if (n2 >= d_02.d.length) continue block1;
                        if (n6 == n5) {
                            d_02 = (d_0)((ArrayList)this.g.get(n4)).get(n3);
                            string = string.substring(0, n8) + d_02.d[n2] + string.substring(n7 + 1, string.length());
                            break block0;
                        }
                        ++n5;
                        ++n2;
                    }
                }
            }
        }
        if ((n8 = string.indexOf("{3,")) != -1) {
            n7 = string.indexOf("}", n8);
            n6 = Integer.parseInt(string.substring(n8 + 3, n7));
            n5 = 0;
            block3: for (n4 = 0; n4 < this.g.size(); ++n4) {
                for (n3 = 0; n3 < ((ArrayList)this.g.get(n4)).size(); ++n3) {
                    d_02 = (d_0)((ArrayList)this.g.get(n4)).get(n3);
                    if ((d_02.a & 0x10) != 16) continue;
                    d_02 = (d_0)((ArrayList)this.g.get(n4)).get(n3);
                    if (d_02.c == 0) continue;
                    d_02 = (d_0)((ArrayList)this.g.get(n4)).get(n3);
                    n5 = d_02.c;
                    break block3;
                }
            }
            if (n6 == 0) {
                string = string.substring(0, n8) + n5 + string.substring(n7 + 1, string.length());
            } else {
                n4 = 0;
                for (n3 = 0; n3 < this.g.size(); ++n3) {
                    for (n2 = 0; n2 < ((ArrayList)this.g.get(n3)).size(); ++n2) {
                        d_02 = (d_0)((ArrayList)this.g.get(n3)).get(n2);
                        if ((d_02.a & 0x10) != 16) continue;
                        d_02 = (d_0)((ArrayList)this.g.get(n3)).get(n2);
                        if (d_02.b <= 0) continue;
                        d_0 d_03 = (d_0)((ArrayList)this.g.get(n3)).get(n2);
                        d_02 = d_03;
                        d_0 d_04 = (d_0)((ArrayList)this.g.get(n3)).get(n2);
                        d_02 = d_04;
                        d_02 = (d_0)((ArrayList)this.g.get(n3)).get(n2);
                        n4 += d_03.d[d_04.d.length - 1] * d_02.b;
                    }
                }
                string = n6 == 1 ? string.substring(0, n8) + n4 + string.substring(n7 + 1, string.length()) : string.substring(0, n8) + (n5 - n4) + string.substring(n7 + 1, string.length());
            }
        }
        return string;
    }
}

