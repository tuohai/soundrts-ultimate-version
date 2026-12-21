/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Display
 */
package game;

import game.Trans;
import game.Win;
import game.al_0;
import game.ap;
import game.as_0;
import game.az;
import game.bv_0;
import game.dd_0;
import game.dq;
import game.ee;
import java.io.File;
import java.io.FileOutputStream;
import org.eclipse.swt.widgets.Display;

final class dp
extends Thread {
    final /* synthetic */ Win a;

    dp(Win win) {
        this.a = win;
    }

    /*
     * Unable to fully structure code
     */
    @Override
    public final void run() {
        block12: while (!this.a.o) {
            try {
                block85: {
                    block86: {
                        block92: {
                            block95: {
                                block93: {
                                    block96: {
                                        block94: {
                                            block87: {
                                                block90: {
                                                    block88: {
                                                        block91: {
                                                            block89: {
                                                                var1_1 = (int[])Win.f.take();
                                                                if (var1_1[0] == -1) {
                                                                    return;
                                                                }
                                                                if (var1_1[0] == 0) {
                                                                    if (var1_1[1] == 0) {
                                                                        this.a.k.b();
                                                                        this.a.k.c();
                                                                        continue;
                                                                    }
                                                                    this.a.k.d();
                                                                    continue;
                                                                }
                                                                if (var1_1[0] == 1) {
                                                                    if (var1_1[1] == 1) {
                                                                        while (true) {
                                                                            try {
                                                                                var1_1 = this.a.l.b();
                                                                                this.a.k.a((String)var1_1, 9);
                                                                                continue block12;
                                                                            }
                                                                            catch (Exception v0) {
                                                                                continue;
                                                                            }
                                                                            break;
                                                                        }
                                                                    }
                                                                    if (var1_1[1] == 2) {
                                                                        var1_2 = this.a.l.d();
                                                                        if (var1_2 > 0) {
                                                                            this.a.k.a(var1_2 + Trans.b("\u51cf\u5c0f\u80cc\u666f\u97f3\u4e50\u97f3\u91cf"), 9);
                                                                            continue;
                                                                        }
                                                                        this.a.k.a(var1_2 + Trans.b("\u6700\u5c0f\u80cc\u666f\u97f3\u4e50\u97f3\u91cf"), 9);
                                                                        continue;
                                                                    }
                                                                    if (var1_1[1] == 3) {
                                                                        var1_3 = this.a.l.c();
                                                                        if (var1_3 < 100) {
                                                                            this.a.k.a(var1_3 + Trans.b("\u589e\u52a0\u80cc\u666f\u97f3\u4e50\u97f3\u91cf"), 9);
                                                                            continue;
                                                                        }
                                                                        this.a.k.a(var1_3 + Trans.b("\u6700\u5927\u80cc\u666f\u97f3\u4e50\u97f3\u91cf"), 9);
                                                                        continue;
                                                                    }
                                                                    if (var1_1[1] == 13) {
                                                                        var1_4 = this.a.l.f();
                                                                        if (var1_4 > 20) {
                                                                            this.a.k.a(var1_4 + Trans.b("\u51cf\u5c0f\u6e38\u620f\u97f3\u91cf"), 9);
                                                                            continue;
                                                                        }
                                                                        this.a.k.a(var1_4 + Trans.b("\u6700\u5c0f\u6e38\u620f\u97f3\u91cf"), 9);
                                                                        continue;
                                                                    }
                                                                    if (var1_1[1] == 14) {
                                                                        var1_5 = this.a.l.e();
                                                                        if (var1_5 < 100) {
                                                                            this.a.k.a(var1_5 + Trans.b("\u589e\u52a0\u6e38\u620f\u97f3\u91cf"), 9);
                                                                            continue;
                                                                        }
                                                                        this.a.k.a(var1_5 + Trans.b("\u6700\u5927\u6e38\u620f\u97f3\u91cf"), 9);
                                                                        continue;
                                                                    }
                                                                    if (var1_1[1] == 5) {
                                                                        while (true) {
                                                                            try {
                                                                                this.a.k.e();
                                                                                continue block12;
                                                                            }
                                                                            catch (Exception v1) {
                                                                                continue;
                                                                            }
                                                                            break;
                                                                        }
                                                                    }
                                                                    if (var1_1[1] == 6) {
                                                                        var1_1 = this.a.k;
                                                                        this.a.k.x = (var1_1.x + 1) % 4;
                                                                        if (var1_1.x == 0) {
                                                                            var1_1.a(0, Trans.b("\u97f3\u91cf"), 9);
                                                                            continue;
                                                                        }
                                                                        if (var1_1.x == 1) {
                                                                            var1_1.a(0, Trans.b("\u8bed\u901f"), 9);
                                                                            continue;
                                                                        }
                                                                        if (var1_1.x == 2) {
                                                                            var1_1.a(0, Trans.b("\u97f3\u8c03"), 9);
                                                                            continue;
                                                                        }
                                                                        var1_1.a(0, Trans.b("\u8bed\u97f3"), 9);
                                                                        continue;
                                                                    }
                                                                    if (var1_1[1] == 7) {
                                                                        this.a.k.j();
                                                                        continue;
                                                                    }
                                                                    if (var1_1[1] == 8) {
                                                                        this.a.k.h();
                                                                        continue;
                                                                    }
                                                                    if (var1_1[1] == 9) {
                                                                        while (true) {
                                                                            try {
                                                                                this.a.k.f();
                                                                                continue block12;
                                                                            }
                                                                            catch (Exception v2) {
                                                                                continue;
                                                                            }
                                                                            break;
                                                                        }
                                                                    }
                                                                    if (var1_1[1] == 10) {
                                                                        var1_1 = this.a.k;
                                                                        this.a.k.y = (var1_1.y + 1) % 4;
                                                                        if (var1_1.y == 0) {
                                                                            var1_1.a(1, Trans.b("\u97f3\u91cf"), 9);
                                                                            continue;
                                                                        }
                                                                        if (var1_1.y == 1) {
                                                                            var1_1.a(1, Trans.b("\u8bed\u901f"), 9);
                                                                            continue;
                                                                        }
                                                                        if (var1_1.y == 2) {
                                                                            var1_1.a(1, Trans.b("\u97f3\u8c03"), 9);
                                                                            continue;
                                                                        }
                                                                        var1_1.a(1, Trans.b("\u8bed\u97f3"), 9);
                                                                        continue;
                                                                    }
                                                                    if (var1_1[1] == 11) {
                                                                        this.a.k.k();
                                                                        continue;
                                                                    }
                                                                    if (var1_1[1] != 12) continue;
                                                                    this.a.k.i();
                                                                    continue;
                                                                }
                                                                if (var1_1[0] == 2) {
                                                                    Display.getDefault().syncExec((Runnable)new dq(this));
                                                                    continue;
                                                                }
                                                                if (var1_1[0] != 3) break block85;
                                                                var3_8 = var1_1[3];
                                                                var2_6 = var1_1[1];
                                                                var1_1 = (Object)this.a;
                                                                if (var2_6 >= 128) break block86;
                                                                if (var3_8 == 27) {
                                                                    if (Win.g[2] != -1) {
                                                                        Win.g[2] = -1;
                                                                        az.a(al_0.b("MENU_BACK"));
                                                                        var3_9 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                                                                        var1_1.k.a(var3_9.b, 9);
                                                                        continue;
                                                                    }
                                                                    if (Win.g[1] == -1) continue;
                                                                    Win.g[1] = -1;
                                                                    az.a(al_0.b("MENU_BACK"));
                                                                    var3_10 = (ap)Win.h.get(Win.g[0]);
                                                                    var1_1.k.a(var3_10.b, 9);
                                                                    continue;
                                                                }
                                                                if (var3_8 != 38 && var3_8 != 40) break block87;
                                                                if (var3_8 != 40) break block88;
                                                                if (Win.g[2] == -1) break block89;
                                                                var3_11 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                                                                Win.g[2] = (Win.g[2] + 1) % var3_11.c.size();
                                                                var3_11 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]).a(Win.g[2]);
                                                                var1_1.k.a(var3_11.b, 9);
                                                                break block90;
                                                            }
                                                            if (Win.g[1] == -1) break block91;
                                                            if (Win.e.containsKey(162) || Win.e.containsKey(163)) {
                                                                var2_6 = Win.g[1] + 10;
                                                                var3_11 = (ap)Win.h.get(Win.g[0]);
                                                                if (var2_6 >= var3_11.c.size()) {
                                                                    var3_11 = (ap)Win.h.get(Win.g[0]);
                                                                    var2_6 = var3_11.c.size() - 1;
                                                                }
                                                                Win.g[1] = var2_6;
                                                            } else {
                                                                var3_11 = (ap)Win.h.get(Win.g[0]);
                                                                Win.g[1] = (Win.g[1] + 1) % var3_11.c.size();
                                                            }
                                                            var3_11 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                                                            var1_1.k.a(var3_11.b, 9);
                                                            break block90;
                                                        }
                                                        v3 = Win.g;
                                                        v4 = 0;
                                                        v5 = (Win.g[0] + 1) % Win.h.size();
                                                        ** GOTO lbl187
                                                    }
                                                    if (Win.g[2] != -1) {
                                                        if (Win.g[2] == 0) {
                                                            var3_12 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                                                            v6 = var3_12.c.size() - 1;
                                                        } else {
                                                            v6 = Win.g[2] - 1;
                                                        }
                                                        Win.g[2] = v6;
                                                        var3_11 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]).a(Win.g[2]);
                                                        var1_1.k.a(var3_11.b, 9);
                                                    } else if (Win.g[1] != -1) {
                                                        if (Win.e.containsKey(162) || Win.e.containsKey(163)) {
                                                            var2_6 = Win.g[1] - 10;
                                                            if (var2_6 < 0) {
                                                                var2_6 = 0;
                                                            }
                                                            v7 = Win.g;
                                                            v8 = 1;
                                                            v9 = var2_6;
                                                        } else {
                                                            v7 = Win.g;
                                                            v8 = 1;
                                                            if (Win.g[1] == 0) {
                                                                var3_13 = (ap)Win.h.get(Win.g[0]);
                                                                v9 = var3_13.c.size() - 1;
                                                            } else {
                                                                v9 = Win.g[1] - 1;
                                                            }
                                                        }
                                                        v7[v8] = v9;
                                                        var3_11 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                                                        var1_1.k.a(var3_11.b, 9);
                                                    } else {
                                                        v3 = Win.g;
                                                        v4 = 0;
                                                        v5 = Win.g[0] == 0 ? Win.h.size() - 1 : Win.g[0] - 1;
lbl187:
                                                        // 2 sources

                                                        v3[v4] = v5;
                                                        var3_11 = (ap)Win.h.get(Win.g[0]);
                                                        var1_1.k.a(var3_11.b, 9);
                                                    }
                                                }
                                                az.a(al_0.b("MENU_SELECT"));
                                                continue;
                                            }
                                            if (var3_8 != 87 && var3_8 != 83) break block92;
                                            if (var3_8 != 83) break block93;
                                            if (Win.g[2] == -1) break block94;
                                            var3_14 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                                            Win.g[2] = (Win.g[2] + 1) % var3_14.c.size();
                                            var3_14 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]).a(Win.g[2]);
                                            var1_1.k.a(var3_14.b, 9);
                                            break block95;
                                        }
                                        if (Win.g[1] == -1) break block96;
                                        if (Win.e.containsKey(162) || Win.e.containsKey(163)) {
                                            var2_6 = Win.g[1] + 10;
                                            var3_14 = (ap)Win.h.get(Win.g[0]);
                                            if (var2_6 >= var3_14.c.size()) {
                                                var3_14 = (ap)Win.h.get(Win.g[0]);
                                                var2_6 = var3_14.c.size() - 1;
                                            }
                                            Win.g[1] = var2_6;
                                        } else {
                                            var3_14 = (ap)Win.h.get(Win.g[0]);
                                            Win.g[1] = (Win.g[1] + 1) % var3_14.c.size();
                                        }
                                        var3_14 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                                        var1_1.k.a(var3_14.b, 9);
                                        break block95;
                                    }
                                    v10 = Win.g;
                                    v11 = 0;
                                    v12 = (Win.g[0] + 1) % Win.h.size();
                                    ** GOTO lbl256
                                }
                                if (Win.g[2] != -1) {
                                    if (Win.g[2] == 0) {
                                        var3_15 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                                        v13 = var3_15.c.size() - 1;
                                    } else {
                                        v13 = Win.g[2] - 1;
                                    }
                                    Win.g[2] = v13;
                                    var3_14 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]).a(Win.g[2]);
                                    var1_1.k.a(var3_14.b, 9);
                                } else if (Win.g[1] != -1) {
                                    if (Win.e.containsKey(162) || Win.e.containsKey(163)) {
                                        var2_6 = Win.g[1] - 10;
                                        if (var2_6 < 0) {
                                            var2_6 = 0;
                                        }
                                        v14 = Win.g;
                                        v15 = 1;
                                        v16 = var2_6;
                                    } else {
                                        v14 = Win.g;
                                        v15 = 1;
                                        if (Win.g[1] == 0) {
                                            var3_16 = (ap)Win.h.get(Win.g[0]);
                                            v16 = var3_16.c.size() - 1;
                                        } else {
                                            v16 = Win.g[1] - 1;
                                        }
                                    }
                                    v14[v15] = v16;
                                    var3_14 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                                    var1_1.k.a(var3_14.b, 9);
                                } else {
                                    v10 = Win.g;
                                    v11 = 0;
                                    v12 = Win.g[0] == 0 ? Win.h.size() - 1 : Win.g[0] - 1;
lbl256:
                                    // 2 sources

                                    v10[v11] = v12;
                                    var3_14 = (ap)Win.h.get(Win.g[0]);
                                    var1_1.k.a(var3_14.b, 9);
                                }
                            }
                            az.a(al_0.b("MENU_SELECT"));
                            continue;
                        }
                        if (var3_8 != 13) continue;
                        az.a(al_0.b("MENU_ENTER"));
                        if (Win.g[1] == -1) {
                            var3_17 = (ap)Win.h.get(Win.g[0]);
                            if (var3_17.c.size() > 0) {
                                Win.g[1] = 0;
                                var3_17 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                                var1_1.k.a(var3_17.b, 9);
                                continue;
                            }
                        }
                        if (Win.g[1] != -1 && Win.g[2] == -1) {
                            var3_18 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                            if (var3_18.c.size() > 0) {
                                Win.g[2] = 0;
                                var3_18 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]).a(Win.g[2]);
                                var1_1.k.a(var3_18.b, 9);
                                continue;
                            }
                        }
                        var3_19 = (ap)Win.h.get(Win.g[0]);
                        if (var3_19.a == 1) {
                            try {
                                var1_1.a(true);
                            }
                            catch (Exception v17) {}
                            continue;
                        }
                        var3_19 = (ap)Win.h.get(Win.g[0]);
                        if (var3_19.a == 2) {
                            Display.getDefault().syncExec((Runnable)new dd_0((Win)var1_1));
                            continue;
                        }
                        var3_19 = (ap)Win.h.get(Win.g[0]);
                        if (var3_19.a == 6 && Win.g[1] == 0) {
                            Display.getDefault().syncExec((Runnable)new ee((Win)var1_1));
                            continue;
                        }
                        var3_19 = (ap)Win.h.get(Win.g[0]);
                        if (var3_19.a == 6 && Win.g[1] == 1) {
                            Display.getDefault().syncExec((Runnable)new bv_0((Win)var1_1));
                            continue;
                        }
                        var3_19 = (ap)Win.h.get(Win.g[0]);
                        if (var3_19.a == 3 && Win.g[1] != -1) continue;
                        var3_19 = (ap)Win.h.get(Win.g[0]);
                        if (var3_19.a != 8 || Win.g[1] == -1) continue;
                        var3_19 = ((ap)Win.h.get(Win.g[0])).a(Win.g[1]);
                        var2_6 = var3_19.a;
                        var3_19 = new File("language/");
                        if (((File[])(var3_19 = var3_19.listFiles())).length > var2_6) {
                            var2_7 = var3_19[var2_6].getName();
                            try {
                                var3_19 = new FileOutputStream("language/lang.txt");
                                var3_19.write(var2_7.getBytes("GBK"));
                                var3_19.close();
                                Trans.a();
                                if (Trans.a.containsKey(var2_7.toLowerCase())) {
                                    var2_7 = (String)Trans.a.get(var2_7.toLowerCase());
                                }
                                if (Trans.b.containsKey(var2_7)) {
                                    Trans.b.get(var2_7);
                                }
                                var1_1.k = new as_0();
                                as_0.a(var1_1.k);
                            }
                            catch (Exception v18) {}
                        }
                        Win.h.clear();
                        Win.a();
                        az.a(al_0.b("MENU_ENTER"));
                        Win.g[1] = -1;
                        Win.g[0] = 0;
                        var3_19 = (ap)Win.h.get(Win.g[0]);
                        var1_1.k.a(var3_19.b, 9);
                        continue;
                    }
                    if (var3_8 != 13) continue;
                    var3_20 = (ap)Win.h.get(Win.g[0]);
                    if (var3_20.a != 5) continue;
                    var1_1.close();
                    continue;
                }
                if (var1_1[0] == 4) {
                    this.a.a(var1_1[1], var1_1[3], var1_1[4] > 0);
                    continue;
                }
                if (var1_1[0] != 5) continue;
                Win.b();
            }
            catch (Exception v19) {}
        }
    }
}

