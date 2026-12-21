/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Display
 */
package game;

import game.Trans;
import game.Win;
import game.a;
import game.ab;
import game.ac;
import game.ac_0;
import game.ad_0;
import game.ah;
import game.ah_0;
import game.al_0;
import game.am;
import game.am_0;
import game.an_0;
import game.ao;
import game.aq;
import game.as;
import game.as_0;
import game.at;
import game.az;
import game.b;
import game.b_0;
import game.c;
import game.c_0;
import game.ck;
import game.d;
import game.d_0;
import game.du_0;
import game.e;
import game.f;
import game.g;
import game.h_0;
import game.i_0;
import game.j;
import game.j_0;
import game.k;
import game.k_0;
import game.l;
import game.l_0;
import game.m;
import game.m_0;
import game.n;
import game.n_0;
import game.o_0;
import game.p_0;
import game.q_0;
import game.r_0;
import game.s;
import game.v_0;
import game.x_0;
import game.y_0;
import game.z_0;
import java.io.ByteArrayInputStream;
import java.io.DataInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.InputStream;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Timer;
import java.util.TimerTask;
import java.util.TreeMap;
import org.eclipse.swt.widgets.Display;

public final class i {
    private Timer D = Win.b;
    Timer a = Win.c;
    private b E = null;
    int b = 0;
    boolean c = false;
    boolean d = false;
    private az F;
    as_0 e;
    int f = 0;
    int g = 0;
    HashMap h = new HashMap();
    private ArrayList G = new ArrayList();
    private HashMap H;
    private HashMap I;
    private HashMap J;
    int i;
    String j;
    HashMap k;
    private HashMap K = new HashMap();
    boolean l = false;
    boolean m = false;
    int n = 0;
    int o = 200;
    boolean p = true;
    private int L = 0;
    private int M = 0;
    private int N = -1;
    am q = null;
    int r;
    private int O;
    private int P;
    private ArrayList Q = new ArrayList();
    private int R = 0;
    private int S;
    private int T = -1;
    private int U;
    private boolean V = true;
    private short W = (short)-1;
    private HashMap X = new HashMap();
    private HashMap Y = new HashMap();
    private ArrayList Z = new ArrayList();
    private ArrayList aa = new ArrayList();
    private ArrayList ab = new ArrayList();
    ArrayList s = new ArrayList();
    private ArrayList ac = new ArrayList();
    private ArrayList ad = new ArrayList();
    private ArrayList ae = new ArrayList();
    private HashMap af = new HashMap();
    private HashMap ag = new HashMap();
    private HashMap ah = new HashMap();
    s t;
    private int ai = 0;
    ArrayList u = new ArrayList();
    long v;
    long w;
    long x;
    long y;
    int z = 0;
    aq A;
    int B;
    private static String[] aj = new String[]{Trans.b("\u6467\u6bc1\u6c34\u6676\u5854\u6570\u6392\u540d"), Trans.b("\u6467\u6bc1\u9632\u5fa1\u5854\u6570\u6392\u540d"), Trans.b("\u6740\u654c\u6570\u6392\u540d"), Trans.b("\u6740\u602a\u6570\u6392\u540d"), Trans.b("\u603b\u4f24\u5bb3\u8f93\u51fa\u6392\u540d"), Trans.b("\u603b\u7597\u4f24\u8f93\u51fa\u6392\u540d"), Trans.b("\u603b\u63a7\u5236\u548c\u635f\u76ca\u8f93\u51fa\u6392\u540d"), Trans.b("\u603b\u589e\u76ca\u8f93\u51fa\u6392\u540d"), Trans.b("\u603b\u89e3\u635f\u76ca\u6570\u6392\u540d"), Trans.b("\u603b\u89e3\u589e\u76ca\u6570\u6392\u540d"), Trans.b("\u603b\u590d\u6d3b\u4eba\u6570\u6392\u540d"), Trans.b("\u6700\u9ad8\u5355\u4f24\u8f93\u51fa\u6392\u540d"), Trans.b("\u6700\u9ad8\u7fa4\u4f24\u8f93\u51fa\u6392\u540d"), Trans.b("\u6700\u9ad8\u5355\u7597\u8f93\u51fa\u6392\u540d"), Trans.b("\u6700\u9ad8\u7fa4\u7597\u8f93\u51fa\u6392\u540d")};
    private long ak;
    private long al = 0L;
    private int am = 0;
    private int an;
    public HashMap C = new HashMap();
    private long ao = 0L;
    private int ap = 0;
    private h_0 aq = null;
    private h_0 ar = null;
    private int[] as = new int[]{16384, 2048, 8192, 1024, 4096, 384, 1536, 128, 512, 64, 128};
    private int at = 0;
    private i_0 au = null;

    public i() {
        FileInputStream fileInputStream;
        byte[] byArray;
        byte[] byArray2;
        int n2;
        this.F = az.a();
        this.e = as_0.a();
        String[] stringArray = null;
        Object object = new File("version/map.gz");
        if (((File)object).exists()) {
            n2 = (int)((File)object).length();
            byArray2 = new byte[n2];
            object = new FileInputStream((File)object);
            ((FileInputStream)object).read(byArray2);
            ((FileInputStream)object).close();
            object = al_0.b(byArray2);
            stringArray = new String((byte[])object, "GBK").split("\r\n--\r\n");
        }
        this.H = new HashMap();
        if (stringArray != null) {
            String[] stringArray2 = stringArray[0].split("\r\n-\r\n");
            for (int i2 = 0; i2 < stringArray2.length; i2 += 2) {
                int n3 = Integer.parseInt(stringArray2[i2]);
                this.b(n3, stringArray2[i2 + 1]);
            }
        }
        if (((File)(object = new File("terrain"))).exists()) {
            File[] fileArray = ((File)object).listFiles();
            for (int i3 = 0; i3 < fileArray.length; ++i3) {
                int n4;
                if (fileArray[i3].isDirectory() || this.H.containsKey(n4 = Integer.parseInt(((String)(object = fileArray[i3].getName())).substring(0, ((String)object).indexOf("."))))) continue;
                int n5 = (int)fileArray[i3].length();
                byArray = new byte[n5];
                fileInputStream = new FileInputStream(fileArray[i3]);
                ((InputStream)fileInputStream).read(byArray);
                ((InputStream)fileInputStream).close();
                this.b(n4, new String(byArray, "GBK"));
            }
        }
        this.J = new HashMap();
        if (stringArray != null) {
            String[] stringArray3 = stringArray[1].split("\r\n-\r\n");
            for (int i4 = 0; i4 < stringArray3.length; i4 += 2) {
                int n6 = Integer.parseInt(stringArray3[i4]);
                this.c(n6, stringArray3[i4 + 1]);
            }
        }
        if (((File)(object = new File("map"))).exists()) {
            File[] fileArray = ((File)object).listFiles();
            for (int i5 = 0; i5 < fileArray.length; ++i5) {
                int n7;
                if (fileArray[i5].isDirectory() || this.J.containsKey(n7 = Integer.parseInt(((String)(object = fileArray[i5].getName())).substring(0, ((String)object).indexOf("."))))) continue;
                int n8 = (int)fileArray[i5].length();
                byArray = new byte[n8];
                fileInputStream = new FileInputStream(fileArray[i5]);
                ((InputStream)fileInputStream).read(byArray);
                ((InputStream)fileInputStream).close();
                this.c(n7, new String(byArray, "GBK"));
            }
        }
        this.I = new HashMap();
        if (stringArray != null) {
            String[] stringArray4 = stringArray[2].split("\r\n-\r\n");
            for (int i6 = 0; i6 < stringArray4.length; i6 += 2) {
                int n9 = Integer.parseInt(stringArray4[i6]);
                this.d(n9, stringArray4[i6 + 1]);
            }
        }
        if (((File)(object = new File("step"))).exists()) {
            File[] fileArray = ((File)object).listFiles();
            for (int i7 = 0; i7 < fileArray.length; ++i7) {
                int n10;
                if (fileArray[i7].isDirectory() || this.I.containsKey(n10 = Integer.parseInt(((String)(object = fileArray[i7].getName())).substring(0, ((String)object).indexOf("."))))) continue;
                int n11 = (int)fileArray[i7].length();
                byArray = new byte[n11];
                fileInputStream = new FileInputStream(fileArray[i7]);
                ((InputStream)fileInputStream).read(byArray);
                ((InputStream)fileInputStream).close();
                this.d(n10, new String(byArray, "GBK"));
            }
        }
        object = new File("config/public.ini");
        n2 = (int)((File)object).length();
        byArray2 = new byte[n2];
        object = new FileInputStream((File)object);
        ((InputStream)object).read(byArray2);
        ((InputStream)object).close();
        object = new String(byArray2, "GBK");
        int n12 = ((String)object).indexOf("turnSpeakType=");
        if (n12 != -1) {
            this.o = Integer.parseInt(((String)object).substring(n12 + 14, ((String)object).indexOf("\r\n", n12 + 14)));
            if ((this.o & 0x80000) != 0) {
                r_0.a = new SimpleDateFormat(Trans.b("yyyy\u5e74MM\u6708dd\u65e5; HH\u70b9mm\u5206ss\u79d2"), Locale.US);
            }
        }
        if ((n12 = ((String)object).indexOf("useSpeak=")) != -1) {
            this.p = ((String)object).substring(n12 + 9, ((String)object).indexOf("\r\n", n12 + 9)).trim().equals("true");
        }
        boolean bl2 = true;
        n12 = ((String)object).indexOf("closeAfterSendMsg=");
        if (n12 != -1) {
            bl2 = ((String)object).substring(n12 + 18, ((String)object).indexOf("\r\n", n12 + 18)).trim().equals("true");
        }
        this.t = new s(this, bl2);
        this.X.put(0, Trans.b("\u7269\u54c1"));
        this.X.put(1, Trans.b("\u88c5\u5907"));
        this.X.put(2, Trans.b("\u878d\u5408\u517d"));
        this.X.put(3, Trans.b("\u5ba0\u7269"));
        this.X.put(4, Trans.b("\u6218\u6597\u6280\u80fd"));
        this.X.put(5, Trans.b("\u5929\u8d4b\u6280\u80fd"));
        this.X.put(6, Trans.b("\u751f\u6d3b\u6280\u80fd"));
        this.Y.put(0, Trans.b("\u6240\u6709\u7269\u54c1"));
        this.Y.put(1, Trans.b("\u65e5\u5e38\u7269\u54c1"));
        this.Y.put(2, Trans.b("\u836f\u54c1\u548c\u98df\u7269"));
        this.Y.put(3, Trans.b("\u91c7\u96c6\u7269\u54c1"));
        this.Y.put(4, Trans.b("\u6750\u6599\u7269\u54c1"));
        this.Y.put(5, Trans.b("\u5b9d\u77f3\u548c\u5f3a\u5316\u7269\u54c1"));
        this.a.schedule((TimerTask)new n_0(this), 60L, 60L);
    }

    private void b(int n2, String stringArray) {
        stringArray = stringArray.split("\r\n\r\n");
        Object object = stringArray[0].split("\r\n");
        an_0 an_02 = new an_0();
        int n3 = n2;
        an_0 an_03 = an_02;
        an_02.a = n3;
        String string = object[1];
        an_03 = an_02;
        an_02.c = string;
        int n4 = Integer.parseInt(object[3]);
        an_03 = an_02;
        an_02.b = n4;
        Object object2 = object = new HashMap();
        an_03 = an_02;
        an_02.d = object2;
        an_03 = an_02;
        if (an_03.b == 0) {
            for (int i2 = 1; i2 < stringArray.length; ++i2) {
                object2 = stringArray[i2].split("\r\n");
                int n5 = Integer.parseInt(object2[0]);
                for (int i3 = 0; i3 < 2; ++i3) {
                    int n6;
                    String[] stringArray2 = ((String)object2[i3 + 1]).split("=");
                    ArrayList<Integer> arrayList = new ArrayList<Integer>();
                    arrayList.add(Integer.parseInt(stringArray2[0]));
                    stringArray2 = stringArray2[1].split(",");
                    for (int i4 = 0; i4 < stringArray2.length; ++i4) {
                        int n7 = stringArray2[i4].indexOf("-");
                        if (n7 != -1) {
                            n6 = Integer.parseInt(stringArray2[i4].substring(0, n7));
                            n7 = Integer.parseInt(stringArray2[i4].substring(n7 + 1, stringArray2[i4].length()));
                            while (n6 <= n7) {
                                arrayList.add(n6);
                                ++n6;
                            }
                            continue;
                        }
                        arrayList.add(Integer.parseInt(stringArray2[i4]));
                    }
                    Object[] objectArray = arrayList.toArray();
                    int[] nArray = new int[objectArray.length];
                    for (n6 = 0; n6 < objectArray.length; ++n6) {
                        nArray[n6] = (Integer)objectArray[n6];
                    }
                    ((HashMap)object).put((n5 << 1) + i3, nArray);
                }
            }
        } else {
            ((HashMap)object).put(0, new int[]{Integer.parseInt(stringArray[1])});
        }
        this.H.put(n2, an_02);
    }

    private void c(int n2, String stringArray) {
        float f2;
        Object object;
        Object object2;
        String[] stringArray2;
        int n3;
        stringArray = stringArray.split("\r\n\r\n");
        Object object3 = stringArray[0].split("\r\n");
        x_0 x_02 = new x_0();
        Object object4 = object3[0];
        object3 = x_02;
        x_02.a = object4;
        object3 = new ArrayList();
        object4 = stringArray[1].split("\r\n");
        for (n3 = 0; n3 < ((String[])object4).length; ++n3) {
            stringArray2 = object4[n3].split(",");
            object2 = new c();
            int n4 = Integer.parseInt(stringArray2[0]);
            object = object2;
            object2.a = n4;
            n4 = Integer.parseInt(stringArray2[1]);
            object = object2;
            object2.b = n4;
            n4 = Integer.parseInt(stringArray2[2]);
            object = object2;
            object2.c = n4;
            n4 = Integer.parseInt(stringArray2[3]);
            object = object2;
            object2.d = n4;
            n4 = Integer.parseInt(stringArray2[4]);
            object = object2;
            object2.e = n4;
            String string = stringArray2[5];
            object = object2;
            object2.f = string;
            f2 = Float.parseFloat(stringArray2[6]);
            object = object2;
            object2.g = f2;
            ((ArrayList)object3).add(object2);
        }
        object4 = object3;
        object3 = x_02;
        x_02.c = object4;
        object3 = new ArrayList();
        object4 = stringArray[2].split("\r\n");
        for (n3 = 0; n3 < ((String[])object4).length; ++n3) {
            stringArray2 = object4[n3].split(",");
            if (stringArray2.length < 7) continue;
            object2 = new c();
            int n5 = Integer.parseInt(stringArray2[0]);
            object = object2;
            object2.a = n5;
            n5 = Integer.parseInt(stringArray2[1]);
            object = object2;
            object2.b = n5;
            n5 = Integer.parseInt(stringArray2[2]);
            object = object2;
            object2.c = n5;
            n5 = Integer.parseInt(stringArray2[3]);
            object = object2;
            object2.d = n5;
            n5 = Integer.parseInt(stringArray2[4]);
            object = object2;
            object2.e = n5;
            String string = stringArray2[5];
            object = object2;
            object2.f = string;
            f2 = Float.parseFloat(stringArray2[6]);
            object = object2;
            object2.g = f2;
            ((ArrayList)object3).add(object2);
        }
        object4 = object3;
        object3 = x_02;
        x_02.e = object4;
        object3 = new ArrayList();
        object4 = stringArray[3].split("\r\n");
        for (n3 = 0; n3 < ((String[])object4).length; ++n3) {
            stringArray2 = object4[n3].split(",");
            if (stringArray2.length < 7) continue;
            object2 = new c();
            int n6 = Integer.parseInt(stringArray2[0]);
            object = object2;
            object2.a = n6;
            n6 = Integer.parseInt(stringArray2[1]);
            object = object2;
            object2.b = n6;
            n6 = Integer.parseInt(stringArray2[2]);
            object = object2;
            object2.c = n6;
            n6 = Integer.parseInt(stringArray2[3]);
            object = object2;
            object2.d = n6;
            n6 = Integer.parseInt(stringArray2[4]);
            object = object2;
            object2.e = n6;
            String string = stringArray2[5];
            object = object2;
            object2.f = string;
            f2 = Float.parseFloat(stringArray2[6]);
            object = object2;
            object2.g = f2;
            ((ArrayList)object3).add(object2);
        }
        object4 = object3;
        object3 = x_02;
        x_02.b = object4;
        ArrayList<i_0> arrayList = new ArrayList<i_0>();
        for (int i2 = 4; i2 < stringArray.length; ++i2) {
            object2 = stringArray[i2].split("\r\n");
            int n7 = Integer.parseInt(object2[0]);
            object4 = object2[1];
            String[] stringArray3 = object2[2].split(",");
            ArrayList<v_0> arrayList2 = new ArrayList<v_0>();
            for (int i3 = 0; i3 < stringArray3.length; i3 += 2) {
                v_0 v_02 = new v_0();
                int n8 = Integer.parseInt(stringArray3[i3]);
                object = v_02;
                v_02.a = n8;
                n8 = Integer.parseInt(stringArray3[i3 + 1]);
                object = v_02;
                v_02.b = n8;
                arrayList2.add(v_02);
            }
            stringArray3 = object2[3].split(",");
            ArrayList<String[]> arrayList3 = new ArrayList<String[]>();
            for (int i4 = 0; i4 < stringArray3.length; i4 += 2) {
                object2 = new at();
                int n9 = Integer.parseInt(stringArray3[i4]);
                object = object2;
                object2.b = n9;
                float f3 = Float.parseFloat(stringArray3[i4 + 1]);
                object = object2;
                object2.f = f3;
                arrayList3.add((String[])object2);
            }
            arrayList.add(new i_0(null, null, n7, (String)object4, arrayList2, arrayList3));
        }
        object4 = arrayList;
        object3 = x_02;
        x_02.d = object4;
        this.J.put(n2, x_02);
    }

    private void d(int n2, String stringArray) {
        am_0 am_02 = new am_0();
        stringArray = stringArray.split("\r\n\r\n");
        for (int i2 = 0; i2 < stringArray.length; ++i2) {
            int n3;
            int n4;
            Object object = stringArray[i2].split("\r\n");
            String[] stringArray2 = object[0].split(",");
            object = object[1].split("=");
            ArrayList<Integer> arrayList = new ArrayList<Integer>();
            arrayList.add(Integer.parseInt(object[0]));
            object = object[1].split(",");
            for (int i3 = 0; i3 < ((String[])object).length; ++i3) {
                int n5 = object[i3].indexOf("-");
                if (n5 != -1) {
                    n4 = Integer.parseInt(object[i3].substring(0, n5));
                    n3 = Integer.parseInt(object[i3].substring(n5 + 1, object[i3].length()));
                    for (n5 = n4; n5 <= n3; ++n5) {
                        arrayList.add(n5);
                    }
                    continue;
                }
                arrayList.add(Integer.parseInt(object[i3]));
            }
            Object[] objectArray = arrayList.toArray();
            int[] nArray = new int[objectArray.length];
            for (n4 = 0; n4 < objectArray.length; ++n4) {
                nArray[n4] = (Integer)objectArray[n4];
            }
            for (n4 = 0; n4 < stringArray2.length; ++n4) {
                n3 = Integer.parseInt(stringArray2[n4]);
                object = am_02;
                object.a.put(n3, nArray);
            }
        }
        this.I.put(n2, am_02);
    }

    public final void a(byte[] objectArray) {
        int n2;
        int n3;
        String[] stringArray = new String(al_0.b(objectArray), "GBK").split("\r\n--\r\n");
        objectArray = stringArray;
        String[] stringArray2 = stringArray[0].split("\r\n-\r\n");
        for (n3 = 0; n3 < stringArray2.length; n3 += 2) {
            n2 = Integer.parseInt(stringArray2[n3]);
            this.b(n2, stringArray2[n3 + 1]);
        }
        stringArray2 = objectArray[1].split("\r\n-\r\n");
        for (n3 = 0; n3 < stringArray2.length; n3 += 2) {
            n2 = Integer.parseInt(stringArray2[n3]);
            this.c(n2, stringArray2[n3 + 1]);
        }
        stringArray2 = objectArray[2].split("\r\n-\r\n");
        for (n3 = 0; n3 < stringArray2.length; n3 += 2) {
            n2 = Integer.parseInt(stringArray2[n3]);
            this.d(n2, stringArray2[n3 + 1]);
        }
    }

    public final synchronized ArrayList a() {
        return this.Q;
    }

    public final synchronized void a(c_0 c_02, short s2) {
        c_0 c_03;
        block13: {
            block15: {
                block14: {
                    if (this.Q.size() <= 0) break block13;
                    c_03 = (c_0)this.Q.get(this.Q.size() - 1);
                    if ((c_03.b & 8) != 8) break block14;
                    c_0 c_04 = (c_0)this.Q.get(this.Q.size() - 1);
                    c_03 = c_04;
                    c_03 = c_02;
                    if (c_04.c == c_03.c) break block14;
                    c_03 = c_02;
                    if ((c_03.b & 0x10) != 16) break block15;
                }
                c_03 = (c_0)this.Q.get(this.Q.size() - 1);
                if ((c_03.b & 0x10) != 16) break block13;
                c_03 = (c_0)this.Q.get(this.Q.size() - 2);
                if ((c_03.b & 8) != 8) break block13;
                c_0 c_05 = (c_0)this.Q.get(this.Q.size() - 2);
                c_03 = c_05;
                c_03 = c_02;
                if (c_05.c == c_03.c) break block13;
            }
            return;
        }
        boolean bl2 = this.Q.size() > 0;
        for (int i2 = 0; i2 < this.Q.size(); ++i2) {
            c_0 c_06 = (c_0)this.Q.get(i2);
            c_03 = c_06;
            c_03 = c_02;
            if (c_06.c != c_03.c) continue;
            c_03 = (c_0)this.Q.get(i2);
            if ((c_03.b & 4) == 4) {
                return;
            }
            c_03 = c_02;
            if ((c_03.b & 0x20) != 0) continue;
            this.Q.remove(i2);
        }
        c_03 = c_02;
        if ((c_03.b & 1) == 1) {
            this.Q.clear();
        }
        if (this.Q.size() > 0) {
            c_03 = (c_0)this.Q.get(this.Q.size() - 1);
            if ((c_03.b & 0x10) == 16) {
                this.Q.remove(this.Q.size() - 1);
            }
        }
        this.Q.add(c_02);
        this.D();
        this.a(0L);
        if (s2 > 0) {
            az.a(s2);
        } else if (bl2) {
            az.a(al_0.b("DIALOG_ADD"));
        } else {
            az.a(al_0.b("DIALOG_OPEN"));
        }
        String string = c_02.b();
        if (!string.startsWith(")")) {
            this.e.a(this.a(string), 9);
        }
    }

    public final synchronized void b() {
        this.Q.clear();
        az.a(al_0.b("DIALOG_AUTO_CLOSE"));
    }

    public final synchronized void c() {
        if (this.Q.size() == 0) {
            return;
        }
        c_0 c_02 = (c_0)this.Q.get(this.Q.size() - 1);
        Object object = c_02;
        if (c_02.f > 0) {
            object = c_02;
            int n2 = ((c_0)object).f - 1;
            object = c_02;
            c_02.f = n2;
        } else {
            object = c_02;
            if (((c_0)object).e > 0) {
                object = c_02;
                int n3 = ((c_0)object).e - 1;
                object = c_02;
                c_02.e = n3;
                object = c_02.c();
                if ((((d_0)object).a & 0x800) == 0) {
                    n3 = c_02.d().length - 1;
                    object = c_02;
                    c_02.f = n3;
                } else {
                    n3 = 0;
                    object = c_02;
                    c_02.f = n3;
                }
            }
        }
        if (c_02.f() <= 0) {
            object = c_02.c();
            if ((((d_0)object).a & 8) == 8) {
                az.a(al_0.b("DIALOG_MOVE2"));
            } else {
                az.a(al_0.b("DIALOG_MOVE"));
            }
        } else {
            az.a(c_02.f());
        }
        this.e.a(this.a(c_02.e()), 9);
    }

    /*
     * Unable to fully structure code
     */
    public final synchronized void d() {
        if (this.Q.size() == 0) {
            return;
        }
        var1_1 = (c_0)this.Q.get(this.Q.size() - 1);
        var2_2 = var1_1.c();
        if ((var2_2.a & 2048) == 2048) ** GOTO lbl-1000
        var2_2 = var1_1;
        if (var1_1.d().length > var2_2.f + 1) {
            var2_2 = var1_1;
            var3_3 = var2_2.f + 1;
            var2_2 = var1_1;
            var1_1.f = var3_3;
        } else lbl-1000:
        // 2 sources

        {
            v0 = var1_1;
            var2_2 = v0;
            var2_2 = var1_1;
            if (((ArrayList)v0.g.get(var2_2.d)).size() > var2_2.e + 1) {
                var2_2 = var1_1;
                var3_4 = var2_2.e + 1;
                var2_2 = var1_1;
                var1_1.e = var3_4;
                var3_4 = 0;
                var2_2 = var1_1;
                var1_1.f = var3_4;
            }
        }
        if (var1_1.f() <= 0) {
            var2_2 = var1_1.c();
            if ((var2_2.a & 8) == 8) {
                az.a(al_0.b("DIALOG_MOVE2"));
            } else {
                az.a(al_0.b("DIALOG_MOVE"));
            }
        } else {
            az.a(var1_1.f());
        }
        this.e.a(this.a(var1_1.e()), 9);
    }

    public final synchronized void e() {
        int n2;
        if (this.Q.size() == 0) {
            return;
        }
        c_0 c_02 = (c_0)this.Q.get(this.Q.size() - 1);
        Object object = c_02;
        if (c_02.d > 0) {
            object = c_02;
            n2 = ((c_0)object).d - 1;
            object = c_02;
            c_02.d = n2;
        } else {
            object = c_02;
            n2 = ((c_0)object).g.size() - 1;
            object = c_02;
            c_02.d = n2;
            az.a(al_0.b("DIALOG_TURN_PAGE"));
        }
        n2 = 0;
        object = c_02;
        c_02.e = n2;
        n2 = 0;
        object = c_02;
        c_02.f = n2;
        if (c_02.f() <= 0) {
            object = c_02.c();
            if ((((d_0)object).a & 8) == 8) {
                az.a(al_0.b("DIALOG_MOVE2"));
            } else {
                az.a(al_0.b("DIALOG_MOVE"));
            }
        } else {
            az.a(c_02.f());
        }
        this.e.a(this.a(c_02.b()), 9);
    }

    public final synchronized void f() {
        int n2;
        if (this.Q.size() == 0) {
            return;
        }
        c_0 c_02 = (c_0)this.Q.get(this.Q.size() - 1);
        Object object = c_02;
        object = c_02;
        if (c_02.d + 1 < ((c_0)object).g.size()) {
            object = c_02;
            n2 = ((c_0)object).d + 1;
            object = c_02;
            c_02.d = n2;
        } else {
            n2 = 0;
            object = c_02;
            c_02.d = n2;
            az.a(al_0.b("DIALOG_TURN_PAGE"));
        }
        n2 = 0;
        object = c_02;
        c_02.e = n2;
        n2 = 0;
        object = c_02;
        c_02.f = n2;
        if (c_02.f() <= 0) {
            object = c_02.c();
            if ((((d_0)object).a & 8) == 8) {
                az.a(al_0.b("DIALOG_MOVE2"));
            } else {
                az.a(al_0.b("DIALOG_MOVE"));
            }
        } else {
            az.a(c_02.f());
        }
        this.e.a(this.a(c_02.b()), 9);
    }

    public final synchronized void g() {
        if (this.Q.size() == 0) {
            return;
        }
        c_0 c_02 = (c_0)this.Q.get(this.Q.size() - 1);
        int n2 = 0;
        Object object = c_02;
        c_02.d = n2;
        n2 = 0;
        object = c_02;
        c_02.e = n2;
        n2 = 0;
        object = c_02;
        c_02.f = n2;
        if (c_02.f() <= 0) {
            object = c_02.c();
            if ((((d_0)object).a & 8) == 8) {
                az.a(al_0.b("DIALOG_MOVE2"));
            } else {
                az.a(al_0.b("DIALOG_MOVE"));
            }
        } else {
            az.a(c_02.f());
        }
        this.e.a(this.a(c_02.b()), 9);
    }

    public final synchronized void h() {
        if (this.Q.size() == 0) {
            return;
        }
        c_0 c_02 = (c_0)this.Q.get(this.Q.size() - 1);
        Object object = c_02;
        int n2 = ((c_0)object).g.size() - 1;
        object = c_02;
        c_02.d = n2;
        n2 = 0;
        object = c_02;
        c_02.e = n2;
        n2 = 0;
        object = c_02;
        c_02.f = n2;
        if (c_02.f() <= 0) {
            object = c_02.c();
            if ((((d_0)object).a & 8) == 8) {
                az.a(al_0.b("DIALOG_MOVE2"));
            } else {
                az.a(al_0.b("DIALOG_MOVE"));
            }
        } else {
            az.a(c_02.f());
        }
        this.e.a(this.a(c_02.b()), 9);
    }

    public final synchronized void i() {
        if (this.Q.size() == 0) {
            return;
        }
        c_0 c_02 = (c_0)this.Q.get(this.Q.size() - 1);
        d_0 d_02 = c_02.c();
        Object object = d_02;
        if ((d_02.a & 0x2000) == 8192) {
            d_0 d_03 = d_02;
            object = d_03;
            object = d_02;
            r_0.a(8, d_03.d[((d_0)object).d.length - 1]);
            return;
        }
        object = d_02;
        if ((((d_0)object).a & 0x40) == 0) {
            return;
        }
        c_0 c_03 = c_02;
        object = c_03;
        c_0 c_04 = c_02;
        object = c_04;
        object = d_02;
        r_0.b(c_03.a, c_04.c, ((d_0)object).d);
    }

    public final synchronized boolean a(Win win) {
        return this.a(win, 0);
    }

    private synchronized boolean a(Win win, int n2) {
        Object object;
        d_0 d_02;
        block98: {
            int n3;
            c_0 c_02;
            block99: {
                Object object2;
                if (this.Q.size() == 0) {
                    return false;
                }
                if (n2 == 0) {
                    az.a(al_0.b("DIALOG_ENTER"));
                }
                c_02 = (c_0)this.Q.get(this.Q.size() - 1);
                d_02 = c_02.c();
                if (n2 <= 0) {
                    object = d_02;
                    if ((((d_0)object).a & 1) == 1) {
                        if (win != null) {
                            win.a(c_02, this.a(d_02.a()), 0);
                        }
                        return false;
                    }
                }
                if (n2 <= 0) {
                    object = d_02;
                    if ((((d_0)object).a & 0x80) == 128) {
                        if (win != null) {
                            win.a(c_02, this.a(d_02.a()), 1);
                        }
                        return false;
                    }
                }
                if (n2 <= 0) {
                    object = d_02;
                    if ((((d_0)object).a & 0x800) == 2048) {
                        c_0 c_03 = new c_0();
                        int n4 = 16;
                        object = c_03;
                        c_03.b = n4;
                        d_0 d_03 = new d_0();
                        String[] stringArray = new String[]{d_02.a()};
                        object = d_03;
                        d_03.j = stringArray;
                        ArrayList<d_0> arrayList = new ArrayList<d_0>();
                        arrayList.add(d_03);
                        object = c_03;
                        ((c_0)object).g.add(arrayList);
                        int n5 = 0;
                        while (true) {
                            object = d_02;
                            if (n5 >= ((d_0)object).j.length) break;
                            d_03 = new d_0();
                            int n6 = 1024;
                            object = d_03;
                            d_03.a = n6;
                            Object[] objectArray = new int[]{n5};
                            object = d_03;
                            d_03.d = objectArray;
                            String[] stringArray2 = new String[1];
                            object = d_02;
                            stringArray2[0] = ((d_0)object).j[n5];
                            objectArray = stringArray2;
                            object = d_03;
                            d_03.j = (String[])objectArray;
                            object = d_02;
                            if (((d_0)object).l != null) {
                                object = d_02;
                                if (((d_0)object).l.length > n5) {
                                    object = d_02;
                                    short s2 = ((d_0)object).l[n5];
                                    object = d_03;
                                    d_03.k = s2;
                                }
                            }
                            arrayList = new ArrayList<d_0>();
                            arrayList.add(d_03);
                            object = c_03;
                            ((c_0)object).g.add(arrayList);
                            ++n5;
                        }
                        this.a(c_03, (short)0);
                        return false;
                    }
                }
                if (n2 <= 0) {
                    object = d_02;
                    if ((((d_0)object).a & 0x20) == 32) {
                        d_0 d_04 = d_02;
                        object = d_04;
                        object = d_02;
                        if (d_04.d[((d_0)object).d.length - 1] == 0) {
                            d_0 d_05 = d_02;
                            object = d_05;
                            object = d_02;
                            d_05.d[((d_0)object).d.length - 1] = 1;
                            this.e.a(Trans.b("\u5df2\u9009\u4e2d"), 9);
                        } else {
                            d_0 d_06 = d_02;
                            object = d_06;
                            object = d_02;
                            d_06.d[((d_0)object).d.length - 1] = 0;
                            this.e.a(Trans.b("\u672a\u9009\u4e2d"), 9);
                        }
                        object = d_02;
                        if ((((d_0)object).a & 8) == 0) {
                            return false;
                        }
                    }
                }
                if (n2 <= 1) {
                    object = d_02;
                    if ((((d_0)object).a & 2) == 2) {
                        c_0 c_04 = new c_0();
                        int n7 = 16;
                        object = c_04;
                        c_04.b = n7;
                        d_0 d_07 = new d_0();
                        String[] stringArray = new String[1];
                        ArrayList<d_0> arrayList = d_02;
                        stringArray[0] = ((d_0)((Object)arrayList)).a(((d_0)((Object)arrayList)).f);
                        String[] stringArray3 = stringArray;
                        object = d_07;
                        d_07.j = stringArray3;
                        arrayList = new ArrayList<d_0>();
                        arrayList.add(d_07);
                        object = c_04;
                        ((c_0)object).g.add(arrayList);
                        d_07 = new d_0();
                        int n8 = 1024;
                        object = d_07;
                        d_07.a = n8;
                        Object[] objectArray = new int[]{-1};
                        object = d_07;
                        d_07.d = objectArray;
                        objectArray = new String[]{Trans.b("\u786e\u5b9a")};
                        object = d_07;
                        d_07.j = (String[])objectArray;
                        arrayList = new ArrayList<d_0>();
                        arrayList.add(d_07);
                        object = c_04;
                        ((c_0)object).g.add(arrayList);
                        d_07 = new d_0();
                        int n9 = 1024;
                        object = d_07;
                        d_07.a = n9;
                        Object[] objectArray2 = new int[]{-2};
                        object = d_07;
                        d_07.d = objectArray2;
                        objectArray2 = new String[]{Trans.b("\u53d6\u6d88")};
                        object = d_07;
                        d_07.j = (String[])objectArray2;
                        arrayList = new ArrayList<d_0>();
                        arrayList.add(d_07);
                        object = c_04;
                        ((c_0)object).g.add(arrayList);
                        this.a(c_04, (short)0);
                        return false;
                    }
                }
                object = d_02;
                if ((((d_0)object).a & 0x200000) == 0x200000) {
                    StringBuilder stringBuilder = new StringBuilder();
                    int n10 = 0;
                    while (true) {
                        object = c_02;
                        if (n10 >= ((c_0)object).g.size()) break;
                        if (n10 > 0) {
                            stringBuilder.append("\r\n");
                        }
                        object = c_02;
                        object2 = (ArrayList)((c_0)object).g.get(n10);
                        block4: for (n3 = 0; n3 < ((ArrayList)object2).size(); ++n3) {
                            d_0 d_08;
                            if (n3 > 0) {
                                stringBuilder.append(" | ");
                            }
                            if ((d_08 = (d_0)((ArrayList)object2).get(n3)).d() != null && !d_08.d().equals("")) {
                                stringBuilder.append(d_08.d()).append(";");
                            }
                            int n11 = 0;
                            while (true) {
                                object = d_08;
                                if (n11 >= ((d_0)object).j.length) continue block4;
                                if (n11 > 0) {
                                    stringBuilder.append(";");
                                }
                                object = d_08;
                                stringBuilder.append(((d_0)object).j[n11]);
                                ++n11;
                            }
                        }
                        ++n10;
                    }
                    game.a.a(stringBuilder.toString().replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", ""));
                    this.e.a(Trans.b("\u62f7\u8d1d"), 9);
                }
                object = d_02;
                if ((((d_0)object).a & 0x1000) == 4096) {
                    win.close();
                    return false;
                }
                object = d_02;
                if ((((d_0)object).a & 0x100000) == 0x100000) {
                    object = d_02;
                    r_0.a(0, 19, ((d_0)object).d);
                }
                object = d_02;
                if ((((d_0)object).a & 0x200) == 512) {
                    try {
                        Runtime.getRuntime().exec("rundll32 url.dll,FileProtocolHandler " + d_02.c());
                    }
                    catch (Exception exception) {}
                    return false;
                }
                object = d_02;
                if ((((d_0)object).a & 0x4000) == 16384) {
                    object = d_02;
                    win.a(this.t, ((d_0)object).d[0]);
                } else {
                    object = d_02;
                    if ((((d_0)object).a & 0x8000) == 32768) {
                        this.t.g = 2;
                        win.a(this.t);
                    } else {
                        object = d_02;
                        if ((((d_0)object).a & 0x20000) == 131072) {
                            if (d_02.c() != null) {
                                game.a.a(d_02.c().replace("|", "\r\n"));
                            }
                        } else {
                            object = d_02;
                            if ((((d_0)object).a & 0x400000) == 0x400000) {
                                r_0.h();
                            } else {
                                object = d_02;
                                if ((((d_0)object).a & 0x80000) == 524288) {
                                    object = d_02;
                                    n2 = ((d_0)object).d[0];
                                    object2 = win;
                                    win.w = n2;
                                    r_0 r_02 = r_0.a();
                                    if (r_02 != null) {
                                        object = r_02;
                                        if (((r_0)object).f != null) {
                                            object = r_02;
                                            if (!((r_0)object).f.equals("")) {
                                                Display.getDefault().syncExec((Runnable)new du_0((Win)((Object)object2), r_02));
                                            }
                                        }
                                    }
                                } else {
                                    object = d_02;
                                    if ((((d_0)object).a & 0x800000) == 0x800000) {
                                        object2 = win;
                                        win.z = 0;
                                        r_0 r_03 = r_0.a();
                                        if (r_03 != null) {
                                            object = r_03;
                                            if (((r_0)object).f != null) {
                                                object = r_03;
                                                if (!((r_0)object).f.equals("")) {
                                                    Display.getDefault().syncExec((Runnable)new ck((Win)((Object)object2), r_03));
                                                }
                                            }
                                        }
                                    } else {
                                        object = d_02;
                                        if ((((d_0)object).a & 0x1000000) == 0x1000000) {
                                            object = d_02;
                                            if (((d_0)object).d[0] <= 0) {
                                                this.T();
                                                return false;
                                            }
                                            object = d_02;
                                            if (((d_0)object).d.length == 1) {
                                                object = d_02;
                                                this.b(win, ((d_0)object).d[0]);
                                                return false;
                                            }
                                            object = d_02;
                                            if (((d_0)object).d[1] == 0) {
                                                if (d_02.c() != null && !d_02.c().equals("")) {
                                                    object = d_02;
                                                    this.t.a(((d_0)object).d[0], d_02.c());
                                                } else {
                                                    d_0 d_09 = d_02;
                                                    object = d_09;
                                                    object = d_02;
                                                    this.t.a(d_09.d[0], ((d_0)object).j[0]);
                                                }
                                                this.e.a(Trans.b("\u5df2\u5c4f\u853d"), 9);
                                            } else {
                                                object = d_02;
                                                if (((d_0)object).d[1] == 1) {
                                                    object = d_02;
                                                    n2 = ((d_0)object).d[0];
                                                    object2 = this.t;
                                                    LinkedHashMap linkedHashMap = ((s)object2).v();
                                                    linkedHashMap.remove(n2);
                                                    ((s)object2).w();
                                                    this.e.a(Trans.b("\u5df2\u89e3\u9664"), 9);
                                                }
                                            }
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
                object = d_02;
                if ((((d_0)object).a & 0x400) == 1024) {
                    this.Q.remove(this.Q.size() - 1);
                    d_0 d_010 = d_02;
                    object = d_010;
                    object = d_02;
                    this.a(null, win, d_010.d[((d_0)object).d.length - 1]);
                    az.a(al_0.b("DIALOG_CANCEL"));
                    return false;
                }
                object = d_02;
                if ((((d_0)object).a & 8) != 8) break block98;
                object = d_02;
                if ((((d_0)object).a & 0x10) != 0) break block99;
                object = d_02;
                if (((d_0)object).c > 0) {
                    d_0 d_011 = d_02;
                    object = d_011;
                    d_0 d_012 = d_02;
                    object = d_012;
                    d_0 d_013 = d_02;
                    object = d_013;
                    object = d_02;
                    if (d_011.d[d_012.d.length - 1] * d_013.b > ((d_0)object).c) {
                        this.e.a(this.a(d_02.b()), 9);
                        return true;
                    }
                } else {
                    object = d_02;
                    if (((d_0)object).c == -1) {
                        int n12 = 0;
                        for (int i2 = 0; i2 < this.Z.size(); ++i2) {
                            object = (o_0)this.Z.get(i2);
                            if (((h_0)object).g != 16385) continue;
                            object = (o_0)this.Z.get(i2);
                            n12 = ((o_0)object).m;
                            break;
                        }
                        d_0 d_014 = d_02;
                        object = d_014;
                        d_0 d_015 = d_02;
                        object = d_015;
                        object = d_02;
                        if (d_014.d[d_015.d.length - 1] * ((d_0)object).b > n12) {
                            this.e.a(this.a(d_02.b()), 9);
                            return true;
                        }
                    } else {
                        object = d_02;
                        if (((d_0)object).c == -2) {
                            int n13 = 0;
                            for (int i3 = 0; i3 < this.Z.size(); ++i3) {
                                object = (o_0)this.Z.get(i3);
                                if (((h_0)object).g != 16386) continue;
                                object = (o_0)this.Z.get(i3);
                                n13 = ((o_0)object).m;
                                break;
                            }
                            d_0 d_016 = d_02;
                            object = d_016;
                            d_0 d_017 = d_02;
                            object = d_017;
                            object = d_02;
                            if (d_016.d[d_017.d.length - 1] * ((d_0)object).b > n13) {
                                this.e.a(this.a(d_02.b()), 9);
                                return true;
                            }
                        }
                    }
                }
                object = d_02;
                if ((((d_0)object).a & 0x80) == 0) {
                    if (d_02.c() == null || d_02.c().equals("")) {
                        c_0 c_05 = c_02;
                        object = c_05;
                        c_0 c_06 = c_02;
                        object = c_06;
                        object = d_02;
                        r_0.a(c_05.a, c_06.c, ((d_0)object).d);
                    } else {
                        c_0 c_07 = c_02;
                        object = c_07;
                        c_0 c_08 = c_02;
                        object = c_08;
                        object = d_02;
                        r_0.a(c_07.a, c_08.c, ((d_0)object).d, d_02.c());
                    }
                } else {
                    c_0 c_09 = c_02;
                    object = c_09;
                    c_0 c_010 = c_02;
                    object = c_010;
                    d_0 d_018 = d_02;
                    object = d_018;
                    d_0 d_019 = d_02;
                    object = d_019;
                    object = d_02;
                    r_0.a(c_09.a, c_010.c, d_018.d, d_019.j[((d_0)object).j.length - 1]);
                }
                break block98;
            }
            int n14 = 0;
            ArrayList<Integer> arrayList = new ArrayList<Integer>();
            int n15 = 0;
            while (true) {
                object = c_02;
                if (n15 >= ((c_0)object).g.size()) break;
                n3 = 0;
                while (true) {
                    block100: {
                        block101: {
                            object = c_02;
                            if (n3 >= ((ArrayList)((c_0)object).g.get(n15)).size()) break;
                            object = c_02;
                            object = (d_0)((ArrayList)((c_0)object).g.get(n15)).get(n3);
                            if ((((d_0)object).a & 0x10) != 16) break block100;
                            object = c_02;
                            object = (d_0)((ArrayList)((c_0)object).g.get(n15)).get(n3);
                            if ((((d_0)object).a & 8) != 8) break block101;
                            object = c_02;
                            if (((ArrayList)((c_0)object).g.get(n15)).get(n3) != d_02) break block100;
                        }
                        object = c_02;
                        object = (d_0)((ArrayList)((c_0)object).g.get(n15)).get(n3);
                        if (((d_0)object).d != null) {
                            object = c_02;
                            object = (d_0)((ArrayList)((c_0)object).g.get(n15)).get(n3);
                            if (((d_0)object).d.length > 0) {
                                object = c_02;
                                d_0 d_020 = (d_0)((ArrayList)((c_0)object).g.get(n15)).get(n3);
                                object = d_020;
                                object = c_02;
                                d_0 d_021 = (d_0)((ArrayList)((c_0)object).g.get(n15)).get(n3);
                                object = d_021;
                                object = c_02;
                                object = (d_0)((ArrayList)((c_0)object).g.get(n15)).get(n3);
                                n14 += d_020.d[d_021.d.length - 1] * ((d_0)object).b;
                            }
                            int n16 = 0;
                            while (true) {
                                object = c_02;
                                object = (d_0)((ArrayList)((c_0)object).g.get(n15)).get(n3);
                                if (n16 >= ((d_0)object).d.length) break;
                                object = c_02;
                                object = (d_0)((ArrayList)((c_0)object).g.get(n15)).get(n3);
                                arrayList.add(((d_0)object).d[n16]);
                                ++n16;
                            }
                        }
                    }
                    ++n3;
                }
                ++n15;
            }
            object = d_02;
            if (((d_0)object).c != 0) {
                object = d_02;
                if (((d_0)object).c > 0) {
                    object = d_02;
                    if (n14 > ((d_0)object).c) {
                        this.e.a(this.a(d_02.b()), 9);
                        return true;
                    }
                } else {
                    n15 = 0;
                    for (n3 = 0; n3 < this.Z.size(); ++n3) {
                        object = (o_0)this.Z.get(n3);
                        object = d_02;
                        if (((h_0)object).g != (((d_0)object).c == -1 ? (short)16385 : 16386)) continue;
                        object = (o_0)this.Z.get(n3);
                        n15 = ((o_0)object).m;
                        break;
                    }
                    if (n14 > n15) {
                        this.e.a(this.a(d_02.b()), 9);
                        return true;
                    }
                }
            }
            int[] nArray = new int[arrayList.size()];
            for (n3 = 0; n3 < arrayList.size(); ++n3) {
                nArray[n3] = (Integer)arrayList.get(n3);
            }
            c_0 c_011 = c_02;
            object = c_011;
            object = c_02;
            r_0.a(c_011.a, ((c_0)object).c, nArray);
        }
        object = d_02;
        if ((((d_0)object).a & 4) == 4) {
            this.Q.clear();
            az.a(al_0.b("DIALOG_CLOSE"));
        } else {
            object = d_02;
            if ((((d_0)object).a & 0x100) == 256) {
                this.Q.remove(this.Q.size() - 1);
                if (this.Q.size() == 0) {
                    az.a(al_0.b("DIALOG_CLOSE"));
                } else {
                    az.a(al_0.b("DIALOG_CANCEL"));
                }
            }
        }
        return false;
    }

    public final synchronized void a(c_0 object, Win win, int n2) {
        if (this.Q.size() == 0) {
            return;
        }
        Object object2 = (c_0)this.Q.get(this.Q.size() - 1);
        if (object != null && object2 != object) {
            return;
        }
        object = ((c_0)object2).c();
        if (n2 >= 0) {
            boolean bl2;
            Object object3 = object;
            object2 = object3;
            object2 = object;
            ((d_0)object3).d[((d_0)object2).d.length - 1] = n2;
            object2 = object;
            if (((d_0)object2).l != null) {
                object2 = object;
                if (((d_0)object2).l.length > n2) {
                    object2 = object;
                    short s2 = ((d_0)object2).l[n2];
                    object2 = object;
                    ((d_0)object).k = s2;
                }
            }
            if (!(bl2 = this.a(win, 1)) && this.Q.size() > 0) {
                this.e.a(this.a(((c_0)this.Q.get(this.Q.size() - 1)).e()), 9);
            }
            return;
        }
        if (n2 == -1) {
            this.a(win, 2);
            return;
        }
        if (this.Q.size() > 0) {
            this.e.a(this.a(((c_0)this.Q.get(this.Q.size() - 1)).e()), 9);
        }
    }

    public final synchronized void a(c_0 object, Win win, String string) {
        if (this.Q.size() == 0) {
            return;
        }
        Object object2 = (c_0)this.Q.get(this.Q.size() - 1);
        if (object2 != object) {
            return;
        }
        object2 = object = ((c_0)object2).c();
        object2 = object;
        ((d_0)object).j[((d_0)object2).j.length - 1] = string;
        boolean bl2 = this.a(win, 1);
        if (!bl2 && this.Q.size() > 0) {
            this.e.a(this.a(((c_0)this.Q.get(this.Q.size() - 1)).e()), 9);
        }
    }

    public final synchronized void j() {
        if (this.Q.size() == 0) {
            return;
        }
        c_0 c_02 = (c_0)this.Q.get(this.Q.size() - 1);
        c_0 c_03 = c_02;
        c_03 = c_02;
        if ((c_02.b & 2) == 2) {
            return;
        }
        this.Q.remove(this.Q.size() - 1);
        if (this.Q.size() > 0) {
            az.a(al_0.b("DIALOG_CANCEL"));
            this.e.a(this.a(((c_0)this.Q.get(this.Q.size() - 1)).b()), 9);
            return;
        }
        az.a(al_0.b("DIALOG_CLOSE"));
    }

    public final synchronized void k() {
        Object object;
        c_0 c_02 = new c_0();
        int n2 = 9;
        Object object2 = c_02;
        c_02.b = n2;
        n2 = 11;
        object2 = c_02;
        c_02.c = n2;
        d_0 d_02 = new d_0();
        Object object3 = new String[]{Trans.b("\u8bbe\u7f6e\u83dc\u5355")};
        object2 = d_02;
        d_02.j = object3;
        object3 = new ArrayList<d_0>();
        object3.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object3);
        d_02 = new d_0();
        int n3 = 40;
        object2 = d_02;
        d_02.a = n3;
        Object object4 = new String[]{Trans.b("\u6717\u8bfb\u5207\u6362\u76ee\u6807\u5e8f\u53f7")};
        object2 = d_02;
        d_02.j = object4;
        if ((this.o & 1) == 0) {
            object4 = new int[]{0, 0};
            object2 = d_02;
            d_02.d = (int[])object4;
        } else {
            object4 = new int[]{0, 1};
            object2 = d_02;
            d_02.d = (int[])object4;
        }
        object4 = new ArrayList<d_0>();
        object4.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object4);
        d_02 = new d_0();
        int n4 = 2056;
        object2 = d_02;
        d_02.a = n4;
        Object object5 = new String[]{Trans.b("\u8ddd\u79bb\u5728\u540e"), Trans.b("\u8ddd\u79bb\u5728\u524d")};
        object2 = d_02;
        d_02.j = object5;
        if ((this.o & 2) == 0) {
            object5 = new int[]{1, 0};
            object2 = d_02;
            d_02.d = (int[])object5;
        } else {
            object5 = new int[]{1, 1};
            object2 = d_02;
            d_02.d = (int[])object5;
        }
        object5 = Trans.b("\u8ddd\u79bb\u6717\u8bfb\u65b9\u5f0f");
        object2 = d_02;
        d_02.i = object5;
        object5 = Trans.b("\u8bf7\u9009\u62e9\u76ee\u6807\u8ddd\u79bb\u6717\u8bfb\u65b9\u5f0f");
        object2 = d_02;
        d_02.e = object5;
        object5 = new ArrayList<d_0>();
        object5.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object5);
        d_02 = new d_0();
        int n5 = 40;
        object2 = d_02;
        d_02.a = n5;
        Object object6 = new String[]{Trans.b("\u5207\u76ee\u6807\u65f6\u8bfb\u51fa\u73a9\u5bb6\u804c\u4e1a")};
        object2 = d_02;
        d_02.j = object6;
        if ((this.o & 4) == 0) {
            object6 = new int[]{2, 0};
            object2 = d_02;
            d_02.d = (int[])object6;
        } else {
            object6 = new int[]{2, 1};
            object2 = d_02;
            d_02.d = (int[])object6;
        }
        object6 = new ArrayList<d_0>();
        object6.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object6);
        d_02 = new d_0();
        int n6 = 2056;
        object2 = d_02;
        d_02.a = n6;
        Object object7 = new String[]{Trans.b("\u4e0d\u6717\u8bfb\u76ee\u6807\u751f\u547d\u72b6\u6001"), Trans.b("\u6717\u8bfb\u751f\u547d\u63cf\u8ff0"), Trans.b("\u6717\u8bfb\u751f\u547d\u503c"), Trans.b("\u6717\u8bfb\u751f\u547d\u767e\u5206\u6bd4")};
        object2 = d_02;
        d_02.j = object7;
        if ((this.o & 0x18) == 0) {
            object7 = new int[]{3, 0};
            object2 = d_02;
            d_02.d = (int[])object7;
        } else if ((this.o & 0x18) == 8) {
            object7 = new int[]{3, 1};
            object2 = d_02;
            d_02.d = (int[])object7;
        } else if ((this.o & 0x18) == 16) {
            object7 = new int[]{3, 2};
            object2 = d_02;
            d_02.d = (int[])object7;
        } else {
            object7 = new int[]{3, 3};
            object2 = d_02;
            d_02.d = (int[])object7;
        }
        object7 = Trans.b("\u5207\u6362\u76ee\u6807\u65f6");
        object2 = d_02;
        d_02.i = object7;
        object7 = Trans.b("\u8bf7\u9009\u62e9\u76ee\u6807\u751f\u547d\u72b6\u6001\u6717\u8bfb\u65b9\u5f0f");
        object2 = d_02;
        d_02.e = object7;
        object7 = new ArrayList<d_0>();
        object7.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object7);
        d_02 = new d_0();
        int n7 = 40;
        object2 = d_02;
        d_02.a = n7;
        Object object8 = new String[]{Trans.b("\u524d\u7f6e\u6717\u8bfb\u5c38\u4f53\u72b6\u6001")};
        object2 = d_02;
        d_02.j = object8;
        if ((this.o & 0x20) == 0) {
            object8 = new int[]{4, 0};
            object2 = d_02;
            d_02.d = (int[])object8;
        } else {
            object8 = new int[]{4, 1};
            object2 = d_02;
            d_02.d = (int[])object8;
        }
        object8 = new ArrayList<d_0>();
        object8.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object8);
        d_02 = new d_0();
        int n8 = 40;
        object2 = d_02;
        d_02.a = n8;
        Object object9 = new String[]{Trans.b("\u67e5\u770b\u76ee\u6807\u6570\u503c\u65f6\u524d\u7f6e\u6717\u8bfb\u589e\u635f\u76ca\u4fe1\u606f")};
        object2 = d_02;
        d_02.j = object9;
        if ((this.o & 0x40000) == 0) {
            object9 = new int[]{18, 0};
            object2 = d_02;
            d_02.d = (int[])object9;
        } else {
            object9 = new int[]{18, 1};
            object2 = d_02;
            d_02.d = (int[])object9;
        }
        object9 = new ArrayList<d_0>();
        object9.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object9);
        d_02 = new d_0();
        int n9 = 40;
        object2 = d_02;
        d_02.a = n9;
        Object object10 = new String[]{Trans.b("\u4f7f\u7528\u7269\u54c1\u65f6\u6717\u8bfb\u6570\u91cf\u548c\u540d\u79f0")};
        object2 = d_02;
        d_02.j = object10;
        if (!this.p) {
            object10 = new int[]{5, 0};
            object2 = d_02;
            d_02.d = (int[])object10;
        } else {
            object10 = new int[]{5, 1};
            object2 = d_02;
            d_02.d = (int[])object10;
        }
        object10 = new ArrayList<d_0>();
        object10.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object10);
        d_02 = new d_0();
        int n10 = 40;
        object2 = d_02;
        d_02.a = n10;
        Object object11 = new String[]{Trans.b("\u6717\u8bfb\u8f93\u51fa\u6570\u503c")};
        object2 = d_02;
        d_02.j = object11;
        if ((this.o & 0x40) == 0) {
            object11 = new int[]{6, 0};
            object2 = d_02;
            d_02.d = (int[])object11;
        } else {
            object11 = new int[]{6, 1};
            object2 = d_02;
            d_02.d = (int[])object11;
        }
        object11 = new ArrayList<d_0>();
        object11.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object11);
        d_02 = new d_0();
        int n11 = 40;
        object2 = d_02;
        d_02.a = n11;
        Object object12 = new String[]{Trans.b("\u6717\u8bfb\u8f93\u5165\u6570\u503c")};
        object2 = d_02;
        d_02.j = object12;
        if ((this.o & 0x80) == 0) {
            object12 = new int[]{7, 0};
            object2 = d_02;
            d_02.d = (int[])object12;
        } else {
            object12 = new int[]{7, 1};
            object2 = d_02;
            d_02.d = (int[])object12;
        }
        object12 = new ArrayList<d_0>();
        object12.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object12);
        d_02 = new d_0();
        int n12 = 40;
        object2 = d_02;
        d_02.a = n12;
        Object object13 = new String[]{Trans.b("\u5207\u5df1\u65b9\u76ee\u6807\u65f6\u8df3\u8fc7\u5c38\u4f53")};
        object2 = d_02;
        d_02.j = object13;
        if ((this.o & 0x100) == 0) {
            object13 = new int[]{8, 0};
            object2 = d_02;
            d_02.d = (int[])object13;
        } else {
            object13 = new int[]{8, 1};
            object2 = d_02;
            d_02.d = (int[])object13;
        }
        object13 = new ArrayList<d_0>();
        object13.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object13);
        d_02 = new d_0();
        int n13 = 40;
        object2 = d_02;
        d_02.a = n13;
        Object object14 = new String[]{Trans.b("\u5207\u654c\u65b9\u76ee\u6807\u65f6\u8df3\u8fc7\u5c38\u4f53")};
        object2 = d_02;
        d_02.j = object14;
        if ((this.o & 0x200) == 0) {
            object14 = new int[]{9, 0};
            object2 = d_02;
            d_02.d = (int[])object14;
        } else {
            object14 = new int[]{9, 1};
            object2 = d_02;
            d_02.d = (int[])object14;
        }
        object14 = new ArrayList<d_0>();
        object14.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object14);
        d_02 = new d_0();
        int n14 = 40;
        object2 = d_02;
        d_02.a = n14;
        Object object15 = new String[]{Trans.b("\u5bf9\u8c03\u8ddf\u968f\u653b\u51fb\u548c\u7ad9\u6869\u653b\u51fb\u7684\u70ed\u952e")};
        object2 = d_02;
        d_02.j = object15;
        if ((this.o & 0x400) == 0) {
            object15 = new int[]{10, 0};
            object2 = d_02;
            d_02.d = (int[])object15;
        } else {
            object15 = new int[]{10, 1};
            object2 = d_02;
            d_02.d = (int[])object15;
        }
        object15 = new ArrayList<d_0>();
        object15.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object15);
        d_02 = new d_0();
        int n15 = 40;
        object2 = d_02;
        d_02.a = n15;
        Object object16 = new String[]{Trans.b("\u6df7\u5408\u663e\u793a\u804a\u5929\u6d88\u606f")};
        object2 = d_02;
        d_02.j = object16;
        if ((this.o & 0x4000) == 0) {
            object16 = new int[]{14, 0};
            object2 = d_02;
            d_02.d = (int[])object16;
        } else {
            object16 = new int[]{14, 1};
            object2 = d_02;
            d_02.d = (int[])object16;
        }
        object16 = new ArrayList<d_0>();
        object16.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object16);
        d_02 = new d_0();
        int n16 = 40;
        object2 = d_02;
        d_02.a = n16;
        Object object17 = new String[]{Trans.b("\u6309\u653b\u51fb\u6280\u80fd\u65f6\u5728\u9762\u5bf9\u7684\u65b9\u5411\u4e0a\u81ea\u52a8\u9501\u5b9a\u65b0\u76ee\u6807")};
        object2 = d_02;
        d_02.j = object17;
        if ((this.o & 0x2000) == 0) {
            object17 = new int[]{13, 0};
            object2 = d_02;
            d_02.d = (int[])object17;
        } else {
            object17 = new int[]{13, 1};
            object2 = d_02;
            d_02.d = (int[])object17;
        }
        object17 = new ArrayList<d_0>();
        object17.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object17);
        d_02 = new d_0();
        int n17 = 40;
        object2 = d_02;
        d_02.a = n17;
        Object object18 = new String[]{Trans.b("\u7528\u526f\u8bed\u97f3\u5e93\u6717\u8bfb\u804a\u5929\u6d88\u606f")};
        object2 = d_02;
        d_02.j = object18;
        if ((this.o & 0x800) == 0) {
            object18 = new int[]{11, 0};
            object2 = d_02;
            d_02.d = (int[])object18;
        } else {
            object18 = new int[]{11, 1};
            object2 = d_02;
            d_02.d = (int[])object18;
        }
        object18 = new ArrayList<d_0>();
        object18.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object18);
        d_02 = new d_0();
        int n18 = 40;
        object2 = d_02;
        d_02.a = n18;
        Object object19 = new String[]{Trans.b("\u7528\u526f\u8bed\u97f3\u5e93\u6717\u8bfb\u7cfb\u7edf\u63d0\u793a\u6d88\u606f")};
        object2 = d_02;
        d_02.j = object19;
        if ((this.o & 0x1000) == 0) {
            object19 = new int[]{12, 0};
            object2 = d_02;
            d_02.d = (int[])object19;
        } else {
            object19 = new int[]{12, 1};
            object2 = d_02;
            d_02.d = (int[])object19;
        }
        object19 = new ArrayList<d_0>();
        object19.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object19);
        d_02 = new d_0();
        int n19 = 40;
        object2 = d_02;
        d_02.a = n19;
        Object object20 = new String[]{Trans.b("\u64ad\u653e\u66b4\u51fb\u97f3\u6548")};
        object2 = d_02;
        d_02.j = object20;
        if ((this.o & 0x8000) == 0) {
            object20 = new int[]{15, 0};
            object2 = d_02;
            d_02.d = (int[])object20;
        } else {
            object20 = new int[]{15, 1};
            object2 = d_02;
            d_02.d = (int[])object20;
        }
        object20 = new ArrayList<d_0>();
        object20.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object20);
        d_02 = new d_0();
        int n20 = 0x1000000;
        object2 = d_02;
        d_02.a = n20;
        Object object21 = new String[]{Trans.b("\u6d88\u606f\u5c4f\u853d\u7ba1\u7406")};
        object2 = d_02;
        d_02.j = object21;
        object21 = new int[]{-1};
        object2 = d_02;
        d_02.d = (int[])object21;
        object21 = new ArrayList<d_0>();
        object21.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object21);
        if (Win.a.indexOf("zh_") == -1 || new File("zkoalk182kakd9_q").exists()) {
            d_02 = new d_0();
            int n21 = 40;
            object2 = d_02;
            d_02.a = n21;
            Object object22 = new String[]{Trans.b("\u542f\u7528NVDA\u6717\u8bfb\u4e3b\u8bed\u97f3\u5e93(\u9700\u8981\u5f00\u542fNVDA)")};
            object2 = d_02;
            d_02.j = object22;
            if ((this.o & 0x10000) == 0) {
                object22 = new int[]{16, 0};
                object2 = d_02;
                d_02.d = (int[])object22;
            } else {
                object22 = new int[]{16, 1};
                object2 = d_02;
                d_02.d = (int[])object22;
            }
            object22 = new ArrayList<d_0>();
            object22.add(d_02);
            object2 = c_02;
            ((c_0)object2).g.add(object22);
            d_02 = new d_0();
            int n22 = 40;
            object2 = d_02;
            d_02.a = n22;
            object21 = new String[]{Trans.b("\u542f\u7528NVDA\u6717\u8bfb\u526f\u8bed\u97f3\u5e93(\u9700\u8981\u5f00\u542fNVDA)")};
            object2 = d_02;
            d_02.j = object21;
            if ((this.o & 0x20000) == 0) {
                object21 = new int[]{17, 0};
                object2 = d_02;
                d_02.d = (int[])object21;
            } else {
                object21 = new int[]{17, 1};
                object2 = d_02;
                d_02.d = (int[])object21;
            }
            object21 = new ArrayList<d_0>();
            object21.add(d_02);
            object2 = c_02;
            ((c_0)object2).g.add(object21);
        }
        d_02 = new d_0();
        int n23 = 12;
        object2 = d_02;
        d_02.a = n23;
        Object object23 = new String[]{Trans.b("\u66f4\u6362\u5e10\u53f7")};
        object2 = d_02;
        d_02.j = object23;
        object23 = new int[]{1001};
        object2 = d_02;
        d_02.d = (int[])object23;
        object23 = new ArrayList<d_0>();
        object23.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object23);
        d_02 = new d_0();
        int n24 = 4096;
        object2 = d_02;
        d_02.a = n24;
        Object object24 = new String[]{Trans.b("\u9000\u51fa")};
        object2 = d_02;
        d_02.j = object24;
        object24 = new ArrayList<d_0>();
        object24.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object24);
        d_02 = new d_0();
        int n25 = 0x100004;
        object2 = d_02;
        d_02.a = n25;
        if (Win.a.indexOf("zh_") != -1) {
            object = new String[]{Trans.b("\u5e2e\u52a9")};
            object2 = d_02;
            d_02.j = object;
            object = new int[]{18, 0};
            object2 = d_02;
            d_02.d = (int[])object;
        } else {
            object = new String[]{Trans.b("\u5e2e\u52a9\u4e0e\u53cd\u9988")};
            object2 = d_02;
            d_02.j = object;
            object = new int[]{18, 0, 1};
            object2 = d_02;
            d_02.d = (int[])object;
        }
        object = new ArrayList<d_0>();
        object.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object);
        this.a(c_02, (short)0);
    }

    public final synchronized void l() {
        c_0 c_02 = new c_0();
        int n2 = 8;
        Object object = c_02;
        c_02.b = n2;
        n2 = 16;
        object = c_02;
        c_02.c = n2;
        d_0 object22 = new d_0();
        Object object3 = new String[]{Trans.b("\u9891\u9053\u6d88\u606f\u6717\u8bfb\u548c\u5feb\u6377\u663e\u793a\u8bbe\u7f6e\u83dc\u5355")};
        object = object22;
        object22.j = object3;
        object3 = new ArrayList<d_0>();
        object3.add(object22);
        object = c_02;
        ((c_0)object).g.add(object3);
        for (Map.Entry entry : game.s.a.entrySet()) {
            String string = (String)entry.getKey();
            int n3 = (Integer)entry.getValue();
            d_0 d_02 = new d_0();
            int n4 = 2056;
            object = d_02;
            d_02.a = n4;
            Object object4 = new String[]{Trans.b("\u5168\u90e8\u6717\u8bfb"), Trans.b("\u53ea\u8bfb\u7cfb\u7edf\u6d88\u606f"), Trans.b("\u7981\u6b62\u6717\u8bfb")};
            object = d_02;
            d_02.j = object4;
            object4 = new int[]{n3 << 1, this.t.h.containsKey(n3) ? (Integer)this.t.h.get(n3) : 0};
            object = d_02;
            d_02.d = (int[])object4;
            object4 = Trans.e(string + "\u6d88\u606f");
            object = d_02;
            d_02.i = object4;
            object4 = Trans.e("\u8bf7\u9009\u62e9" + string + "\u6d88\u606f\u6717\u8bfb\u65b9\u5f0f");
            object = d_02;
            d_02.e = object4;
            object4 = new ArrayList<d_0>();
            object4.add(d_02);
            object = c_02;
            ((c_0)object).g.add(object4);
            d_0 d_03 = new d_0();
            int n5 = 2056;
            object = d_03;
            d_03.a = n5;
            object3 = new String[]{Trans.b("\u5168\u90e8\u663e\u793a"), Trans.b("\u53ea\u663e\u793a\u7cfb\u7edf\u6d88\u606f"), Trans.b("\u7981\u6b62\u663e\u793a")};
            object = d_03;
            d_03.j = object3;
            object3 = new int[]{(n3 << 1) + 1, this.t.i.containsKey(n3) ? (Integer)this.t.i.get(n3) : 0};
            object = d_03;
            d_03.d = (int[])object3;
            object3 = Trans.e(string + "\u6d88\u606f");
            object = d_03;
            d_03.i = object3;
            object3 = Trans.e("\u8bf7\u9009\u62e9" + string + "\u6d88\u606f\u5feb\u6377\u663e\u793a\u65b9\u5f0f");
            object = d_03;
            d_03.e = object3;
            object3 = new ArrayList<d_0>();
            object3.add(d_03);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        this.a(c_02, (short)0);
    }

    public final synchronized void m() {
        c_0 c_02 = new c_0();
        int n2 = 8;
        Object object = c_02;
        c_02.b = n2;
        n2 = 12;
        object = c_02;
        c_02.c = n2;
        d_0 d_02 = new d_0();
        Object object2 = new String[]{Trans.b("\u5feb\u6377\u77ed\u8bed\u8bbe\u7f6e\u83dc\u5355")};
        object = d_02;
        d_02.j = object2;
        object2 = new ArrayList<d_0>();
        object2.add(d_02);
        object = c_02;
        ((c_0)object).g.add(object2);
        for (int i2 = 1; i2 <= 12; ++i2) {
            d_02 = new d_0();
            int n3 = 136;
            object = d_02;
            d_02.a = n3;
            if (this.t.n.containsKey(i2)) {
                object2 = new String[]{(String)this.t.n.get(i2)};
                object = d_02;
                d_02.j = object2;
            } else {
                object2 = new String[]{""};
                object = d_02;
                d_02.j = object2;
            }
            object2 = new int[]{i2};
            object = d_02;
            d_02.d = (int[])object2;
            object2 = Trans.e("\u77ed\u8bed" + i2);
            object = d_02;
            d_02.i = object2;
            object2 = Trans.b("\u8bf7\u8f93\u5165\u77ed\u8bed");
            object = d_02;
            d_02.e = object2;
            object2 = new ArrayList<d_0>();
            object2.add(d_02);
            object = c_02;
            ((c_0)object).g.add(object2);
        }
        this.a(c_02, (short)0);
    }

    public final String a(String string) {
        if (string == null) {
            return null;
        }
        int n2 = string.indexOf("{4,");
        if (n2 != -1) {
            int n3 = string.indexOf("}", n2);
            String[] stringArray = string.substring(n2 + 3, n3).split(",");
            int n4 = Integer.parseInt(stringArray[0]) + 16384;
            int n5 = 0;
            if (stringArray.length > 1) {
                n5 = Integer.parseInt(stringArray[1]);
            }
            int n6 = 0;
            for (int i2 = 0; i2 < this.Z.size(); ++i2) {
                o_0 o_02 = (o_0)this.Z.get(i2);
                if (o_02.g != n4) continue;
                o_02 = (o_0)this.Z.get(i2);
                if (o_02.n < n5) continue;
                o_02 = (o_0)this.Z.get(i2);
                n6 += o_02.m;
            }
            string = string.substring(0, n2) + n6 + string.substring(n3 + 1, string.length());
        }
        return string;
    }

    /*
     * Unable to fully structure code
     * Could not resolve type clashes
     */
    public final synchronized void n() {
        var1_1 = new c_0();
        var3_2 = 1;
        var4_10 = var1_1;
        var1_1.b = var3_2;
        var3_2 = 18;
        var4_10 = var1_1;
        var1_1.c = var3_2;
        var2_11 = new d_0();
        var3_2 = 8;
        var4_10 = var2_11;
        var2_11.a = var3_2;
        v0 = new String[1];
        v1 = new StringBuilder().append(Trans.b("\u6218\u62a5"));
        if (this.u.size() <= 0) ** GOTO lbl-1000
        var4_10 = (l_0)this.u.get(this.u.size() - 1);
        if (var4_10.o > this.v) {
            v2 = Trans.b(",\u6709\u65b0");
        } else lbl-1000:
        // 2 sources

        {
            v2 = "";
        }
        v0[0] = v1.append(v2).toString();
        var3_3 /* !! */  = v0;
        var4_10 = var2_11;
        var2_11.j = var3_3 /* !! */ ;
        var3_3 /* !! */  = (String[])new int[]{1, 0, 1};
        var4_10 = var2_11;
        var2_11.d = (int[])var3_3 /* !! */ ;
        var3_3 /* !! */  = new ArrayList<d_0>();
        var3_3 /* !! */ .add(var2_11);
        var4_10 = var1_1;
        var4_10.g.add(var3_3 /* !! */ );
        var2_11 = new d_0();
        var3_4 = 8;
        var4_10 = var2_11;
        var2_11.a = var3_4;
        var3_5 /* !! */  = new String[]{Trans.b("\u516c\u544a") + (this.w > 0L ? Trans.b(",\u6709\u65b0") : "")};
        var4_10 = var2_11;
        var2_11.j = var3_5 /* !! */ ;
        var3_5 /* !! */  = (String[])new int[]{2};
        var4_10 = var2_11;
        var2_11.d = (int[])var3_5 /* !! */ ;
        var3_5 /* !! */  = new ArrayList<d_0>();
        var3_5 /* !! */ .add(var2_11);
        var4_10 = var1_1;
        var4_10.g.add(var3_5 /* !! */ );
        var2_11 = new d_0();
        var3_6 = 8;
        var4_10 = var2_11;
        var2_11.a = var3_6;
        var3_7 /* !! */  = new String[]{Trans.b("\u5e2e\u6d3e\u516c\u544a") + (this.x > 0L ? Trans.b(",\u6709\u65b0") : "")};
        var4_10 = var2_11;
        var2_11.j = var3_7 /* !! */ ;
        var3_7 /* !! */  = (String[])new int[]{3};
        var4_10 = var2_11;
        var2_11.d = (int[])var3_7 /* !! */ ;
        var3_7 /* !! */  = new ArrayList<d_0>();
        var3_7 /* !! */ .add(var2_11);
        var4_10 = var1_1;
        var4_10.g.add(var3_7 /* !! */ );
        var2_11 = new d_0();
        var3_8 = 8;
        var4_10 = var2_11;
        var2_11.a = var3_8;
        var3_9 /* !! */  = new String[]{Trans.b("\u79c1\u4fe1") + (this.y > 0L ? Trans.b(",\u6709\u65b0") : "")};
        var4_10 = var2_11;
        var2_11.j = var3_9 /* !! */ ;
        var3_9 /* !! */  = (String[])new int[]{4};
        var4_10 = var2_11;
        var2_11.d = (int[])var3_9 /* !! */ ;
        var3_9 /* !! */  = new ArrayList<d_0>();
        var3_9 /* !! */ .add(var2_11);
        var4_10 = var1_1;
        var4_10.g.add(var3_9 /* !! */ );
        this.a(var1_1, (short)0);
    }

    public final synchronized void a(int n2) {
        ArrayList<d_0> arrayList;
        if (this.u.size() == 0) {
            return;
        }
        this.v = new Date().getTime();
        if (n2 <= 0) {
            n2 = 1;
        } else if ((this.u.size() + 19) / 20 < n2) {
            n2 = (this.u.size() + 19) / 20;
        }
        int n3 = this.u.size() - 1 - (n2 - 1) * 20;
        int n4 = n3 > 19 ? n3 - 19 : 0;
        int n5 = n2 * 20 - 19;
        c_0 c_02 = new c_0();
        int n6 = 0;
        Object object = c_02;
        c_02.b = n6;
        n6 = 18;
        object = c_02;
        c_02.c = n6;
        while (n3 >= n4) {
            object = (l_0)this.u.get(n3);
            arrayList = r_0.a.format(new Date(((l_0)object).o));
            d_0 d_02 = new d_0();
            n6 = 8;
            object = d_02;
            d_02.a = n6;
            String[] stringArray = new String[2];
            int n7 = n5++;
            object = (l_0)this.u.get(n3);
            stringArray[0] = n7 + ";" + Trans.e(((l_0)object).a + "\u6218\u62a5");
            stringArray[1] = arrayList;
            Object[] objectArray = stringArray;
            object = d_02;
            d_02.j = objectArray;
            objectArray = new int[]{1, 1, n3--};
            object = d_02;
            d_02.d = (int[])objectArray;
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            object = c_02;
            ((c_0)object).g.add(arrayList);
        }
        if (n2 > 1) {
            d_0 d_03 = new d_0();
            n6 = 8;
            object = d_03;
            d_03.a = n6;
            Object[] objectArray = new String[]{Trans.b("\u4e0a\u4e00\u9875")};
            object = d_03;
            d_03.j = objectArray;
            objectArray = new int[]{1, 0, n2 - 1};
            object = d_03;
            d_03.d = (int[])objectArray;
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_03);
            object = c_02;
            ((c_0)object).g.add(arrayList);
        }
        if (n4 > 0) {
            d_0 d_04 = new d_0();
            int n8 = 8;
            object = d_04;
            d_04.a = n8;
            Object[] objectArray = new String[]{Trans.b("\u4e0b\u4e00\u9875")};
            object = d_04;
            d_04.j = objectArray;
            objectArray = new int[]{1, 0, n2 + 1};
            object = d_04;
            d_04.d = (int[])objectArray;
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_04);
            object = c_02;
            ((c_0)object).g.add(arrayList);
        }
        this.a(c_02, (short)0);
    }

    /*
     * Enabled aggressive block sorting
     */
    public final synchronized void b(int n2) {
        ArrayList<d_0> arrayList;
        d_0 d_02;
        if (this.u.size() <= n2) {
            return;
        }
        l_0 l_02 = (l_0)this.u.get(n2);
        Object object = r_0.a.format(new Date(l_02.f()));
        c_0 c_02 = new c_0();
        c_02.a(32);
        c_02.b(18);
        if (l_02.d() == 7) {
            int n3;
            if (l_02.e().size() <= 1) {
                this.b(n2, ((k_0)l_02.e().get(0)).a());
                return;
            }
            d_02 = new d_0();
            d_02.a(8);
            d_02.a(new int[]{1, 2, n2, 0});
            d_02.a(new String[]{Trans.e(l_02.b() + "\u961f\u4f0d" + l_02.a() + "\u6218\u62a5")});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            d_02 = new d_0();
            d_02.a(new String[]{Trans.b("\u65f6\u95f4;") + (String)object});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            d_02 = new d_0();
            d_02.a(new String[]{Trans.b("\u603b\u6740\u602a\u6570:") + l_02.h});
            d_02.a(8);
            d_02.a(new int[]{1, 3, n2, 4});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            d_02 = new d_0();
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).e() >= ((k_0)l_02.e().get(n3)).e() && (((k_0)object).e() != ((k_0)l_02.e().get(n3)).e() || ((k_0)object).f() >= ((k_0)l_02.e().get(n3)).f())) continue;
                object = (k_0)l_02.e().get(n3);
            }
            d_02.a(new String[]{Trans.b("\u6740\u602a\u6700\u591a\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u6740\u602a\u6570;") + ((k_0)object).e()});
            d_02.a(8);
            d_02.a(new int[]{1, 3, n2, 4});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            d_02 = new d_0();
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).f() >= ((k_0)l_02.e().get(n3)).f()) continue;
                object = (k_0)l_02.e().get(n3);
            }
            d_02.a(new String[]{Trans.b("\u603b\u4f24\u5bb3\u8f93\u51fa\u6700\u591a\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u603b\u4f24\u5bb3\u8f93\u51fa:") + ((k_0)object).f()});
            d_02.a(8);
            d_02.a(new int[]{1, 3, n2, 5});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).g() >= ((k_0)l_02.e().get(n3)).g()) continue;
                object = (k_0)l_02.e().get(n3);
            }
            if (((k_0)object).g() > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u603b\u7597\u4f24\u8f93\u51fa\u6700\u591a\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u603b\u7597\u4f24\u8f93\u51fa:") + ((k_0)object).g()});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 6});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            d_02 = new d_0();
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).m() >= ((k_0)l_02.e().get(n3)).m()) continue;
                object = (k_0)l_02.e().get(n3);
            }
            d_02.a(new String[]{Trans.b("\u6700\u9ad8\u5355\u4f24\u5bb3\u8f93\u51fa\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u4f24\u5bb3\u503c:") + ((k_0)object).m()});
            d_02.a(8);
            d_02.a(new int[]{1, 3, n2, 12});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            d_02 = new d_0();
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).n() >= ((k_0)l_02.e().get(n3)).n()) continue;
                object = (k_0)l_02.e().get(n3);
            }
            d_02.a(new String[]{Trans.b("\u6700\u9ad8\u7fa4\u4f53\u4f24\u5bb3\u8f93\u51fa\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u4f24\u5bb3\u503c:") + ((k_0)object).n()});
            d_02.a(8);
            d_02.a(new int[]{1, 3, n2, 13});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).o() >= ((k_0)l_02.e().get(n3)).o()) continue;
                object = (k_0)l_02.e().get(n3);
            }
            if (((k_0)object).o() > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u6700\u9ad8\u5355\u7597\u4f24\u8f93\u51fa\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u7597\u4f24\u503c:") + ((k_0)object).o()});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 14});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).p() >= ((k_0)l_02.e().get(n3)).p()) continue;
                object = (k_0)l_02.e().get(n3);
            }
            if (((k_0)object).p() > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u6700\u9ad8\u7fa4\u4f53\u7597\u4f24\u8f93\u51fa\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u7597\u4f24\u503c:") + ((k_0)object).p()});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 15});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).h() >= ((k_0)l_02.e().get(n3)).h()) continue;
                object = (k_0)l_02.e().get(n3);
            }
            if (((k_0)object).h() > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u635f\u76ca\u8f93\u51fa\u548c\u63a7\u5236\u6700\u591a\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u5f71\u54cd\u4eba\u6b21:") + ((k_0)object).h()});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 7});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).i() >= ((k_0)l_02.e().get(n3)).i()) continue;
                object = (k_0)l_02.e().get(n3);
            }
            if (((k_0)object).i() > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u589e\u76ca\u8f93\u51fa\u6700\u591a\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u5f71\u54cd\u4eba\u6b21:") + ((k_0)object).i()});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 8});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).j() >= ((k_0)l_02.e().get(n3)).j()) continue;
                object = (k_0)l_02.e().get(n3);
            }
            if (((k_0)object).j() > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u89e3\u635f\u76ca\u6700\u591a\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u89e3\u635f\u76ca\u6570:") + ((k_0)object).j()});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 9});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).k() >= ((k_0)l_02.e().get(n3)).k()) continue;
                object = (k_0)l_02.e().get(n3);
            }
            if (((k_0)object).k() > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u89e3\u589e\u76ca\u6700\u591a\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u89e3\u589e\u76ca\u6570:") + ((k_0)object).k()});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 10});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            object = null;
            for (n3 = 0; n3 < l_02.e().size(); ++n3) {
                if (object != null && ((k_0)object).l() >= ((k_0)l_02.e().get(n3)).l()) continue;
                object = (k_0)l_02.e().get(n3);
            }
            if (((k_0)object).l() > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u590d\u6d3b\u4eba\u6b21\u6700\u591a\u73a9\u5bb6:") + ((k_0)object).d(), Trans.b("\u590d\u6d3b\u6570:") + ((k_0)object).l()});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 11});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
        } else if (l_02.d() == 8) {
            d_02 = new d_0();
            d_02.a(new String[]{Trans.b("\u5df1\u65b9:") + ((k_0)l_02.m.get(0)).d() + "," + (String)game.am.m.get((((k_0)l_02.m.get(0)).c() - 1) / 2) + "," + (((k_0)l_02.m.get(0)).c() % 2 == 0 ? Trans.b("\u5973") : Trans.b("\u7537")) + Trans.b(",\u7b49\u7ea7") + ((k_0)l_02.m.get(0)).b(), Trans.b("\u654c\u65b9:") + ((k_0)l_02.n.get(0)).d() + "," + (((k_0)l_02.n.get(0)).c() > 20 ? Trans.b("\u602a\u89d2\u8272") : (String)game.am.m.get((((k_0)l_02.n.get(0)).c() - 1) / 2) + "," + (((k_0)l_02.n.get(0)).c() % 2 == 0 ? Trans.b("\u5973") : Trans.b("\u7537"))) + Trans.b(",\u7b49\u7ea7") + ((k_0)l_02.n.get(0)).b()});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            d_02 = new d_0();
            d_02.a(new String[]{Trans.b("\u5df1\u65b9\u6740\u654c\u6570:") + l_02.g, Trans.b("\u654c\u65b9\u6740\u654c\u6570:") + l_02.k});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            d_02 = new d_0();
            d_02.a(new String[]{Trans.b("\u5df1\u65b9\u6740\u602a\u6570:") + l_02.h, Trans.b("\u654c\u65b9\u6740\u602a\u6570:") + l_02.l});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            d_02 = new d_0();
            d_02.a(new String[]{Trans.b("\u5df1\u65b9\u4f24\u5bb3\u603b\u8f93\u51fa:") + ((k_0)l_02.m.get((int)0)).i, Trans.b("\u654c\u65b9\u4f24\u5bb3\u603b\u8f93\u51fa:") + ((k_0)l_02.n.get((int)0)).i});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            d_02 = new d_0();
            d_02.a(new String[]{Trans.b("\u5df1\u65b9\u7597\u4f24\u603b\u8f93\u51fa:") + ((k_0)l_02.m.get((int)0)).j, Trans.b("\u654c\u65b9\u7597\u4f24\u603b\u8f93\u51fa:") + ((k_0)l_02.n.get((int)0)).j});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            d_02 = new d_0();
            d_02.a(new String[]{Trans.b("\u5df1\u65b9\u5355\u6b21\u6700\u9ad8\u4f24\u5bb3:") + ((k_0)l_02.m.get((int)0)).q, Trans.b("\u654c\u65b9\u5355\u6b21\u6700\u9ad8\u4f24\u5bb3:") + ((k_0)l_02.n.get((int)0)).q});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            d_02 = new d_0();
            d_02.a(new String[]{Trans.b("\u5df1\u65b9\u5355\u6b21\u6700\u9ad8\u7597\u4f24:") + ((k_0)l_02.m.get((int)0)).s, Trans.b("\u654c\u65b9\u5355\u6b21\u6700\u9ad8\u7597\u4f24:") + ((k_0)l_02.n.get((int)0)).s});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            c_02.a().add(arrayList);
        } else {
            int n4;
            String[] stringArray = l_02.d() <= 6 ? new String[]{Trans.e("\u5df1\u65b9;" + l_02.b() + "\u5e2e\u6d3e"), Trans.e("\u654c\u65b9;" + l_02.c() + "\u5e2e\u6d3e")} : new String[]{Trans.e("\u5df1\u65b9;" + l_02.b() + "\u961f\u4f0d"), Trans.e("\u654c\u65b9;" + l_02.c() + "\u961f\u4f0d")};
            d_0 d_03 = new d_0();
            d_03.a(8);
            d_03.a(new int[]{1, 2, n2, 0});
            d_03.a(new String[]{stringArray[0]});
            ArrayList<d_0> arrayList2 = new ArrayList<d_0>();
            arrayList2.add(d_03);
            d_03 = new d_0();
            d_03.a(8);
            d_03.a(new int[]{1, 2, n2, 1});
            d_03.a(new String[]{stringArray[1]});
            arrayList2.add(d_03);
            c_02.a().add(arrayList2);
            if (l_02.e > 0 || l_02.i > 0) {
                d_03 = new d_0();
                d_03.a(new String[]{Trans.b("\u5df1\u65b9\u6467\u6bc1\u6c34\u6676\u5854\u6570:") + l_02.e});
                d_03.a(8);
                d_03.a(new int[]{1, 3, n2, 1});
                arrayList2 = new ArrayList<d_0>();
                arrayList2.add(d_03);
                d_03 = new d_0();
                d_03.a(new String[]{Trans.b("\u654c\u65b9\u6467\u6bc1\u6c34\u6676\u5854\u6570:") + l_02.i});
                d_03.a(8);
                d_03.a(new int[]{1, 4, n2, 1});
                arrayList2.add(d_03);
                c_02.a().add(arrayList2);
            }
            if (l_02.f > 0 || l_02.j > 0) {
                d_03 = new d_0();
                d_03.a(new String[]{Trans.b("\u5df1\u65b9\u6467\u6bc1\u9632\u5fa1\u5854\u6570:") + l_02.f});
                d_03.a(8);
                d_03.a(new int[]{1, 3, n2, 2});
                arrayList2 = new ArrayList<d_0>();
                arrayList2.add(d_03);
                d_03 = new d_0();
                d_03.a(new String[]{Trans.b("\u654c\u65b9\u6467\u6bc1\u9632\u5fa1\u5854\u6570:") + l_02.j});
                d_03.a(8);
                d_03.a(new int[]{1, 4, n2, 2});
                arrayList2.add(d_03);
                c_02.a().add(arrayList2);
            }
            d_03 = new d_0();
            d_03.a(new String[]{Trans.b("\u5df1\u65b9\u603b\u6740\u654c\u6570:") + l_02.g});
            d_03.a(8);
            d_03.a(new int[]{1, 3, n2, 3});
            arrayList2 = new ArrayList<d_0>();
            arrayList2.add(d_03);
            d_03 = new d_0();
            d_03.a(new String[]{Trans.b("\u654c\u65b9\u603b\u6740\u654c\u6570:") + l_02.k});
            d_03.a(8);
            d_03.a(new int[]{1, 4, n2, 3});
            arrayList2.add(d_03);
            c_02.a().add(arrayList2);
            d_03 = new d_0();
            d_03.a(new String[]{Trans.b("\u5df1\u65b9\u603b\u6740\u602a\u6570:") + l_02.h});
            d_03.a(8);
            d_03.a(new int[]{1, 3, n2, 4});
            arrayList2 = new ArrayList<d_0>();
            arrayList2.add(d_03);
            d_03 = new d_0();
            d_03.a(new String[]{Trans.b("\u654c\u65b9\u603b\u6740\u602a\u6570:") + l_02.l});
            d_03.a(8);
            d_03.a(new int[]{1, 4, n2, 4});
            arrayList2.add(d_03);
            c_02.a().add(arrayList2);
            int n5 = 0;
            int n6 = 0;
            int n7 = 0;
            int n8 = 0;
            int n9 = 0;
            int n10 = 0;
            int n11 = 0;
            int n12 = 0;
            int n13 = 0;
            int n14 = 0;
            int n15 = 0;
            int n16 = 0;
            int n17 = 0;
            int n18 = 0;
            int n19 = 0;
            int n20 = 0;
            int n21 = 0;
            int n22 = 0;
            int n23 = 0;
            int n24 = 0;
            int n25 = 0;
            int n26 = 0;
            for (n4 = 0; n4 < l_02.m.size(); ++n4) {
                object = (k_0)l_02.m.get(n4);
                n5 += ((k_0)object).i;
                n6 += ((k_0)object).j;
                n7 += ((k_0)object).k;
                n8 += ((k_0)object).l;
                n9 += ((k_0)object).m;
                n10 += ((k_0)object).n;
                n11 += ((k_0)object).o;
                if (n12 < ((k_0)object).p) {
                    n12 = ((k_0)object).p;
                }
                if (n13 < ((k_0)object).q) {
                    n13 = ((k_0)object).q;
                }
                if (n14 < ((k_0)object).r) {
                    n14 = ((k_0)object).r;
                }
                if (n15 >= ((k_0)object).s) continue;
                n15 = ((k_0)object).s;
            }
            for (n4 = 0; n4 < l_02.n.size(); ++n4) {
                object = (k_0)l_02.n.get(n4);
                n16 += ((k_0)object).i;
                n17 += ((k_0)object).j;
                n18 += ((k_0)object).k;
                n19 += ((k_0)object).l;
                n20 += ((k_0)object).m;
                n21 += ((k_0)object).n;
                n22 += ((k_0)object).o;
                if (n23 < ((k_0)object).p) {
                    n23 = ((k_0)object).p;
                }
                if (n24 < ((k_0)object).q) {
                    n24 = ((k_0)object).q;
                }
                if (n25 < ((k_0)object).r) {
                    n25 = ((k_0)object).r;
                }
                if (n26 >= ((k_0)object).s) continue;
                n26 = ((k_0)object).s;
            }
            d_02 = new d_0();
            d_02.a(new String[]{Trans.b("\u5df1\u65b9\u603b\u4f24\u5bb3\u8f93\u51fa:") + n5});
            d_02.a(8);
            d_02.a(new int[]{1, 3, n2, 5});
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            d_02 = new d_0();
            d_02.a(new String[]{Trans.b("\u654c\u65b9\u603b\u4f24\u5bb3\u8f93\u51fa:") + n16});
            d_02.a(8);
            d_02.a(new int[]{1, 4, n2, 5});
            arrayList.add(d_02);
            c_02.a().add(arrayList);
            if (n6 > 0 || n17 > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u5df1\u65b9\u603b\u7597\u4f24\u8f93\u51fa:") + n6});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 6});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u654c\u65b9\u603b\u7597\u4f24\u8f93\u51fa:") + n17});
                d_02.a(8);
                d_02.a(new int[]{1, 4, n2, 6});
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            if (n7 > 0 || n18 > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u5df1\u65b9\u603b\u635f\u76ca\u8f93\u51fa:") + n7});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 7});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u654c\u65b9\u603b\u635f\u76ca\u8f93\u51fa:") + n18});
                d_02.a(8);
                d_02.a(new int[]{1, 4, n2, 7});
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            if (n8 > 0 || n19 > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u5df1\u65b9\u603b\u589e\u76ca\u8f93\u51fa:") + n8});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 8});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u654c\u65b9\u603b\u589e\u76ca\u8f93\u51fa:") + n19});
                d_02.a(8);
                d_02.a(new int[]{1, 4, n2, 8});
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            if (n9 > 0 || n20 > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u5df1\u65b9\u603b\u89e3\u635f\u76ca\u6570:") + n9});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 9});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u654c\u65b9\u603b\u89e3\u635f\u76ca\u6570:") + n20});
                d_02.a(8);
                d_02.a(new int[]{1, 4, n2, 9});
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            if (n10 > 0 || n21 > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u5df1\u65b9\u603b\u89e3\u589e\u76ca\u6570:") + n10});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 10});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u654c\u65b9\u603b\u89e3\u589e\u76ca\u6570:") + n21});
                d_02.a(8);
                d_02.a(new int[]{1, 4, n2, 10});
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            if (n11 > 0 || n22 > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u5df1\u65b9\u603b\u590d\u6d3b\u4eba\u6570:") + n11});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 11});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u654c\u65b9\u603b\u590d\u6d3b\u4eba\u6570:") + n22});
                d_02.a(8);
                d_02.a(new int[]{1, 4, n2, 11});
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            if (n12 > 0 || n23 > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u5df1\u65b9\u6700\u9ad8\u5355\u4f53\u4f24\u5bb3\u8f93\u51fa:") + n12});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 12});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u654c\u65b9\u6700\u9ad8\u5355\u4f53\u4f24\u5bb3\u8f93\u51fa:") + n23});
                d_02.a(8);
                d_02.a(new int[]{1, 4, n2, 12});
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            if (n13 > 0 || n24 > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u5df1\u65b9\u6700\u9ad8\u7fa4\u4f53\u4f24\u5bb3\u8f93\u51fa:") + n13});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 13});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u654c\u65b9\u6700\u9ad8\u7fa4\u4f53\u4f24\u5bb3\u8f93\u51fa:") + n24});
                d_02.a(8);
                d_02.a(new int[]{1, 4, n2, 13});
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            if (n14 > 0 || n25 > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u5df1\u65b9\u6700\u9ad8\u5355\u4f53\u7597\u4f24\u8f93\u51fa:") + n14});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 14});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u654c\u65b9\u6700\u9ad8\u5355\u4f53\u7597\u4f24\u8f93\u51fa:") + n25});
                d_02.a(8);
                d_02.a(new int[]{1, 4, n2, 14});
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
            if (n15 > 0 || n26 > 0) {
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u5df1\u65b9\u6700\u9ad8\u7fa4\u4f53\u7597\u4f24\u8f93\u51fa:") + n15});
                d_02.a(8);
                d_02.a(new int[]{1, 3, n2, 15});
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_02);
                d_02 = new d_0();
                d_02.a(new String[]{Trans.b("\u654c\u65b9\u6700\u9ad8\u7fa4\u4f53\u7597\u4f24\u8f93\u51fa:") + n26});
                d_02.a(8);
                d_02.a(new int[]{1, 4, n2, 15});
                arrayList.add(d_02);
                c_02.a().add(arrayList);
            }
        }
        d_02 = new d_0();
        d_02.a(0x200000);
        d_02.a(new String[]{Trans.b("\u62f7\u8d1d\u7a97\u53e3\u6587\u5b57")});
        arrayList = new ArrayList<d_0>();
        arrayList.add(d_02);
        c_02.a().add(arrayList);
        this.a(c_02, (short)0);
    }

    public final synchronized void a(int n2, int n3) {
        if (this.u.size() <= n2) {
            return;
        }
        Object object = (l_0)this.u.get(n2);
        if (n3 != 0 && (((l_0)object).n == null || ((l_0)object).n.size() == 0)) {
            return;
        }
        object = n3 == 0 ? ((l_0)object).m : ((l_0)object).n;
        c_0 c_02 = new c_0();
        int n4 = 32;
        Object object2 = c_02;
        c_02.b = n4;
        n4 = 18;
        object2 = c_02;
        c_02.c = n4;
        for (int i2 = 0; i2 < ((ArrayList)object).size(); ++i2) {
            Object object3 = (String[])((ArrayList)object).get(i2);
            Object object4 = new ArrayList<String>();
            object2 = object3;
            ((ArrayList)object4).add(object3.d);
            object2 = object3;
            if (object3.c <= 20) {
                object2 = object3;
                object2 = object3;
                ((ArrayList)object4).add((String)game.am.m.get((object3.c - 1) / 2) + "," + (object3.c % 2 == 0 ? Trans.b("\u5973") : Trans.b("\u7537")));
            } else {
                ((ArrayList)object4).add(Trans.b("\u602a\u89d2\u8272"));
            }
            object2 = object3;
            ((ArrayList)object4).add(Trans.e("\u7b49\u7ea7" + object3.b));
            if (object3.e > 0) {
                ((ArrayList)object4).add(Trans.e("\u6467\u6bc1\u6c34\u6676\u5854" + object3.e));
            }
            if (object3.f > 0) {
                ((ArrayList)object4).add(Trans.e("\u6467\u6bc1\u9632\u5fa1\u5854" + object3.f));
            }
            if (object3.g > 0) {
                ((ArrayList)object4).add(Trans.e("\u6740\u654c" + object3.g));
            }
            if (object3.h > 0) {
                ((ArrayList)object4).add(Trans.e("\u6740\u602a" + object3.h));
            }
            if (object3.q > 0) {
                ((ArrayList)object4).add(Trans.e("\u6700\u9ad8\u7fa4\u4f24\u8f93\u51fa" + object3.q));
            }
            if (object3.p > 0) {
                ((ArrayList)object4).add(Trans.e("\u6700\u9ad8\u5355\u4f24\u8f93\u51fa" + object3.p));
            }
            if (object3.s > 0) {
                ((ArrayList)object4).add(Trans.e("\u6700\u9ad8\u7fa4\u7597\u8f93\u51fa" + object3.s));
            }
            if (object3.r > 0) {
                ((ArrayList)object4).add(Trans.e("\u6700\u9ad8\u5355\u7597\u8f93\u51fa" + object3.r));
            }
            ((ArrayList)object4).add(Trans.e("\u603b\u4f24\u5bb3\u8f93\u51fa" + object3.i));
            if (object3.j > 0) {
                ((ArrayList)object4).add(Trans.e("\u603b\u7597\u4f24\u8f93\u51fa" + object3.j));
            }
            if (object3.k > 0) {
                ((ArrayList)object4).add(Trans.e("\u635f\u76ca\u548c\u63a7\u5236\u8f93\u51fa" + object3.k));
            }
            if (object3.l > 0) {
                ((ArrayList)object4).add(Trans.e("\u589e\u76ca\u8f93\u51fa" + object3.l));
            }
            if (object3.m > 0) {
                ((ArrayList)object4).add(Trans.e("\u89e3\u635f\u76ca\u6570" + object3.m));
            }
            if (object3.n > 0) {
                ((ArrayList)object4).add(Trans.e("\u89e3\u589e\u76ca\u6570" + object3.n));
            }
            if (object3.o > 0) {
                ((ArrayList)object4).add(Trans.e("\u590d\u6d3b\u4eba\u6570" + object3.o));
            }
            object3 = new String[]{};
            object3 = ((ArrayList)object4).toArray((T[])object3);
            object2 = object4 = new d_0();
            ((d_0)object4).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object4);
            object2 = c_02;
            ((c_0)object2).g.add(object3);
        }
        d_0 d_02 = new d_0();
        n4 = 0x200000;
        object2 = d_02;
        d_02.a = n4;
        Object object5 = new String[]{Trans.b("\u62f7\u8d1d\u7a97\u53e3\u6587\u5b57")};
        object2 = d_02;
        d_02.j = object5;
        object5 = new ArrayList<d_0>();
        object5.add(d_02);
        object2 = c_02;
        ((c_0)object2).g.add(object5);
        this.a(c_02, (short)0);
    }

    public final synchronized void a(int n2, int n3, int n4) {
        int n5;
        Object object;
        int n6;
        Object object2;
        if (n4 <= 0 || n4 > 15 || this.u.size() <= n2) {
            return;
        }
        Object object3 = (l_0)this.u.get(n2);
        if (n3 != 0 && (((l_0)object3).n == null || ((l_0)object3).n.size() == 0)) {
            return;
        }
        object3 = n3 == 0 ? ((l_0)object3).m : ((l_0)object3).n;
        ArrayList<int[]> arrayList = new ArrayList<int[]>();
        int n7 = 0;
        while (n7 < ((ArrayList)object3).size()) {
            object2 = (k_0)((ArrayList)object3).get(n7);
            if (n4 == 1) {
                k_0 k_02 = object2;
                n6 = k_02.e;
            } else if (n4 == 2) {
                k_0 k_03 = object2;
                n6 = k_03.f;
            } else if (n4 == 3) {
                k_0 k_04 = object2;
                n6 = k_04.g;
            } else if (n4 == 4) {
                object = object2;
                n6 = ((k_0)object).h;
            } else if (n4 == 5) {
                object = object2;
                n6 = ((k_0)object).i;
            } else if (n4 == 6) {
                object = object2;
                n6 = ((k_0)object).j;
            } else if (n4 == 7) {
                object = object2;
                n6 = ((k_0)object).k;
            } else if (n4 == 8) {
                object = object2;
                n6 = ((k_0)object).l;
            } else if (n4 == 9) {
                object = object2;
                n6 = ((k_0)object).m;
            } else if (n4 == 10) {
                object = object2;
                n6 = ((k_0)object).n;
            } else if (n4 == 11) {
                object = object2;
                n6 = ((k_0)object).o;
            } else if (n4 == 12) {
                object = object2;
                n6 = ((k_0)object).p;
            } else if (n4 == 13) {
                object = object2;
                n6 = ((k_0)object).q;
            } else if (n4 == 14) {
                object = object2;
                n6 = ((k_0)object).r;
            } else {
                object = object2;
                n6 = ((k_0)object).s;
            }
            for (n5 = 0; n5 < arrayList.size() && n6 <= ((int[])arrayList.get(n5))[1]; ++n5) {
                object = object2;
                if (((k_0)object).b > ((int[])arrayList.get(n5))[2]) break;
            }
            int[] nArray = new int[3];
            nArray[0] = n7++;
            nArray[1] = n6;
            object = object2;
            nArray[2] = ((k_0)object).b;
            arrayList.add(n5, nArray);
        }
        c_0 c_02 = new c_0();
        n6 = 32;
        object = c_02;
        c_02.b = n6;
        n6 = 18;
        object = c_02;
        c_02.c = n6;
        object2 = new d_0();
        Object object4 = new String[]{(n3 == 0 ? Trans.b("\u5df1\u65b9") : Trans.b("\u654c\u65b9")) + aj[n4 - 1]};
        object = object2;
        ((d_0)object2).j = object4;
        object4 = new ArrayList<Object>();
        object4.add(object2);
        object = c_02;
        ((c_0)object).g.add(object4);
        for (n5 = 0; n5 < arrayList.size(); ++n5) {
            String[] stringArray = (String[])((ArrayList)object3).get(((int[])arrayList.get(n5))[0]);
            ArrayList<String> arrayList2 = new ArrayList<String>();
            object = stringArray;
            arrayList2.add(stringArray.d);
            object = stringArray;
            if (stringArray.c <= 20) {
                object = stringArray;
                object = stringArray;
                arrayList2.add((String)game.am.m.get((stringArray.c - 1) / 2) + "," + (stringArray.c % 2 == 0 ? Trans.b("\u5973") : Trans.b("\u7537")));
            } else {
                arrayList2.add(Trans.b("\u602a\u89d2\u8272"));
            }
            object = stringArray;
            arrayList2.add(Trans.e("\u7b49\u7ea7" + stringArray.b));
            arrayList2.add("" + ((int[])arrayList.get(n5))[1]);
            stringArray = new String[arrayList2.size()];
            arrayList2.toArray(stringArray);
            object2 = new d_0();
            object4 = stringArray;
            object = object2;
            ((d_0)object2).j = object4;
            object4 = new ArrayList<Object>();
            object4.add(object2);
            object = c_02;
            ((c_0)object).g.add(object4);
        }
        object2 = new d_0();
        int n8 = 0x200000;
        object = object2;
        ((d_0)object2).a = n8;
        Object object5 = new String[]{Trans.b("\u62f7\u8d1d\u7a97\u53e3\u6587\u5b57")};
        object = object2;
        ((d_0)object2).j = object5;
        object5 = new ArrayList<Object>();
        object5.add(object2);
        object = c_02;
        ((c_0)object).g.add(object5);
        this.a(c_02, (short)0);
    }

    public final synchronized void b(int n2, int n3) {
        Object object;
        int n4;
        if (this.u.size() <= n2) {
            return;
        }
        Object object2 = (l_0)this.u.get(n2);
        k_0 k_02 = null;
        for (n4 = 0; n4 < ((l_0)object2).m.size(); ++n4) {
            object = (k_0)((l_0)object2).m.get(n4);
            if (((k_0)object).a != n3) continue;
            k_02 = (k_0)((l_0)object2).m.get(n4);
            break;
        }
        if (k_02 == null && ((l_0)object2).n != null) {
            for (n4 = 0; n4 < ((l_0)object2).n.size(); ++n4) {
                object = (k_0)((l_0)object2).n.get(n4);
                if (((k_0)object).a != n3) continue;
                k_02 = (k_0)((l_0)object2).n.get(n4);
                break;
            }
        }
        if (k_02 == null) {
            return;
        }
        c_0 c_02 = new c_0();
        n3 = 32;
        object = c_02;
        c_02.b = n3;
        n3 = 18;
        object = c_02;
        c_02.c = n3;
        object2 = new d_0();
        String[] stringArray = new String[1];
        object = k_02;
        stringArray[0] = ((k_0)object).d;
        Object object3 = stringArray;
        object = object2;
        ((d_0)object2).j = object3;
        object3 = new ArrayList<Object>();
        object3.add(object2);
        object = c_02;
        ((c_0)object).g.add(object3);
        object2 = new d_0();
        object = k_02;
        if (((k_0)object).c <= 20) {
            String[] stringArray2 = new String[3];
            object = k_02;
            stringArray2[0] = (String)game.am.m.get((((k_0)object).c - 1) / 2);
            object = k_02;
            stringArray2[1] = ((k_0)object).c % 2 == 0 ? Trans.b("\u5973") : Trans.b("\u7537");
            object = k_02;
            stringArray2[2] = Trans.e("\u7b49\u7ea7" + ((k_0)object).b);
            object3 = stringArray2;
            object = object2;
            ((d_0)object2).j = object3;
        } else {
            String[] stringArray3 = new String[2];
            stringArray3[0] = Trans.b("\u602a\u89d2\u8272");
            object = k_02;
            stringArray3[1] = Trans.e("\u7b49\u7ea7" + ((k_0)object).b);
            object3 = stringArray3;
            object = object2;
            ((d_0)object2).j = object3;
        }
        object3 = new ArrayList<Object>();
        object3.add(object2);
        object = c_02;
        ((c_0)object).g.add(object3);
        if (k_02.e > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u6467\u6bc1\u6c34\u6676\u5854" + k_02.e)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.f > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u6467\u6bc1\u9632\u5fa1\u5854" + k_02.f)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.g > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u6740\u654c" + k_02.g)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.h > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u6740\u602a" + k_02.h)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.i > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u603b\u4f24\u5bb3\u8f93\u51fa" + k_02.i)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.q > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u6700\u9ad8\u7fa4\u4f24\u8f93\u51fa" + k_02.q)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.p > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u6700\u9ad8\u5355\u4f24\u8f93\u51fa" + k_02.p)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.j > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u603b\u7597\u4f24\u8f93\u51fa" + k_02.j)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.s > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u6700\u9ad8\u7fa4\u7597\u8f93\u51fa" + k_02.s)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.r > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u6700\u9ad8\u5355\u7597\u8f93\u51fa" + k_02.r)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.k > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u635f\u76ca\u548c\u63a7\u5236\u8f93\u51fa" + k_02.k)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.l > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u589e\u76ca\u8f93\u51fa" + k_02.l)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.m > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u89e3\u635f\u76ca\u6570" + k_02.m)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.n > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u89e3\u589e\u76ca\u6570" + k_02.n)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        if (k_02.o > 0) {
            object2 = new d_0();
            object3 = new String[]{Trans.e("\u590d\u6d3b\u4eba\u6570" + k_02.o)};
            object = object2;
            ((d_0)object2).j = object3;
            object3 = new ArrayList<Object>();
            object3.add(object2);
            object = c_02;
            ((c_0)object).g.add(object3);
        }
        object2 = new d_0();
        int n5 = 0x200000;
        object = object2;
        ((d_0)object2).a = n5;
        Object object4 = new String[]{Trans.b("\u62f7\u8d1d\u7a97\u53e3\u6587\u5b57")};
        object = object2;
        ((d_0)object2).j = object4;
        object4 = new ArrayList<Object>();
        object4.add(object2);
        object = c_02;
        ((c_0)object).g.add(object4);
        this.a(c_02, (short)0);
    }

    private synchronized void T() {
        c_0 c_02 = new c_0();
        int n2 = 9;
        Object object = c_02;
        c_02.b = n2;
        n2 = 11;
        object = c_02;
        c_02.c = n2;
        d_0 object22 = new d_0();
        String[] stringArray = new String[]{Trans.b("\u6d88\u606f\u5c4f\u853d\u7ba1\u7406")};
        object = object22;
        object22.j = stringArray;
        ArrayList<d_0> arrayList = new ArrayList<d_0>();
        arrayList.add(object22);
        object = c_02;
        ((c_0)object).g.add(arrayList);
        d_0 d_02 = new d_0();
        stringArray = new String[]{Trans.b("\u8bf4\u660e:\u5c4f\u853d\u4e00\u4e2a\u89d2\u8272\u540e\uff0c\u672c\u5730\u5ba2\u6237\u7aef\u5c06\u4e0d\u518d\u63a5\u6536\u8be5\u89d2\u8272\u7684\u4efb\u4f55\u6d88\u606f")};
        object = d_02;
        d_02.j = stringArray;
        arrayList = new ArrayList<d_0>();
        arrayList.add(d_02);
        object = c_02;
        ((c_0)object).g.add(arrayList);
        d_0 d_03 = new d_0();
        int n3 = 0x1000001;
        object = d_03;
        d_03.a = n3;
        Object object3 = new String[]{Trans.b("\u6dfb\u52a0\u65b0\u7684\u5c4f\u853d\u89d2\u8272")};
        object = d_03;
        d_03.j = object3;
        object3 = Trans.b("\u8bf7\u586b\u5199\u89d2\u8272ID");
        object = d_03;
        d_03.e = object3;
        object3 = new int[]{0};
        object = d_03;
        d_03.d = (int[])object3;
        arrayList = new ArrayList<d_0>();
        arrayList.add(d_03);
        object = c_02;
        ((c_0)object).g.add(arrayList);
        LinkedHashMap linkedHashMap = this.t.v();
        if (linkedHashMap.size() > 0) {
            d_0 d_04 = new d_0();
            object3 = new String[]{Trans.b("\u5df2\u5c4f\u853d\u7684ID")};
            object = d_04;
            d_04.j = object3;
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_04);
            object = c_02;
            ((c_0)object).g.add(arrayList);
            for (Map.Entry entry : linkedHashMap.entrySet()) {
                int n4 = (Integer)entry.getKey();
                arrayList = (String)entry.getValue();
                d_0 d_05 = new d_0();
                object3 = new String[]{Trans.b("\u89d2\u8272ID:") + n4, Trans.b("\u5907\u6ce8\u540d\u79f0:") + (String)((Object)arrayList)};
                object = d_05;
                d_05.j = object3;
                arrayList = new ArrayList<d_0>();
                arrayList.add(d_05);
                d_0 d_06 = new d_0();
                int n5 = 0x1000006;
                object = d_06;
                d_06.a = n5;
                object3 = new String[]{Trans.b("\u89e3\u9664")};
                object = d_06;
                d_06.j = object3;
                object3 = new int[]{n4, 1};
                object = d_06;
                d_06.d = (int[])object3;
                object3 = Trans.b("\u786e\u5b9a\u89e3\u9664\u5bf9\u8be5ID\u7684\u5c4f\u853d\u5417\uff1f");
                object = d_06;
                d_06.f = object3;
                arrayList.add(d_06);
                object = c_02;
                ((c_0)object).g.add(arrayList);
            }
        }
        this.a(c_02, (short)0);
    }

    private synchronized void b(Win win, int n2) {
        c_0 c_02 = new c_0();
        int n3 = 8;
        Object object = c_02;
        c_02.b = n3;
        n3 = 11;
        object = c_02;
        c_02.c = n3;
        d_0 d_02 = new d_0();
        String[] stringArray = new String[]{Trans.b("\u5907\u6ce8\u540d\u79f0")};
        object = d_02;
        d_02.j = stringArray;
        int n4 = 16777348;
        object = d_02;
        d_02.a = n4;
        Object object2 = Trans.b("\u8bf7\u586b\u5199\u5907\u6ce8\u540d\u79f0");
        object = d_02;
        d_02.e = object2;
        object2 = new int[]{n2, 0};
        object = d_02;
        d_02.d = (int[])object2;
        ArrayList<d_0> arrayList = new ArrayList<d_0>();
        arrayList.add(d_02);
        object = c_02;
        ((c_0)object).g.add(arrayList);
        this.a(c_02, (short)0);
        if (win != null) {
            Win.d.execute(new j(this, win, c_02, d_02));
        }
    }

    public final synchronized void b(int n2, int n3, int n4) {
        this.r = n2;
        this.O = n3;
        this.P = n4;
    }

    public final synchronized void c(int n2) {
        this.r = n2;
    }

    public final synchronized void c(int n2, int n3) {
        this.O = n2;
        this.P = n3;
    }

    public final synchronized int[] o() {
        return new int[]{this.O, this.P};
    }

    public final synchronized void a(o_0 o_02) {
        for (int i2 = 0; i2 < this.Z.size(); ++i2) {
            o_0 o_03 = (o_0)this.Z.get(i2);
            o_0 o_04 = o_03;
            o_04 = o_02;
            if (o_03.e != o_04.e) continue;
            this.Z.remove(i2);
            this.Z.add(i2, o_02);
            return;
        }
        this.Z.add(o_02);
    }

    public final synchronized void d(int n2, int n3) {
        for (int i2 = 0; i2 < this.Z.size(); ++i2) {
            o_0 o_02 = (o_0)this.Z.get(i2);
            if (o_02.e != n2) continue;
            if (n3 > 0) {
                o_0 o_03 = (o_0)this.Z.get(i2);
                ((o_0)this.Z.get(i2)).m = n3;
                return;
            }
            this.Z.remove(i2);
            if (this.S != 0) break;
            if (this.T == i2) {
                this.V = false;
            }
            if (this.T <= i2 && (this.T != i2 || this.T < this.Z.size())) break;
            --this.T;
            return;
        }
    }

    public final synchronized void a(m_0 m_02) {
        for (int i2 = 0; i2 < this.aa.size(); ++i2) {
            m_0 m_03 = (m_0)this.aa.get(i2);
            m_0 m_04 = m_03;
            m_04 = m_02;
            if (m_03.e != m_04.e) continue;
            this.aa.remove(i2);
            this.aa.add(i2, m_02);
            return;
        }
        this.aa.add(m_02);
    }

    public final synchronized void e(int n2, int n3) {
        for (int i2 = 0; i2 < this.aa.size(); ++i2) {
            m_0 m_02 = (m_0)this.aa.get(i2);
            if (m_02.e != n2) continue;
            if (n3 == -2) {
                this.aa.remove(i2);
                if (this.S != 1 || this.T <= i2 && (this.T != i2 || this.T < this.aa.size())) break;
                --this.T;
                return;
            }
            m_0 m_03 = (m_0)this.aa.get(i2);
            ((m_0)this.aa.get(i2)).m = n3;
            return;
        }
    }

    public final synchronized void f(int n2, int n3) {
        for (int i2 = 0; i2 < this.aa.size(); ++i2) {
            m_0 m_02 = (m_0)this.aa.get(i2);
            if (m_02.e != n2) continue;
            m_0 m_03 = (m_0)this.aa.get(i2);
            ((m_0)this.aa.get(i2)).o = n3;
            return;
        }
    }

    public final synchronized void c(int n2, int n3, int n4) {
        for (int i2 = 0; i2 < this.aa.size(); ++i2) {
            m_0 m_02 = (m_0)this.aa.get(i2);
            if (m_02.e != n2) continue;
            m_0 m_03 = (m_0)this.aa.get(i2);
            ((m_0)this.aa.get(i2)).n = n3;
            int n5 = n4;
            m_02 = (m_0)this.aa.get(i2);
            ((m_0)this.aa.get(i2)).p = n5;
            return;
        }
    }

    public final synchronized void a(int n2, short s2, int n3, String string) {
        for (int i2 = 0; i2 < this.aa.size(); ++i2) {
            m_0 m_02 = (m_0)this.aa.get(i2);
            if (m_02.e != n2) continue;
            n2 = s2;
            m_02 = (m_0)this.aa.get(i2);
            ((m_0)this.aa.get(i2)).g = (short)n2;
            n2 = n3;
            m_02 = (m_0)this.aa.get(i2);
            ((m_0)this.aa.get(i2)).p = n2;
            String string2 = string;
            m_02 = (m_0)this.aa.get(i2);
            ((m_0)this.aa.get(i2)).h = string2;
            return;
        }
    }

    public final synchronized String d(int n2) {
        for (int i2 = 0; i2 < this.aa.size(); ++i2) {
            m_0 m_02 = (m_0)this.aa.get(i2);
            if (m_02.e != n2) continue;
            m_02 = (m_0)this.aa.get(i2);
            return m_02.h;
        }
        return null;
    }

    public final synchronized void a(q_0 q_02) {
        for (int i2 = 0; i2 < this.ab.size(); ++i2) {
            q_0 q_03 = (q_0)this.ab.get(i2);
            q_0 q_04 = q_03;
            q_04 = q_02;
            if (q_03.a != q_04.a) continue;
            this.ab.remove(i2);
            this.ab.add(i2, q_02);
            return;
        }
        this.ab.add(q_02);
    }

    public final synchronized void g(int n2, int n3) {
        for (int i2 = 0; i2 < this.ab.size(); ++i2) {
            q_0 q_02 = (q_0)this.ab.get(i2);
            if (q_02.a != n2) continue;
            if (n3 == -1) {
                this.ab.remove(i2);
                if (this.S != 2 || this.T <= i2 && (this.T != i2 || this.T < this.ab.size())) break;
                --this.T;
                return;
            }
            n2 = n3 == 0 ? 0 : 1;
            q_02 = (q_0)this.ab.get(i2);
            ((q_0)this.ab.get(i2)).b = n2;
            return;
        }
    }

    public final synchronized void a(ah ah2) {
        for (int i2 = 0; i2 < this.s.size(); ++i2) {
            ah ah3 = (ah)this.s.get(i2);
            ah ah4 = ah3;
            ah4 = ah2;
            if (ah3.a != ah4.a) continue;
            this.s.remove(i2);
            this.s.add(i2, ah2);
            return;
        }
        this.s.add(ah2);
    }

    public final synchronized void h(int n2, int n3) {
        for (int i2 = 0; i2 < this.s.size(); ++i2) {
            ah ah2 = (ah)this.s.get(i2);
            if (ah2.a != n2) continue;
            if (n3 == -2) {
                this.s.remove(i2);
                if (this.S != 3 || this.T <= i2 && (this.T != i2 || this.T < this.s.size())) break;
                --this.T;
                return;
            }
            n2 = n3;
            ah2 = (ah)this.s.get(i2);
            ((ah)this.s.get(i2)).b = n2;
            return;
        }
    }

    public final synchronized void a(f f2) {
        f f3;
        if (this.W == -1) {
            f3 = f2;
            this.W = f3.a;
        }
        for (int i2 = 0; i2 < this.ac.size(); ++i2) {
            f f4 = (f)this.ac.get(i2);
            f3 = f4;
            f3 = f2;
            if (f4.a != f3.a) continue;
            this.ac.remove(i2);
            this.ac.add(i2, f2);
            return;
        }
        this.ac.add(f2);
    }

    public final synchronized void a(short[] sArray) {
        block0: for (int i2 = this.ac.size() - 1; i2 >= 0; --i2) {
            for (int i3 = 0; i3 < sArray.length; ++i3) {
                f f2 = (f)this.ac.get(i2);
                if (f2.a != sArray[i3]) continue;
                this.ac.remove(i2);
                continue block0;
            }
        }
    }

    public final synchronized void a(d d2) {
        for (int i2 = 0; i2 < this.ad.size(); ++i2) {
            d d3 = (d)this.ad.get(i2);
            d d4 = d3;
            d4 = d2;
            if (d3.a != d4.a) continue;
            this.ad.remove(i2);
            this.ad.add(i2, d2);
            return;
        }
        this.ad.add(d2);
    }

    public final synchronized void a(int[] nArray) {
        block0: for (int i2 = this.ad.size() - 1; i2 >= 0; --i2) {
            for (int i3 = 0; i3 < nArray.length; ++i3) {
                d d2 = (d)this.ad.get(i2);
                if (d2.a != nArray[i3]) continue;
                this.ad.remove(i2);
                continue block0;
            }
        }
    }

    public final synchronized void a(as as2) {
        for (int i2 = 0; i2 < this.ae.size(); ++i2) {
            as as3 = (as)this.ae.get(i2);
            as as4 = as3;
            as4 = as2;
            if (as3.a != as4.a) continue;
            this.ae.remove(i2);
            this.ae.add(i2, as2);
            return;
        }
        this.ae.add(as2);
    }

    public final synchronized void b(int[] nArray) {
        block0: for (int i2 = this.ae.size() - 1; i2 >= 0; --i2) {
            for (int i3 = 0; i3 < nArray.length; ++i3) {
                as as2 = (as)this.ae.get(i2);
                if (as2.a != nArray[i3]) continue;
                this.ae.remove(i2);
                continue block0;
            }
        }
    }

    public final synchronized void e(int n2) {
        if (n2 == 1) {
            this.Z.clear();
        } else if (n2 == 2) {
            this.aa.clear();
        } else if (n2 == 3) {
            this.ab.clear();
        } else if (n2 == 4) {
            this.s.clear();
        } else if (n2 == 5) {
            this.ac.clear();
        } else if (n2 == 6) {
            this.ad.clear();
        } else if (n2 == 7) {
            this.ae.clear();
        }
        if (this.S == n2 - 1) {
            this.T = -1;
        }
    }

    public final synchronized void p() {
        if (this.q == null) {
            return;
        }
        this.V = true;
        this.S = this.S == 0 ? 6 : --this.S;
        this.T = -1;
        if (this.S == 0) {
            this.e.a((String)this.X.get(this.S) + ";" + (String)this.Y.get(this.U), 9);
            return;
        }
        this.e.a((String)this.X.get(this.S), 9);
    }

    public final synchronized void q() {
        if (this.q == null) {
            return;
        }
        this.V = true;
        this.S = (this.S + 1) % 7;
        this.T = -1;
        if (this.S == 0) {
            this.e.a((String)this.X.get(this.S) + ";" + (String)this.Y.get(this.U), 9);
            return;
        }
        this.e.a((String)this.X.get(this.S), 9);
    }

    /*
     * Enabled force condition propagation
     * Lifted jumps to return sites
     */
    public final synchronized void r() {
        if (this.q == null) {
            return;
        }
        this.V = true;
        if (this.S == 0) {
            o_0 o_02;
            if (this.U == 0) {
                if (this.Z.size() <= 0) return;
                if (this.T <= 0 || this.T >= this.Z.size()) {
                    if (this.T == 0) {
                        az.a(al_0.b("BAO_TURN_PAGE"));
                    }
                    this.T = this.Z.size() - 1;
                } else {
                    --this.T;
                }
                this.R = 1;
                this.e.a(((o_0)this.Z.get(this.T)).i(), 9);
                return;
            }
            int[] nArray = this.t(this.U);
            int n2 = nArray[0];
            int n3 = nArray[1];
            if (n2 <= 0) return;
            if (n3 == -1) {
                this.T = -1;
            }
            n3 = 0;
            if (this.T > 0) {
                for (n2 = this.T - 1; n2 >= 0; --n2) {
                    o_02 = (o_0)this.Z.get(n2);
                    if (game.i.a(o_02.g) != this.U) continue;
                    this.T = n2;
                    n3 = 1;
                    break;
                }
            }
            if (n3 == 0) {
                for (n2 = this.Z.size() - 1; n2 >= this.T; --n2) {
                    o_02 = (o_0)this.Z.get(n2);
                    if (game.i.a(o_02.g) != this.U) continue;
                    this.T = n2;
                    n3 = 1;
                    az.a(al_0.b("BAO_TURN_PAGE"));
                    break;
                }
            }
            if (n3 == 0) return;
            this.R = 1;
            this.e.a(((o_0)this.Z.get(this.T)).i(), 9);
            return;
        }
        if (this.S == 1) {
            if (this.aa.size() <= 0) return;
            if (this.T <= 0 || this.T >= this.aa.size()) {
                if (this.T == 0) {
                    az.a(al_0.b("BAO_TURN_PAGE"));
                }
                this.T = this.aa.size() - 1;
            } else {
                --this.T;
            }
            this.R = 1;
            m_0 m_02 = (m_0)this.aa.get(this.T);
            if (m_02.m == -1) {
                az.a(al_0.b("BAO_BROKEN"));
            } else {
                m_02 = (m_0)this.aa.get(this.T);
                if (m_02.m == 1) {
                    az.a(al_0.b("BAO_WEARING"));
                }
            }
            this.e.a(((m_0)this.aa.get(this.T)).h(), 9);
            return;
        }
        if (this.S == 2) {
            if (this.ab.size() <= 0) return;
            if (this.T <= 0 || this.T >= this.ab.size()) {
                if (this.T == 0) {
                    az.a(al_0.b("BAO_TURN_PAGE"));
                }
                this.T = this.ab.size() - 1;
            } else {
                --this.T;
            }
            this.R = 1;
            q_0 q_02 = (q_0)this.ab.get(this.T);
            if (q_02.b) {
                az.a(al_0.b("BAO_WEARING"));
            }
            this.e.a(((q_0)this.ab.get(this.T)).a(), 9);
            return;
        }
        if (this.S == 3) {
            if (this.s.size() <= 0) return;
            if (this.T <= 0 || this.T >= this.s.size()) {
                if (this.T == 0) {
                    az.a(al_0.b("BAO_TURN_PAGE"));
                }
                this.T = this.s.size() - 1;
            } else {
                --this.T;
            }
            this.R = 1;
            Object object = (ah)this.s.get(this.T);
            if (((ah)object).b == -1) {
                az.a(al_0.b("BAO_WEARING"));
                object = (ah)this.s.get(this.T);
                if (this.h.containsKey(((ah)object).a)) {
                    ah ah2 = (ah)this.s.get(this.T);
                    object = ah2;
                    object = (ah)this.s.get(this.T);
                    object = (am)this.h.get(((ah)object).a);
                    this.e.a(ah2.c + ";" + Trans.e(((am)object).r + "\u8840\u91cf"), 9);
                    return;
                }
                object = (ah)this.s.get(this.T);
                this.e.a(((ah)object).c, 9);
                return;
            }
            object = (ah)this.s.get(this.T);
            String string = ((ah)object).c;
            object = (ah)this.s.get(this.T);
            int n4 = (int)((long)((ah)object).b - new Date().getTime() / 1000L);
            if (n4 >= 60) {
                string = n4 % 60 > 0 ? string + Trans.e(";\u51b7\u5374\u5269\u4f59" + n4 / 60 + "\u5206" + n4 % 60 + "\u79d2") : string + Trans.e(";\u51b7\u5374\u5269\u4f59" + n4 / 60 + "\u5206");
            } else if (n4 > 0) {
                string = string + Trans.e(";\u51b7\u5374\u5269\u4f59" + n4 + "\u79d2");
            }
            this.e.a(string, 9);
            return;
        }
        if (this.S == 4) {
            if (this.ac.size() <= 0) return;
            if (this.T <= 0 || this.T >= this.ac.size()) {
                if (this.T == 0) {
                    az.a(al_0.b("BAO_TURN_PAGE"));
                }
                this.T = this.ac.size() - 1;
            } else {
                --this.T;
            }
            this.R = 1;
            f f2 = (f)this.ac.get(this.T);
            this.W = f2.a;
            f2 = (f)this.ac.get(this.T);
            this.e.a(f2.c, 9);
            return;
        }
        if (this.S == 5) {
            if (this.ad.size() <= 0) return;
            if (this.T <= 0 || this.T >= this.ad.size()) {
                if (this.T == 0) {
                    az.a(al_0.b("BAO_TURN_PAGE"));
                }
                this.T = this.ad.size() - 1;
            } else {
                --this.T;
            }
            this.R = 1;
            d d2 = (d)this.ad.get(this.T);
            if (d2.b == 1) {
                az.a(al_0.b("BAO_WEARING"));
            }
            d2 = (d)this.ad.get(this.T);
            this.e.a(d2.c, 9);
            return;
        }
        if (this.S != 6 || this.ae.size() <= 0) return;
        if (this.T <= 0 || this.T >= this.ae.size()) {
            if (this.T == 0) {
                az.a(al_0.b("BAO_TURN_PAGE"));
            }
            this.T = this.ae.size() - 1;
        } else {
            --this.T;
        }
        this.R = 1;
        as as2 = (as)this.ae.get(this.T);
        this.W = (short)as2.a;
        as2 = (as)this.ae.get(this.T);
        this.e.a(as2.b, 9);
    }

    /*
     * Enabled force condition propagation
     * Lifted jumps to return sites
     */
    public final synchronized void s() {
        if (this.q == null) {
            return;
        }
        this.V = true;
        if (this.S == 0) {
            o_0 o_02;
            if (this.U == 0) {
                if (this.Z.size() <= 0) return;
                if (this.T == -1 || this.T >= this.Z.size() - 1) {
                    if (this.T > 0) {
                        az.a(al_0.b("BAO_TURN_PAGE"));
                    }
                    this.T = 0;
                } else {
                    ++this.T;
                }
                this.R = 1;
                this.e.a(((o_0)this.Z.get(this.T)).i(), 9);
                return;
            }
            int[] nArray = this.t(this.U);
            int n2 = nArray[0];
            int n3 = nArray[1];
            if (n2 <= 0) return;
            if (n3 == -1) {
                this.T = -1;
            }
            n3 = 0;
            for (n2 = this.T + 1; n2 < this.Z.size(); ++n2) {
                o_02 = (o_0)this.Z.get(n2);
                if (game.i.a(o_02.g) != this.U) continue;
                this.T = n2;
                n3 = 1;
                break;
            }
            if (n3 == 0) {
                for (n2 = 0; n2 <= this.T; ++n2) {
                    o_02 = (o_0)this.Z.get(n2);
                    if (game.i.a(o_02.g) != this.U) continue;
                    this.T = n2;
                    n3 = 1;
                    az.a(al_0.b("BAO_TURN_PAGE"));
                    break;
                }
            }
            if (n3 == 0) return;
            this.R = 1;
            this.e.a(((o_0)this.Z.get(this.T)).i(), 9);
            return;
        }
        if (this.S == 1) {
            if (this.aa.size() <= 0) return;
            if (this.T == -1 || this.T >= this.aa.size() - 1) {
                if (this.T > 0) {
                    az.a(al_0.b("BAO_TURN_PAGE"));
                }
                this.T = 0;
            } else {
                ++this.T;
            }
            this.R = 1;
            m_0 m_02 = (m_0)this.aa.get(this.T);
            if (m_02.m == -1) {
                az.a(al_0.b("BAO_BROKEN"));
            } else {
                m_02 = (m_0)this.aa.get(this.T);
                if (m_02.m == 1) {
                    az.a(al_0.b("BAO_WEARING"));
                }
            }
            this.e.a(((m_0)this.aa.get(this.T)).h(), 9);
            return;
        }
        if (this.S == 2) {
            if (this.ab.size() <= 0) return;
            if (this.T == -1 || this.T >= this.ab.size() - 1) {
                if (this.T > 0) {
                    az.a(al_0.b("BAO_TURN_PAGE"));
                }
                this.T = 0;
            } else {
                ++this.T;
            }
            this.R = 1;
            q_0 q_02 = (q_0)this.ab.get(this.T);
            if (q_02.b) {
                az.a(al_0.b("BAO_WEARING"));
            }
            this.e.a(((q_0)this.ab.get(this.T)).a(), 9);
            return;
        }
        if (this.S == 3) {
            if (this.s.size() <= 0) return;
            if (this.T == -1 || this.T >= this.s.size() - 1) {
                if (this.T > 0) {
                    az.a(al_0.b("BAO_TURN_PAGE"));
                }
                this.T = 0;
            } else {
                ++this.T;
            }
            this.R = 1;
            Object object = (ah)this.s.get(this.T);
            if (((ah)object).b == -1) {
                az.a(al_0.b("BAO_WEARING"));
                object = (ah)this.s.get(this.T);
                if (this.h.containsKey(((ah)object).a)) {
                    ah ah2 = (ah)this.s.get(this.T);
                    object = ah2;
                    object = (ah)this.s.get(this.T);
                    object = (am)this.h.get(((ah)object).a);
                    this.e.a(ah2.c + ";" + Trans.e(((am)object).r + "\u8840\u91cf"), 9);
                    return;
                }
                object = (ah)this.s.get(this.T);
                this.e.a(((ah)object).c, 9);
                return;
            }
            object = (ah)this.s.get(this.T);
            String string = ((ah)object).c;
            object = (ah)this.s.get(this.T);
            int n4 = (int)((long)((ah)object).b - new Date().getTime() / 1000L);
            if (n4 >= 60) {
                string = n4 % 60 > 0 ? string + Trans.e(";\u51b7\u5374\u5269\u4f59" + n4 / 60 + "\u5206" + n4 % 60 + "\u79d2") : string + Trans.e(";\u51b7\u5374\u5269\u4f59" + n4 / 60 + "\u5206");
            } else if (n4 > 0) {
                string = string + Trans.e(";\u51b7\u5374\u5269\u4f59" + n4 + "\u79d2");
            }
            this.e.a(string, 9);
            return;
        }
        if (this.S == 4) {
            if (this.ac.size() <= 0) return;
            if (this.T == -1 || this.T >= this.ac.size() - 1) {
                if (this.T > 0) {
                    az.a(al_0.b("BAO_TURN_PAGE"));
                }
                this.T = 0;
            } else {
                ++this.T;
            }
            this.R = 1;
            f f2 = (f)this.ac.get(this.T);
            this.W = f2.a;
            f2 = (f)this.ac.get(this.T);
            this.e.a(f2.c, 9);
            return;
        }
        if (this.S == 5) {
            if (this.ad.size() <= 0) return;
            if (this.T == -1 || this.T >= this.ad.size() - 1) {
                if (this.T > 0) {
                    az.a(al_0.b("BAO_TURN_PAGE"));
                }
                this.T = 0;
            } else {
                ++this.T;
            }
            this.R = 1;
            d d2 = (d)this.ad.get(this.T);
            if (d2.b == 1) {
                az.a(al_0.b("BAO_WEARING"));
            }
            d2 = (d)this.ad.get(this.T);
            this.e.a(d2.c, 9);
            return;
        }
        if (this.S != 6 || this.ae.size() <= 0) return;
        if (this.T == -1 || this.T >= this.ae.size() - 1) {
            if (this.T > 0) {
                az.a(al_0.b("BAO_TURN_PAGE"));
            }
            this.T = 0;
        } else {
            ++this.T;
        }
        this.R = 1;
        as as2 = (as)this.ae.get(this.T);
        this.W = (short)as2.a;
        as2 = (as)this.ae.get(this.T);
        this.e.a(as2.b, 9);
    }

    public final synchronized void t() {
        if (this.q == null) {
            return;
        }
        this.V = true;
        if (this.S > 2) {
            return;
        }
        if (this.S == 0) {
            if (this.U == 0) {
                if (this.T > 0 && this.T < this.Z.size()) {
                    this.Z.add(this.T - 1, this.Z.remove(this.T));
                    --this.T;
                    o_0 o_02 = (o_0)this.Z.get(this.T);
                    o_0 o_03 = o_02;
                    o_03 = (o_0)this.Z.get(this.T + 1);
                    r_0.a(this.S, o_02.e, o_03.e);
                }
                az.a(al_0.b("BAO_MOVE_ITEM"));
                this.e.a(this.T + 1 + "/" + this.Z.size(), 9);
                return;
            }
            int[] nArray = this.t(this.U);
            int n2 = nArray[0];
            int n3 = nArray[1];
            if (n3 > 0 && n3 < n2) {
                for (int i2 = this.T - 1; i2 >= 0; --i2) {
                    o_0 o_04 = (o_0)this.Z.get(i2);
                    if (game.i.a(o_04.g) != this.U) continue;
                    this.Z.add(i2, this.Z.remove(this.T));
                    this.Z.add(this.T, this.Z.remove(i2 + 1));
                    o_0 o_05 = (o_0)this.Z.get(i2);
                    o_04 = o_05;
                    o_04 = (o_0)this.Z.get(this.T);
                    r_0.a(this.S, o_05.e, o_04.e);
                    this.T = i2;
                    --n3;
                    break;
                }
            }
            az.a(al_0.b("BAO_MOVE_ITEM"));
            this.e.a(n3 + 1 + "/" + n2, 9);
            return;
        }
        if (this.S == 1) {
            if (this.T > 0 && this.T < this.aa.size()) {
                this.aa.add(this.T - 1, this.aa.remove(this.T));
                --this.T;
                m_0 m_02 = (m_0)this.aa.get(this.T);
                m_0 m_03 = m_02;
                m_03 = (m_0)this.aa.get(this.T + 1);
                r_0.a(this.S, m_02.e, m_03.e);
            }
            az.a(al_0.b("BAO_MOVE_ITEM"));
            this.e.a(this.T + 1 + "/" + this.aa.size(), 9);
            return;
        }
        if (this.T > 0 && this.T < this.ab.size()) {
            this.ab.add(this.T - 1, this.ab.remove(this.T));
            --this.T;
            q_0 q_02 = (q_0)this.ab.get(this.T);
            q_0 q_03 = q_02;
            q_03 = (q_0)this.ab.get(this.T + 1);
            r_0.a(this.S, q_02.a, q_03.a);
        }
        az.a(al_0.b("BAO_MOVE_ITEM"));
        this.e.a(this.T + 1 + "/" + this.ab.size(), 9);
    }

    public final synchronized void u() {
        if (this.q == null) {
            return;
        }
        this.V = true;
        if (this.T < 0 || this.S > 2) {
            return;
        }
        if (this.S == 0) {
            int n2;
            if (this.U == 0) {
                if (this.T < this.Z.size() - 1) {
                    this.Z.add(this.T + 1, this.Z.remove(this.T));
                    ++this.T;
                    o_0 o_02 = (o_0)this.Z.get(this.T - 1);
                    o_0 o_03 = o_02;
                    o_03 = (o_0)this.Z.get(this.T);
                    r_0.a(this.S, o_02.e, o_03.e);
                }
                az.a(al_0.b("BAO_MOVE_ITEM"));
                this.e.a(this.T + 1 + "/" + this.Z.size(), 9);
                return;
            }
            int[] nArray = this.t(this.U);
            int n3 = nArray[1];
            if (n3 < (n2 = nArray[0]) - 1) {
                for (int i2 = this.T + 1; i2 < this.Z.size(); ++i2) {
                    o_0 o_04 = (o_0)this.Z.get(i2);
                    if (game.i.a(o_04.g) != this.U) continue;
                    this.Z.add(i2, this.Z.remove(this.T));
                    this.Z.add(this.T, this.Z.remove(i2 - 1));
                    o_0 o_05 = (o_0)this.Z.get(this.T);
                    o_04 = o_05;
                    o_04 = (o_0)this.Z.get(i2);
                    r_0.a(this.S, o_05.e, o_04.e);
                    this.T = i2;
                    ++n3;
                    break;
                }
            }
            az.a(al_0.b("BAO_MOVE_ITEM"));
            this.e.a(n3 + 1 + "/" + n2, 9);
            return;
        }
        if (this.S == 1) {
            if (this.T < this.aa.size() - 1) {
                this.aa.add(this.T + 1, this.aa.remove(this.T));
                ++this.T;
                m_0 m_02 = (m_0)this.aa.get(this.T - 1);
                m_0 m_03 = m_02;
                m_03 = (m_0)this.aa.get(this.T);
                r_0.a(this.S, m_02.e, m_03.e);
            }
            az.a(al_0.b("BAO_MOVE_ITEM"));
            this.e.a(this.T + 1 + "/" + this.aa.size(), 9);
            return;
        }
        if (this.T < this.ab.size() - 1) {
            this.ab.add(this.T + 1, this.ab.remove(this.T));
            ++this.T;
            q_0 q_02 = (q_0)this.ab.get(this.T - 1);
            q_0 q_03 = q_02;
            q_03 = (q_0)this.ab.get(this.T);
            r_0.a(this.S, q_02.a, q_03.a);
        }
        az.a(al_0.b("BAO_MOVE_ITEM"));
        this.e.a(this.T + 1 + "/" + this.ab.size(), 9);
    }

    /*
     * Unable to fully structure code
     */
    public final synchronized void v() {
        block11: {
            block14: {
                block12: {
                    block13: {
                        block10: {
                            if (this.q == null) {
                                return;
                            }
                            if (this.S > 3 || this.T < 0) {
                                return;
                            }
                            if (this.S != 0) break block10;
                            if (!this.V) {
                                return;
                            }
                            if (this.T >= this.Z.size()) break block11;
                            if (this.p) {
                                this.e.a(((o_0)this.Z.get(this.T)).h(), 9);
                            }
                            v0 = 0;
                            var1_1 = (o_0)this.Z.get(this.T);
                            v1 = var1_1.e;
                            ** GOTO lbl-1000
                        }
                        if (this.S != 1) break block12;
                        if (this.T >= this.aa.size()) break block11;
                        var1_2 = (m_0)this.aa.get(this.T);
                        if (var1_2.m < 0) break block13;
                        v0 = 1;
                        var1_2 = (m_0)this.aa.get(this.T);
                        v1 = var1_2.e;
                        var1_2 = (m_0)this.aa.get(this.T);
                        v2 = var1_2.m;
                        break block14;
                    }
                    this.e.a(Trans.b("\u5df2\u635f\u574f;\u65e0\u6cd5\u88c5\u5907"), 9);
                    return;
                }
                if (this.S == 2) {
                    if (this.T < this.ab.size()) {
                        var1_3 = (q_0)this.ab.get(this.T);
                        var1_3 = (q_0)this.ab.get(this.T);
                        r_0.b(2, var1_3.a, var1_3.b != false ? 1 : 0);
                        return;
                    }
                } else if (this.T < this.s.size()) {
                    v0 = 3;
                    var1_4 = (ah)this.s.get(this.T);
                    v1 = var1_4.a;
                    var1_4 = (ah)this.s.get(this.T);
                    ** if (var1_4.b >= 0) goto lbl-1000
lbl-1000:
                    // 1 sources

                    {
                        v2 = 1;
                        ** GOTO lbl47
                    }
                }
                break block11;
lbl-1000:
                // 2 sources

                {
                    v2 = 0;
                }
            }
            r_0.b(v0, v1, v2);
        }
    }

    public final synchronized void f(int n2) {
        ah ah2;
        if (this.q == null) {
            return;
        }
        if (!this.af.containsKey(n2)) {
            return;
        }
        int[] nArray = (int[])this.af.get(n2);
        if (nArray[0] >= 16384) {
            o_0 o_02;
            o_0 o_03 = null;
            for (int i2 = 0; i2 < this.Z.size(); ++i2) {
                o_02 = (o_0)this.Z.get(i2);
                if (o_02.g != nArray[0]) continue;
                if (o_03 != null) {
                    o_0 o_04 = o_03;
                    o_02 = o_04;
                    o_02 = (o_0)this.Z.get(i2);
                    if (o_04.n >= o_02.n) {
                        o_0 o_05 = o_03;
                        o_02 = o_05;
                        o_02 = (o_0)this.Z.get(i2);
                        if (o_05.n != o_02.n) continue;
                        o_02 = (o_0)this.Z.get(i2);
                        if (o_02.e != nArray[1]) continue;
                    }
                }
                o_03 = (o_0)this.Z.get(i2);
            }
            if (o_03 != null) {
                if (this.p) {
                    this.e.a(o_03.h(), 9);
                }
                o_02 = o_03;
                r_0.b(0, o_02.e, 0);
            }
            return;
        }
        if (nArray[0] >= 8192) {
            m_0 m_02;
            m_0 m_03 = null;
            for (int i3 = 0; i3 < this.aa.size(); ++i3) {
                m_02 = (m_0)this.aa.get(i3);
                if (m_02.g != nArray[0]) continue;
                m_02 = (m_0)this.aa.get(i3);
                if (m_02.m < 0) continue;
                if (m_03 != null) {
                    m_02 = (m_0)this.aa.get(i3);
                    if (m_02.e != nArray[1]) continue;
                }
                m_03 = (m_0)this.aa.get(i3);
            }
            if (m_03 != null) {
                m_0 m_04 = m_03;
                m_02 = m_04;
                m_02 = m_03;
                r_0.b(1, m_04.e, m_02.m);
            }
            return;
        }
        if (nArray[0] <= 0) {
            q_0 q_02;
            q_0 q_03 = null;
            for (int i4 = 0; i4 < this.ab.size(); ++i4) {
                q_02 = (q_0)this.ab.get(i4);
                if (q_02.a != nArray[1]) continue;
                q_03 = (q_0)this.ab.get(i4);
                break;
            }
            if (q_03 != null) {
                q_02 = q_03;
                q_02 = q_03;
                r_0.b(2, q_02.a, q_02.b ? 1 : 0);
            }
            return;
        }
        ah ah3 = null;
        for (int i5 = 0; i5 < this.s.size(); ++i5) {
            ah2 = (ah)this.s.get(i5);
            if (ah2.a != nArray[1]) continue;
            ah3 = (ah)this.s.get(i5);
            break;
        }
        if (ah3 != null) {
            ah2 = ah3;
            ah2 = ah3;
            r_0.b(3, ah2.a, ah2.b < 0 ? 1 : 0);
        }
    }

    public final synchronized void b(Win object) {
        if (this.q == null) {
            return;
        }
        if (this.S > 3 || this.T < 0) {
            return;
        }
        if (this.S == 0) {
            if (this.T < this.Z.size()) {
                o_0 o_02 = (o_0)this.Z.get(this.T);
                o_0 o_03 = o_02;
                o_03 = (o_0)this.Z.get(this.T);
                object.a(0, o_02.e, o_03.h);
                return;
            }
        } else if (this.S == 1) {
            if (this.T < this.aa.size()) {
                m_0 m_02 = (m_0)this.aa.get(this.T);
                if (m_02.m == 1) {
                    this.e.a(Trans.b("\u4e0d\u80fd\u4e22\u5f03\u7a7f\u4e0a\u7684\u88c5\u5907"), 9);
                    return;
                }
                m_0 m_03 = (m_0)this.aa.get(this.T);
                m_02 = m_03;
                m_02 = (m_0)this.aa.get(this.T);
                object.a(1, m_03.e, m_02.h);
                return;
            }
        } else if (this.S == 2) {
            if (this.T < this.ab.size()) {
                q_0 q_02 = (q_0)this.ab.get(this.T);
                if (q_02.b) {
                    this.e.a(Trans.b("\u4e0d\u80fd\u4e22\u5f03\u5316\u8eab\u4e2d\u7684\u878d\u5408\u517d"), 9);
                    return;
                }
                Win win = object;
                q_02 = (q_0)this.ab.get(this.T);
                object = (q_0)this.ab.get(this.T);
                win.a(2, q_02.a, ((q_0)object).c);
                return;
            }
        } else if (this.T < this.s.size()) {
            ah ah2 = (ah)this.s.get(this.T);
            if (ah2.b < 0) {
                this.e.a(Trans.b("\u4e0d\u80fd\u629b\u5f03\u653e\u51fa\u7684\u5ba0\u7269"), 9);
                return;
            }
            ah ah3 = (ah)this.s.get(this.T);
            ah2 = ah3;
            ah2 = (ah)this.s.get(this.T);
            object.a(3, ah3.a, ah2.c);
        }
    }

    public final synchronized void d(int n2, int n3, int n4) {
        if (this.q == null) {
            return;
        }
        if (n2 > 3 || this.T < 0) {
            return;
        }
        if (n2 == 0) {
            r_0.b(0, n3, -n4);
            return;
        }
        r_0.b(n2, n3, 2);
    }

    public final synchronized void w() {
        if (this.q == null || this.R <= 0) {
            return;
        }
        if (this.R == 1) {
            if (this.S > 6 || this.T < 0) {
                return;
            }
            if (this.S == 0) {
                if (this.T < this.Z.size()) {
                    o_0 o_02 = (o_0)this.Z.get(this.T);
                    r_0.a(0, o_02.e);
                    return;
                }
            } else if (this.S == 1) {
                if (this.T < this.aa.size()) {
                    m_0 m_02 = (m_0)this.aa.get(this.T);
                    r_0.a(1, m_02.e);
                    return;
                }
            } else if (this.S == 2) {
                if (this.T < this.ab.size()) {
                    q_0 q_02 = (q_0)this.ab.get(this.T);
                    r_0.a(2, q_02.a);
                    return;
                }
            } else if (this.S == 3) {
                if (this.T < this.s.size()) {
                    ah ah2 = (ah)this.s.get(this.T);
                    r_0.a(3, ah2.a);
                    return;
                }
            } else if (this.S == 4) {
                if (this.T < this.ac.size()) {
                    f f2 = (f)this.ac.get(this.T);
                    r_0.a(4, f2.a);
                    return;
                }
            } else if (this.S == 5) {
                if (this.T < this.ad.size()) {
                    d d2 = (d)this.ad.get(this.T);
                    r_0.a(5, d2.a);
                    return;
                }
            } else if (this.S == 6 && this.T < this.ae.size()) {
                as as2 = (as)this.ae.get(this.T);
                r_0.a(6, as2.a);
                return;
            }
        } else if (this.R == 2 && this.aq != null) {
            h_0 h_02 = this.aq;
            r_0.a(8, h_02.e);
        }
    }

    public final synchronized void x() {
        this.S = 0;
        this.T = -1;
        this.W = (short)-1;
        this.Z.clear();
        this.aa.clear();
        this.ab.clear();
        this.s.clear();
        this.ac.clear();
        this.ad.clear();
        this.ae.clear();
        this.af.clear();
        this.ag.clear();
        this.ah.clear();
        this.R = 0;
    }

    public final synchronized void i(int n2, int n3) {
        if (n3 == 1) {
            if (this.Z.size() == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u7269\u54c1"), 9);
                return;
            }
            c_0 c_02 = new c_0();
            int n4 = 32;
            Object object = c_02;
            c_02.b = n4;
            n4 = 21;
            object = c_02;
            c_02.c = n4;
            n4 = n2;
            object = c_02;
            c_02.a = n4;
            n2 = 0;
            for (int i2 = 0; i2 < this.Z.size(); ++i2) {
                Object object2;
                object = object2 = (o_0)this.Z.get(i2);
                if (((o_0)object2).n >= 2) continue;
                object = object2;
                if (((o_0)object).o != 0L) continue;
                object = object2;
                if (((o_0)object).p != 0L) continue;
                d_0 d_02 = new d_0();
                n4 = 13;
                object = d_02;
                d_02.a = n4;
                Object object3 = new String[]{((o_0)object2).h()};
                object = d_02;
                d_02.j = object3;
                object3 = Trans.b("\u8bf7\u586b\u5199\u5b58\u5165\u6570\u91cf");
                object = d_02;
                d_02.e = object3;
                int[] nArray = new int[3];
                nArray[0] = 2;
                object = object2;
                nArray[1] = ((h_0)object).e;
                nArray[2] = 0;
                object3 = nArray;
                object = d_02;
                d_02.d = (int[])object3;
                object2 = new ArrayList<d_0>();
                ((ArrayList)object2).add(d_02);
                object = c_02;
                ((c_0)object).g.add(object2);
                ++n2;
            }
            if (n2 == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u53ef\u5b58\u5165\u7684\u7269\u54c1"), 9);
                return;
            }
            this.a(c_02, (short)0);
            return;
        }
        if (n3 == 2) {
            if (this.aa.size() == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u88c5\u5907"), 9);
                return;
            }
            c_0 c_03 = new c_0();
            int n5 = 32;
            Object object = c_03;
            c_03.b = n5;
            n5 = n2;
            object = c_03;
            c_03.a = n5;
            n5 = 21;
            object = c_03;
            c_03.c = n5;
            n2 = 0;
            for (int i3 = 0; i3 < this.aa.size(); ++i3) {
                Object object4;
                object = object4 = (m_0)this.aa.get(i3);
                if (((m_0)object4).m > 0) continue;
                object = object4;
                if (((m_0)object).n >= 2) continue;
                object = object4;
                if (((m_0)object).q != 0L) continue;
                object = object4;
                if (((m_0)object).r != 0L) continue;
                d_0 d_03 = new d_0();
                int n6 = 12;
                object = d_03;
                d_03.a = n6;
                Object[] objectArray = new String[]{((m_0)object4).h()};
                object = d_03;
                d_03.j = objectArray;
                int[] nArray = new int[2];
                nArray[0] = 4;
                object = object4;
                nArray[1] = ((h_0)object).e;
                objectArray = nArray;
                object = d_03;
                d_03.d = (int[])objectArray;
                object4 = new ArrayList<d_0>();
                ((ArrayList)object4).add(d_03);
                object = c_03;
                ((c_0)object).g.add(object4);
                ++n2;
            }
            if (n2 == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u53ef\u5b58\u5165\u7684\u88c5\u5907"), 9);
                return;
            }
            this.a(c_03, (short)0);
            return;
        }
        if (n3 == 3) {
            if (this.ab.size() == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u878d\u5408\u517d"), 9);
                return;
            }
            c_0 c_04 = new c_0();
            int n7 = 32;
            Object object = c_04;
            c_04.b = n7;
            n7 = n2;
            object = c_04;
            c_04.a = n7;
            n7 = 21;
            object = c_04;
            c_04.c = n7;
            n2 = 0;
            for (int i4 = 0; i4 < this.ab.size(); ++i4) {
                Object object5;
                object = object5 = (q_0)this.ab.get(i4);
                if (((q_0)object5).b) continue;
                Object object6 = object5;
                if (((q_0)object6).d != 0L) continue;
                object6 = object5;
                if (((q_0)object6).e != 0L) continue;
                object6 = new d_0();
                int n8 = 12;
                object = object6;
                ((d_0)object6).a = n8;
                Object[] objectArray = new String[]{((q_0)object5).a()};
                object = object6;
                ((d_0)object6).j = objectArray;
                int[] nArray = new int[2];
                nArray[0] = 6;
                object = object5;
                nArray[1] = ((q_0)object).a;
                objectArray = nArray;
                object = object6;
                ((d_0)object6).d = (int[])objectArray;
                object5 = new ArrayList<Object>();
                ((ArrayList)object5).add(object6);
                object = c_04;
                ((c_0)object).g.add(object5);
                ++n2;
            }
            if (n2 == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u53ef\u5b58\u5165\u7684\u878d\u5408\u517d"), 9);
                return;
            }
            this.a(c_04, (short)0);
            return;
        }
        if (n3 == 4) {
            if (this.aa.size() == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u88c5\u5907"), 9);
                return;
            }
            c_0 c_05 = new c_0();
            int n9 = 32;
            Object object = c_05;
            c_05.b = n9;
            n9 = n2;
            object = c_05;
            c_05.a = n9;
            n9 = 26;
            object = c_05;
            c_05.c = n9;
            n2 = 0;
            for (int i5 = 0; i5 < this.aa.size(); ++i5) {
                Object object7;
                object = object7 = (m_0)this.aa.get(i5);
                if (((m_0)object7).m > 0) continue;
                object = object7;
                if (((m_0)object).n != 1) continue;
                object = object7;
                if (((m_0)object).q != 0L) continue;
                object = object7;
                if (((m_0)object).r != 0L) continue;
                d_0 d_04 = new d_0();
                int n10 = 12;
                object = d_04;
                d_04.a = n10;
                Object[] objectArray = new String[]{((m_0)object7).h()};
                object = d_04;
                d_04.j = objectArray;
                int[] nArray = new int[2];
                nArray[0] = 2;
                object = object7;
                nArray[1] = ((h_0)object).e;
                objectArray = nArray;
                object = d_04;
                d_04.d = (int[])objectArray;
                object7 = new ArrayList<d_0>();
                ((ArrayList)object7).add(d_04);
                object = c_05;
                ((c_0)object).g.add(object7);
                ++n2;
            }
            if (n2 == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u53ef\u5b58\u5165\u7684\u88c5\u5907"), 9);
                return;
            }
            this.a(c_05, (short)0);
            return;
        }
        if (n3 == 5) {
            if (this.Z.size() == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u7269\u54c1"), 9);
                return;
            }
            c_0 c_06 = new c_0();
            int n11 = 1;
            Object object = c_06;
            c_06.b = n11;
            n11 = 27;
            object = c_06;
            c_06.c = n11;
            n11 = n2;
            object = c_06;
            c_06.a = n11;
            n2 = 0;
            for (int i6 = 0; i6 < this.Z.size(); ++i6) {
                Object object8;
                object = object8 = (o_0)this.Z.get(i6);
                if (((o_0)object8).n != 0) continue;
                object = object8;
                if (((o_0)object).o != 0L) continue;
                object = object8;
                if (((o_0)object).p != 0L) continue;
                object = object8;
                if (((h_0)object).g <= 16386) continue;
                d_0 d_05 = new d_0();
                int n12 = 13;
                object = d_05;
                d_05.a = n12;
                Object object9 = new String[]{((o_0)object8).h()};
                object = d_05;
                d_05.j = object9;
                object9 = Trans.b("\u8bf7\u586b\u5199\u8981\u51fa\u552e\u7684\u6570\u91cf");
                object = d_05;
                d_05.e = object9;
                int[] nArray = new int[3];
                nArray[0] = 6;
                object = object8;
                nArray[1] = ((h_0)object).e;
                nArray[2] = 0;
                object9 = nArray;
                object = d_05;
                d_05.d = (int[])object9;
                object8 = new ArrayList<d_0>();
                ((ArrayList)object8).add(d_05);
                object = c_06;
                ((c_0)object).g.add(object8);
                ++n2;
            }
            if (n2 == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u53ef\u51fa\u552e\u7684\u7269\u54c1"), 9);
                return;
            }
            this.a(c_06, (short)0);
            return;
        }
        if (n3 == 6) {
            if (this.aa.size() == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u88c5\u5907"), 9);
                return;
            }
            c_0 c_07 = new c_0();
            int n13 = 1;
            Object object = c_07;
            c_07.b = n13;
            n13 = n2;
            object = c_07;
            c_07.a = n13;
            n13 = 27;
            object = c_07;
            c_07.c = n13;
            n2 = 0;
            for (int i7 = 0; i7 < this.aa.size(); ++i7) {
                Object object10;
                object = object10 = (m_0)this.aa.get(i7);
                if (((m_0)object10).m > 0) continue;
                object = object10;
                if (((m_0)object).n != 0) continue;
                object = object10;
                if (((m_0)object).q != 0L) continue;
                object = object10;
                if (((m_0)object).r != 0L) continue;
                d_0 d_06 = new d_0();
                int n14 = 13;
                object = d_06;
                d_06.a = n14;
                Object object11 = new String[]{((m_0)object10).h()};
                object = d_06;
                d_06.j = object11;
                object11 = Trans.b("\u8bf7\u586b\u5199\u51fa\u552e\u4ef7\u683c");
                object = d_06;
                d_06.e = object11;
                int[] nArray = new int[3];
                nArray[0] = 5;
                object = object10;
                nArray[1] = ((h_0)object).e;
                nArray[2] = 0;
                object11 = nArray;
                object = d_06;
                d_06.d = (int[])object11;
                object10 = new ArrayList<d_0>();
                ((ArrayList)object10).add(d_06);
                object = c_07;
                ((c_0)object).g.add(object10);
                ++n2;
            }
            if (n2 == 0) {
                this.e.a(Trans.b("\u6ca1\u6709\u53ef\u51fa\u552e\u7684\u88c5\u5907"), 9);
                return;
            }
            this.a(c_07, (short)0);
        }
    }

    public final synchronized void e(int n2, int n3, int n4) {
        this.af.put(n2, new int[]{n3, n4});
    }

    public final synchronized void a(int n2, short s2) {
        this.ag.put(n2, s2);
    }

    public final synchronized void j(int n2, int n3) {
        this.ah.put(n2, n3);
    }

    public final synchronized void g(int n2) {
        if (this.q == null || n2 <= 0 || n2 > 12 || this.S > 3 || this.T < 0) {
            return;
        }
        if (this.S == 0) {
            if (this.T < this.Z.size()) {
                o_0 o_02 = (o_0)this.Z.get(this.T);
                o_0 o_03 = o_02;
                o_03 = (o_0)this.Z.get(this.T);
                r_0.a(1, n2, (int)o_02.g, o_03.e);
                int[] nArray = new int[2];
                o_03 = (o_0)this.Z.get(this.T);
                nArray[0] = o_03.g;
                o_03 = (o_0)this.Z.get(this.T);
                nArray[1] = o_03.e;
                this.af.put(n2, nArray);
                this.e.a(Trans.b("\u5df2\u8bbe\u7f6e"), 9);
                return;
            }
        } else if (this.S == 1) {
            if (this.T < this.aa.size()) {
                m_0 m_02 = (m_0)this.aa.get(this.T);
                m_0 m_03 = m_02;
                m_03 = (m_0)this.aa.get(this.T);
                r_0.a(1, n2, (int)m_02.g, m_03.e);
                int[] nArray = new int[2];
                m_03 = (m_0)this.aa.get(this.T);
                nArray[0] = m_03.g;
                m_03 = (m_0)this.aa.get(this.T);
                nArray[1] = m_03.e;
                this.af.put(n2, nArray);
                this.e.a(Trans.b("\u5df2\u8bbe\u7f6e"), 9);
                return;
            }
        } else if (this.S == 2) {
            if (this.T < this.ab.size()) {
                q_0 q_02 = (q_0)this.ab.get(this.T);
                r_0.a(1, n2, 0, q_02.a);
                int[] nArray = new int[2];
                nArray[0] = 0;
                q_02 = (q_0)this.ab.get(this.T);
                nArray[1] = q_02.a;
                this.af.put(n2, nArray);
                this.e.a(Trans.b("\u5df2\u8bbe\u7f6e"), 9);
                return;
            }
        } else if (this.S == 3 && this.T < this.s.size()) {
            ah ah2 = (ah)this.s.get(this.T);
            r_0.a(1, n2, 1, ah2.a);
            int[] nArray = new int[2];
            nArray[0] = 1;
            ah2 = (ah)this.s.get(this.T);
            nArray[1] = ah2.a;
            this.af.put(n2, nArray);
            this.e.a(Trans.b("\u5df2\u8bbe\u7f6e"), 9);
        }
    }

    public final synchronized void h(int n2) {
        if (this.q == null || n2 <= 0 || n2 > 20 || n2 == 4 || this.S != 4 || this.T < 0 || this.T >= this.ac.size()) {
            return;
        }
        f f2 = (f)this.ac.get(this.T);
        r_0.a(2, n2, (int)f2.a, 0);
        f2 = (f)this.ac.get(this.T);
        this.ag.put(n2, f2.a);
        this.e.a(Trans.b("\u5df2\u8bbe\u7f6e"), 9);
    }

    public final synchronized void i(int n2) {
        if (this.q == null || n2 <= 0 || n2 > 3 || this.S != 6 || this.T < 0 || this.T >= this.ae.size()) {
            return;
        }
        as as2 = (as)this.ae.get(this.T);
        r_0.a(3, n2, 0, as2.a);
        as2 = (as)this.ae.get(this.T);
        this.ah.put(n2, as2.a);
        this.e.a(Trans.b("\u5df2\u8bbe\u7f6e"), 9);
    }

    public final synchronized void a(int n2, short s2, int n3, int n4, String string) {
        p_0 p_02;
        int n5;
        Object object;
        x_0 x_02 = (x_0)this.J.get(n2);
        this.k = new HashMap();
        Object object2 = x_02;
        object2 = object = (c)((x_0)object2).c.get(0);
        int n6 = ((c)object).c;
        while (true) {
            object2 = object;
            if (n6 > ((c)object2).e) break;
            HashMap<Integer, p_0> hashMap = new HashMap<Integer, p_0>();
            this.k.put(n6, hashMap);
            object2 = object;
            n5 = ((c)object2).b;
            while (true) {
                object2 = object;
                if (n5 > ((c)object2).d) break;
                c c2 = object;
                object2 = c2;
                object2 = object;
                hashMap.put(n5, new p_0(c2.a, Trans.d(((c)object2).f)));
                ++n5;
            }
            ++n6;
        }
        n6 = 1;
        while (true) {
            object2 = x_02;
            if (n6 >= ((x_0)object2).c.size()) break;
            object2 = x_02;
            object2 = object = (c)((x_0)object2).c.get(n6);
            int n7 = ((c)object).c;
            while (true) {
                object2 = object;
                if (n7 > ((c)object2).e) break;
                object2 = object;
                n5 = ((c)object2).b;
                while (true) {
                    object2 = object;
                    if (n5 > ((c)object2).d) break;
                    c c3 = object;
                    object2 = c3;
                    object2 = object;
                    ((HashMap)this.k.get(n7)).put(n5, new p_0(c3.a, Trans.d(((c)object2).f)));
                    ++n5;
                }
                ++n7;
            }
            ++n6;
        }
        n6 = 0;
        while (true) {
            object2 = x_02;
            if (n6 >= ((x_0)object2).e.size()) break;
            object2 = x_02;
            object2 = object = (c)((x_0)object2).e.get(n6);
            int n8 = ((c)object).c;
            while (true) {
                object2 = object;
                if (n8 > ((c)object2).e) break;
                object2 = object;
                n5 = ((c)object2).b;
                while (true) {
                    object2 = object;
                    if (n5 > ((c)object2).d) break;
                    Object object3 = object;
                    object2 = object3;
                    Object object4 = object;
                    object2 = object4;
                    object2 = object;
                    String string2 = Trans.d(((c)object2).f);
                    int n9 = ((c)object4).a;
                    int n10 = (int)((c)object3).g;
                    p_02 = (p_0)((HashMap)this.k.get(n8)).get(n5);
                    p_02.g[0] = n10;
                    p_02.g[1] = n9;
                    p_02.h = string2;
                    ++n5;
                }
                ++n8;
            }
            ++n6;
        }
        n6 = 0;
        while (true) {
            object2 = x_02;
            if (n6 >= ((x_0)object2).b.size()) break;
            object2 = x_02;
            object2 = object = (c)((x_0)object2).b.get(n6);
            int n11 = ((c)object).c;
            while (true) {
                object2 = object;
                if (n11 > ((c)object2).e) break;
                object2 = object;
                n5 = ((c)object2).b;
                while (true) {
                    object2 = object;
                    if (n5 > ((c)object2).d) break;
                    object2 = object;
                    if (((c)object2).f != null) {
                        object2 = object;
                        if (!((c)object2).f.equals("")) {
                            object2 = object;
                            if (((c)object2).g != -2.0f) {
                                object2 = object;
                                String string3 = Trans.d(((c)object2).f);
                                p_02 = (p_0)((HashMap)this.k.get(n11)).get(n5);
                                ((p_0)((HashMap)this.k.get(n11)).get(n5)).c = string3;
                            }
                        }
                    }
                    object2 = object;
                    if (((c)object2).a > 0) {
                        Object object5;
                        object2 = object;
                        if (((c)object5).g > 0.0f) {
                            Object object6 = object;
                            object2 = object6;
                            object2 = object;
                            float f2 = ((c)object2).g;
                            int n12 = ((c)object6).a;
                            p_02 = (p_0)((HashMap)this.k.get(n11)).get(n5);
                            p_02.d.put(n12, Float.valueOf(f2));
                        }
                    }
                    object2 = object;
                    if (((c)object2).g == -3.0f) {
                        boolean bl2 = true;
                        p_02 = (p_0)((HashMap)this.k.get(n11)).get(n5);
                        ((p_0)((HashMap)this.k.get(n11)).get(n5)).i = 1;
                    }
                    ++n5;
                }
                ++n11;
            }
            ++n6;
        }
        n6 = 0;
        while (true) {
            i_0 i_02;
            object2 = x_02;
            if (n6 >= ((x_0)object2).d.size()) break;
            object2 = x_02;
            i_0 i_03 = i_02 = (i_0)((x_0)object2).d.get(n6);
            Object object7 = i_02.e;
            object = new ArrayList();
            i_03 = i_02;
            object2 = i_02;
            object7 = new i_0(this.F, this, i_03.b, Trans.d(((i_0)object2).c), (ArrayList)object, (ArrayList)object7);
            int n13 = 0;
            while (true) {
                object2 = i_02;
                if (n13 >= ((i_0)object2).d.size()) break;
                object2 = i_02;
                object2 = (v_0)((i_0)object2).d.get(n13);
                int n14 = ((v_0)object2).a;
                object2 = i_02;
                object2 = (v_0)((i_0)object2).d.get(n13);
                int n15 = ((v_0)object2).b;
                object2 = i_02;
                object2 = (v_0)((i_0)object2).d.get(n13 + 1);
                int n16 = ((v_0)object2).a;
                object2 = i_02;
                object2 = (v_0)((i_0)object2).d.get(n13 + 1);
                int n17 = ((v_0)object2).b;
                while (n15 <= n17) {
                    for (int i2 = n14; i2 <= n16; ++i2) {
                        v_0 v_02 = new v_0();
                        int n18 = i2;
                        object2 = v_02;
                        v_02.a = n18;
                        n18 = n15;
                        object2 = v_02;
                        v_02.b = n18;
                        ((ArrayList)object).add(v_02);
                        object2 = (p_0)((HashMap)this.k.get(n15)).get(i2);
                        ((p_0)object2).f.add(object7);
                    }
                    ++n15;
                }
                n13 += 2;
            }
            ++n6;
        }
        if (s2 > 0) {
            if (n3 == 0) {
                this.F.a(s2, 1);
            } else {
                this.F.a(s2, 1, n3);
            }
        } else {
            this.F.c(1);
        }
        if (string != null && !string.equals("")) {
            this.j = Trans.c(string);
        } else {
            x_0 x_03 = x_02;
            this.j = Trans.c(x_03.a);
        }
        this.i = n2;
        if (n4 >= 0) {
            this.N = this.M;
            this.M = n4;
        }
        this.ai = 0;
    }

    public final synchronized void y() {
        this.a(0L);
        this.i = 0;
        this.j = "";
        this.q = null;
        this.f = 0;
        this.g = 0;
        if (this.N >= 0) {
            this.M = this.N;
            this.N = -1;
        }
        Iterator iterator = this.h.values().iterator();
        while (iterator.hasNext()) {
            h_0 h_02;
            h_0 h_03 = h_02 = (h_0)iterator.next();
            if (h_02.g < 8192) {
                ((am)h_02).e();
                continue;
            }
            h_02.e();
        }
        this.h.clear();
        this.aq = null;
        for (int i2 = this.G.size() - 1; i2 >= 0; --i2) {
            ((i_0)this.G.get(i2)).b();
            this.G.remove(i2);
        }
    }

    public final synchronized void k(int n2, int n3) {
        if (n2 > 0) {
            if (n3 > 0) {
                this.F.a(n2, 1, n3);
                return;
            }
            this.F.a(n2, 1);
            return;
        }
        this.F.c(1);
    }

    public final synchronized void l(int n2, int n3) {
        if ((n2 + 500) / 1000 != (this.f + 500) / 1000 || (n3 + 500) / 1000 != (this.g + 500) / 1000) {
            int n4;
            int n5;
            Object object = (p_0)((HashMap)this.k.get((n3 + 500) / 1000)).get((n2 + 500) / 1000);
            HashMap hashMap = ((p_0)object).d;
            Object object2 = hashMap.keySet();
            object2 = object2.iterator();
            while (object2.hasNext()) {
                at at2;
                n5 = (Integer)object2.next();
                float f2 = ((Float)hashMap.get(n5)).floatValue();
                if (!this.K.containsKey(n5)) {
                    at2 = new at();
                    int n6 = n5;
                    at at3 = at2;
                    at2.b = n6;
                    n6 = 1;
                    at3 = at2;
                    at2.d = n6;
                    if (f2 < 10.0f) {
                        float f3 = f2 * 0.01f;
                        at3 = at2;
                        at2.f = f3;
                        az.a(at2);
                        float f4 = f2;
                        at at4 = at2;
                        az az2 = this.F;
                        Win.d.execute(new ac_0(az2, at4, f4));
                    } else {
                        float f5 = f2;
                        at3 = at2;
                        at2.f = f5;
                        az.a(at2);
                    }
                    this.K.put(n5, at2);
                    continue;
                }
                at2 = (at)this.K.get(n5);
                float f6 = f2;
                at at5 = at2;
                at2.f = f6;
            }
            object2 = this.K.keySet();
            object2 = object2.iterator();
            while (object2.hasNext()) {
                at at6;
                n5 = (Integer)object2.next();
                if (hashMap.containsKey(n5)) continue;
                at at7 = (at)this.K.get(n5);
                if (at6.f < 10.0f) {
                    at at8 = (at)this.K.get(n5);
                    object = this.F;
                    Win.d.execute(new ad_0((az)object, at8));
                } else {
                    int n7 = 4;
                    at7 = (at)this.K.get(n5);
                    ((at)this.K.get(n5)).d = n7;
                }
                object2.remove();
            }
            HashSet hashSet = new HashSet();
            int n8 = (n2 + 500) / 1000;
            int n9 = (n3 + 500) / 1000;
            for (n4 = n9 - 52; n4 <= n9 + 52; ++n4) {
                if (!this.k.containsKey(n4)) continue;
                for (int i2 = n8 - 52; i2 <= n8 + 52; ++i2) {
                    if (!((HashMap)this.k.get(n4)).containsKey(i2)) continue;
                    p_0 p_02 = (p_0)((HashMap)this.k.get(n4)).get(i2);
                    object2 = p_02.f;
                    for (int i3 = 0; i3 < ((ArrayList)object2).size(); ++i3) {
                        if (hashSet.contains(((ArrayList)object2).get(i3))) continue;
                        hashSet.add(((ArrayList)object2).get(i3));
                    }
                }
            }
            for (n4 = this.G.size() - 1; n4 >= 0; --n4) {
                if (hashSet.contains(this.G.get(n4))) continue;
                ((i_0)this.G.get(n4)).b();
                this.G.remove(n4);
            }
            hashSet.clear();
            for (n4 = n9 - 50; n4 <= n9 + 50; ++n4) {
                if (!this.k.containsKey(n4)) continue;
                for (int i4 = n8 - 50; i4 <= n8 + 50; ++i4) {
                    if (!((HashMap)this.k.get(n4)).containsKey(i4)) continue;
                    p_0 p_03 = (p_0)((HashMap)this.k.get(n4)).get(i4);
                    object2 = p_03.f;
                    for (int i5 = 0; i5 < ((ArrayList)object2).size(); ++i5) {
                        if (hashSet.contains(((ArrayList)object2).get(i5))) continue;
                        hashSet.add(((ArrayList)object2).get(i5));
                    }
                }
            }
            for (i_0 i_02 : hashSet) {
                if (this.G.contains(i_02)) continue;
                if (i_02.f) {
                    for (int i6 = 0; i6 < this.G.size(); ++i6) {
                        if (!((i_0)this.G.get((int)i6)).f) continue;
                        i_02.d();
                        break;
                    }
                }
                this.G.add(i_02);
                i_02.a();
            }
        }
        this.f = n2;
        this.g = n3;
        for (Object object2 : this.h.values()) {
            ((h_0)object2).a();
        }
        for (int i7 = 0; i7 < this.G.size(); ++i7) {
            ((i_0)this.G.get(i7)).c();
        }
    }

    public final synchronized void j(int n2) {
        int n3;
        i i2;
        if (this.q == null) {
            return;
        }
        if (n2 == 0) {
            i2 = this;
            n3 = (this.L + 1) % 4;
        } else {
            i2 = this;
            n3 = i2.L = this.L == 0 ? 3 : this.L - 1;
        }
        if (this.L == 0) {
            this.e.a(Trans.b("\u5168\u90e8"), 9);
            return;
        }
        if (this.L == 1) {
            this.e.a(Trans.b("\u5df1\u65b9 "), 9);
            return;
        }
        if (this.L == 2) {
            this.e.a(Trans.b("\u654c\u65b9 "), 9);
            return;
        }
        this.e.a(Trans.b("NPC"), 9);
    }

    public final synchronized void k(int n2) {
        if (this.q == null) {
            return;
        }
        if (this.N == -1) {
            int n3;
            i i2;
            if (n2 != 0) {
                i2 = this;
                n3 = (this.M + 1) % 6;
            } else {
                i2 = this;
                n3 = i2.M = this.M == 0 ? 5 : this.M - 1;
            }
        }
        if (this.M == 0) {
            this.e.a(Trans.b("\u548c\u5e73\u6a21\u5f0f"), 9);
            return;
        }
        if (this.M == 1) {
            this.e.a(Trans.b("\u548c\u5e73\u53cd\u51fb\u6a21\u5f0f"), 9);
            return;
        }
        if (this.M == 2) {
            this.e.a(Trans.b("\u5584\u6076\u6a21\u5f0f"), 9);
            return;
        }
        if (this.M == 3) {
            this.e.a(Trans.b("\u5e2e\u6d3e\u6a21\u5f0f"), 9);
            return;
        }
        if (this.M == 4) {
            this.e.a(Trans.b("\u56e2\u961f\u6a21\u5f0f"), 9);
            return;
        }
        this.e.a(Trans.b("\u6240\u6709\u6a21\u5f0f"), 9);
    }

    public final synchronized void a(int n2, short s2, int n3, String stringArray, int n4, int n5, int n6, short s3, short s4, int n7, int n8, short s5, short s6, short s7, int n9, int n10, int n11) {
        if (this.i <= 0) {
            return;
        }
        if (n2 == this.ai) {
            n3 += 64;
        }
        stringArray = stringArray.split(",");
        Object object = new am(n2, s2, n3, stringArray[0], n4, n5, n6, s3, s4, n7, n8, s5, s6, s7, n9, n10, n11);
        if (stringArray.length > 1) {
            if (!stringArray[1].equals("")) {
                String string = stringArray[1];
                am am2 = object;
                ((am)object).G = string;
            }
            if (stringArray.length > 2) {
                if (!stringArray[2].equals("")) {
                    String string = stringArray[2];
                    am am3 = object;
                    ((am)object).H = string;
                }
                if (stringArray.length > 3 && !stringArray[3].equals("")) {
                    String string = stringArray[3];
                    Object object2 = object;
                    ((am)object).I = string;
                }
            }
        }
        if ((n3 & 1) == 1) {
            this.q = object;
            am am4 = object;
            this.t.a(am4.e);
            if (b_0.a != null && this.z == 0) {
                am4 = object;
                this.z = am4.e;
                this.A = new aq(this);
                this.D.scheduleAtFixedRate((TimerTask)this.A, 0L, 1000L);
            }
            if (this.Q.size() > 0) {
                this.Q.clear();
                az.a(al_0.b("DIALOG_AUTO_CLOSE"));
            }
            object = al_0.a();
            int n12 = 0;
            if (Win.e.containsKey(((al_0)object).a("W_MOVE_WEST") & 0x3FF)) {
                n12 = 1;
            }
            if (Win.e.containsKey(((al_0)object).a("W_MOVE_NORTH") & 0x3FF)) {
                n12 += 2;
            }
            if (Win.e.containsKey(((al_0)object).a("W_MOVE_EAST") & 0x3FF)) {
                n12 += 4;
            }
            if (Win.e.containsKey(((al_0)object).a("W_MOVE_SOUTH") & 0x3FF)) {
                n12 += 8;
            }
            if (n12 > 0 && n12 <= 4 || n12 == 6 || n12 == 8 || n12 == 9 || n12 == 12) {
                this.o(n12);
            }
        }
    }

    public final synchronized void a(int n2, short s2, String string, int n3, int n4, int n5, int n6, int n7, short s3) {
        if (this.i <= 0) {
            return;
        }
        new m_0(n2, s2, string, 0, n3, n4, n5, 0L, 0L, n6, n7, s3);
    }

    public final synchronized void a(int n2, short s2, String string, int n3, int n4, String string2, int n5, int n6, short s3) {
        if (this.i <= 0) {
            return;
        }
        new o_0(n2, s2, string, n3, n4, string2, 0L, 0L, n5, n6, s3);
    }

    public final synchronized void a(h_0 h_02) {
        if (this.i <= 0) {
            return;
        }
        h_0 h_03 = h_02;
        this.h.put(h_03.e, h_02);
        if (this.l) {
            h_03 = h_02;
            if (this.n == h_03.e) {
                h_02.c();
            }
        }
    }

    public final synchronized void l(int n2) {
        h_0 h_02;
        if (this.h.containsKey(n2)) {
            h_0 h_03 = (h_0)this.h.get(n2);
            h_02 = h_03;
            if (h_03.g < 8192) {
                ((am)h_03).e();
            } else {
                h_03.e();
            }
            this.h.remove(n2);
        }
        if (this.q != null) {
            h_02 = this.q;
            if (h_02.e == n2) {
                this.q = null;
            }
        }
        if (this.aq != null) {
            h_02 = this.aq;
            if (h_02.e == n2) {
                this.aq = null;
            }
        }
    }

    /*
     * Unable to fully structure code
     */
    public final synchronized void b(byte[] var1_1) {
        block34: {
            block33: {
                if (this.i <= 0 || var1_1.length < 6) {
                    return;
                }
                var2_3 = new ByteArrayInputStream(var1_1);
                var3_4 = new DataInputStream(var2_3);
                var4_5 = var3_4.readInt();
                if (!this.h.containsKey(var4_5)) break block33;
                var6_7 = (h_0)this.h.get(var4_5);
                if (var6_7.g < 8192) break block34;
            }
            try {
                var3_4.close();
                var2_3.close();
                return;
            }
            catch (Exception v0) {
                return;
            }
        }
        var4_6 = (am)this.h.get(var4_5);
        var5_21 = 4;
        do {
            var6_8 = var3_4.readByte();
            ++var5_21;
            if (var6_8 / 10 == 0) ** GOTO lbl-1000
            if (var6_8 / 10 == 1) {
                v1 = 2;
            } else if (var6_8 / 10 == 2) {
                v1 = 1;
            } else lbl-1000:
            // 2 sources

            {
                v1 = var7_22 = 4;
            }
            if (var1_1.length - var5_21 < var7_22) break;
            if (var6_8 == 1) {
                var4_6.e(var3_4.readInt());
                continue;
            }
            if (var6_8 == 2) {
                var8_23 = var3_4.readInt();
                var6_9 = var4_6;
                var4_6.s = var8_23;
                continue;
            }
            if (var6_8 == 3) {
                var8_23 = var3_4.readInt();
                var6_10 = var4_6;
                var4_6.v = var8_23;
                continue;
            }
            if (var6_8 == 11) {
                var8_23 = var3_4.readShort();
                var6_11 = var4_6;
                var4_6.g = (short)var8_23;
                continue;
            }
            if (var6_8 == 12) {
                var8_23 = var3_4.readShort();
                var6_12 = var4_6;
                var4_6.x = (short)var8_23;
                continue;
            }
            if (var6_8 == 13) {
                var8_23 = var3_4.readShort();
                var6_13 = var4_6;
                var4_6.y = (short)var8_23;
                continue;
            }
            if (var6_8 == 14) {
                var8_23 = var3_4.readShort();
                var6_14 = var4_6;
                var4_6.z = (short)var8_23;
                continue;
            }
            if (var6_8 == 15) {
                var8_23 = var3_4.readShort();
                var6_15 = var4_6;
                var4_6.A = (short)var8_23;
                if (var4_6 != this.q) continue;
                this.w = 0L;
                continue;
            }
            if (var6_8 == 21) {
                var6_16 = var4_6;
                var4_6.c((var6_16.f & 239) + var3_4.readByte());
                var6_16 = var4_6;
                if ((var6_16.f & 16) != 16 || var4_6 != this.aq) continue;
                var4_6.d();
                this.l = false;
                this.n = 0;
                continue;
            }
            if (var6_8 == 22) {
                var8_23 = var3_4.readByte();
                var6_17 = var4_6;
                var4_6.u = var8_23;
                continue;
            }
            if (var6_8 == 23) {
                var8_23 = var3_4.readByte();
                var6_18 = var4_6;
                var4_6.w = var8_23;
                continue;
            }
            if (var6_8 == 24) {
                var8_23 = var3_4.readByte();
                var6_19 = var4_6;
                var4_6.t = var8_23;
                continue;
            }
            if (var6_8 == 31) {
                var1_1 = new byte[var1_1.length - var5_21];
                var3_4.read(var1_1);
                var8_24 = new String(var1_1, "GBK");
                var6_20 = var4_6;
                var4_6.h = var8_24;
                break;
            }
            if (var7_22 == 1) {
                var3_4.readByte();
                continue;
            }
            if (var7_22 == 2) {
                var3_4.readShort();
                continue;
            }
            if (var7_22 != 4) continue;
            var3_4.readInt();
        } while (var1_1.length - (var5_21 += var7_22) >= 2);
        try {
            var3_4.close();
            var2_3.close();
            return;
        }
        catch (Exception v2) {
            return;
        }
        catch (Exception v3) {
            try {
                var3_4.close();
                var2_3.close();
                return;
            }
            catch (Exception v4) {
                return;
            }
        }
        catch (Throwable var1_2) {
            try {
                var3_4.close();
                var2_3.close();
            }
            catch (Exception v5) {}
            throw var1_2;
        }
    }

    public final synchronized void m(int n2, int n3) {
        h_0 h_02;
        block5: {
            block4: {
                if (!this.h.containsKey(n2)) break block4;
                h_02 = (h_0)this.h.get(n2);
                if (h_02.g < 8192) break block5;
            }
            return;
        }
        am am2 = (am)this.h.get(n2);
        am2.e(n3);
        if (n3 <= 0) {
            am am3 = am2;
            h_02 = am3;
            h_02 = am2;
            am2.a(am3.i, h_02.j, null, 0L);
        }
    }

    public final synchronized void z() {
        int n2;
        h_0 h_02;
        block11: {
            block10: {
                h_0 h_03;
                block9: {
                    block8: {
                        if (this.ai == 0 || !this.h.containsKey(this.ai)) {
                            return;
                        }
                        h_03 = h_02 = (h_0)this.h.get(this.ai);
                        if (Math.abs(h_02.i - this.f) > 20000) break block8;
                        h_03 = h_02;
                        if (Math.abs(h_03.j - this.g) <= 20000) break block9;
                    }
                    return;
                }
                h_0 h_04 = h_02;
                h_03 = h_04;
                h_0 h_05 = h_02;
                h_03 = h_05;
                h_0 h_06 = h_02;
                h_03 = h_06;
                h_03 = h_02;
                n2 = (h_04.i - this.f) * (h_05.i - this.f) + (h_06.j - this.g) * (h_03.j - this.g);
                int n3 = (this.f + 500) / 1000;
                int n4 = (this.g + 500) / 1000;
                if (n2 > 400000000) break block10;
                h_0 h_07 = h_02;
                h_0 h_08 = h_07;
                h_08 = h_02;
                if (this.a((double)n3, (double)n4, (double)((h_07.i + 500) / 1000), (double)((h_08.j + 500) / 1000))) break block11;
            }
            return;
        }
        this.R = 2;
        this.aq = h_02;
        if (this.m) {
            this.b(true);
        }
        double d2 = Math.sqrt(n2);
        this.a(this.q, h_02, d2, 1);
    }

    public final synchronized void A() {
        h_0 h_02;
        h_0 h_03;
        block5: {
            block4: {
                if (this.aq == null) {
                    return;
                }
                h_03 = this.aq;
                int n2 = (this.f + 500) / 1000;
                int n3 = (this.g + 500) / 1000;
                h_02 = h_03;
                if (Math.abs(h_02.i - this.f) > 20000) break block4;
                h_02 = h_03;
                if (Math.abs(h_02.j - this.g) > 20000) break block4;
                h_0 h_04 = h_03;
                h_02 = h_04;
                h_0 h_05 = h_03;
                h_02 = h_05;
                h_0 h_06 = h_03;
                h_02 = h_06;
                h_02 = h_03;
                if ((h_04.i - this.f) * (h_05.i - this.f) + (h_06.j - this.g) * (h_02.j - this.g) > 400000000) break block4;
                h_0 h_07 = h_03;
                h_02 = h_07;
                h_02 = h_03;
                if (this.a((double)n2, (double)n3, (double)((h_07.i + 500) / 1000), (double)((h_02.j + 500) / 1000))) break block5;
            }
            return;
        }
        h_02 = h_03;
        r_0.b(h_02.e);
    }

    public final synchronized void m(int n2) {
        h_0 h_02;
        h_0 h_03;
        block7: {
            block6: {
                if (n2 == 3) {
                    if (this.q != null) {
                        am am2 = this.q;
                        r_0.b(am2.e, 2);
                    }
                    return;
                }
                if (this.aq == null) {
                    return;
                }
                h_03 = this.aq;
                int n3 = (this.f + 500) / 1000;
                int n4 = (this.g + 500) / 1000;
                h_02 = h_03;
                if (Math.abs(h_02.i - this.f) > 20000) break block6;
                h_02 = h_03;
                if (Math.abs(h_02.j - this.g) > 20000) break block6;
                h_0 h_04 = h_03;
                h_02 = h_04;
                h_0 h_05 = h_03;
                h_02 = h_05;
                h_0 h_06 = h_03;
                h_02 = h_06;
                h_02 = h_03;
                if ((h_04.i - this.f) * (h_05.i - this.f) + (h_06.j - this.g) * (h_02.j - this.g) > 400000000) break block6;
                h_0 h_07 = h_03;
                h_02 = h_07;
                h_02 = h_03;
                if (this.a((double)n3, (double)n4, (double)((h_07.i + 500) / 1000), (double)((h_02.j + 500) / 1000))) break block7;
            }
            return;
        }
        h_02 = h_03;
        r_0.b(h_02.e, n2);
    }

    public final synchronized void B() {
        if (this.q == null) {
            return;
        }
        am am2 = this.q;
        r_0.b(am2.e);
    }

    public final synchronized void n(int n2) {
        Object object;
        h_0 h_02;
        if (n2 == this.ai) {
            return;
        }
        if (this.ai != 0 && this.h.containsKey(this.ai)) {
            h_02 = (h_0)this.h.get(this.ai);
            object = h_02;
            if ((h_02.f & 0x40) == 64) {
                object = h_02;
                h_02.c(((h_0)object).f - 64);
                h_02.a();
            }
        }
        this.ai = n2;
        if (n2 != 0 && this.h.containsKey(n2)) {
            h_02 = (h_0)this.h.get(n2);
            object = h_02;
            if ((h_02.f & 0x40) == 0) {
                at at2 = new at();
                int n3 = al_0.b("SQSD_OPEN");
                object = at2;
                at2.b = n3;
                object = h_02;
                ah_0 ah_02 = ((h_0)object).c;
                object = at2;
                at2.a = ah_02;
                az.a(at2);
                object = h_02;
                h_02.c(((h_0)object).f + 64);
                h_02.a();
            }
        }
    }

    public final synchronized void a(int n2, int n3, int n4, String string) {
        Object object;
        if (this.h.containsKey(n2)) {
            h_0 h_02 = (h_0)this.h.get(n2);
            object = h_02;
            if (Math.abs(h_02.i - this.f) <= 20000) {
                object = h_02;
                if (Math.abs(((h_0)object).j - this.g) <= 20000) {
                    h_0 h_03 = h_02;
                    object = h_03;
                    h_0 h_04 = h_02;
                    object = h_04;
                    h_0 h_05 = h_02;
                    object = h_05;
                    object = h_02;
                    int n5 = (h_03.i - this.f) * (h_04.i - this.f) + (h_05.j - this.g) * (((h_0)object).j - this.g);
                    n2 = (this.f + 500) / 1000;
                    int n6 = (this.g + 500) / 1000;
                    if (n5 <= 400000000) {
                        h_0 h_06;
                        object = h_02;
                        object = h_02;
                        if (this.a((double)n2, (double)n6, (double)((h_06.i + 500) / 1000), (double)((((h_0)object).j + 500) / 1000))) {
                            this.R = 2;
                            this.aq = h_02;
                            if (this.m) {
                                this.b(true);
                            }
                            double d2 = Math.sqrt(n5);
                            this.a(this.q, h_02, d2, 1);
                            return;
                        }
                    }
                }
            }
        }
        if (n3 == 0) {
            return;
        }
        double d3 = Math.sqrt(Math.pow(n3 - this.f, 2.0) + Math.pow(n4 - this.g, 2.0));
        float f2 = (float)(n3 - this.f) / 300.0f;
        float f3 = (float)(n4 - this.g) / 300.0f;
        if (f2 > 100.0f) {
            f2 = 100.0f;
        } else if (f2 < -100.0f) {
            f2 = -100.0f;
        }
        if (f3 > 100.0f) {
            f3 = 100.0f;
        } else if (f3 < -100.0f) {
            f3 = -100.0f;
        }
        g g2 = new g();
        n3 = 800;
        object = g2;
        g2.a = 800;
        n3 = 70;
        object = g2;
        g2.b = n3;
        int[] nArray = this.as;
        object = g2;
        g2.c = nArray;
        int n7 = 0;
        object = g2;
        g2.d = n7;
        g g3 = new g();
        n7 = 800;
        object = g3;
        g3.a = 800;
        n7 = 50;
        object = g3;
        g3.b = n7;
        int[] nArray2 = this.as;
        object = g3;
        g3.c = nArray2;
        boolean bl2 = true;
        object = g3;
        g3.d = bl2;
        this.F.a(f2, f3, new g[]{g2, g3});
        this.e.a(0, Trans.e(Math.round(d3 / 1000.0) + "\u7801") + ";" + string, 9, f2, f3);
    }

    public final synchronized void C() {
        h_0 h_02;
        h_0 h_03;
        block9: {
            block8: {
                if (this.B > 0) {
                    if (this.q != null) {
                        am am2 = this.q;
                        if (am2.e == this.B) {
                            this.e.a(Trans.b("\u65e0\u6cd5\u67e5\u770b\u81ea\u5df1"), 9);
                            return;
                        }
                    }
                    r_0.a(0, 19, new int[]{13, 1, this.B}, null);
                    return;
                }
                long l2 = new Date().getTime();
                if (l2 - this.ak < 50L) {
                    this.ak = l2 + 1000L;
                    return;
                }
                this.ak = l2;
                if (this.aq == null) {
                    return;
                }
                h_03 = this.aq;
                int n2 = (this.f + 500) / 1000;
                int n3 = (this.g + 500) / 1000;
                h_02 = h_03;
                if (Math.abs(h_02.i - this.f) > 5000) break block8;
                h_02 = h_03;
                if (Math.abs(h_02.j - this.g) > 5000) break block8;
                h_0 h_04 = h_03;
                h_02 = h_04;
                h_0 h_05 = h_03;
                h_02 = h_05;
                h_0 h_06 = h_03;
                h_02 = h_06;
                h_02 = h_03;
                if ((h_04.i - this.f) * (h_05.i - this.f) + (h_06.j - this.g) * (h_02.j - this.g) > 25000000) break block8;
                h_0 h_07 = h_03;
                h_02 = h_07;
                h_02 = h_03;
                if (this.a((double)n2, (double)n3, (double)((h_07.i + 500) / 1000), (double)((h_02.j + 500) / 1000))) break block9;
            }
            return;
        }
        h_02 = h_03;
        r_0.c(h_02.e, 0);
    }

    public final synchronized void c(Win win) {
        h_0 h_02;
        if (this.B > 0) {
            if (this.q != null) {
                am am2 = this.q;
                if (am2.e == this.B) {
                    this.e.a(Trans.b("\u4e0d\u80fd\u79c1\u804a\u81ea\u5df1"), 9);
                    return;
                }
            }
            win.a(this.t, this.B);
            return;
        }
        if (this.aq == null) {
            return;
        }
        h_0 h_03 = h_02 = this.aq;
        if (h_02.g > 20) {
            return;
        }
        h_03 = h_02;
        win.a(this.t, h_03.e);
    }

    public final void a(int n2, int n3, int n4, List list) {
        block3: {
            block2: {
                if (this.i <= 0 || !this.h.containsKey(n2)) break block2;
                h_0 h_02 = (h_0)this.h.get(n2);
                if (h_02.g < 8192) break block3;
            }
            return;
        }
        am am2 = (am)this.h.get(n2);
        am2.a(n3, n4, list, 0L);
    }

    public final synchronized void f(int n2, int n3, int n4) {
        if (this.q == null) {
            return;
        }
        this.a.schedule((TimerTask)new n(this, n2, n3, n4), 0L);
    }

    public final synchronized void o(int n2) {
        this.d = true;
        if (this.q == null) {
            return;
        }
        long l2 = 0L;
        int n3 = n2;
        am am2 = this.q;
        ao ao2 = new ao(am2, 4, am2.i, am2.j, n3, null);
        am2.o.schedule((TimerTask)ao2, 0L);
    }

    public final synchronized void D() {
        this.d = false;
        if (this.q == null) {
            return;
        }
        this.q.a(0L);
    }

    public final synchronized void a(boolean bl2) {
        if (bl2 && this.aq != null) {
            h_0 h_02 = this.aq;
            this.b = h_02.e;
            this.e.a(Trans.b("\u542f\u52a8\u8ddf\u968f"), 9);
        } else if (this.b != 0) {
            this.b = 0;
            this.e.a(Trans.b("\u505c\u6b62\u8ddf\u968f"), 9);
        }
        this.a(21, false, false, 0L);
    }

    /*
     * Unable to fully structure code
     */
    public final synchronized void a(int var1_1, boolean var2_2, boolean var3_3) {
        block50: {
            block54: {
                block71: {
                    block76: {
                        block74: {
                            block75: {
                                block72: {
                                    block73: {
                                        block69: {
                                            block70: {
                                                block65: {
                                                    block68: {
                                                        block67: {
                                                            block66: {
                                                                block64: {
                                                                    block63: {
                                                                        block56: {
                                                                            block60: {
                                                                                block62: {
                                                                                    block61: {
                                                                                        block59: {
                                                                                            block58: {
                                                                                                block57: {
                                                                                                    block55: {
                                                                                                        block51: {
                                                                                                            block53: {
                                                                                                                block52: {
                                                                                                                    block49: {
                                                                                                                        this.c = true;
                                                                                                                        var4_4 = new Date().getTime();
                                                                                                                        if (this.an != var1_1 && var4_4 - this.al < (long)(80 + this.am)) {
                                                                                                                            this.an = var1_1;
                                                                                                                            this.al = var4_4;
                                                                                                                            r_0.a(0);
                                                                                                                            return;
                                                                                                                        }
                                                                                                                        if (this.an != var1_1 && var4_4 - this.al < 120L) {
                                                                                                                            r_0.a(1);
                                                                                                                        }
                                                                                                                        if (this.an != var1_1 && var4_4 - this.al < 100L) {
                                                                                                                            this.an = var1_1;
                                                                                                                            this.al = var4_4;
                                                                                                                            ++this.am;
                                                                                                                            if (this.am > 10) {
                                                                                                                                this.am = 0;
                                                                                                                                return;
                                                                                                                            }
                                                                                                                        }
                                                                                                                        this.an = var1_1;
                                                                                                                        this.al = var4_4;
                                                                                                                        if (this.q == null || var1_1 > 24) {
                                                                                                                            return;
                                                                                                                        }
                                                                                                                        if ((var1_1 == 0 && this.W > 100 || var1_1 > 0 && var1_1 <= 19) && (var4_5 = this.q.K) != null) {
                                                                                                                            var10_8 = var4_5;
                                                                                                                            if (var10_8.i == 1) {
                                                                                                                                this.e.a(Trans.b("\u5b89\u5168\u533a\u7981\u7528\u6280\u80fd"), 9);
                                                                                                                                return;
                                                                                                                            }
                                                                                                                        }
                                                                                                                        if ((this.o & 1024) == 1024 && var1_1 > 0 && var1_1 <= 20) {
                                                                                                                            var2_2 = var2_2 == false;
                                                                                                                        }
                                                                                                                        var4_6 = 0;
                                                                                                                        var5_9 = 0;
                                                                                                                        v0 = var6_10 = var3_3 != false ? -1 : this.M;
                                                                                                                        if (var1_1 > 0) break block49;
                                                                                                                        if (this.W <= 0) {
                                                                                                                            az.a(al_0.b("ATK_KEY_EMPTY"));
                                                                                                                            return;
                                                                                                                        }
                                                                                                                        var5_9 = this.W;
                                                                                                                        var2_2 = false;
                                                                                                                        var6_10 = this.M;
                                                                                                                        break block50;
                                                                                                                    }
                                                                                                                    if (var1_1 < 22) break block51;
                                                                                                                    if (!this.ah.containsKey(var1_1 -= 21)) {
                                                                                                                        az.a(al_0.b("ATK_KEY_EMPTY"));
                                                                                                                        return;
                                                                                                                    }
                                                                                                                    for (var7_11 = 0; var7_11 < this.ae.size(); ++var7_11) {
                                                                                                                        var10_8 = (as)this.ae.get(var7_11);
                                                                                                                        if (var10_8.a != (Integer)this.ah.get(var1_1)) continue;
                                                                                                                        var5_9 = (short)((Integer)this.ah.get(var1_1)).intValue();
                                                                                                                        break;
                                                                                                                    }
                                                                                                                    if (var5_9 == 0) {
                                                                                                                        az.a(al_0.b("ATK_KEY_EMPTY"));
                                                                                                                        return;
                                                                                                                    }
                                                                                                                    this.W = var5_9;
                                                                                                                    if (var5_9 <= 20) break block50;
                                                                                                                    if (this.aq == null) break block52;
                                                                                                                    var10_8 = this.aq;
                                                                                                                    if (var10_8.g >= 8192) break block52;
                                                                                                                    v1 = this.q;
                                                                                                                    var10_8 = v1;
                                                                                                                    v2 = this.q;
                                                                                                                    var10_8 = v2;
                                                                                                                    v3 = this.aq;
                                                                                                                    var10_8 = v3;
                                                                                                                    var10_8 = this.aq;
                                                                                                                    if (this.c(v1.i, v2.j, (v3.i + 500) / 1000, (var10_8.j + 500) / 1000) != null) break block53;
                                                                                                                }
                                                                                                                az.a(al_0.b("ATK_FAILED"));
                                                                                                                return;
                                                                                                            }
                                                                                                            var7_12 = (am)this.aq;
                                                                                                            var10_8 = var7_12;
                                                                                                            if (var7_12.r != 0) {
                                                                                                                az.a(al_0.b("ATK_FAILED"));
                                                                                                                return;
                                                                                                            }
                                                                                                            var10_8 = this.q;
                                                                                                            var10_8 = var7_12;
                                                                                                            var10_8 = this.q;
                                                                                                            var10_8 = var7_12;
                                                                                                            if (Math.pow((double)(v4.i - v5.i) / 1000.0, 2.0) + Math.pow((double)(v6.j - v7.j) / 1000.0, 2.0) > 400.0) {
                                                                                                                az.a(al_0.b("ATK_FAILED"));
                                                                                                                return;
                                                                                                            }
                                                                                                            var10_8 = var7_12;
                                                                                                            var4_6 = var10_8.e;
                                                                                                            break block50;
                                                                                                        }
                                                                                                        if (var1_1 > 20) break block54;
                                                                                                        if (!this.ag.containsKey(var1_1)) {
                                                                                                            az.a(al_0.b("ATK_KEY_EMPTY"));
                                                                                                            return;
                                                                                                        }
                                                                                                        var7_13 = null;
                                                                                                        for (var8_16 = 0; var8_16 < this.ac.size(); ++var8_16) {
                                                                                                            var10_8 = (f)this.ac.get(var8_16);
                                                                                                            if (var10_8.a != (Short)this.ag.get(var1_1)) continue;
                                                                                                            var7_13 = (f)this.ac.get(var8_16);
                                                                                                            break;
                                                                                                        }
                                                                                                        if (var7_13 == null) {
                                                                                                            az.a(al_0.b("ATK_KEY_EMPTY"));
                                                                                                            return;
                                                                                                        }
                                                                                                        var10_8 = var7_13;
                                                                                                        this.W = var10_8.a;
                                                                                                        var10_8 = var7_13;
                                                                                                        var5_9 = var10_8.a;
                                                                                                        var10_8 = var7_13;
                                                                                                        var8_16 = var10_8.b;
                                                                                                        if (var8_16 > 0) break block55;
                                                                                                        if (var3_3 && this.aq != null) {
                                                                                                            var10_8 = this.aq;
                                                                                                            if (var10_8.g < 8192) {
                                                                                                                var10_8 = this.aq;
                                                                                                                var4_6 = var10_8.e;
                                                                                                            }
                                                                                                        }
                                                                                                        break block50;
                                                                                                    }
                                                                                                    var4_7 = null;
                                                                                                    if (var8_16 != 1) break block56;
                                                                                                    if (this.aq == null) break block57;
                                                                                                    var10_8 = this.aq;
                                                                                                    if (var10_8.g >= 8192) break block57;
                                                                                                    var10_8 = (am)this.aq;
                                                                                                    if (var10_8.r <= 0) break block57;
                                                                                                    var10_8 = (am)this.aq;
                                                                                                    if (var10_8.A != -1 && game.i.a(this.q, this.M, (am)this.aq)) break block56;
                                                                                                }
                                                                                                if ((this.o & 8192) != 8192 || this.h.size() <= 0) break block56;
                                                                                                var7_14 = this.o;
                                                                                                if ((this.o & 512) == 0) {
                                                                                                    this.o += 512;
                                                                                                }
                                                                                                var9_17 = this.L;
                                                                                                this.L = 4;
                                                                                                var10_8 = this.q;
                                                                                                if (var10_8.C == 1) break block58;
                                                                                                var10_8 = this.q;
                                                                                                if (var10_8.C != 3) break block59;
                                                                                            }
                                                                                            this.n(1, 0);
                                                                                            break block60;
                                                                                        }
                                                                                        var10_8 = this.q;
                                                                                        if (var10_8.C == 2) break block61;
                                                                                        var10_8 = this.q;
                                                                                        if (var10_8.C != 6) break block62;
                                                                                    }
                                                                                    this.n(2, 0);
                                                                                    break block60;
                                                                                }
                                                                                var10_8 = this.q;
                                                                                if (var10_8.C == 4) ** GOTO lbl-1000
                                                                                var10_8 = this.q;
                                                                                if (var10_8.C == 12) lbl-1000:
                                                                                // 2 sources

                                                                                {
                                                                                    this.n(4, 0);
                                                                                } else {
                                                                                    this.n(8, 0);
                                                                                }
                                                                            }
                                                                            this.L = var9_17;
                                                                            this.o = var7_14;
                                                                        }
                                                                        if (this.aq == null) break block63;
                                                                        var10_8 = this.aq;
                                                                        if (var10_8.g < 8192) break block64;
                                                                    }
                                                                    if (var8_16 == 1 || var8_16 == 4) {
                                                                        az.a(al_0.b("ATK_FAILED"));
                                                                        return;
                                                                    }
                                                                    var4_7 = this.q;
                                                                    break block65;
                                                                }
                                                                var10_8 = this.q;
                                                                var10_8 = this.aq;
                                                                var10_8 = this.q;
                                                                var10_8 = this.aq;
                                                                if (!(Math.pow((double)(v8.i - v9.i) / 1000.0, 2.0) + Math.pow((double)(v10.j - v11.j) / 1000.0, 2.0) > 400.0)) break block66;
                                                                if (var8_16 == 1 || var8_16 == 4) {
                                                                    az.a(al_0.b("ATK_FAILED"));
                                                                    return;
                                                                }
                                                                var4_7 = this.q;
                                                                break block65;
                                                            }
                                                            v12 = this.q;
                                                            var10_8 = v12;
                                                            v13 = this.q;
                                                            var10_8 = v13;
                                                            v14 = this.aq;
                                                            var10_8 = v14;
                                                            var10_8 = this.aq;
                                                            if (this.c(v12.i, v13.j, (v14.i + 500) / 1000, (var10_8.j + 500) / 1000) != null) break block67;
                                                            if (var8_16 != 1 && var8_16 != 4) break block68;
                                                            if (!var2_2) {
                                                                if ((this.o & 1024) == 1024) {
                                                                    this.a(var1_1, false, var3_3);
                                                                    return;
                                                                }
                                                                this.a(var1_1, true, var3_3);
                                                                return;
                                                            }
                                                            break block65;
                                                        }
                                                        var10_8 = this.aq;
                                                        if (var10_8.g > 7000 && var8_16 != 1) {
                                                            if (var8_16 == 4) {
                                                                az.a(al_0.b("ATK_FAILED"));
                                                                return;
                                                            } else {
                                                                ** GOTO lbl199
                                                            }
                                                        }
                                                        break block65;
                                                    }
                                                    var4_7 = this.q;
                                                }
                                                var7_15 = 0;
                                                if (var4_7 == null) {
                                                    var4_7 = (am)this.aq;
                                                    var10_8 = var4_7;
                                                    var7_15 = var4_7.A == -1 ? 2 : (var6_10 == -1 ? -1 : (game.i.a(this.q, this.M, var4_7) == false ? 0 : 1));
                                                }
                                                if (var8_16 != 1) break block69;
                                                if (var7_15 != -1 && var7_15 != 1) break block70;
                                                var10_8 = var4_7;
                                                if (var10_8.r > 0) break block71;
                                            }
                                            az.a(al_0.b("ATK_FAILED"));
                                            return;
                                        }
                                        if (var8_16 != 2) break block72;
                                        if (var7_15 != -1 && var7_15 != 0) break block73;
                                        var10_8 = var4_7;
                                        if (var10_8.r > 0) break block71;
                                    }
                                    var4_7 = this.q;
                                    break block71;
                                }
                                if (var8_16 != 3) break block74;
                                if (var7_15 == 2) break block75;
                                var10_8 = var4_7;
                                if (var10_8.r > 0) break block71;
                            }
                            var4_7 = this.q;
                            break block71;
                        }
                        if (var7_15 > 0) break block76;
                        var10_8 = var4_7;
                        if (var10_8.r <= 0) break block71;
                    }
                    az.a(al_0.b("ATK_FAILED"));
                    return;
                }
                var10_8 = var4_7;
                var4_6 = var10_8.e;
                break block50;
            }
            if (this.aq == null) {
                az.a(al_0.b("ATK_FAILED"));
                return;
            }
            var10_8 = this.q;
            var10_8 = this.aq;
            var10_8 = this.q;
            var10_8 = this.aq;
            if (Math.pow((double)(v15.i - v16.i) / 1000.0, 2.0) + Math.pow((double)(v17.j - v18.j) / 1000.0, 2.0) > 400.0) {
                az.a(al_0.b("ATK_FAILED"));
                return;
            }
            var10_8 = this.aq;
            var4_6 = var10_8.e;
        }
        if (this.E != null) {
            this.E.cancel();
        }
        this.E = new b(this, var4_6, var5_9, var6_10, var2_2);
        this.a.scheduleAtFixedRate((TimerTask)this.E, 0L, 60L);
    }

    public final synchronized void a(int n2, boolean bl2, boolean bl3, long l2) {
        if (this.q == null || n2 > 24) {
            return;
        }
        this.a.schedule((TimerTask)new k(this, n2, bl2, bl3), 0L);
    }

    public final synchronized void a(int n2, short s2, int n3, boolean bl2) {
        h_0 h_02;
        am am2;
        h_0 h_03;
        am am3;
        h_0 h_04;
        if (this.q == null) {
            this.E.cancel();
            return;
        }
        if (n2 == 0) {
            am am4 = this.q;
            r_0.a(s2, n3, am4.C, n2);
            return;
        }
        h_0 h_05 = this.q;
        if (h_05.e != n2) {
            h_04 = this.q;
            if (((am)h_04).q) {
                if (((am)h_04).O != null) {
                    ((am)h_04).O.cancel();
                }
                if (((am)h_04).N != null) {
                    ((am)h_04).N.cancel();
                }
            } else {
                if (((am)h_04).L == 2) {
                    ((am)h_04).N.cancel();
                    ((am)h_04).O.cancel();
                    ((am)h_04).e(0, 2);
                }
                ((am)h_04).L |= 4;
            }
        }
        if (!this.h.containsKey(n2)) {
            return;
        }
        if (s2 == 0) {
            h_0 h_06;
            am am5;
            h_0 h_07;
            am am6;
            h_04 = (h_0)this.h.get(n2);
            h_05 = this.q;
            h_05 = h_04;
            h_05 = this.q;
            h_05 = h_04;
            if (Math.pow((double)(am6.i - h_07.i) / 1000.0, 2.0) + Math.pow((double)(am5.j - h_06.j) / 1000.0, 2.0) > 400.0) {
                return;
            }
            am am7 = this.q;
            h_05 = am7;
            am am8 = this.q;
            h_05 = am8;
            h_0 h_08 = h_04;
            h_05 = h_08;
            h_05 = h_04;
            ArrayList arrayList = this.c(am7.i, am8.j, (h_08.i + 500) / 1000, (h_05.j + 500) / 1000);
            if (arrayList == null) {
                return;
            }
            if (arrayList.size() == 0) {
                return;
            }
            this.q.a(arrayList, (short)0, 0, 0);
            return;
        }
        h_05 = (h_0)this.h.get(n2);
        if (h_05.g >= 8192) {
            return;
        }
        h_04 = (am)this.h.get(n2);
        h_05 = this.q;
        h_05 = h_04;
        h_05 = this.q;
        h_05 = h_04;
        if (Math.pow((double)(am3.i - h_03.i) / 1000.0, 2.0) + Math.pow((double)(am2.j - h_02.j) / 1000.0, 2.0) > 400.0) {
            return;
        }
        if (h_04 == this.q || bl2) {
            this.q.k();
            r_0.a(s2, n3, 0, n2);
            return;
        }
        am am9 = this.q;
        h_05 = am9;
        am am10 = this.q;
        h_05 = am10;
        h_0 h_09 = h_04;
        h_05 = h_09;
        h_05 = h_04;
        ArrayList arrayList = this.c(am9.i, am10.j, (h_09.i + 500) / 1000, (h_05.j + 500) / 1000);
        if (arrayList == null) {
            return;
        }
        r_0.a(s2, n3, 0, n2);
        if (arrayList.size() == 0) {
            return;
        }
        this.q.a(arrayList, s2, n3, n2);
    }

    public final synchronized void E() {
        if (this.E != null) {
            this.E.cancel();
            this.E = null;
        }
        if (this.q != null) {
            am am2 = this.q;
            if (am2.q) {
                if (am2.O != null) {
                    am2.O.cancel();
                }
                if (am2.N != null) {
                    am2.N.cancel();
                }
                return;
            }
            if ((am2.L & 4) == 4) {
                am2.L -= 4;
                if (am2.L == 2 || am2.L == 3) {
                    if (am2.L == 3) {
                        am2.N.cancel();
                        am2.O.cancel();
                        am2.d(0, 2);
                        am2.p.clear();
                        am2.L = 2;
                    }
                    am2.d(am2.D);
                    am2.M = new Date().getTime();
                    am2.N = new y_0(am2);
                    am2.O = new ab(am2);
                    am2.o.scheduleAtFixedRate((TimerTask)am2.N, 50L, 50L);
                    am2.n.scheduleAtFixedRate((TimerTask)am2.O, 0L, 1L);
                    am2.e(0, -1);
                }
            }
        }
    }

    public final synchronized void a(long l2) {
        this.c = false;
        this.a.schedule((TimerTask)new k(this, -1, false, false), 0L);
    }

    public final synchronized void p(int n2) {
        Object object;
        if (this.q == null || n2 <= 0 || n2 > 20) {
            return;
        }
        if (!this.ag.containsKey(n2)) {
            az.a(al_0.b("ATK_KEY_EMPTY"));
            return;
        }
        f f2 = null;
        for (int i2 = 0; i2 < this.ac.size(); ++i2) {
            object = (f)this.ac.get(i2);
            if (((f)object).a != (Short)this.ag.get(n2)) continue;
            f2 = (f)this.ac.get(i2);
            break;
        }
        if (f2 == null) {
            az.a(al_0.b("ATK_KEY_EMPTY"));
            return;
        }
        object = f2;
        if (((f)object).b != 2) {
            object = f2;
            if (((f)object).b != 3) {
                az.a(al_0.b("ATK_FAILED"));
                return;
            }
        }
        f f3 = f2;
        object = f3;
        object = this.q;
        r_0.a(f3.a, -1, 0, ((h_0)object).e);
    }

    public final synchronized void a(int n2, int n3, int n4, String object, short s2, short s3, short s4, int n5, short s5, int n6, int n7, int n8, int n9, short s6, short s7, short s8, short s9, short s10, ArrayList arrayList, ArrayList arrayList2, ArrayList arrayList3, ArrayList arrayList4) {
        Object object2;
        block10: {
            block9: {
                if (!this.h.containsKey(n3)) break block9;
                object2 = (h_0)this.h.get(n3);
                if (((h_0)object2).g < 8192) break block10;
            }
            return;
        }
        long l2 = new Date().getTime();
        am am2 = (am)this.h.get(n3);
        String string = object;
        object2 = am2;
        am2.F = string;
        long l3 = l2 + 6000L;
        object2 = am2;
        am2.J = l3;
        object2 = am2;
        object = ((h_0)object2).c;
        if (s2 > 0) {
            at at2 = new at();
            short s11 = s2;
            object2 = at2;
            at2.b = s11;
            Object object3 = object;
            object2 = at2;
            at2.a = object3;
            az.a(at2);
        }
        if (s3 > 0) {
            at at3 = new at();
            short s12 = s3;
            object2 = at3;
            at3.b = s12;
            Object object4 = object;
            object2 = at3;
            at3.a = object4;
            az.a(at3);
        }
        if (s4 > 0) {
            am2.b(n2, s4);
        }
        HashMap hashMap = new HashMap();
        for (int i2 = 0; i2 < arrayList2.size(); ++i2) {
            if (!this.h.containsKey(((int[])arrayList2.get(i2))[0])) continue;
            object2 = (h_0)this.h.get(((int[])arrayList2.get(i2))[0]);
            if (((h_0)object2).g >= 8192) continue;
            hashMap.put((am)this.h.get(((int[])arrayList2.get(i2))[0]), arrayList2.get(i2));
        }
        Object object5 = new HashMap();
        for (s2 = 0; s2 < arrayList3.size(); s2 = (short)(s2 + 1)) {
            if (!this.h.containsKey(((int[])arrayList3.get(s2))[0])) continue;
            object2 = (h_0)this.h.get(((int[])arrayList3.get(s2))[0]);
            if (((h_0)object2).g >= 8192) continue;
            ((HashMap)object5).put((am)this.h.get(((int[])arrayList3.get(s2))[0]), arrayList3.get(s2));
        }
        e e2 = null;
        if (((HashMap)object5).size() > 0 || arrayList4.size() > 0) {
            e2 = new e();
            Cloneable cloneable = object5;
            object5 = e2;
            e2.a = cloneable;
            cloneable = arrayList4;
            object5 = e2;
            e2.b = cloneable;
            this.C.put(n4, e2);
        }
        this.a.schedule((TimerTask)new l(this, am2, n2, n4, n5, s5, n6, n7, n8, n9, s6, s7, s8, s9, s10, arrayList, hashMap, e2), 0L, 50L);
    }

    public final void q(int n2) {
        f f2;
        if (n2 <= 0 || n2 > 20) {
            return;
        }
        if (!this.ag.containsKey(n2)) {
            this.e.a(Trans.b("\u672a\u8bbe\u7f6e"), 9);
            return;
        }
        f f3 = null;
        for (int i2 = 0; i2 < this.ac.size(); ++i2) {
            f2 = (f)this.ac.get(i2);
            if (f2.a != (Short)this.ag.get(n2)) continue;
            f3 = (f)this.ac.get(i2);
            break;
        }
        if (f3 == null) {
            this.e.a(Trans.b("\u672a\u8bbe\u7f6e"), 9);
            return;
        }
        f2 = f3;
        r_0.a(f2.a);
    }

    public final synchronized void a(int n2, String string) {
        if (n2 == 0) {
            String[] stringArray = string.split("\n");
            if ((this.o & 0x1000) == 0) {
                for (int i2 = 0; i2 < stringArray.length; ++i2) {
                    as_0.a().a(stringArray[i2], 0);
                    this.t.a(stringArray[i2]);
                }
                return;
            }
            for (int i3 = 0; i3 < stringArray.length; ++i3) {
                as_0.a().a(1, stringArray[i3], 0);
                this.t.a(stringArray[i3]);
            }
            return;
        }
        this.a.schedule((TimerTask)new ac(this, n2, string), 0L);
    }

    public final synchronized void a(int n2, int n3, int n4, short s2, short s3) {
        Object object;
        block12: {
            block11: {
                if (!this.h.containsKey(n2)) break block11;
                object = (h_0)this.h.get(n2);
                if (((h_0)object).g < 8192) break block12;
            }
            return;
        }
        am am2 = (am)this.h.get(n2);
        am2.e(n3);
        if (n3 <= 0) {
            am am3 = am2;
            object = am3;
            object = am2;
            am2.a(am3.i, ((h_0)object).j, null, 0L);
            am2.m();
        }
        if (s2 > 0) {
            at at2 = new at();
            object = at2;
            at2.b = s2;
            object = am2;
            ah_0 ah_02 = ((h_0)object).c;
            object = at2;
            at2.a = ah_02;
            az.a(at2);
        }
        if (s3 > 0) {
            am2.a(s3);
        }
        if ((this.o & 0x80) == 0) {
            return;
        }
        if (n4 != 0) {
            object = am2;
            if ((((h_0)object).f & 1) == 1) {
                if (n4 > 0) {
                    String string = Trans.e("\u7597" + n4);
                    object = am2;
                    ah_0 ah_03 = ((h_0)object).c;
                    object = ah_03;
                    object = am2;
                    object = ((h_0)object).c;
                    this.e.a(1, string, 1, ah_03.a, ((ah_0)object).b);
                    return;
                }
                if (n4 < 0) {
                    String string = "" + -n4;
                    object = am2;
                    ah_0 ah_04 = ((h_0)object).c;
                    object = ah_04;
                    object = am2;
                    object = ((h_0)object).c;
                    this.e.a(1, string, 1, ah_04.a, ((ah_0)object).b);
                }
            }
        }
    }

    public final synchronized void b(int n2, short s2) {
        Object object;
        block3: {
            block2: {
                if (!this.h.containsKey(n2)) break block2;
                object = (h_0)this.h.get(n2);
                if (((h_0)object).g < 8192) break block3;
            }
            return;
        }
        am am2 = (am)this.h.get(n2);
        am2.e(0);
        am am3 = am2;
        object = am3;
        object = am2;
        am2.a(am3.i, ((h_0)object).j, null, 0L);
        at at2 = new at();
        object = at2;
        at2.b = s2;
        object = am2;
        ah_0 ah_02 = ((h_0)object).c;
        object = at2;
        at2.a = ah_02;
        az.a(at2);
        am2.n();
    }

    public final synchronized void a(short s2, int n2, int n3, int n4) {
        if (this.i == 0) {
            return;
        }
        am am2 = new am(n2, n3, 48);
        new am(n2, n3, 48).k = n4 / 1000;
        am2.l = n4 / 1000;
        am2.a();
        am2.a(s2);
        am am3 = am2;
        this.a.schedule((TimerTask)new m(this, am3.e), 120000L);
    }

    public final synchronized void a(int n2, short s2, int n3) {
        if (this.h.containsKey(n2)) {
            if (n3 == 1) {
                ((h_0)this.h.get(n2)).a(s2);
                return;
            }
            if (n3 == 2) {
                ((h_0)this.h.get(n2)).b(s2);
                return;
            }
            at at2 = new at();
            short s3 = s2;
            Object object = at2;
            at2.b = s3;
            object = (h_0)this.h.get(n2);
            ah_0 ah_02 = ((h_0)object).c;
            object = at2;
            at2.a = ah_02;
            az.a(at2);
        }
    }

    public final synchronized void a(int n2, int n3, int n4, short s2, int n5, String string) {
        Object object;
        block7: {
            block6: {
                if (!this.h.containsKey(n2)) break block6;
                object = (h_0)this.h.get(n2);
                if (((h_0)object).g < 8192) break block7;
            }
            return;
        }
        am am2 = (am)this.h.get(n2);
        am2.e(n3);
        object = am2;
        am2.s = n4;
        if (s2 > 0) {
            at at2 = new at();
            n4 = s2;
            object = at2;
            at2.b = n4;
            object = am2;
            ah_0 ah_02 = ((h_0)object).c;
            object = at2;
            at2.a = ah_02;
            az.a(at2);
        }
        if (n5 == 0) {
            String string2 = string;
            object = am2;
            am2.G = string2;
            return;
        }
        if (n5 == 1) {
            String string3 = string;
            object = am2;
            am2.H = string3;
            return;
        }
        String string4 = string;
        object = am2;
        am2.I = string4;
    }

    public final synchronized void F() {
        h_0 h_02;
        block5: {
            block4: {
                if (this.aq == null) break block4;
                h_02 = this.aq;
                if (h_02.g < 8192) break block5;
            }
            return;
        }
        am am2 = (am)this.aq;
        h_02 = am2;
        h_02 = am2;
        if (am2.r <= 0) {
            this.e.a("0", 9);
            return;
        }
        h_02 = this.aq;
        r_0.c(h_02.e);
    }

    public final synchronized void G() {
        if (this.q == null) {
            return;
        }
        am am2 = this.q;
        if (am2.r <= 0) {
            this.e.a(2, "0", 9);
            return;
        }
        am2 = this.q;
        r_0.c(am2.e);
    }

    public final synchronized void H() {
        if (this.q == null || this.h.size() == 0) {
            return;
        }
        r_0.c(0);
    }

    public final synchronized void a(int n2, int n3, int n4, int n5) {
        String string = n2 + ";" + n3;
        String string2 = "";
        if (n4 > 0) {
            string2 = Trans.e("\u589e" + n4);
        }
        if (n5 > 0) {
            string2 = string2 + Trans.e("\u635f" + n5);
        }
        if (string2.equals("")) {
            this.e.a(string, 9);
            return;
        }
        if ((this.o & 0x40000) == 0) {
            this.e.a(string + ";" + string2, 9);
            return;
        }
        this.e.a(string2 + ";" + string, 9);
    }

    public final synchronized void I() {
        block5: {
            block4: {
                if (this.q == null) {
                    return;
                }
                am am2 = this.q;
                if (am2.g == 13) break block4;
                am2 = this.q;
                if (am2.g != 14) break block5;
            }
            r_0.d(this.M);
            return;
        }
        r_0.d(-1);
    }

    public final synchronized void J() {
        if (this.q == null) {
            return;
        }
        long l2 = new Date().getTime();
        if (l2 - this.ao < 2000L) {
            return;
        }
        this.ao = l2;
        int[] nArray = new int[3];
        nArray[0] = 13;
        nArray[1] = 1;
        am am2 = this.q;
        nArray[2] = am2.e;
        r_0.a(0, 19, nArray, null);
    }

    public final synchronized void K() {
        block5: {
            block4: {
                if (this.aq == null) break block4;
                h_0 h_02 = this.aq;
                if (h_02.g < 8192) break block5;
            }
            return;
        }
        long l2 = new Date().getTime();
        if (l2 - this.ao < 2000L) {
            return;
        }
        this.ao = l2;
        int[] nArray = new int[3];
        nArray[0] = 13;
        nArray[1] = 1;
        h_0 h_03 = this.aq;
        nArray[2] = h_03.e;
        r_0.a(0, 19, nArray, null);
    }

    public final synchronized void c(int n2, short s2) {
        long l2 = new Date().getTime();
        if ((n2 & 1) == 1) {
            this.w = l2;
        }
        if ((n2 & 2) == 2) {
            this.x = l2;
        }
        if ((n2 & 4) == 4) {
            this.y = l2;
        }
        az.a(s2);
    }

    public final synchronized void a(l_0 l_02, short s2) {
        if (this.q == null) {
            return;
        }
        if (s2 > 0) {
            az.a(s2);
        }
        Object object = l_02;
        if (((l_0)object).d != 7) {
            s2 = 0;
            int n2 = 0;
            while (true) {
                object = l_02;
                if (n2 >= ((l_0)object).n.size()) break;
                object = l_02;
                k_0 k_02 = (k_0)((l_0)object).n.get(n2);
                object = k_02;
                object = this.q;
                if (k_02.a == ((h_0)object).e) {
                    s2 = 1;
                    break;
                }
                ++n2;
            }
            if (s2 != 0) {
                String string = l_02.b;
                l_02.b = l_02.c;
                l_02.c = string;
                s2 = (short)l_02.e;
                int n3 = l_02.f;
                int n4 = l_02.g;
                int n5 = l_02.h;
                l_02.e = l_02.i;
                l_02.f = l_02.j;
                l_02.g = l_02.k;
                l_02.h = l_02.l;
                l_02.i = s2;
                l_02.j = n3;
                l_02.k = n4;
                l_02.l = n5;
                ArrayList arrayList = l_02.m;
                l_02.m = l_02.n;
                l_02.n = arrayList;
            }
        }
        this.u.add(l_02);
    }

    public final synchronized void a(int n2, int n3, boolean bl2, short s2, short s3, short s4, int n4, String string) {
        Object object;
        block8: {
            block7: {
                if (!this.h.containsKey(n3)) break block7;
                object = (h_0)this.h.get(n3);
                if (((h_0)object).g < 8192) break block8;
            }
            return;
        }
        am am2 = (am)this.h.get(n3);
        long l2 = new Date().getTime();
        if (!string.equals("")) {
            String string2 = string;
            object = am2;
            am2.F = string2;
            long l3 = l2 + (long)n4;
            object = am2;
            am2.J = l3;
        }
        if (s4 > 0) {
            at at2 = new at();
            short s5 = s4;
            object = at2;
            at2.b = s5;
            object = am2;
            ah_0 ah_02 = ((h_0)object).c;
            object = ah_02;
            object = am2;
            object = ((h_0)object).c;
            ah_0 ah_03 = new ah_0(ah_02.a, ((ah_0)object).b);
            object = at2;
            at2.a = ah_03;
            az.a(at2);
        }
        if (bl2) {
            am2.b(n2, s2, s3);
            return;
        }
        if (s2 > 0) {
            at at3 = new at();
            short s6 = s2;
            object = at3;
            at3.b = s6;
            object = am2;
            ah_0 ah_04 = ((h_0)object).c;
            object = at3;
            at3.a = ah_04;
            az.a(at3);
        }
        am2.b(n2, s3);
    }

    public final synchronized void n(int n2, int n3) {
        if (this.q == null) {
            return;
        }
        this.B = 0;
        TreeMap<Double, h_0> treeMap = new TreeMap<Double, h_0>();
        int n4 = (this.f + 500) / 1000;
        int n5 = (this.g + 500) / 1000;
        block0: for (h_0 h_02 : this.h.values()) {
            double d2;
            h_0 h_03;
            block18: {
                block21: {
                    block20: {
                        block19: {
                            h_0 h_04;
                            if (this.q == h_02) continue;
                            h_03 = h_02;
                            if ((h_03.f & 0x30) != 0) continue;
                            h_03 = h_02;
                            h_03 = h_02;
                            if (!this.a((double)n4, (double)n5, (double)((h_04.i + 500) / 1000), (double)((h_03.j + 500) / 1000))) continue;
                            if (this.L == 0) break block18;
                            if (this.L != 3) break block19;
                            h_03 = h_02;
                            if (h_03.g >= 8192) break block18;
                            h_03 = h_02;
                            if (h_03.g >= 8192) break block19;
                            h_03 = (am)h_02;
                            if (((am)h_03).A == -1) break block18;
                        }
                        if (this.L != 1) break block20;
                        h_03 = h_02;
                        if (h_03.g >= 8192) break block18;
                        if (game.i.a(this.q, this.M, (am)h_02)) break block20;
                        if ((this.o & 0x100) == 0) break block18;
                        h_03 = (am)h_02;
                        if (((am)h_03).r > 0) break block18;
                    }
                    if (this.L != 2) break block21;
                    h_03 = h_02;
                    if (h_03.g >= 8192) break block18;
                    h_03 = (am)h_02;
                    if (((am)h_03).A == -1 || !game.i.a(this.q, this.M, (am)h_02)) break block21;
                    if ((this.o & 0x200) == 0) break block18;
                    h_03 = (am)h_02;
                    if (((am)h_03).r > 0) break block18;
                }
                if (this.L != 4) continue;
                h_03 = h_02;
                if (h_03.g >= 8192) continue;
                h_03 = (am)h_02;
                if (((am)h_03).A == -1 || !game.i.a(this.q, this.M, (am)h_02)) continue;
                if ((this.o & 0x200) != 0) {
                    h_03 = (am)h_02;
                    if (((am)h_03).r <= 0) continue;
                }
            }
            h_0 h_05 = h_02;
            h_03 = h_05;
            h_03 = h_02;
            double d3 = Math.sqrt(Math.pow(h_05.i - this.f, 2.0) + Math.pow(h_03.j - this.g, 2.0));
            if (!(d2 <= 20000.0)) continue;
            h_03 = h_02;
            int n6 = (h_03.i + 500) / 1000;
            h_03 = h_02;
            int n7 = (h_03.j + 500) / 1000;
            if (!(n2 == 1 && n6 <= n4 || n2 == 2 && n7 <= n5 || n2 == 4 && n6 >= n4) && (n2 != 8 || n7 < n5)) continue;
            while (true) {
                if (!treeMap.containsKey(d3)) {
                    treeMap.put(d3, h_02);
                    continue block0;
                }
                d3 += 0.001;
            }
        }
        if (treeMap.size() == 0) {
            this.ar = null;
            return;
        }
        if (this.ap != n2) {
            this.ap = n2;
            this.aq = null;
            this.ar = null;
        }
        int n8 = 0;
        double d4 = -1.0;
        Iterator iterator = n3 == 0 ? treeMap.keySet().iterator() : treeMap.descendingKeySet().iterator();
        while (iterator.hasNext()) {
            double d5 = (Double)iterator.next();
            if (n8++ == 0) {
                d4 = d5;
            }
            h_0 h_06 = (h_0)treeMap.get(d5);
            if (this.ar != null) {
                if (this.ar != h_06) continue;
                this.aq = null;
                this.ar = null;
                continue;
            }
            this.R = 2;
            this.aq = h_06;
            this.ar = h_06;
            if (this.m) {
                this.b(true);
            }
            if (n3 == 0) {
                treeMap.size();
                this.a(this.q, h_06, d5, n8);
                return;
            }
            int n9 = treeMap.size() + 1 - n8;
            treeMap.size();
            this.a(this.q, h_06, d5, n9);
            return;
        }
        if (d4 != -1.0) {
            h_0 h_07 = (h_0)treeMap.get(d4);
            this.ap = n2;
            this.R = 2;
            this.aq = h_07;
            this.ar = h_07;
            if (this.m) {
                this.b(true);
            }
            if (n3 == 0) {
                treeMap.size();
                this.a(this.q, h_07, d4, 1);
                return;
            }
            int n10 = treeMap.size();
            treeMap.size();
            this.a(this.q, h_07, d4, n10);
            return;
        }
        this.aq = null;
        this.ar = null;
    }

    private void a(am am2, h_0 h_02, double d2, int n2) {
        Object object;
        Object object2;
        int n3;
        Object object3 = h_02;
        if (((h_0)object3).g >= 8192) {
            n3 = 3;
        } else {
            object3 = object2 = (am)h_02;
            if (((am)object2).A == -1) {
                n3 = 2;
            } else {
                object3 = object2;
                n3 = ((am)object3).r <= 0 ? -1 : (!game.i.a(am2, this.M, (am)object2) ? 0 : 1);
            }
        }
        if (n3 == -1) {
            object2 = new at();
            int n4 = al_0.b("TURN_CORPSE");
            object3 = object2;
            ((at)object2).b = n4;
            object3 = h_02;
            ah_0 ah_02 = ((h_0)object3).c;
            object3 = object2;
            ((at)object2).a = ah_02;
            az.a((at)object2);
        } else if (n3 == 3) {
            object2 = new at();
            int n5 = al_0.b("TURN_DROP");
            object3 = object2;
            ((at)object2).b = n5;
            object3 = h_02;
            ah_0 ah_03 = ((h_0)object3).c;
            object3 = object2;
            ((at)object2).a = ah_03;
            az.a((at)object2);
        } else {
            object2 = new g();
            int n6 = 800;
            object3 = object2;
            ((g)object2).a = 800;
            n6 = 70;
            object3 = object2;
            ((g)object2).b = n6;
            int[] nArray = this.as;
            object3 = object2;
            ((g)object2).c = nArray;
            int n7 = 0;
            object3 = object2;
            ((g)object2).d = n7;
            object = new g();
            n7 = 800;
            object3 = object;
            ((g)object).a = 800;
            n7 = 50;
            object3 = object;
            ((g)object).b = n7;
            int[] nArray2 = this.as;
            object3 = object;
            ((g)object).c = nArray2;
            boolean bl2 = true;
            object3 = object;
            ((g)object).d = bl2;
            object3 = h_02;
            ah_0 ah_04 = ((h_0)object3).c;
            object3 = ah_04;
            object3 = h_02;
            object3 = ((h_0)object3).c;
            this.F.a(ah_04.a, ((ah_0)object3).b, new g[]{object2, object});
        }
        object2 = "";
        if ((this.o & 1) > 0) {
            object2 = n2 + ";";
        }
        object2 = (String)object2 + h_02.h();
        object2 = (this.o & 2) == 0 ? (String)object2 + Trans.e((int)Math.round(d2 / 1000.0) + "\u7801") : Trans.e((int)Math.round(d2 / 1000.0) + "\u7801") + ";" + (String)object2;
        object3 = h_02;
        if (((h_0)object3).g < 8192) {
            Object object4;
            Object object5 = object = (am)h_02;
            if (((am)object).F != null && !((am)object5).F.equals("") && new Date().getTime() < ((am)object5).J) {
                object4 = ((am)object5).F;
            } else {
                String string = "";
                if (((am)object5).H != null && !((am)object5).H.equals("")) {
                    string = ((am)object5).H;
                }
                if (((am)object5).G != null && !((am)object5).G.equals("")) {
                    string = string.equals("") ? ((am)object5).G : string + ";" + ((am)object5).G;
                }
                if (((am)object5).I != null && !((am)object5).I.equals("")) {
                    string = string.equals("") ? ((am)object5).I : string + ";" + ((am)object5).I;
                }
                object4 = object5 = string;
            }
            if (object4 != null && !((String)object5).equals("")) {
                object2 = (String)object2 + ";" + (String)object5;
            }
        }
        if (n3 != 2) {
            object3 = h_02;
            ah_0 ah_05 = ((h_0)object3).c;
            object3 = ah_05;
            object3 = h_02;
            object3 = ((h_0)object3).c;
            this.e.a(2, (String)object2, 9, ah_05.a, ((ah_0)object3).b);
            return;
        }
        object3 = h_02;
        ah_0 ah_06 = ((h_0)object3).c;
        object3 = ah_06;
        object3 = h_02;
        object3 = ((h_0)object3).c;
        this.e.a(0, (String)object2, 9, ah_06.a, ((ah_0)object3).b);
    }

    public final boolean a(double d2, double d3, double d4, double d5) {
        block20: {
            Object object;
            p_0 p_02;
            int n2;
            int n3;
            double d6;
            double d7;
            double d8;
            block19: {
                if (d2 > d4) {
                    d8 = (d3 - d5) / (d2 - d4);
                    d7 = d3 - d2 * d8;
                    for (d6 = d2 - 0.5; d6 > d4; d6 -= 1.0) {
                        n3 = (int)Math.round((d6 + 1.0E-4) * d8 + d7);
                        int n4 = (int)Math.round(d6 - 1.0E-4);
                        n2 = (int)Math.round((d6 - 1.0E-4) * d8 + d7);
                        p_02 = (p_0)((HashMap)this.k.get(n2)).get(n4);
                        object = p_02;
                        object = this.r(((p_0)object).a);
                        if (((an_0)object).b == 1) {
                            return false;
                        }
                        if (n3 == n2) {
                            object = p_02;
                            if ((((p_0)object).g[0] & 4) != 4) continue;
                            object = p_02;
                            object = this.r(((p_0)object).g[1]);
                            if (((an_0)object).b > 2) continue;
                            return false;
                        }
                        if (n3 > n2) {
                            object = p_02;
                            if ((((p_0)object).g[0] & 0xC) <= 0) continue;
                            object = p_02;
                            object = this.r(((p_0)object).g[1]);
                            if (((an_0)object).b > 2) continue;
                            return false;
                        }
                        object = p_02;
                        if ((((p_0)object).g[0] & 6) <= 0) continue;
                        object = p_02;
                        object = this.r(((p_0)object).g[1]);
                        if (((an_0)object).b > 2) continue;
                        return false;
                    }
                } else if (d2 < d4) {
                    d8 = (d3 - d5) / (d2 - d4);
                    d7 = d3 - d2 * d8;
                    for (d6 = d2 + 0.5; d6 < d4; d6 += 1.0) {
                        n3 = (int)Math.round((d6 - 1.0E-4) * d8 + d7);
                        int n5 = (int)Math.round(d6 + 1.0E-4);
                        n2 = (int)Math.round((d6 + 1.0E-4) * d8 + d7);
                        p_02 = (p_0)((HashMap)this.k.get(n2)).get(n5);
                        object = p_02;
                        object = this.r(((p_0)object).a);
                        if (((an_0)object).b == 1) {
                            return false;
                        }
                        if (n3 == n2) {
                            object = p_02;
                            if ((((p_0)object).g[0] & 1) != 1) continue;
                            object = p_02;
                            object = this.r(((p_0)object).g[1]);
                            if (((an_0)object).b > 2) continue;
                            return false;
                        }
                        if (n3 > n2) {
                            object = p_02;
                            if ((((p_0)object).g[0] & 9) <= 0) continue;
                            object = p_02;
                            object = this.r(((p_0)object).g[1]);
                            if (((an_0)object).b > 2) continue;
                            return false;
                        }
                        object = p_02;
                        if ((((p_0)object).g[0] & 3) <= 0) continue;
                        object = p_02;
                        object = this.r(((p_0)object).g[1]);
                        if (((an_0)object).b > 2) continue;
                        return false;
                    }
                }
                if (!(d3 > d5)) break block19;
                d8 = (d2 - d4) / (d3 - d5);
                d7 = d2 - d3 * d8;
                for (d6 = d3 - 0.5; d6 > d5; d6 -= 1.0) {
                    n3 = (int)Math.round((d6 + 1.0E-4) * d8 + d7);
                    int n6 = (int)Math.round(d6 - 1.0E-4);
                    n2 = (int)Math.round((d6 - 1.0E-4) * d8 + d7);
                    p_02 = (p_0)((HashMap)this.k.get(n6)).get(n2);
                    object = p_02;
                    object = this.r(((p_0)object).a);
                    if (((an_0)object).b == 1) {
                        return false;
                    }
                    if (n3 == n2) {
                        object = p_02;
                        if ((((p_0)object).g[0] & 8) != 8) continue;
                        object = p_02;
                        object = this.r(((p_0)object).g[1]);
                        if (((an_0)object).b > 2) continue;
                        return false;
                    }
                    if (n3 > n2) {
                        object = p_02;
                        if ((((p_0)object).g[0] & 0xC) <= 0) continue;
                        object = p_02;
                        object = this.r(((p_0)object).g[1]);
                        if (((an_0)object).b > 2) continue;
                        return false;
                    }
                    object = p_02;
                    if ((((p_0)object).g[0] & 9) <= 0) continue;
                    object = p_02;
                    object = this.r(((p_0)object).g[1]);
                    if (((an_0)object).b > 2) continue;
                    return false;
                }
                break block20;
            }
            if (!(d3 < d5)) break block20;
            d8 = (d2 - d4) / (d3 - d5);
            d7 = d2 - d3 * d8;
            for (d6 = d3 + 0.5; d6 < d5; d6 += 1.0) {
                n3 = (int)Math.round((d6 - 1.0E-4) * d8 + d7);
                int n7 = (int)Math.round(d6 + 1.0E-4);
                n2 = (int)Math.round((d6 + 1.0E-4) * d8 + d7);
                p_02 = (p_0)((HashMap)this.k.get(n7)).get(n2);
                object = p_02;
                object = this.r(((p_0)object).a);
                if (((an_0)object).b == 1) {
                    return false;
                }
                if (n3 == n2) {
                    object = p_02;
                    if ((((p_0)object).g[0] & 2) != 2) continue;
                    object = p_02;
                    object = this.r(((p_0)object).g[1]);
                    if (((an_0)object).b > 2) continue;
                    return false;
                }
                if (n3 > n2) {
                    object = p_02;
                    if ((((p_0)object).g[0] & 6) <= 0) continue;
                    object = p_02;
                    object = this.r(((p_0)object).g[1]);
                    if (((an_0)object).b > 2) continue;
                    return false;
                }
                object = p_02;
                if ((((p_0)object).g[0] & 3) <= 0) continue;
                object = p_02;
                object = this.r(((p_0)object).g[1]);
                if (((an_0)object).b > 2) continue;
                return false;
            }
        }
        return true;
    }

    private static boolean a(am am2, int n2, am am3) {
        block11: {
            block7: {
                am am4;
                block10: {
                    block9: {
                        int n3;
                        block8: {
                            block6: {
                                block5: {
                                    block4: {
                                        if (am2 == am3) break block4;
                                        am4 = am3;
                                        if ((am4.f & 2) != 2) break block5;
                                    }
                                    return false;
                                }
                                am am5 = am3;
                                n3 = am5.w;
                                if (n2 != 0 || (n3 & 4) != 0) break block6;
                                am4 = am3;
                                if (am4.A >= 0) break block7;
                            }
                            if (n2 != 1 || (n3 & 0x14) != 0) break block8;
                            am4 = am3;
                            if (am4.A >= 0) break block7;
                        }
                        if (n2 != 2 || (n3 & 0x1C) != 0) break block9;
                        am4 = am3;
                        if (am4.A >= 0) break block7;
                    }
                    if (n2 != 3) break block10;
                    am4 = am2;
                    if (am4.A <= 0) break block10;
                    am am6 = am2;
                    am4 = am6;
                    am4 = am3;
                    if (am6.A == am4.A) break block7;
                }
                if (n2 != 4) break block11;
                am4 = am2;
                if (am4.v <= 0) break block11;
                am am7 = am2;
                am4 = am7;
                am4 = am3;
                if (am7.v != am4.v) break block11;
            }
            return false;
        }
        return true;
    }

    private String b(boolean bl2) {
        h_0 h_02;
        block10: {
            block11: {
                if (!this.l) break block10;
                if (!bl2) break block11;
                if (this.aq == null) break block10;
                h_02 = this.aq;
                if (h_02.e == this.n) break block10;
            }
            if (this.h.containsKey(this.n)) {
                ((h_0)this.h.get(this.n)).d();
            }
        }
        if (this.aq != null) {
            if (this.l) {
                h_02 = this.aq;
                if (this.n == h_02.e) {
                    if (!bl2) {
                        this.l = false;
                        this.n = 0;
                        return Trans.b("\u53d6\u6d88\u5bfc\u822a");
                    }
                    return null;
                }
            }
            this.aq.c();
            this.l = true;
            h_02 = this.aq;
            this.n = h_02.e;
            return Trans.b("\u5bfc\u822a;") + this.aq.h();
        }
        if (!bl2) {
            if (this.l) {
                this.l = false;
                this.n = 0;
                return Trans.b("\u53d6\u6d88\u5bfc\u822a");
            }
            return Trans.b("\u5bfc\u822a\u5931\u8d25");
        }
        return null;
    }

    public final String L() {
        return this.b(false);
    }

    public final boolean M() {
        this.m = !this.m;
        return this.m;
    }

    public final void o(int n2, int n3) {
        double d2;
        Object object;
        int n4;
        TreeMap<Double, j_0> treeMap = new TreeMap<Double, j_0>();
        int n5 = (this.f + 500) / 1000;
        int n6 = (this.g + 500) / 1000;
        block0: for (n4 = 0; n4 < this.G.size(); ++n4) {
            object = (i_0)this.G.get(n4);
            if (((i_0)object).c.startsWith("_")) continue;
            object = (i_0)this.G.get(n4);
            ArrayList arrayList = ((i_0)object).d;
            int n7 = 0;
            int n8 = 0;
            d2 = 1000.0;
            for (int i2 = 0; i2 < arrayList.size(); ++i2) {
                double d3;
                v_0 v_02 = (v_0)arrayList.get(i2);
                object = v_02;
                object = (v_0)arrayList.get(i2);
                double d4 = Math.sqrt(Math.pow(v_02.a - n5, 2.0) + Math.pow(((v_0)object).b - n6, 2.0));
                if (!(d3 < d2)) continue;
                d2 = d4;
                v_0 v_03 = (v_0)arrayList.get(i2);
                n7 = v_03.a;
                v_03 = (v_0)arrayList.get(i2);
                n8 = v_03.b;
            }
            if (!(n2 == 1 && n7 <= n5 || n2 == 2 && n8 <= n6 || n2 == 4 && n7 >= n5) && (n2 != 8 || n8 < n6)) continue;
            while (true) {
                if (!treeMap.containsKey(d2)) {
                    treeMap.put(d2, new j_0(n7, n8, (i_0)this.G.get(n4)));
                    continue block0;
                }
                d2 += 0.001;
            }
        }
        if (this.at != n2) {
            this.at = n2;
            this.au = null;
        }
        n4 = 0;
        double d5 = -1.0;
        Iterator iterator = n3 == 0 ? treeMap.keySet().iterator() : treeMap.descendingKeySet().iterator();
        while (iterator.hasNext()) {
            d2 = (Double)iterator.next();
            if (n4++ == 0) {
                d5 = d2;
            }
            j_0 j_02 = (j_0)treeMap.get(d2);
            if (this.au != null) {
                object = j_02;
                if (this.au != ((j_0)object).a) continue;
                this.au = null;
                continue;
            }
            object = j_02;
            this.au = ((j_0)object).a;
            if (n3 == 0) {
                object = j_02;
                object = ((j_0)object).a;
                String string = ((i_0)object).c;
                object = j_02;
                float f2 = (float)((j_0)object).b * 2.0f - (float)this.f / 500.0f;
                object = j_02;
                float f3 = (float)((j_0)object).c * 2.0f - (float)this.g / 500.0f;
                treeMap.size();
                this.a(string, d2, f2, f3);
                return;
            }
            object = j_02;
            object = ((j_0)object).a;
            String string = ((i_0)object).c;
            object = j_02;
            float f4 = (float)((j_0)object).b * 2.0f - (float)this.f / 500.0f;
            object = j_02;
            float f5 = (float)((j_0)object).c * 2.0f - (float)this.g / 500.0f;
            treeMap.size();
            treeMap.size();
            this.a(string, d2, f4, f5);
            return;
        }
        if (d5 != -1.0) {
            j_0 j_03 = (j_0)treeMap.get(d5);
            this.at = n2;
            object = j_03;
            this.au = ((j_0)object).a;
            if (n3 == 0) {
                object = j_03;
                object = ((j_0)object).a;
                String string = ((i_0)object).c;
                object = j_03;
                float f6 = (float)((j_0)object).b * 2.0f - (float)this.f / 500.0f;
                object = j_03;
                float f7 = (float)((j_0)object).c * 2.0f - (float)this.g / 500.0f;
                treeMap.size();
                this.a(string, d5, f6, f7);
                return;
            }
            object = j_03;
            object = ((j_0)object).a;
            String string = ((i_0)object).c;
            object = j_03;
            float f8 = (float)((j_0)object).b * 2.0f - (float)this.f / 500.0f;
            object = j_03;
            float f9 = (float)((j_0)object).c * 2.0f - (float)this.g / 500.0f;
            treeMap.size();
            treeMap.size();
            this.a(string, d5, f8, f9);
            return;
        }
        this.au = null;
    }

    private void a(String string, double d2, float f2, float f3) {
        g g2 = new g();
        int n2 = 800;
        g g3 = g2;
        g2.a = 800;
        n2 = 70;
        g3 = g2;
        g2.b = n2;
        int[] nArray = this.as;
        g3 = g2;
        g2.c = nArray;
        int n3 = 0;
        g3 = g2;
        g2.d = n3;
        g g4 = new g();
        n3 = 800;
        g3 = g4;
        g4.a = 800;
        n3 = 50;
        g3 = g4;
        g4.b = n3;
        int[] nArray2 = this.as;
        g3 = g4;
        g4.c = nArray2;
        boolean bl2 = true;
        g3 = g4;
        g4.d = bl2;
        this.F.a(f2, f3, new g[]{g2, g4});
        this.e.a(0, string + ";" + Trans.e((int)Math.round(d2) + "\u7801"), 9, f2, f3);
    }

    public final String N() {
        Object object;
        if (this.au == null) {
            for (int i2 = 0; i2 < this.G.size(); ++i2) {
                i_0 i_02;
                i_0 i_03 = (i_0)this.G.get(i2);
                if (i_03.c.startsWith("_") || !(i_02 = (i_0)this.G.get(i2)).d()) continue;
                return Trans.b("\u53d6\u6d88\u73af\u5883\u5bfc\u822a");
            }
            return null;
        }
        boolean bl2 = false;
        boolean bl3 = false;
        for (int i3 = 0; i3 < this.G.size(); ++i3) {
            boolean bl4;
            object = (i_0)this.G.get(i3);
            if (((i_0)object).c.startsWith("_")) continue;
            i_0 i_04 = (i_0)this.G.get(i3);
            if (i_04 != this.au) {
                if (!i_04.d()) continue;
                bl3 = true;
                continue;
            }
            if (i_04 != this.au) continue;
            if (i_04.d()) {
                bl3 = true;
                continue;
            }
            if (i_04.f) {
                bl4 = false;
            } else {
                i_04.g = new at();
                int n2 = al_0.b("TNSD_E");
                object = i_04.g;
                i_04.g.b = n2;
                n2 = 1;
                object = i_04.g;
                i_04.g.d = n2;
                ah_0 ah_02 = i_04.a;
                object = i_04.g;
                i_04.g.a = ah_02;
                float f2 = 100.0f;
                object = i_04.g;
                i_04.g.f = f2;
                az.a(i_04.g);
                ah_0 ah_03 = i_04.a;
                object = ah_03;
                ah_0 ah_04 = i_04.a;
                object = ah_04;
                ah_0 ah_05 = i_04.a;
                object = ah_05;
                object = i_04.a;
                double d2 = Math.sqrt(ah_03.a * ah_04.a + ah_05.b * ((ah_0)object).b) / 2.0;
                float f3 = (float)((int)d2 * 10) + 41.2f;
                object = i_04.g;
                i_04.g.f = f3;
                i_04.f = true;
                bl4 = true;
            }
            if (!bl4) continue;
            bl2 = true;
        }
        if (bl2) {
            object = this.au;
            return Trans.b("\u73af\u5883\u5bfc\u822a;") + ((i_0)object).c;
        }
        if (bl3) {
            return Trans.b("\u53d6\u6d88\u73af\u5883\u5bfc\u822a");
        }
        return null;
    }

    public final synchronized void O() {
        if (this.Q.size() == 0) {
            return;
        }
        c_0 c_02 = (c_0)this.Q.get(this.Q.size() - 1);
        StringBuilder stringBuilder = new StringBuilder();
        int n2 = 0;
        while (true) {
            Object object = c_02;
            if (n2 >= ((c_0)object).g.size()) break;
            if (n2 > 0) {
                stringBuilder.append("\r\n");
            }
            object = c_02;
            ArrayList arrayList = (ArrayList)((c_0)object).g.get(n2);
            block1: for (int i2 = 0; i2 < arrayList.size(); ++i2) {
                d_0 d_02;
                if (i2 > 0) {
                    stringBuilder.append(" | ");
                }
                if ((d_02 = (d_0)arrayList.get(i2)).d() != null && !d_02.d().equals("")) {
                    stringBuilder.append(d_02.d()).append(";");
                }
                int n3 = 0;
                while (true) {
                    object = d_02;
                    if (n3 >= ((d_0)object).j.length) continue block1;
                    if (n3 > 0) {
                        stringBuilder.append(";");
                    }
                    object = d_02;
                    stringBuilder.append(((d_0)object).j[n3]);
                    ++n3;
                }
            }
            ++n2;
        }
        game.a.a(stringBuilder.toString().replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", ""));
        this.e.a(Trans.b("\u62f7\u8d1d\u7a97\u53e3"), 9);
    }

    /*
     * Unable to fully structure code
     */
    private ArrayList a(HashMap var1_1, HashMap var2_2, int var3_3, int var4_4, int var5_5, int var6_6) {
        while (true) {
            if (var6_6 > 500) {
                return null;
            }
            var7_7 = var3_3 >> 10;
            var8_8 = var3_3 & 1023;
            for (var9_9 = var8_8 - 1; var9_9 <= var8_8 + 1; ++var9_9) {
                for (var10_10 = var7_7 - 1; var10_10 <= var7_7 + 1; ++var10_10) {
                    block18: {
                        block20: {
                            block21: {
                                block19: {
                                    block17: {
                                        if (var10_10 == var7_7 && var9_9 == var8_8) continue;
                                        var24_30 = var5_5;
                                        var23_28 = var4_4;
                                        var22_27 = var9_9;
                                        var21_26 = var10_10;
                                        var20_25 = var8_8;
                                        var19_24 = var7_7;
                                        var18_23 = this;
                                        if (var18_23.k.containsKey(var22_27) && ((HashMap)var18_23.k.get(var22_27)).containsKey(var21_26)) break block17;
                                        v0 = false;
                                        break block18;
                                    }
                                    var25_32 = var11_11 = (p_0)((HashMap)var18_23.k.get(var22_27)).get(var21_26);
                                    var12_13 = (an_0)var18_23.H.get(var25_32.a);
                                    var25_32 = var12_13;
                                    if (var12_13.b != 1) break block19;
                                    v0 = false;
                                    break block18;
                                }
                                var25_32 = var11_11;
                                if (var25_32.g[0] <= 0) break block20;
                                var25_32 = var11_11;
                                var12_13 = (an_0)var18_23.H.get(var25_32.g[1]);
                                var25_32 = var12_13;
                                if (var12_13.b != 1) break block20;
                                var25_32 = var11_11;
                                if ((var25_32.g[0] & 1) == 1 && var21_26 > var19_24) break block21;
                                var25_32 = var11_11;
                                if ((var25_32.g[0] & 2) == 2 && var22_27 > var20_25) break block21;
                                var25_32 = var11_11;
                                if ((var25_32.g[0] & 4) == 4 && var21_26 < var19_24) break block21;
                                var25_32 = var11_11;
                                if ((var25_32.g[0] & 8) != 8 || var22_27 >= var20_25) break block20;
                            }
                            v0 = false;
                            break block18;
                        }
                        if (var21_26 == var23_28 && var22_27 == var24_30) ** GOTO lbl-1000
                        var25_32 = var11_11;
                        if (var25_32.e.size() > 0) {
                            v0 = false;
                        } else lbl-1000:
                        // 2 sources

                        {
                            v0 = true;
                        }
                    }
                    if (!v0 || var1_1.containsKey(var11_12 = (var10_10 << 10) + var9_9) || var2_2.containsKey(var11_12)) continue;
                    var25_32 = (a)var2_2.get(var3_3);
                    var12_14 = var25_32.c + (Math.abs(var7_7 - var10_10) + Math.abs(var8_8 - var9_9) == 1 ? 10 : 14);
                    var13_17 = var7_7;
                    var14_18 = var8_8;
                    for (var15_20 = var9_9 - 1; var15_20 <= var9_9 + 1; ++var15_20) {
                        for (var16_21 = var10_10 - 1; var16_21 <= var10_10 + 1; ++var16_21) {
                            if (var16_21 == var10_10 && var15_20 == var9_9 || !var1_1.containsKey(var17_22 = (var16_21 << 10) + var15_20)) continue;
                            var22_27 = var9_9;
                            var21_26 = var10_10;
                            var20_25 = var15_20;
                            var19_24 = var16_21;
                            var18_23 = this;
                            var23_29 = (p_0)((HashMap)var18_23.k.get(var22_27)).get(var21_26);
                            var25_32 = var23_29;
                            if (var23_29.g[0] <= 0) ** GOTO lbl-1000
                            var25_32 = var23_29;
                            var24_31 = (an_0)var18_23.H.get(var25_32.g[1]);
                            var25_32 = var24_31;
                            if (var24_31.b != 1) ** GOTO lbl-1000
                            var25_32 = var23_29;
                            if ((var25_32.g[0] & 1) == 1 && var21_26 > var19_24) ** GOTO lbl-1000
                            var25_32 = var23_29;
                            if ((var25_32.g[0] & 2) == 2 && var22_27 > var20_25) ** GOTO lbl-1000
                            var25_32 = var23_29;
                            if ((var25_32.g[0] & 4) == 4 && var21_26 < var19_24) ** GOTO lbl-1000
                            var25_32 = var23_29;
                            if ((var25_32.g[0] & 8) == 8 && var22_27 < var20_25) lbl-1000:
                            // 4 sources

                            {
                                v1 = false;
                            } else lbl-1000:
                            // 3 sources

                            {
                                v1 = true;
                            }
                            if (!v1) continue;
                            var25_32 = (a)var1_1.get(var17_22);
                            var17_22 = var25_32.c + (Math.abs(var16_21 - var10_10) + Math.abs(var15_20 - var9_9) == 1 ? 10 : 14);
                            if (var17_22 >= var12_14) continue;
                            var12_14 = var17_22;
                            var13_17 = var16_21;
                            var14_18 = var15_20;
                        }
                    }
                    var15_19 = new a();
                    var16_21 = var11_12;
                    var25_32 = var15_19;
                    var15_19.a = var16_21;
                    var19_24 = var12_14;
                    var18_23 = var15_19;
                    var15_19.c = var19_24;
                    var19_24 = (var13_17 << 10) + var14_18;
                    var18_23 = var15_19;
                    var15_19.b = var19_24;
                    if (var12_14 <= 220) {
                        var16_21 = Math.abs(var10_10 - var4_4);
                        var16_21 = var16_21 >= (var17_22 = Math.abs(var9_9 - var5_5)) ? var17_22 * 14 + (var16_21 - var17_22) * 10 : var16_21 * 14 + (var17_22 - var16_21) * 10;
                        var25_32 = var15_19;
                        var15_19.d = var16_21;
                        var1_1.put(var11_12, var15_19);
                        continue;
                    }
                    var2_2.put(var11_12, var15_19);
                }
            }
            var9_9 = 15000;
            var10_10 = 0;
            var11_11 = var1_1.values().iterator();
            while (var11_11.hasNext()) {
                var12_15 = (a)var11_11.next();
                var25_32 = var12_15;
                if (var12_15.d >= var9_9) {
                    var25_32 = var12_15;
                    if (var25_32.d != var9_9 || System.nanoTime() % 10L < 5L) continue;
                }
                var25_32 = var12_15;
                var9_9 = var25_32.d;
                var18_23 = var12_15;
                var10_10 = var18_23.a;
            }
            if (var9_9 == 15000) {
                return null;
            }
            if (var9_9 <= 0) break;
            var2_2.put(var10_10, var1_1.remove(var10_10));
            ++var6_6;
            var3_3 = var10_10;
        }
        var12_16 = new ArrayList<Integer>();
        while (true) {
            var12_16.add(var10_10);
            if (var1_1.containsKey(var10_10)) {
                var25_32 = (a)var1_1.get(var10_10);
                if (var25_32.b > 0) {
                    var25_32 = (a)var1_1.get(var10_10);
                    var10_10 = var25_32.b;
                    continue;
                }
            }
            if (!var2_2.containsKey(var10_10)) break;
            var25_32 = (a)var2_2.get(var10_10);
            if (var25_32.b <= 0) break;
            var25_32 = (a)var2_2.get(var10_10);
            var10_10 = var25_32.b;
        }
        return var12_16;
    }

    private ArrayList c(int n2, int n3, int n4, int n5) {
        int n6;
        int n7 = (n2 + 500) / 1000;
        int n8 = (n3 + 500) / 1000;
        if (n7 == n4 && n8 == n5) {
            return new ArrayList();
        }
        HashMap<Integer, a> hashMap = new HashMap<Integer, a>();
        Object object = new a();
        int n9 = n6 = (n7 << 10) + n8;
        Object object2 = object;
        ((a)object).a = n9;
        n9 = (n7 = Math.abs(n7 - n4)) <= (n8 = Math.abs(n8 - n5)) ? n7 * 14 + (n8 - n7) * 10 : n8 * 14 + (n7 - n8) * 10;
        object2 = object;
        ((a)object).d = n9;
        hashMap.put(n6, (a)object);
        ArrayList arrayList = this.a(new HashMap(), hashMap, n6, n4, n5, 0);
        if (arrayList == null || arrayList.size() <= 1) {
            return null;
        }
        n7 = (Integer)arrayList.get(arrayList.size() - 1) >> 10;
        n8 = (Integer)arrayList.get(arrayList.size() - 1) & 0x3FF;
        n5 = (Integer)arrayList.get(arrayList.size() - 2) >> 10;
        int n10 = (Integer)arrayList.get(arrayList.size() - 2) & 0x3FF;
        object = new ArrayList();
        if (n7 > n5) {
            if (n8 > n10) {
                if (n2 > n7 * 1000) {
                    z_0 z_02 = new z_0();
                    n9 = n7 * 1000;
                    object2 = z_02;
                    z_02.a = n9;
                    if (n3 > n8 * 1000) {
                        n9 = n8 * 1000;
                        object2 = z_02;
                        z_02.b = n9;
                    } else {
                        n9 = n3;
                        object2 = z_02;
                        z_02.b = n9;
                    }
                    ((ArrayList)object).add(z_02);
                } else if (n3 > n8 * 1000) {
                    z_0 z_03 = new z_0();
                    n9 = n2;
                    object2 = z_03;
                    z_03.a = n9;
                    n9 = n8 * 1000;
                    object2 = z_03;
                    z_03.b = n9;
                    ((ArrayList)object).add(z_03);
                }
            } else if (n8 == n10) {
                if (n2 > n7 * 1000) {
                    z_0 z_04 = new z_0();
                    n9 = n7 * 1000;
                    object2 = z_04;
                    z_04.a = n9;
                    n9 = n3;
                    object2 = z_04;
                    z_04.b = n9;
                    ((ArrayList)object).add(z_04);
                }
            } else if (n2 > n7 * 1000) {
                z_0 z_05 = new z_0();
                n9 = n7 * 1000;
                object2 = z_05;
                z_05.a = n9;
                if (n3 < n8 * 1000) {
                    n9 = n8 * 1000;
                    object2 = z_05;
                    z_05.b = n9;
                } else {
                    n9 = n3;
                    object2 = z_05;
                    z_05.b = n9;
                }
                ((ArrayList)object).add(z_05);
            } else if (n3 < n8 * 1000) {
                z_0 z_06 = new z_0();
                n9 = n2;
                object2 = z_06;
                z_06.a = n9;
                n9 = n8 * 1000;
                object2 = z_06;
                z_06.b = n9;
                ((ArrayList)object).add(z_06);
            }
        } else if (n7 < n5) {
            if (n8 > n10) {
                if (n2 < n7 * 1000) {
                    z_0 z_07 = new z_0();
                    n9 = n7 * 1000;
                    object2 = z_07;
                    z_07.a = n9;
                    if (n3 > n8 * 1000) {
                        n9 = n8 * 1000;
                        object2 = z_07;
                        z_07.b = n9;
                    } else {
                        n9 = n3;
                        object2 = z_07;
                        z_07.b = n9;
                    }
                    ((ArrayList)object).add(z_07);
                } else if (n3 > n8 * 1000) {
                    z_0 z_08 = new z_0();
                    n9 = n2;
                    object2 = z_08;
                    z_08.a = n9;
                    n9 = n8 * 1000;
                    object2 = z_08;
                    z_08.b = n9;
                    ((ArrayList)object).add(z_08);
                }
            } else if (n8 == n10) {
                if (n2 < n7 * 1000) {
                    z_0 z_09 = new z_0();
                    n9 = n7 * 1000;
                    object2 = z_09;
                    z_09.a = n9;
                    n9 = n3;
                    object2 = z_09;
                    z_09.b = n9;
                    ((ArrayList)object).add(z_09);
                }
            } else if (n2 < n7 * 1000) {
                z_0 z_010 = new z_0();
                n9 = n7 * 1000;
                object2 = z_010;
                z_010.a = n9;
                if (n3 < n8 * 1000) {
                    n9 = n8 * 1000;
                    object2 = z_010;
                    z_010.b = n9;
                } else {
                    n9 = n3;
                    object2 = z_010;
                    z_010.b = n9;
                }
                ((ArrayList)object).add(z_010);
            } else if (n3 < n8 * 1000) {
                z_0 z_011 = new z_0();
                n9 = n2;
                object2 = z_011;
                z_011.a = n9;
                n9 = n8 * 1000;
                object2 = z_011;
                z_011.b = n9;
                ((ArrayList)object).add(z_011);
            }
        } else if (n8 > n10) {
            if (n3 > n8 * 1000) {
                z_0 z_012 = new z_0();
                n9 = n2;
                object2 = z_012;
                z_012.a = n9;
                n9 = n8 * 1000;
                object2 = z_012;
                z_012.b = n9;
                ((ArrayList)object).add(z_012);
            }
        } else if (n3 < n8 * 1000) {
            z_0 z_013 = new z_0();
            n9 = n2;
            object2 = z_013;
            z_013.a = n9;
            n9 = n8 * 1000;
            object2 = z_013;
            z_013.b = n9;
            ((ArrayList)object).add(z_013);
        }
        for (int i2 = arrayList.size() - 2; i2 >= 0; --i2) {
            z_0 z_014 = new z_0();
            n9 = ((Integer)arrayList.get(i2) >> 10) * 1000;
            object2 = z_014;
            z_014.a = n9;
            n9 = ((Integer)arrayList.get(i2) & 0x3FF) * 1000;
            object2 = z_014;
            z_014.b = n9;
            ((ArrayList)object).add(z_014);
        }
        return object;
    }

    public final synchronized int[] b(int n2, int n3, int n4, int n5) {
        block23: {
            block22: {
                if (!this.h.containsKey(n2)) break block22;
                h_0 h_02 = (h_0)this.h.get(n2);
                if (h_02.g < 8192) break block23;
            }
            return null;
        }
        am am2 = (am)this.h.get(n2);
        int n6 = n3;
        int n7 = n4;
        if (n5 == 1) {
            n6 = (n3 - 1) / 1000 * 1000;
        } else if (n5 == 2) {
            n7 = (n4 - 1) / 1000 * 1000;
        } else if (n5 == 4) {
            n6 = (n3 + 1000) / 1000 * 1000;
        } else if (n5 == 8) {
            n7 = (n4 + 1000) / 1000 * 1000;
        } else {
            if (n5 == 3) {
                n6 = (n3 - 1) / 1000 * 1000;
                n7 = (n4 - 1) / 1000 * 1000;
            } else if (n5 == 9) {
                n6 = (n3 - 1) / 1000 * 1000;
                n7 = (n4 / 1000 + 1) * 1000;
            } else if (n5 == 12) {
                n6 = (n3 / 1000 + 1) * 1000;
                n7 = (n4 / 1000 + 1) * 1000;
            } else {
                n6 = (n3 / 1000 + 1) * 1000;
                n7 = (n4 - 1) / 1000 * 1000;
            }
            if (!am2.a(n6, n7, false)) {
                if (am2.a(n6, n4, false) && am2.a(n3, n7, false) || !am2.a(n6, n4, false) && !am2.a(n3, n7, false)) {
                    return null;
                }
                if (am2.a(n6, n4, false)) {
                    n7 = n4;
                } else {
                    n6 = n3;
                }
            }
        }
        if (!am2.a(n6, n7, false)) {
            return null;
        }
        return new int[]{n6, n7};
    }

    public final String P() {
        return this.j;
    }

    public final an_0 r(int n2) {
        return (an_0)this.H.get(n2);
    }

    public final am_0 s(int n2) {
        return (am_0)this.I.get(n2);
    }

    public final am Q() {
        return this.q;
    }

    private static int a(short s2) {
        int n2 = s2 - 16384;
        s2 = (short)n2;
        if (n2 >= 21 && s2 <= 80 || s2 >= 7001 && s2 <= 7100 || s2 >= 7561 && s2 <= 7580) {
            return 2;
        }
        if (s2 >= 101 && s2 <= 130 || s2 >= 1001 && s2 <= 1300) {
            return 3;
        }
        if (s2 >= 200 && s2 <= 1000) {
            return 4;
        }
        if (s2 >= 4001 && s2 <= 5000) {
            return 5;
        }
        return 1;
    }

    private int[] t(int n2) {
        if (this.Z.size() == 0) {
            return new int[]{0, -1};
        }
        if (n2 == 0) {
            return new int[]{this.Z.size(), this.T};
        }
        int n3 = 0;
        int n4 = -1;
        for (int i2 = 0; i2 < this.Z.size(); ++i2) {
            o_0 o_02 = (o_0)this.Z.get(i2);
            if (game.i.a(o_02.g) != n2) continue;
            ++n3;
            if (this.T < i2) continue;
            ++n4;
        }
        return new int[]{n3, n4};
    }

    public final synchronized void R() {
        if (this.S != 0) {
            return;
        }
        this.U = this.U == 0 ? 5 : --this.U;
        this.e.a((String)this.Y.get(this.U), 9);
        this.T = -1;
    }

    public final synchronized void S() {
        if (this.S != 0) {
            return;
        }
        this.U = (this.U + 1) % 6;
        this.e.a((String)this.Y.get(this.U), 9);
        this.T = -1;
    }
}

