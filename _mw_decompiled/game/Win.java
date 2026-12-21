/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.ShellEvent
 *  org.eclipse.swt.events.ShellListener
 *  org.eclipse.swt.graphics.Color
 *  org.eclipse.swt.graphics.Device
 *  org.eclipse.swt.graphics.Image
 *  org.eclipse.swt.graphics.ImageData
 *  org.eclipse.swt.graphics.ImageLoader
 *  org.eclipse.swt.widgets.Button
 *  org.eclipse.swt.widgets.Display
 *  org.eclipse.swt.widgets.Label
 *  org.eclipse.swt.widgets.List
 *  org.eclipse.swt.widgets.Shell
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.Nn;
import game.Trans;
import game.a;
import game.al_0;
import game.am;
import game.ap;
import game.as_0;
import game.az;
import game.bu_0;
import game.bv;
import game.c;
import game.c_0;
import game.cd_0;
import game.cl_0;
import game.ct_0;
import game.dc;
import game.do;
import game.dp;
import game.dr;
import game.i;
import game.r_0;
import game.s;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.net.ServerSocket;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashMap;
import java.util.Locale;
import java.util.Timer;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.LinkedBlockingQueue;
import org.eclipse.swt.events.ShellEvent;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.graphics.Color;
import org.eclipse.swt.graphics.Device;
import org.eclipse.swt.graphics.Image;
import org.eclipse.swt.graphics.ImageData;
import org.eclipse.swt.graphics.ImageLoader;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Display;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.List;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

public class Win
extends Shell
implements ShellListener {
    static String a = Locale.getDefault().toString();
    public static Timer b = new Timer();
    public static Timer c = new Timer();
    static ExecutorService d = Executors.newCachedThreadPool();
    static HashMap e = new HashMap();
    private static int ak = 0;
    private static long al = 0L;
    static LinkedBlockingQueue f = new LinkedBlockingQueue();
    private static boolean am = false;
    private static boolean an = false;
    static int[] g = new int[]{0, -1, -1, -1};
    static ArrayList h = new ArrayList();
    Win i;
    private al_0 ao;
    i j = null;
    as_0 k = null;
    az l = null;
    bv m = null;
    private int ap = 0;
    ServerSocket n;
    boolean o = false;
    private Thread aq = new dp(this);
    private int[] ar = new int[]{7168, 6144, 5120, 4096, 3072, 2048, 1024, 0};
    Shell p;
    Shell q;
    Label r;
    Button s;
    boolean t;
    boolean u;
    boolean v;
    int w;
    boolean x;
    boolean y;
    int z;
    Shell A;
    Shell B;
    Label C;
    Label D;
    Button E;
    c_0 F;
    int G;
    Shell H;
    Shell I;
    Label J;
    Label K;
    Text L;
    Button M;
    Button N;
    int O;
    int P;
    Shell Q;
    Shell R;
    Text S;
    Text T;
    List U;
    List V;
    Button W;
    Button X;
    Label Y;
    s Z;
    Shell aa;
    Shell ab;
    Text ac;
    Text ad;
    Text ae;
    List af;
    List ag;
    Button ah;
    Button ai;
    Label aj;

    protected void checkSubclass() {
    }

    private Win(Display image, Shell object, String object2) {
        super(object, 2152);
        new c();
        this.t = false;
        this.u = false;
        this.v = false;
        this.x = false;
        this.y = false;
        this.z = 0;
        if (!new File("zkoalk182kakd9_q").exists()) {
            try {
                this.n = new ServerSocket(18457);
            }
            catch (Exception exception) {
                System.exit(0);
            }
        }
        this.i = this;
        this.setText((String)object2);
        this.ao = new al_0();
        al_0.a(this.ao);
        Trans.a();
        this.k = new as_0();
        as_0.a(this.k);
        this.l = new az();
        az.a(this.l);
        this.j = new i();
        object2 = this.j;
        object = this.k;
        this.k.a = object2;
        try {
            object.o = new Nn();
        }
        catch (Exception exception) {}
        this.m = new bv(this);
        Win.a();
        object = (ap)h.get(g[0]);
        this.k.a(object.b, 9);
        az.a(al_0.b("GAME_OPEN"));
        this.l.a(al_0.b("LOGINMUSIC"), 5, 75);
        this.aq.start();
        game.a.b();
        this.setSize(800, 600);
        this.setBackground(new Color((Device)image, 16, 16, 16));
        image = "mist.jpg";
        try {
            object = new ImageLoader();
            image = object.load((String)image);
            if (image != null && ((ImageData[])image).length > 0) {
                image = new Image(null, image[0]);
                this.setBackgroundImage(image);
            }
        }
        catch (Exception exception) {}
        this.addShellListener(this);
        this.open();
        this.setFullScreen(true);
        if (this.n != null) {
            d.execute(new bu_0(this));
        }
        d.execute(new do(this));
    }

    private static void a(int[] nArray) {
        try {
            f.put(nArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void a() {
        ap ap2 = new ap(1, Trans.b("\u767b\u5f55"));
        h.add(ap2);
        ap2 = new ap(2, Trans.b("\u6ce8\u518c"));
        h.add(ap2);
        if (new File("language/lang.txt").exists()) {
            ap2 = new ap(8, "Language");
            File[] fileArray = new File("language/");
            fileArray = fileArray.listFiles();
            for (int i2 = 0; i2 < fileArray.length; ++i2) {
                if (!fileArray[i2].isDirectory()) continue;
                String string = Trans.a.containsKey(fileArray[i2].getName().toLowerCase()) ? (String)Trans.a.get(fileArray[i2].getName().toLowerCase()) : fileArray[i2].getName();
                ap2.a(i2, string);
            }
            h.add(ap2);
        }
        ap2 = new ap(6, Trans.b("\u4fee\u6539\u548c\u627e\u56de\u5bc6\u7801"));
        ap2.a(0, Trans.b("\u4fee\u6539\u5bc6\u7801"));
        ap2.a(1, Trans.b("\u627e\u56de\u5bc6\u7801"));
        h.add(ap2);
        ap2 = new ap(5, Trans.b("\u9000\u51fa\u6e38\u620f"));
        h.add(ap2);
    }

    /*
     * Enabled force condition propagation
     * Lifted jumps to return sites
     */
    public static int a(int n2, int n3, int n4) {
        int n5;
        if (n2 < 128) {
            if (n4 == 162 && !e.containsKey(162)) {
                e.put(162, new Date().getTime());
                Win.a(new int[]{0, 0});
                return 0;
            }
        } else if (n4 == 162 && e.containsKey(162)) {
            e.remove(n4);
            return 0;
        }
        if (!am) {
            return 0;
        }
        if (n2 < 128) {
            if (n4 == 160 || n4 == 161) {
                if (e.containsKey(n4)) return 1;
                e.put(n4, new Date().getTime());
                return 1;
            }
            if (n4 == 164 || n4 == 165) {
                if (e.containsKey(n4)) return 0;
                e.put(n4, new Date().getTime());
                return 0;
            }
            if (n4 == 91) {
                if (e.containsKey(91)) return 1;
                e.put(91, new Date().getTime());
                Win.a(new int[]{0, 1});
                return 1;
            }
            if (n4 == 9 && (e.containsKey(164) || e.containsKey(165))) {
                return 0;
            }
            if (n4 == 77 && e.containsKey(91)) {
                Win.a(new int[]{2});
                return 1;
            }
        } else {
            if (n4 == 160 || n4 == 161) {
                if (!e.containsKey(n4)) return 1;
                e.remove(n4);
                return 1;
            }
            if (n4 == 164 || n4 == 165) {
                if (!e.containsKey(n4)) return 0;
                e.remove(n4);
                return 0;
            }
            if (n4 == 91) {
                e.remove(91);
                return 1;
            }
        }
        if ((n2 & 0x10) == 16) return 1;
        if (n2 < 128 && n4 >= 116 && n4 <= 123) {
            if (n4 == 116) {
                Win.a(new int[]{1, 1});
                return 1;
            } else if (n4 == 117) {
                if (!e.containsKey(160) && !e.containsKey(161)) {
                    Win.a(new int[]{1, 13});
                    return 1;
                } else {
                    Win.a(new int[]{1, 2});
                }
                return 1;
            } else if (n4 == 118) {
                if (!e.containsKey(160) && !e.containsKey(161)) {
                    Win.a(new int[]{1, 14});
                    return 1;
                } else {
                    Win.a(new int[]{1, 3});
                }
                return 1;
            } else if (n4 == 120) {
                if (!e.containsKey(160) && !e.containsKey(161)) {
                    Win.a(new int[]{1, 5});
                    return 1;
                } else {
                    Win.a(new int[]{1, 9});
                }
                return 1;
            } else if (n4 == 121) {
                if (!e.containsKey(160) && !e.containsKey(161)) {
                    Win.a(new int[]{1, 6});
                    return 1;
                } else {
                    Win.a(new int[]{1, 10});
                }
                return 1;
            } else if (n4 == 122) {
                if (!e.containsKey(160) && !e.containsKey(161)) {
                    Win.a(new int[]{1, 7});
                    return 1;
                } else {
                    Win.a(new int[]{1, 11});
                }
                return 1;
            } else {
                if (n4 != 123) return 1;
                if (!e.containsKey(160) && !e.containsKey(161)) {
                    Win.a(new int[]{1, 8});
                    return 1;
                } else {
                    Win.a(new int[]{1, 12});
                }
            }
            return 1;
        }
        if (n4 == 113) {
            return 0;
        }
        if (n2 == 0 || n2 == 128) {
            if (n4 == 45) {
                n4 = 96;
            } else if (n4 == 35) {
                n4 = 97;
            } else if (n4 == 40) {
                n4 = 98;
            } else if (n4 == 34) {
                n4 = 99;
            } else if (n4 == 37) {
                n4 = 100;
            } else if (n4 == 12) {
                n4 = 101;
            } else if (n4 == 39) {
                n4 = 102;
            } else if (n4 == 36) {
                n4 = 103;
            } else if (n4 == 38) {
                n4 = 104;
            } else if (n4 == 33) {
                n4 = 105;
            } else if (n4 == 46) {
                n4 = 110;
            }
        } else if ((n2 == 1 || n2 == 129) && n4 == 13) {
            n4 = 269;
        }
        boolean bl2 = false;
        if (n2 < 128) {
            if (e.containsKey(n4)) return 1;
            long l2 = new Date().getTime();
            e.put(n4, l2);
            if (n4 == ak && l2 - al <= 300L) {
                bl2 = true;
            }
            ak = n4;
            al = l2;
        } else if (e.containsKey(n4)) {
            e.remove(n4);
        }
        int n6 = n5 = bl2 ? 1 : 0;
        if (g[1] != 999 && g[2] != 999 && g[3] != 999) {
            Win.a(new int[]{3, n2, n3, n4, n5});
            return 1;
        } else {
            ap ap2 = (ap)h.get(g[0]);
            if (ap2.a == 1 && g[1] == 999) {
                Win.a(new int[]{4, n2, n3, n4, n5});
                return 1;
            } else {
                ap2 = (ap)h.get(g[0]);
                if (ap2.a != 3 || g[1] == -1 || g[2] != 999) return 1;
                Win.a(new int[]{5, n2, n3, n4, n5});
            }
        }
        return 1;
    }

    public final void a(int n2, int n3, boolean bl2) {
        block620: {
            int n4 = 0;
            if (e.containsKey(164) || e.containsKey(165)) {
                n4 = 1024;
            }
            if (e.containsKey(160) || e.containsKey(161)) {
                n4 += 2048;
            }
            if (e.containsKey(162)) {
                n4 += 4096;
            }
            try {
                ArrayList arrayList = this.j.a();
                if (arrayList != null && arrayList.size() > 0) {
                    for (int i2 = 0; i2 < 8; ++i2) {
                        if ((n4 & this.ar[i2]) != this.ar[i2] || n2 >= 128) continue;
                        if ((this.ao.a("W_OPTION") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_OPTION")) == n3) {
                            this.j.k();
                            return;
                        }
                        if ((this.ao.a("W_ESC") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_ESC")) == n3) {
                            this.j.j();
                            return;
                        }
                        if ((this.ao.a("W_MOVE_WEST") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MOVE_WEST")) == n3) {
                            this.j.c();
                            return;
                        }
                        if ((this.ao.a("W_MOVE_NORTH") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MOVE_NORTH")) == n3) {
                            this.j.e();
                            return;
                        }
                        if ((this.ao.a("W_MOVE_EAST") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MOVE_EAST")) == n3) {
                            this.j.d();
                            return;
                        }
                        if ((this.ao.a("W_MOVE_SOUTH") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MOVE_SOUTH")) == n3) {
                            this.j.f();
                            return;
                        }
                        if ((this.ao.a("W_DIALOG_TOP") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_DIALOG_TOP")) == n3) {
                            this.j.g();
                            return;
                        }
                        if ((this.ao.a("W_DIALOG_END") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_DIALOG_END")) == n3) {
                            this.j.h();
                            return;
                        }
                        if ((this.ao.a("W_UP") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_UP")) == n3) {
                            this.j.r();
                            return;
                        }
                        if ((this.ao.a("W_DOWN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_DOWN")) == n3) {
                            this.j.s();
                            return;
                        }
                        if ((this.ao.a("W_LEFT") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_LEFT")) == n3) {
                            this.j.p();
                            return;
                        }
                        if ((this.ao.a("W_RIGHT") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_RIGHT")) == n3) {
                            this.j.q();
                            return;
                        }
                        if ((this.ao.a("W_ENTER") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_ENTER")) == n3) {
                            this.j.a(this);
                            return;
                        }
                        if ((this.ao.a("W_INFO") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_INFO")) == n3) {
                            this.j.i();
                            return;
                        }
                        if ((this.ao.a("W_MSG1") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG1")) == n3) {
                            this.j.t.b(1);
                            return;
                        }
                        if ((this.ao.a("W_MSG2") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG2")) == n3) {
                            this.j.t.b(2);
                            return;
                        }
                        if ((this.ao.a("W_MSG3") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG3")) == n3) {
                            this.j.t.b(3);
                            return;
                        }
                        if ((this.ao.a("W_MSG4") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG4")) == n3) {
                            this.j.t.b(4);
                            return;
                        }
                        if ((this.ao.a("W_MSG5") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG5")) == n3) {
                            this.j.t.b(5);
                            return;
                        }
                        if ((this.ao.a("W_MSG6") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG6")) == n3) {
                            this.j.t.b(6);
                            return;
                        }
                        if ((this.ao.a("W_MSG7") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG7")) == n3) {
                            this.j.t.b(7);
                            return;
                        }
                        if ((this.ao.a("W_MSG8") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG8")) == n3) {
                            this.j.t.b(8);
                            return;
                        }
                        if ((this.ao.a("W_MSG9") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG9")) == n3) {
                            this.j.t.b(9);
                            return;
                        }
                        if ((this.ao.a("W_MSG10") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG10")) == n3) {
                            this.j.t.b(10);
                            return;
                        }
                        if ((this.ao.a("W_MSG11") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG11")) == n3) {
                            this.j.t.b(11);
                            return;
                        }
                        if ((this.ao.a("W_MSG12") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_MSG12")) == n3) {
                            this.j.t.b(12);
                            return;
                        }
                        if ((this.ao.a("W_CHAT_DIALOG") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_CHAT_DIALOG")) == n3) {
                            if (this.j.q == null) break;
                            this.a(this.j.t);
                            return;
                        }
                        if ((this.ao.a("W_SET_CHAT") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SET_CHAT")) == n3) {
                            this.j.l();
                            return;
                        }
                        if ((this.ao.a("W_CHAT_UP") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_CHAT_UP")) == n3) {
                            this.j.t.f();
                            return;
                        }
                        if ((this.ao.a("W_CHAT_DOWN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_CHAT_DOWN")) == n3) {
                            this.j.t.g();
                            return;
                        }
                        if ((this.ao.a("W_CHAT_HOME") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_CHAT_HOME")) == n3) {
                            this.j.t.h();
                            return;
                        }
                        if ((this.ao.a("W_CHAT_END") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_CHAT_END")) == n3) {
                            this.j.t.i();
                            return;
                        }
                        if ((this.ao.a("W_CHAT_CHANNEL_UP") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_CHAT_CHANNEL_UP")) == n3) {
                            this.j.t.b();
                            return;
                        }
                        if ((this.ao.a("W_CHAT_CHANNEL_DOWN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_CHAT_CHANNEL_DOWN")) == n3) {
                            this.j.t.c();
                            return;
                        }
                        if ((this.ao.a("W_PRIVATE_CHAT") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PRIVATE_CHAT")) == n3) {
                            if (this.j.q == null) break;
                            this.b(this.j.t);
                            return;
                        }
                        if ((this.ao.a("W_PRIVATE_CHAT_UP") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_UP")) == n3) {
                            this.j.t.j();
                            return;
                        }
                        if ((this.ao.a("W_PRIVATE_CHAT_DOWN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_DOWN")) == n3) {
                            this.j.t.k();
                            return;
                        }
                        if ((this.ao.a("W_PRIVATE_CHAT_HOME") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_HOME")) == n3) {
                            this.j.t.l();
                            return;
                        }
                        if ((this.ao.a("W_PRIVATE_CHAT_END") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_END")) == n3) {
                            this.j.t.m();
                            return;
                        }
                        if ((this.ao.a("W_PRIVATE_CHAT_ROLE_UP") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_ROLE_UP")) == n3) {
                            this.j.t.n();
                            return;
                        }
                        if ((this.ao.a("W_PRIVATE_CHAT_ROLE_DOWN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_ROLE_DOWN")) == n3) {
                            this.j.t.o();
                            return;
                        }
                        if ((this.ao.a("W_PRIVATE_CHAT_ROLE_HOME") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_ROLE_HOME")) == n3) {
                            this.j.t.p();
                            return;
                        }
                        if ((this.ao.a("W_PRIVATE_CHAT_ROLE_END") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_ROLE_END")) == n3) {
                            this.j.t.q();
                            return;
                        }
                        if ((this.ao.a("W_PRIVATE_CHAT") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PRIVATE_CHAT")) == n3) {
                            if (this.j.q == null) break;
                            this.j.c(this);
                            return;
                        }
                        if ((this.ao.a("W_SYSMSG_UP") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SYSMSG_UP")) == n3) {
                            this.j.t.r();
                            return;
                        }
                        if ((this.ao.a("W_SYSMSG_DOWN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SYSMSG_DOWN")) == n3) {
                            this.j.t.s();
                            return;
                        }
                        if ((this.ao.a("W_SYSMSG_HOME") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SYSMSG_HOME")) == n3) {
                            this.j.t.t();
                            return;
                        }
                        if ((this.ao.a("W_SYSMSG_END") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SYSMSG_END")) == n3) {
                            this.j.t.u();
                            return;
                        }
                        if ((this.ao.a("W_COPY") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_COPY")) == n3) {
                            if (this.k.l() == null || this.k.l().equals("")) break;
                            game.a.a(this.k.l());
                            this.k.a(Trans.b("\u62f7\u8d1d"), 9);
                            return;
                        }
                        if ((this.ao.a("W_PLUSCOPY") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PLUSCOPY")) == n3) {
                            if (this.k.l() == null || this.k.l().equals("")) break;
                            try {
                                String string = game.a.a();
                                string = string != null && !string.equals("") ? string + "\r\n" + this.k.l() : this.k.l();
                                game.a.a(string);
                                this.k.a(Trans.b("\u6dfb\u52a0"), 9);
                                return;
                            }
                            catch (Exception exception) {
                                return;
                            }
                        }
                        if ((this.ao.a("W_COPY_WIN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_COPY_WIN")) == n3) {
                            this.j.O();
                            return;
                        }
                        if ((this.ao.a("W_SELF_HP") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SELF_HP")) == n3) {
                            this.j.G();
                            return;
                        }
                        if ((this.ao.a("W_PET_HP") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_PET_HP")) == n3) {
                            this.j.H();
                            return;
                        }
                        if ((this.ao.a("W_SELF_LJ") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SELF_LJ")) == n3) {
                            this.j.I();
                            return;
                        }
                        if ((this.ao.a("W_SELF_INFO") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SELF_INFO")) == n3) {
                            this.j.J();
                            return;
                        }
                        if ((this.ao.a("W_TARGET_HP") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_TARGET_HP")) == n3) {
                            this.j.F();
                            return;
                        }
                        if ((this.ao.a("W_TARGET_INFO") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_TARGET_INFO")) == n3) {
                            this.j.K();
                            return;
                        }
                        if ((this.ao.a("W_SET_TURNMODE") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SET_TURNMODE")) == n3) {
                            this.j.j(0);
                            return;
                        }
                        if ((this.ao.a("W_SET_TURNMODE_BACK") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SET_TURNMODE_BACK")) == n3) {
                            this.j.j(1);
                            return;
                        }
                        if ((this.ao.a("W_WEST_TURN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_WEST_TURN")) == n3) {
                            this.j.n(1, 0);
                            return;
                        }
                        if ((this.ao.a("W_WEST_TURN_BACK") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_WEST_TURN_BACK")) == n3) {
                            this.j.n(1, 1);
                            return;
                        }
                        if ((this.ao.a("W_NORTH_TURN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_NORTH_TURN")) == n3) {
                            this.j.n(2, 0);
                            return;
                        }
                        if ((this.ao.a("W_NORTH_TURN_BACK") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_NORTH_TURN_BACK")) == n3) {
                            this.j.n(2, 1);
                            return;
                        }
                        if ((this.ao.a("W_EAST_TURN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_EAST_TURN")) == n3) {
                            this.j.n(4, 0);
                            return;
                        }
                        if ((this.ao.a("W_EAST_TURN_BACK") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_EAST_TURN_BACK")) == n3) {
                            this.j.n(4, 1);
                            return;
                        }
                        if ((this.ao.a("W_SOUTH_TURN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SOUTH_TURN")) == n3) {
                            this.j.n(8, 0);
                            return;
                        }
                        if ((this.ao.a("W_SOUTH_TURN_BACK") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SOUTH_TURN_BACK")) == n3) {
                            this.j.n(8, 1);
                            return;
                        }
                        if ((this.ao.a("W_WEST_ESTATE_TURN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_WEST_ESTATE_TURN")) == n3) {
                            this.j.o(1, 0);
                            return;
                        }
                        if ((this.ao.a("W_WEST_TURN_ESTATE_BACK") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_WEST_TURN_ESTATE_BACK")) == n3) {
                            this.j.o(1, 1);
                            return;
                        }
                        if ((this.ao.a("W_NORTH_ESTATE_TURN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_NORTH_ESTATE_TURN")) == n3) {
                            this.j.o(2, 0);
                            return;
                        }
                        if ((this.ao.a("W_NORTH_TURN_ESTATE_BACK") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_NORTH_TURN_ESTATE_BACK")) == n3) {
                            this.j.o(2, 1);
                            return;
                        }
                        if ((this.ao.a("W_EAST_ESTATE_TURN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_EAST_ESTATE_TURN")) == n3) {
                            this.j.o(4, 0);
                            return;
                        }
                        if ((this.ao.a("W_EAST_TURN_ESTATE_BACK") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_EAST_TURN_ESTATE_BACK")) == n3) {
                            this.j.o(4, 1);
                            return;
                        }
                        if ((this.ao.a("W_SOUTH_ESTATE_TURN") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SOUTH_ESTATE_TURN")) == n3) {
                            this.j.o(8, 0);
                            return;
                        }
                        if ((this.ao.a("W_SOUTH_ESTATE_TURN_BACK") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SOUTH_ESTATE_TURN_BACK")) == n3) {
                            this.j.o(8, 1);
                            return;
                        }
                        if ((this.ao.a("W_NAVIGATION") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_NAVIGATION")) == n3) {
                            this.k.a(this.j.L(), 9);
                            return;
                        }
                        if ((this.ao.a("W_NAVIGATION_VOLATILE") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_NAVIGATION_VOLATILE")) == n3) {
                            this.k.a(this.j.M() ? Trans.b("\u5f00\u542f\u5207\u6362\u5b9e\u65f6\u5bfc\u822a") : Trans.b("\u5173\u95ed\u5207\u6362\u5b9e\u65f6\u5bfc\u822a"), 9);
                            return;
                        }
                        if ((this.ao.a("W_ESTATE_NAVIGATION") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_ESTATE_NAVIGATION")) == n3) {
                            this.k.a(this.j.N(), 9);
                            return;
                        }
                        if ((this.ao.a("W_SQUAD_TO_TARGET") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SQUAD_TO_TARGET")) == n3) {
                            this.j.z();
                            return;
                        }
                        if ((this.ao.a("W_SQUAD_LEADER") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_SQUAD_LEADER")) == n3) {
                            r_0.b();
                            return;
                        }
                        if ((this.ao.a("W_LOCAL_OPTION") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_LOCAL_OPTION")) == n3) {
                            r_0.a(0, 19, null, null);
                            return;
                        }
                        if ((this.ao.a("W_NOTICE") & 0x1C00) == this.ar[i2] && (0x3FF & this.ao.a("W_NOTICE")) == n3) {
                            this.j.n();
                            return;
                        }
                        if ((this.ao.a("W_SET_MSG") & 0x1C00) != this.ar[i2] || (0x3FF & this.ao.a("W_SET_MSG")) != n3) continue;
                        this.j.m();
                        return;
                    }
                    return;
                }
                for (int i3 = 0; i3 < 8; ++i3) {
                    if ((n4 & this.ar[i3]) != this.ar[i3]) continue;
                    if (n2 < 128) {
                        if ((this.ao.a("W_OPTION") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_OPTION")) == n3) {
                            this.j.k();
                        } else if ((this.ao.a("W_MOVE_WEST") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MOVE_WEST")) == n3) {
                            this.c();
                        } else if ((this.ao.a("W_MOVE_NORTH") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MOVE_NORTH")) == n3) {
                            this.c();
                        } else if ((this.ao.a("W_MOVE_EAST") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MOVE_EAST")) == n3) {
                            this.c();
                        } else if ((this.ao.a("W_MOVE_SOUTH") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MOVE_SOUTH")) == n3) {
                            this.c();
                        } else if ((this.ao.a("W_SELF_HP") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_HP")) == n3) {
                            this.j.G();
                        } else if ((this.ao.a("W_PET_HP") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PET_HP")) == n3) {
                            this.j.H();
                        } else if ((this.ao.a("W_SELF_LJ") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_LJ")) == n3) {
                            this.j.I();
                        } else if ((this.ao.a("W_SELF_INFO") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_INFO")) == n3) {
                            this.j.J();
                        } else if ((this.ao.a("W_TARGET_HP") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_TARGET_HP")) == n3) {
                            this.j.F();
                        } else if ((this.ao.a("W_INFO") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_INFO")) == n3) {
                            this.j.w();
                        } else if ((this.ao.a("W_TARGET_INFO") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_TARGET_INFO")) == n3) {
                            this.j.K();
                        } else if ((this.ao.a("W_SET_TURNMODE") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_TURNMODE")) == n3) {
                            this.j.j(0);
                        } else if ((this.ao.a("W_SET_TURNMODE_BACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_TURNMODE_BACK")) == n3) {
                            this.j.j(1);
                        } else if ((this.ao.a("W_GRID") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_GRID")) == n3) {
                            am am2 = this.j.Q();
                            this.k.a(am2.i() + ";" + am2.j() + ";" + (am2.f() + 500) / 1000 + ";" + (am2.g() + 500) / 1000 + ";" + this.j.P(), 9);
                        } else if ((this.ao.a("W_TIME") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_TIME")) == n3) {
                            r_0.g();
                        } else if ((this.ao.a("W_SET_ATTACKMODE") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACKMODE")) == n3) {
                            this.j.k(0);
                        } else if ((this.ao.a("W_SET_ATTACKMODE_BACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACKMODE_BACK")) == n3) {
                            this.j.k(1);
                        } else if ((this.ao.a("W_ATTACK_PAGETURN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK_PAGETURN")) == n3) {
                            if (this.ap == 1) {
                                this.ap = 0;
                                this.k.a(Trans.b("\u7b2c\u4e00\u9875"), 9);
                            } else {
                                this.ap = 1;
                                this.k.a(Trans.b("\u7b2c\u4e8c\u9875"), 9);
                            }
                        } else if ((this.ao.a("W_DEFAULT_ATTACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_DEFAULT_ATTACK")) == n3) {
                            this.j.a(0, false, false, 0L);
                        } else if ((this.ao.a("W_ATTACK1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK1")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(1, false, false, 0L);
                            } else {
                                this.j.a(11, false, false, 0L);
                            }
                        } else if ((this.ao.a("W_ATTACK2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK2")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(2, false, false, 0L);
                            } else {
                                this.j.a(12, false, false, 0L);
                            }
                        } else if ((this.ao.a("W_ATTACK3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK3")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(3, false, false, 0L);
                            } else {
                                this.j.a(13, false, false, 0L);
                            }
                        } else if ((this.ao.a("W_ATTACK4") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK4")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(4, false, false, 0L);
                            } else {
                                this.j.a(14, false, false, 0L);
                            }
                        } else if ((this.ao.a("W_ATTACK5") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK5")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(5, false, false, 0L);
                            } else {
                                this.j.a(15, false, false, 0L);
                            }
                        } else if ((this.ao.a("W_ATTACK6") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK6")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(6, false, false, 0L);
                            } else {
                                this.j.a(16, false, false, 0L);
                            }
                        } else if ((this.ao.a("W_ATTACK7") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK7")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(7, false, false, 0L);
                            } else {
                                this.j.a(17, false, false, 0L);
                            }
                        } else if ((this.ao.a("W_ATTACK8") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK8")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(8, false, false, 0L);
                            } else {
                                this.j.a(18, false, false, 0L);
                            }
                        } else if ((this.ao.a("W_ATTACK9") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK9")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(9, false, false, 0L);
                            } else {
                                this.j.a(19, false, false, 0L);
                            }
                        } else if ((this.ao.a("W_ATTACK10") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK10")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(10, false, false, 0L);
                            } else {
                                this.j.a(20, false, false, 0L);
                            }
                        } else if ((this.ao.a("W_SUSTAIN_ATTACK1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SUSTAIN_ATTACK1")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(1, true, false, 0L);
                            } else {
                                this.j.a(11, true, false, 0L);
                            }
                        } else if ((this.ao.a("W_SUSTAIN_ATTACK2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SUSTAIN_ATTACK2")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(2, true, false, 0L);
                            } else {
                                this.j.a(12, true, false, 0L);
                            }
                        } else if ((this.ao.a("W_SUSTAIN_ATTACK3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SUSTAIN_ATTACK3")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(3, true, false, 0L);
                            } else {
                                this.j.a(13, true, false, 0L);
                            }
                        } else if ((this.ao.a("W_SUSTAIN_ATTACK4") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SUSTAIN_ATTACK4")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(4, true, false, 0L);
                            } else {
                                this.j.a(14, true, false, 0L);
                            }
                        } else if ((this.ao.a("W_SUSTAIN_ATTACK5") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SUSTAIN_ATTACK5")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(5, true, false, 0L);
                            } else {
                                this.j.a(15, true, false, 0L);
                            }
                        } else if ((this.ao.a("W_SUSTAIN_ATTACK6") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SUSTAIN_ATTACK6")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(6, true, false, 0L);
                            } else {
                                this.j.a(16, true, false, 0L);
                            }
                        } else if ((this.ao.a("W_SUSTAIN_ATTACK7") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SUSTAIN_ATTACK7")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(7, true, false, 0L);
                            } else {
                                this.j.a(17, true, false, 0L);
                            }
                        } else if ((this.ao.a("W_SUSTAIN_ATTACK8") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SUSTAIN_ATTACK8")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(8, true, false, 0L);
                            } else {
                                this.j.a(18, true, false, 0L);
                            }
                        } else if ((this.ao.a("W_SUSTAIN_ATTACK9") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SUSTAIN_ATTACK9")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(9, true, false, 0L);
                            } else {
                                this.j.a(19, true, false, 0L);
                            }
                        } else if ((this.ao.a("W_SUSTAIN_ATTACK10") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SUSTAIN_ATTACK10")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(10, true, false, 0L);
                            } else {
                                this.j.a(20, true, false, 0L);
                            }
                        } else if ((this.ao.a("W_LOCK_ATTACK1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LOCK_ATTACK1")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(1, false, true, 0L);
                            } else {
                                this.j.a(11, false, true, 0L);
                            }
                        } else if ((this.ao.a("W_LOCK_ATTACK2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LOCK_ATTACK2")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(2, false, true, 0L);
                            } else {
                                this.j.a(12, false, true, 0L);
                            }
                        } else if ((this.ao.a("W_LOCK_ATTACK3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LOCK_ATTACK3")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(3, false, true, 0L);
                            } else {
                                this.j.a(13, false, true, 0L);
                            }
                        } else if ((this.ao.a("W_LOCK_ATTACK4") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LOCK_ATTACK4")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(4, false, true, 0L);
                            } else {
                                this.j.a(14, false, true, 0L);
                            }
                        } else if ((this.ao.a("W_LOCK_ATTACK5") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LOCK_ATTACK5")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(5, false, true, 0L);
                            } else {
                                this.j.a(15, false, true, 0L);
                            }
                        } else if ((this.ao.a("W_LOCK_ATTACK6") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LOCK_ATTACK6")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(6, false, true, 0L);
                            } else {
                                this.j.a(16, false, true, 0L);
                            }
                        } else if ((this.ao.a("W_LOCK_ATTACK7") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LOCK_ATTACK7")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(7, false, true, 0L);
                            } else {
                                this.j.a(17, false, true, 0L);
                            }
                        } else if ((this.ao.a("W_LOCK_ATTACK8") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LOCK_ATTACK8")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(8, false, true, 0L);
                            } else {
                                this.j.a(18, false, true, 0L);
                            }
                        } else if ((this.ao.a("W_LOCK_ATTACK9") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LOCK_ATTACK9")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(9, false, true, 0L);
                            } else {
                                this.j.a(19, false, true, 0L);
                            }
                        } else if ((this.ao.a("W_LOCK_ATTACK10") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LOCK_ATTACK10")) == n3) {
                            if (this.ap == 0) {
                                this.j.a(10, false, true, 0L);
                            } else {
                                this.j.a(20, false, true, 0L);
                            }
                        } else if ((this.ao.a("W_SHOW_ATTACK1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SHOW_ATTACK1")) == n3) {
                            if (this.ap == 0) {
                                this.j.q(1);
                            } else {
                                this.j.q(11);
                            }
                        } else if ((this.ao.a("W_SHOW_ATTACK2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SHOW_ATTACK2")) == n3) {
                            if (this.ap == 0) {
                                this.j.q(2);
                            } else {
                                this.j.q(12);
                            }
                        } else if ((this.ao.a("W_SHOW_ATTACK3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SHOW_ATTACK3")) == n3) {
                            if (this.ap == 0) {
                                this.j.q(3);
                            } else {
                                this.j.q(13);
                            }
                        } else if ((this.ao.a("W_SHOW_ATTACK4") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SHOW_ATTACK4")) == n3) {
                            if (this.ap == 0) {
                                this.j.q(4);
                            } else {
                                this.j.q(14);
                            }
                        } else if ((this.ao.a("W_SHOW_ATTACK5") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SHOW_ATTACK5")) == n3) {
                            if (this.ap == 0) {
                                this.j.q(5);
                            } else {
                                this.j.q(15);
                            }
                        } else if ((this.ao.a("W_SHOW_ATTACK6") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SHOW_ATTACK6")) == n3) {
                            if (this.ap == 0) {
                                this.j.q(6);
                            } else {
                                this.j.q(16);
                            }
                        } else if ((this.ao.a("W_SHOW_ATTACK7") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SHOW_ATTACK7")) == n3) {
                            if (this.ap == 0) {
                                this.j.q(7);
                            } else {
                                this.j.q(17);
                            }
                        } else if ((this.ao.a("W_SHOW_ATTACK8") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SHOW_ATTACK8")) == n3) {
                            if (this.ap == 0) {
                                this.j.q(8);
                            } else {
                                this.j.q(18);
                            }
                        } else if ((this.ao.a("W_SHOW_ATTACK9") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SHOW_ATTACK9")) == n3) {
                            if (this.ap == 0) {
                                this.j.q(9);
                            } else {
                                this.j.q(19);
                            }
                        } else if ((this.ao.a("W_SHOW_ATTACK10") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SHOW_ATTACK10")) == n3) {
                            if (this.ap == 0) {
                                this.j.q(10);
                            } else {
                                this.j.q(20);
                            }
                        } else if ((this.ao.a("W_SELF_ATTACK1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_ATTACK1")) == n3) {
                            if (this.ap == 0) {
                                this.j.p(1);
                            } else {
                                this.j.p(11);
                            }
                        } else if ((this.ao.a("W_SELF_ATTACK2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_ATTACK2")) == n3) {
                            if (this.ap == 0) {
                                this.j.p(2);
                            } else {
                                this.j.p(12);
                            }
                        } else if ((this.ao.a("W_SELF_ATTACK3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_ATTACK3")) == n3) {
                            if (this.ap == 0) {
                                this.j.p(3);
                            } else {
                                this.j.p(13);
                            }
                        } else if ((this.ao.a("W_SELF_ATTACK4") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_ATTACK4")) == n3) {
                            if (this.ap == 0) {
                                this.j.p(4);
                            } else {
                                this.j.p(14);
                            }
                        } else if ((this.ao.a("W_SELF_ATTACK5") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_ATTACK5")) == n3) {
                            if (this.ap == 0) {
                                this.j.p(5);
                            } else {
                                this.j.p(15);
                            }
                        } else if ((this.ao.a("W_SELF_ATTACK6") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_ATTACK6")) == n3) {
                            if (this.ap == 0) {
                                this.j.p(6);
                            } else {
                                this.j.p(16);
                            }
                        } else if ((this.ao.a("W_SELF_ATTACK7") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_ATTACK7")) == n3) {
                            if (this.ap == 0) {
                                this.j.p(7);
                            } else {
                                this.j.p(17);
                            }
                        } else if ((this.ao.a("W_SELF_ATTACK8") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_ATTACK8")) == n3) {
                            if (this.ap == 0) {
                                this.j.p(8);
                            } else {
                                this.j.p(18);
                            }
                        } else if ((this.ao.a("W_SELF_ATTACK9") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_ATTACK9")) == n3) {
                            if (this.ap == 0) {
                                this.j.p(9);
                            } else {
                                this.j.p(19);
                            }
                        } else if ((this.ao.a("W_SELF_ATTACK10") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SELF_ATTACK10")) == n3) {
                            if (this.ap == 0) {
                                this.j.p(10);
                            } else {
                                this.j.p(20);
                            }
                        } else if ((this.ao.a("W_SET_ATTACK1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACK1")) == n3) {
                            if (this.ap == 0) {
                                this.j.h(1);
                            } else {
                                this.j.h(11);
                            }
                        } else if ((this.ao.a("W_SET_ATTACK2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACK2")) == n3) {
                            if (this.ap == 0) {
                                this.j.h(2);
                            } else {
                                this.j.h(12);
                            }
                        } else if ((this.ao.a("W_SET_ATTACK3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACK3")) == n3) {
                            if (this.ap == 0) {
                                this.j.h(3);
                            } else {
                                this.j.h(13);
                            }
                        } else if ((this.ao.a("W_SET_ATTACK4") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACK4")) == n3) {
                            if (this.ap == 0) {
                                this.j.h(4);
                            } else {
                                this.j.h(14);
                            }
                        } else if ((this.ao.a("W_SET_ATTACK5") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACK5")) == n3) {
                            if (this.ap == 0) {
                                this.j.h(5);
                            } else {
                                this.j.h(15);
                            }
                        } else if ((this.ao.a("W_SET_ATTACK6") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACK6")) == n3) {
                            if (this.ap == 0) {
                                this.j.h(6);
                            } else {
                                this.j.h(16);
                            }
                        } else if ((this.ao.a("W_SET_ATTACK7") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACK7")) == n3) {
                            if (this.ap == 0) {
                                this.j.h(7);
                            } else {
                                this.j.h(17);
                            }
                        } else if ((this.ao.a("W_SET_ATTACK8") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACK8")) == n3) {
                            if (this.ap == 0) {
                                this.j.h(8);
                            } else {
                                this.j.h(18);
                            }
                        } else if ((this.ao.a("W_SET_ATTACK9") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACK9")) == n3) {
                            if (this.ap == 0) {
                                this.j.h(9);
                            } else {
                                this.j.h(19);
                            }
                        } else if ((this.ao.a("W_SET_ATTACK10") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_ATTACK10")) == n3) {
                            if (this.ap == 0) {
                                this.j.h(10);
                            } else {
                                this.j.h(20);
                            }
                        } else if ((this.ao.a("W_SKILL1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SKILL1")) == n3) {
                            this.j.a(22, false, false, 0L);
                        } else if ((this.ao.a("W_SKILL2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SKILL2")) == n3) {
                            this.j.a(23, false, false, 0L);
                        } else if ((this.ao.a("W_SKILL3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SKILL3")) == n3) {
                            this.j.a(24, false, false, 0L);
                        } else if ((this.ao.a("W_SET_SKILL1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_SKILL1")) == n3) {
                            this.j.i(1);
                        } else if ((this.ao.a("W_SET_SKILL2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_SKILL2")) == n3) {
                            this.j.i(2);
                        } else if ((this.ao.a("W_SET_SKILL3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_SKILL3")) == n3) {
                            this.j.i(3);
                        } else if ((this.ao.a("W_WEST_TURN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_WEST_TURN")) == n3) {
                            this.j.n(1, 0);
                        } else if ((this.ao.a("W_WEST_TURN_BACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_WEST_TURN_BACK")) == n3) {
                            this.j.n(1, 1);
                        } else if ((this.ao.a("W_NORTH_TURN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_NORTH_TURN")) == n3) {
                            this.j.n(2, 0);
                        } else if ((this.ao.a("W_NORTH_TURN_BACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_NORTH_TURN_BACK")) == n3) {
                            this.j.n(2, 1);
                        } else if ((this.ao.a("W_EAST_TURN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_EAST_TURN")) == n3) {
                            this.j.n(4, 0);
                        } else if ((this.ao.a("W_EAST_TURN_BACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_EAST_TURN_BACK")) == n3) {
                            this.j.n(4, 1);
                        } else if ((this.ao.a("W_SOUTH_TURN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SOUTH_TURN")) == n3) {
                            this.j.n(8, 0);
                        } else if ((this.ao.a("W_SOUTH_TURN_BACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SOUTH_TURN_BACK")) == n3) {
                            this.j.n(8, 1);
                        } else if ((this.ao.a("W_WEST_ESTATE_TURN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_WEST_ESTATE_TURN")) == n3) {
                            this.j.o(1, 0);
                        } else if ((this.ao.a("W_WEST_TURN_ESTATE_BACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_WEST_TURN_ESTATE_BACK")) == n3) {
                            this.j.o(1, 1);
                        } else if ((this.ao.a("W_NORTH_ESTATE_TURN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_NORTH_ESTATE_TURN")) == n3) {
                            this.j.o(2, 0);
                        } else if ((this.ao.a("W_NORTH_TURN_ESTATE_BACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_NORTH_TURN_ESTATE_BACK")) == n3) {
                            this.j.o(2, 1);
                        } else if ((this.ao.a("W_EAST_ESTATE_TURN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_EAST_ESTATE_TURN")) == n3) {
                            this.j.o(4, 0);
                        } else if ((this.ao.a("W_EAST_TURN_ESTATE_BACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_EAST_TURN_ESTATE_BACK")) == n3) {
                            this.j.o(4, 1);
                        } else if ((this.ao.a("W_SOUTH_ESTATE_TURN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SOUTH_ESTATE_TURN")) == n3) {
                            this.j.o(8, 0);
                        } else if ((this.ao.a("W_SOUTH_ESTATE_TURN_BACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SOUTH_ESTATE_TURN_BACK")) == n3) {
                            this.j.o(8, 1);
                        } else if ((this.ao.a("W_FOLLOW") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_FOLLOW")) == n3) {
                            this.j.a(bl2);
                        } else if ((this.ao.a("W_AMOVE") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_AMOVE")) == n3) {
                            r_0.i();
                        } else if ((this.ao.a("W_NAVIGATION") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_NAVIGATION")) == n3) {
                            this.k.a(this.j.L(), 9);
                        } else if ((this.ao.a("W_NAVIGATION_VOLATILE") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_NAVIGATION_VOLATILE")) == n3) {
                            this.k.a(this.j.M() ? Trans.b("\u5f00\u542f\u5207\u6362\u5b9e\u65f6\u5bfc\u822a") : Trans.b("\u5173\u95ed\u5207\u6362\u5b9e\u65f6\u5bfc\u822a"), 9);
                        } else if ((this.ao.a("W_ESTATE_NAVIGATION") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ESTATE_NAVIGATION")) == n3) {
                            this.k.a(this.j.N(), 9);
                        } else if ((this.ao.a("W_SQUAD_TO_TARGET") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SQUAD_TO_TARGET")) == n3) {
                            this.j.z();
                        } else if ((this.ao.a("W_SQUAD_LEADER") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SQUAD_LEADER")) == n3) {
                            r_0.b();
                        } else if ((this.ao.a("W_CANCEL_SQUAD_NAVIGATION") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_CANCEL_SQUAD_NAVIGATION")) == n3) {
                            r_0.b(0);
                        } else if ((this.ao.a("W_ENTER") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ENTER")) == n3) {
                            this.j.C();
                        } else if ((this.ao.a("W_LOCAL_OPTION") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LOCAL_OPTION")) == n3) {
                            r_0.a(0, 19, null, null);
                        } else if ((this.ao.a("W_UP") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_UP")) == n3) {
                            this.j.r();
                        } else if ((this.ao.a("W_DOWN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_DOWN")) == n3) {
                            this.j.s();
                        } else if ((this.ao.a("W_LEFT") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_LEFT")) == n3) {
                            this.j.p();
                        } else if ((this.ao.a("W_RIGHT") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_RIGHT")) == n3) {
                            this.j.q();
                        } else if ((this.ao.a("W_MOVEUP") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MOVEUP")) == n3) {
                            this.j.t();
                        } else if ((this.ao.a("W_MOVEDOWN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MOVEDOWN")) == n3) {
                            this.j.u();
                        } else if ((this.ao.a("W_WPTYPEUP") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_WPTYPEUP")) == n3) {
                            this.j.R();
                        } else if ((this.ao.a("W_WPTYPEDOWN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_WPTYPEDOWN")) == n3) {
                            this.j.S();
                        } else if ((this.ao.a("W_USE") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE")) == n3) {
                            this.j.v();
                        } else if ((this.ao.a("W_DEL") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_DEL")) == n3) {
                            this.j.b(this);
                        } else if ((this.ao.a("W_USE1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE1")) == n3) {
                            this.j.f(1);
                        } else if ((this.ao.a("W_USE2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE2")) == n3) {
                            this.j.f(2);
                        } else if ((this.ao.a("W_USE3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE3")) == n3) {
                            this.j.f(3);
                        } else if ((this.ao.a("W_USE4") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE4")) == n3) {
                            this.j.f(4);
                        } else if ((this.ao.a("W_USE5") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE5")) == n3) {
                            this.j.f(5);
                        } else if ((this.ao.a("W_USE6") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE6")) == n3) {
                            this.j.f(6);
                        } else if ((this.ao.a("W_USE7") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE7")) == n3) {
                            this.j.f(7);
                        } else if ((this.ao.a("W_USE8") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE8")) == n3) {
                            this.j.f(8);
                        } else if ((this.ao.a("W_USE9") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE9")) == n3) {
                            this.j.f(9);
                        } else if ((this.ao.a("W_USE10") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE10")) == n3) {
                            this.j.f(10);
                        } else if ((this.ao.a("W_USE11") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE11")) == n3) {
                            this.j.f(11);
                        } else if ((this.ao.a("W_USE12") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_USE12")) == n3) {
                            this.j.f(12);
                        } else if ((this.ao.a("W_SET_USE1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE1")) == n3) {
                            this.j.g(1);
                        } else if ((this.ao.a("W_SET_USE2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE2")) == n3) {
                            this.j.g(2);
                        } else if ((this.ao.a("W_SET_USE3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE3")) == n3) {
                            this.j.g(3);
                        } else if ((this.ao.a("W_SET_USE4") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE4")) == n3) {
                            this.j.g(4);
                        } else if ((this.ao.a("W_SET_USE5") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE5")) == n3) {
                            this.j.g(5);
                        } else if ((this.ao.a("W_SET_USE6") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE6")) == n3) {
                            this.j.g(6);
                        } else if ((this.ao.a("W_SET_USE7") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE7")) == n3) {
                            this.j.g(7);
                        } else if ((this.ao.a("W_SET_USE8") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE8")) == n3) {
                            this.j.g(8);
                        } else if ((this.ao.a("W_SET_USE9") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE9")) == n3) {
                            this.j.g(9);
                        } else if ((this.ao.a("W_SET_USE10") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE10")) == n3) {
                            this.j.g(10);
                        } else if ((this.ao.a("W_SET_USE11") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE11")) == n3) {
                            this.j.g(11);
                        } else if ((this.ao.a("W_SET_USE12") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_USE12")) == n3) {
                            this.j.g(12);
                        } else if ((this.ao.a("W_COPY") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_COPY")) == n3) {
                            if (this.k.l() == null || this.k.l().equals("")) break;
                            game.a.a(this.k.l());
                            this.k.a(Trans.b("\u62f7\u8d1d"), 9);
                        } else if ((this.ao.a("W_PLUSCOPY") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PLUSCOPY")) == n3) {
                            if (this.k.l() == null || this.k.l().equals("")) break;
                            try {
                                String string = game.a.a();
                                string = string != null && !string.equals("") ? string + "\r\n" + this.k.l() : this.k.l();
                                game.a.a(string);
                                this.k.a(Trans.b("\u6dfb\u52a0"), 9);
                            }
                            catch (Exception exception) {}
                        } else if ((this.ao.a("W_NOTICE") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_NOTICE")) == n3) {
                            this.j.n();
                        } else if ((this.ao.a("W_SET_MSG") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_MSG")) == n3) {
                            this.j.m();
                        } else if ((this.ao.a("W_MSG1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG1")) == n3) {
                            this.j.t.b(1);
                        } else if ((this.ao.a("W_MSG2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG2")) == n3) {
                            this.j.t.b(2);
                        } else if ((this.ao.a("W_MSG3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG3")) == n3) {
                            this.j.t.b(3);
                        } else if ((this.ao.a("W_MSG4") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG4")) == n3) {
                            this.j.t.b(4);
                        } else if ((this.ao.a("W_MSG5") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG5")) == n3) {
                            this.j.t.b(5);
                        } else if ((this.ao.a("W_MSG6") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG6")) == n3) {
                            this.j.t.b(6);
                        } else if ((this.ao.a("W_MSG7") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG7")) == n3) {
                            this.j.t.b(7);
                        } else if ((this.ao.a("W_MSG8") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG8")) == n3) {
                            this.j.t.b(8);
                        } else if ((this.ao.a("W_MSG9") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG9")) == n3) {
                            this.j.t.b(9);
                        } else if ((this.ao.a("W_MSG10") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG10")) == n3) {
                            this.j.t.b(10);
                        } else if ((this.ao.a("W_MSG11") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG11")) == n3) {
                            this.j.t.b(11);
                        } else if ((this.ao.a("W_MSG12") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MSG12")) == n3) {
                            this.j.t.b(12);
                        } else if ((this.ao.a("W_CHAT_DIALOG") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_CHAT_DIALOG")) == n3) {
                            if (this.j.q == null) break;
                            this.a(this.j.t);
                        } else if ((this.ao.a("W_SET_CHAT") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SET_CHAT")) == n3) {
                            this.j.l();
                        } else if ((this.ao.a("W_CHAT_UP") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_CHAT_UP")) == n3) {
                            this.j.t.f();
                        } else if ((this.ao.a("W_CHAT_DOWN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_CHAT_DOWN")) == n3) {
                            this.j.t.g();
                        } else if ((this.ao.a("W_CHAT_HOME") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_CHAT_HOME")) == n3) {
                            this.j.t.h();
                        } else if ((this.ao.a("W_CHAT_END") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_CHAT_END")) == n3) {
                            this.j.t.i();
                        } else if ((this.ao.a("W_CHAT_CHANNEL_UP") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_CHAT_CHANNEL_UP")) == n3) {
                            this.j.t.b();
                        } else if ((this.ao.a("W_CHAT_CHANNEL_DOWN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_CHAT_CHANNEL_DOWN")) == n3) {
                            this.j.t.c();
                        } else if ((this.ao.a("W_PRIVATE_CHAT") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PRIVATE_CHAT")) == n3) {
                            if (this.j.q == null) break;
                            this.b(this.j.t);
                        } else if ((this.ao.a("W_PRIVATE_CHAT_UP") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_UP")) == n3) {
                            this.j.t.j();
                        } else if ((this.ao.a("W_PRIVATE_CHAT_DOWN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_DOWN")) == n3) {
                            this.j.t.k();
                        } else if ((this.ao.a("W_PRIVATE_CHAT_HOME") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_HOME")) == n3) {
                            this.j.t.l();
                        } else if ((this.ao.a("W_PRIVATE_CHAT_END") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_END")) == n3) {
                            this.j.t.m();
                        } else if ((this.ao.a("W_PRIVATE_CHAT_ROLE_UP") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_ROLE_UP")) == n3) {
                            this.j.t.n();
                        } else if ((this.ao.a("W_PRIVATE_CHAT_ROLE_DOWN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_ROLE_DOWN")) == n3) {
                            this.j.t.o();
                        } else if ((this.ao.a("W_PRIVATE_CHAT_ROLE_HOME") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_ROLE_HOME")) == n3) {
                            this.j.t.p();
                        } else if ((this.ao.a("W_PRIVATE_CHAT_ROLE_END") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_ROLE_END")) == n3) {
                            this.j.t.q();
                        } else if ((this.ao.a("W_PRIVATE_CHAT_TO") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_PRIVATE_CHAT_TO")) == n3) {
                            if (this.j.q == null) break;
                            this.j.c(this);
                        } else if ((this.ao.a("W_SYSMSG_UP") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SYSMSG_UP")) == n3) {
                            this.j.t.r();
                        } else if ((this.ao.a("W_SYSMSG_DOWN") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SYSMSG_DOWN")) == n3) {
                            this.j.t.s();
                        } else if ((this.ao.a("W_SYSMSG_HOME") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SYSMSG_HOME")) == n3) {
                            this.j.t.t();
                        } else {
                            if ((this.ao.a("W_SYSMSG_END") & 0x1C00) != this.ar[i3] || (0x3FF & this.ao.a("W_SYSMSG_END")) != n3) continue;
                            this.j.t.u();
                        }
                    } else if ((this.ao.a("W_MOVE_WEST") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MOVE_WEST")) == n3) {
                        this.c();
                    } else if ((this.ao.a("W_MOVE_NORTH") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MOVE_NORTH")) == n3) {
                        this.c();
                    } else if ((this.ao.a("W_MOVE_EAST") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MOVE_EAST")) == n3) {
                        this.c();
                    } else if ((this.ao.a("W_MOVE_SOUTH") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_MOVE_SOUTH")) == n3) {
                        this.c();
                    } else if ((this.ao.a("W_DEFAULT_ATTACK") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_DEFAULT_ATTACK")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_ATTACK1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK1")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_ATTACK2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK2")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_ATTACK3") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK3")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_ATTACK4") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK4")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_ATTACK5") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK5")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_ATTACK6") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK6")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_ATTACK7") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK7")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_ATTACK8") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK8")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_ATTACK9") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK9")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_ATTACK10") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_ATTACK10")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_FOLLOW") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_FOLLOW")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_SKILL1") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SKILL1")) == n3) {
                        this.d();
                    } else if ((this.ao.a("W_SKILL2") & 0x1C00) == this.ar[i3] && (0x3FF & this.ao.a("W_SKILL2")) == n3) {
                        this.d();
                    } else {
                        if ((this.ao.a("W_SKILL3") & 0x1C00) != this.ar[i3] || (0x3FF & this.ao.a("W_SKILL3")) != n3) continue;
                        this.d();
                    }
                    break block620;
                }
                return;
            }
            catch (Exception exception) {}
        }
    }

    private void c() {
        int n2 = 0;
        if (e.containsKey(this.ao.a("W_MOVE_WEST") & 0x3FF)) {
            n2 = 1;
        }
        if (e.containsKey(this.ao.a("W_MOVE_NORTH") & 0x3FF)) {
            n2 += 2;
        }
        if (e.containsKey(this.ao.a("W_MOVE_EAST") & 0x3FF)) {
            n2 += 4;
        }
        if (e.containsKey(this.ao.a("W_MOVE_SOUTH") & 0x3FF)) {
            n2 += 8;
        }
        if (n2 > 0 && n2 <= 4 || n2 == 6 || n2 == 8 || n2 == 9 || n2 == 12) {
            this.j.o(n2);
            return;
        }
        this.j.D();
    }

    private void d() {
        if (e.containsKey(this.ao.a("W_ATTACK1") & 0x3FF)) {
            return;
        }
        if (e.containsKey(this.ao.a("W_ATTACK2") & 0x3FF)) {
            return;
        }
        if (e.containsKey(this.ao.a("W_ATTACK3") & 0x3FF)) {
            return;
        }
        if (e.containsKey(this.ao.a("W_ATTACK4") & 0x3FF)) {
            return;
        }
        if (e.containsKey(this.ao.a("W_ATTACK5") & 0x3FF)) {
            return;
        }
        if (e.containsKey(this.ao.a("W_ATTACK6") & 0x3FF)) {
            return;
        }
        if (e.containsKey(this.ao.a("W_ATTACK7") & 0x3FF)) {
            return;
        }
        if (e.containsKey(this.ao.a("W_ATTACK8") & 0x3FF)) {
            return;
        }
        if (e.containsKey(this.ao.a("W_ATTACK9") & 0x3FF)) {
            return;
        }
        if (e.containsKey(this.ao.a("W_FOLLOW") & 0x3FF)) {
            return;
        }
        if (e.containsKey(this.ao.a("W_DEFAULT_ATTACK") & 0x3FF)) {
            return;
        }
        this.j.a(0L);
    }

    public static void b() {
    }

    public void shellActivated(ShellEvent shellEvent) {
        this.l.a(false);
        if (this.i == shellEvent.getSource()) {
            am = true;
            return;
        }
        an = true;
    }

    public void shellDeactivated(ShellEvent object) {
        if (this.i == object.getSource()) {
            e.clear();
            object = this.j;
            object = ((i)object).q;
            if (object != null) {
                ((am)object).a(0L);
            }
            am = false;
        } else {
            an = false;
        }
        if (!am && !an) {
            this.l.a(true);
        }
    }

    public void shellClosed(ShellEvent shellEvent) {
        if (shellEvent.getSource() != this.i) {
            an = false;
        }
    }

    public void shellDeiconified(ShellEvent shellEvent) {
    }

    public void shellIconified(ShellEvent shellEvent) {
    }

    public final void a(boolean bl2) {
        this.a(bl2, null);
    }

    public final void a(boolean bl2, String string) {
        String string2 = null;
        Object object = new File("config/public.ini");
        int n2 = (int)((File)object).length();
        byte[] byArray = new byte[n2];
        object = new FileInputStream((File)object);
        ((InputStream)object).read(byArray);
        ((InputStream)object).close();
        object = new String(byArray);
        int n3 = ((String)object).indexOf("last_login=");
        if (n3 != -1) {
            string2 = ((String)object).substring(n3 + 11, ((String)object).indexOf("\r\n", n3 + 11)).trim();
        }
        ArrayList<String> arrayList = new ArrayList<String>();
        HashMap<String, byte[]> hashMap = new HashMap<String, byte[]>();
        object = new File("user");
        File[] fileArray = ((File)object).listFiles();
        if (fileArray != null) {
            for (int i2 = 0; i2 < fileArray.length; ++i2) {
                String string3;
                if (fileArray[i2].isDirectory() || (string3 = fileArray[i2].getName()).endsWith(".dat")) continue;
                arrayList.add(string3);
                int n4 = (int)fileArray[i2].length();
                if (n4 <= 0) continue;
                byte[] byArray2 = new byte[n4];
                object = new FileInputStream(fileArray[i2]);
                ((InputStream)object).read(byArray2);
                ((InputStream)object).close();
                hashMap.put(string3, byArray2);
            }
        }
        String string4 = string2 != null && arrayList.contains(string2) ? string2 : null;
        Display.getDefault().syncExec((Runnable)new dr(this, string, string4, hashMap, arrayList, bl2));
    }

    public final void a(c_0 c_02, String string, int n2) {
        this.F = c_02;
        this.G = n2;
        Display.getDefault().syncExec((Runnable)new cd_0(this, string));
    }

    public final void a(int n2, int n3, String string) {
        this.O = n2;
        this.P = n3;
        Display.getDefault().syncExec((Runnable)new cl_0(this, n2, string));
    }

    public final void a(String string) {
        game.a.c();
        f.clear();
        this.o = true;
        Win.a(new int[]{-1});
        this.l.a(true);
        this.k.a(string, 9);
        try {
            Thread.sleep(800L);
        }
        catch (Exception exception) {}
        this.k.g();
        System.exit(0);
    }

    public void close() {
        this.a(Trans.b("\u9000\u51fa\u6e38\u620f"));
    }

    public final void a(s s2) {
        this.Z = s2;
        Display.getDefault().syncExec((Runnable)new ct_0(this));
    }

    private void b(s s2) {
        this.Z = s2;
        this.a(this.Z, 0);
    }

    public final void a(s s2, int n2) {
        Display.getDefault().syncExec((Runnable)new dc(this, s2, n2));
    }

    public static void main(String[] object) {
        Object object2;
        object = new File("mw.exe");
        File file = new File("version/mw.exe");
        if (((File)object).exists() && file.exists() && file.lastModified() > ((File)object).lastModified()) {
            Runtime.getRuntime().exec("update.exe");
            Thread.sleep(500L);
            System.exit(0);
            return;
        }
        object = new File(System.getProperty("user.dir"));
        if ((object = ((File)object).listFiles()) != null) {
            for (int i2 = 0; i2 < ((Object)object).length; ++i2) {
                object2 = ((File)object[i2]).getName();
                if (!object2.startsWith("hs_")) continue;
                ((File)object[i2]).delete();
            }
        }
        file = new Display();
        object2 = new Shell((Display)file);
        new Win((Display)file, (Shell)object2, "\u8ff7\u96fe\u4e16\u754c");
        while (!object2.isDisposed()) {
            if (file.readAndDispatch()) continue;
            file.sleep();
        }
        file.dispose();
    }
}

