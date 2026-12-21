/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  io.netty.channel.Channel
 *  org.eclipse.swt.widgets.Display
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.Trans;
import game.Win;
import game.a;
import game.aa;
import game.ah;
import game.al_0;
import game.as;
import game.as_0;
import game.az;
import game.c_0;
import game.cb_0;
import game.cd;
import game.cr;
import game.d;
import game.d_0;
import game.dn_0;
import game.ec;
import game.f;
import game.h_0;
import game.i;
import game.k_0;
import game.l_0;
import game.m_0;
import game.o_0;
import game.q_0;
import game.s;
import game.v;
import game.z_0;
import io.netty.channel.Channel;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.DataInputStream;
import java.io.DataOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.FilterInputStream;
import java.io.FilterOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.text.SimpleDateFormat;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;
import org.eclipse.swt.widgets.Display;
import org.eclipse.swt.widgets.Shell;

/*
 * Renamed from game.R
 */
public final class r_0 {
    private static r_0 k = null;
    static SimpleDateFormat a = new SimpleDateFormat(Trans.b("yyyy\u5e74MM\u6708dd\u65e5; HH\u70b9mm\u5206ss\u79d2"));
    private static ConcurrentHashMap l = new ConcurrentHashMap();
    private static long m = 0L;
    private static volatile int n = 0;
    private static long o;
    private static int p;
    private static int q;
    Win b;
    Channel c;
    byte[] d = null;
    long e;
    private int r;
    String f;
    private byte s;
    byte[] g;
    private int t;
    i h;
    Shell i;
    int j = 0;

    public static void a(r_0 r_02) {
        k = r_02;
    }

    public static r_0 a() {
        return k;
    }

    /*
     * Enabled force condition propagation
     * Lifted jumps to return sites
     */
    public static void a(byte[] byArray) {
        if (k == null) return;
        if (byArray.length == 1) {
            byte by2 = byArray[0];
            if (by2 == -1) {
                r_0.k.b.a(Trans.b("\u975e\u6cd5\u64cd\u4f5c;\u9000\u51fa\u6e38\u620f"));
                return;
            }
            if (by2 == -2) {
                r_0.k.b.a(Trans.b("\u7a0b\u5e8f\u7248\u672c\u8fc7\u4f4e;\u9000\u51fa\u6e38\u620f"));
                return;
            }
            if (by2 == -3) {
                r_0.k.b.a(Trans.b("\u8bf7\u6821\u51c6\u7cfb\u7edf\u65f6\u95f4;\u9000\u51fa\u6e38\u620f"));
                return;
            }
            if (by2 == -4) {
                r_0.k.b.a(Trans.b("\u975e\u6cd5\u767b\u5f55;\u9000\u51fa\u6e38\u620f"));
                return;
            }
            if (by2 == -5) {
                r_0.k.b.a(Trans.b("\u8be5\u7535\u8111\u7981\u6b62\u767b\u5f55;\u9000\u51fa\u6e38\u620f"));
                return;
            }
            if (by2 == -6) {
                r_0.k.b.a(Trans.b("\u7528\u6237\u540d\u9519\u8bef;\u9000\u51fa\u6e38\u620f"));
                return;
            }
            if (by2 == -7) {
                r_0.k.b.a(Trans.b("\u5bc6\u7801\u9519\u8bef;\u9000\u51fa\u6e38\u620f"));
                return;
            }
            if (by2 == -8) {
                r_0.k.b.a(Trans.b("\u4fdd\u5b58\u7684\u5bc6\u7801\u5df2\u5931\u6548;\u9000\u51fa\u6e38\u620f"));
                return;
            }
            if (by2 == -9) {
                r_0.k.b.a(Trans.b("\u8be5\u7528\u6237\u7981\u6b62\u767b\u5f55;\u9000\u51fa\u6e38\u620f"));
                return;
            }
            if (by2 == -10) {
                r_0.k.b.a(Trans.b("\u670d\u52a1\u5668\u6545\u969c;\u9000\u51fa\u6e38\u620f"));
                return;
            }
            if (by2 == -11) {
                r_0.k.b.a(Trans.b("\u5e10\u53f7\u5728\u522b\u5904\u767b\u5f55;\u9000\u51fa\u6e38\u620f"));
                return;
            }
            r_0.k.b.close();
            return;
        }
        String string = "";
        try {
            string = new String(byArray, "GBK");
        }
        catch (Exception exception) {}
        r_0.k.b.a(string + ";" + Trans.b("\u9000\u51fa\u6e38\u620f"));
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void b(byte[] object) {
        if (((Object)object).length != 8) {
            return;
        }
        object = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream((InputStream)object);
        try {
            r_0.k.r = dataInputStream.readInt();
            dataInputStream.readInt();
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            ((ByteArrayInputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void c(byte[] byArray) {
        int n2;
        block7: {
            int n3 = 10;
            byte[] byArray2 = byArray;
            boolean bl2 = false;
            byte by2 = 10;
            byte[] byArray3 = byArray;
            for (int i2 = 0; i2 < byArray3.length; ++i2) {
                if (byArray3[i2] != by2) continue;
                n2 = i2;
                break block7;
            }
            n2 = -1;
        }
        int n4 = n2;
        try {
            int n5;
            Object object;
            String string;
            if (n4 == -1) {
                string = new String(game.a.a(byArray, 1, byArray.length));
                object = new File("user/" + string);
                ((File)object).createNewFile();
            } else {
                string = new String(game.a.a(byArray, 1, n4));
                object = new FileOutputStream("user/" + string);
                ((FileOutputStream)object).write(game.a.a(byArray, n4 + 1, byArray.length));
                if (byArray[0] == 2) {
                    ((FileOutputStream)object).write(0);
                }
                ((FileOutputStream)object).close();
            }
            object = new File("config/public.ini");
            int n6 = (int)((File)object).length();
            String string2 = "";
            if (n6 > 0) {
                byte[] byArray4 = new byte[n6];
                FileInputStream fileInputStream = new FileInputStream((File)object);
                fileInputStream.read(byArray4);
                fileInputStream.close();
                string2 = new String(byArray4);
            }
            string2 = (n5 = string2.indexOf("last_login=")) == -1 ? string2 + "last_login=" + string + "\r\n" : string2.replace(string2.substring(n5, string2.indexOf("\r\n", n5 + 11)), "last_login=" + string);
            FileOutputStream fileOutputStream = new FileOutputStream((File)object);
            fileOutputStream.write(string2.getBytes());
            fileOutputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void d(byte[] object) {
        object = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream((InputStream)object);
        try {
            int n2 = dataInputStream.readInt();
            c_0 c_02 = new c_0();
            int n3 = 3;
            Object object2 = c_02;
            c_02.b = n3;
            n3 = 0;
            object2 = c_02;
            c_02.c = n3;
            d_0 d_02 = new d_0();
            String[] stringArray = new String[]{Trans.e("\u670d\u52a1\u5668\u7206\u6ee1\uff0c\u60a8\u524d\u8fb9\u7ea6\u6709" + n2 + "\u4eba\u5728\u6392\u961f")};
            object2 = d_02;
            d_02.j = stringArray;
            ArrayList<d_0> arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            object2 = c_02;
            ((c_0)object2).g.add(arrayList);
            d_02 = new d_0();
            int n4 = 8;
            object2 = d_02;
            d_02.a = n4;
            Object[] objectArray = new String[]{Trans.b("\u5237\u65b0\u67e5\u770b")};
            object2 = d_02;
            d_02.j = objectArray;
            objectArray = new int[0];
            object2 = d_02;
            d_02.d = (int[])objectArray;
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            object2 = c_02;
            ((c_0)object2).g.add(arrayList);
            d_02 = new d_0();
            int n5 = 4096;
            object2 = d_02;
            d_02.a = n5;
            String[] stringArray2 = new String[]{Trans.b("\u9000\u51fa")};
            object2 = d_02;
            d_02.j = stringArray2;
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            object2 = c_02;
            ((c_0)object2).g.add(arrayList);
            r_0.k.h.a(c_02, (short)0);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            ((ByteArrayInputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void e(byte[] object) {
        if (((byte[])object).length <= 0) {
            return;
        }
        az.a().b(60);
        String[] stringArray = null;
        try {
            stringArray = new String((byte[])object, "GBK").split("\n");
        }
        catch (Exception exception) {}
        c_0 c_02 = new c_0();
        object = c_02;
        int n2 = 11;
        Object object2 = c_02;
        c_02.b = n2;
        n2 = 1;
        object2 = object;
        object.c = n2;
        d_0 d_02 = new d_0();
        Object object3 = new String[]{Trans.b("\u521b\u5efa\u65b0\u89d2\u8272\uff0c\u8bf7\u6309\uff0cS\uff0c\u548c\uff0cW\uff0c\u952e\u9009\u62e9\u89d2\u8272\u79cd\u7c7b\uff0c\u9009\u62e9\u540e\u56de\u8f66\u786e\u5b9a\u3002")};
        object2 = d_02;
        d_02.j = object3;
        ArrayList<d_0> arrayList = new ArrayList<d_0>();
        arrayList.add(d_02);
        object2 = object;
        object.g.add(arrayList);
        int n3 = 0;
        String string = "";
        for (int i2 = 0; i2 < stringArray.length; ++i2) {
            String[] stringArray2 = stringArray[i2].split("=");
            d_02 = new d_0();
            int n4 = 140;
            object2 = d_02;
            d_02.a = n4;
            int n5 = Integer.parseInt(stringArray2[0]);
            object3 = new int[]{n5};
            object2 = d_02;
            d_02.d = (int[])object3;
            int n6 = Integer.parseInt(stringArray2[1]);
            object3 = new String[]{stringArray2[2] + "lzs0lzs" + n6 + "lzs1lzs", n5 % 2 == 1 ? Trans.b("\u7537") : Trans.b("\u5973"), stringArray2[3]};
            object2 = d_02;
            d_02.j = object3;
            object3 = Trans.b("\u586b\u5199\u60a8\u60f3\u8981\u7684\u6635\u79f0;\u9700\u8981\u662f\u4e24\u5230\u516d\u4e2a\u6c49\u5b57");
            object2 = d_02;
            d_02.e = object3;
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            object2 = object;
            object.g.add(arrayList);
            if (stringArray2.length <= 4) continue;
            n3 = i2 + 1;
            string = stringArray2[4];
        }
        r_0.k.h.a((c_0)object, (short)0);
        if (n3 > 0) {
            int n7 = n3;
            object2 = object;
            object.d = n7;
            n7 = 0;
            object2 = object;
            object.e = n7;
            r_0.k.h.a(r_0.k.b);
            r_0.k.h.e.a(string + Trans.b("\uff0c\u8bf7\u91cd\u65b0\u586b\u5199"), 9);
        }
    }

    public static void f(byte[] object) {
        Object object2;
        Object object3;
        ArrayList<d_0> arrayList;
        int n2;
        Object object4;
        int n3;
        if (r_0.k.h.z > 0) {
            try {
                ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
                DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
                object = dataOutputStream;
                dataOutputStream.write(6);
                ((DataOutputStream)object).writeInt(r_0.k.h.z);
                ((FilterOutputStream)object).close();
                byte[] byArray = byteArrayOutputStream.toByteArray();
                byteArrayOutputStream.close();
                r_0 r_02 = k;
                r_02.c.writeAndFlush((Object)byArray);
                return;
            }
            catch (Exception exception) {
                return;
            }
        }
        if (((byte[])object).length <= 0) {
            return;
        }
        az.a().b(60);
        String[] stringArray = null;
        try {
            stringArray = new String((byte[])object, "GBK").split("\r\n");
        }
        catch (Exception exception) {}
        object = new TreeMap();
        for (n3 = 0; n3 < stringArray.length; ++n3) {
            object4 = stringArray[n3].split(",");
            int n4 = Integer.parseInt(object4[0]);
            n2 = Integer.parseInt(object4[1]);
            arrayList = new d_0();
            int n5 = 12;
            object3 = arrayList;
            ((d_0)((Object)arrayList)).a = n5;
            Object[] objectArray = new int[]{n4};
            object3 = arrayList;
            ((d_0)((Object)arrayList)).d = objectArray;
            object2 = Trans.b("\u4e0a\u6b21\u8fdb\u5165\uff1a") + a.format(new Date((long)n2 * 1000L));
            objectArray = new String[]{object4[2], object4[3], object2};
            object3 = arrayList;
            ((d_0)((Object)arrayList)).j = (String[])objectArray;
            while (((TreeMap)object).containsKey(n2)) {
                ++n2;
            }
            ((TreeMap)object).put(n2, arrayList);
        }
        n3 = (int)(new Date().getTime() / 1000L);
        object4 = new c_0();
        int n6 = 11;
        object3 = object4;
        object4.b = n6;
        n6 = 2;
        object3 = object4;
        object4.c = n6;
        Iterator iterator = ((TreeMap)object).descendingKeySet().iterator();
        while (iterator.hasNext()) {
            n2 = (Integer)iterator.next();
            arrayList = (d_0)((TreeMap)object).get(n2);
            object2 = new ArrayList<d_0>();
            ((ArrayList)object2).add(arrayList);
            object3 = arrayList;
            int n7 = object3.d[0];
            arrayList = new d_0();
            if (n3 - n2 < 864000) {
                int n8 = 8;
                object3 = arrayList;
                ((d_0)((Object)arrayList)).a = n8;
                n8 = 1;
                object3 = arrayList;
                ((d_0)((Object)arrayList)).c = n8;
                String string = Trans.b("\u8be5\u89d2\u8272\u5341\u5929\u5185\u767b\u5f55\u8fc7,\u4e0d\u80fd\u5220\u9664!");
                object3 = arrayList;
                ((d_0)((Object)arrayList)).g = string;
            } else {
                int n9 = 524288;
                object3 = arrayList;
                ((d_0)((Object)arrayList)).a = n9;
            }
            Object[] objectArray = new int[]{n7};
            object3 = arrayList;
            ((d_0)((Object)arrayList)).d = objectArray;
            objectArray = new String[]{Trans.b("\u5220\u9664\u89d2\u8272")};
            object3 = arrayList;
            ((d_0)((Object)arrayList)).j = (String[])objectArray;
            ((ArrayList)object2).add(arrayList);
            object3 = object4;
            object4.g.add(object2);
        }
        if (stringArray.length < 8) {
            d_0 d_02 = new d_0();
            int n10 = 12;
            object3 = d_02;
            d_02.a = n10;
            Object[] objectArray = new String[]{Trans.b("\u521b\u5efa\u65b0\u89d2\u8272")};
            object3 = d_02;
            d_02.j = objectArray;
            objectArray = new int[]{0};
            object3 = d_02;
            d_02.d = (int[])objectArray;
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_02);
            d_02 = new d_0();
            int n11 = 0x800002;
            object3 = d_02;
            d_02.a = n11;
            Object object5 = new int[]{0};
            object3 = d_02;
            d_02.d = object5;
            object5 = new String[]{Trans.b("\u4fee\u6539\u7ed1\u5b9a\u90ae\u7bb1/\u624b\u673a")};
            object3 = d_02;
            d_02.j = (String[])object5;
            object5 = Trans.b("\u8be5\u529f\u80fd\u53ef\u5c06\u5df2\u6ce8\u518c\u7684\u5e10\u53f7\u4fee\u6539\u6210\u8fd8\u6ca1\u6ce8\u518c\u8fc7\u7684\u90ae\u7bb1/\u624b\u673a\uff0c\u4fee\u6539\u540e\u7684\u5e10\u53f7\u9700\u8981\u91cd\u65b0\u627e\u56de\u5bc6\u7801\u540e\u767b\u5f55\uff0c\u786e\u5b9a\u7ee7\u7eed\u5417\uff1f");
            object3 = d_02;
            d_02.f = object5;
            arrayList.add(d_02);
            object3 = object4;
            object4.g.add(arrayList);
        } else {
            d_0 d_03 = new d_0();
            int n12 = 0x800002;
            object3 = d_03;
            d_03.a = n12;
            Object object6 = new int[]{0};
            object3 = d_03;
            d_03.d = object6;
            object6 = new String[]{Trans.b("\u4fee\u6539\u7ed1\u5b9a\u90ae\u7bb1/\u624b\u673a")};
            object3 = d_03;
            d_03.j = (String[])object6;
            object6 = Trans.b("\u8be5\u529f\u80fd\u53ef\u5c06\u5df2\u6ce8\u518c\u7684\u5e10\u53f7\u4fee\u6539\u6210\u8fd8\u6ca1\u6ce8\u518c\u8fc7\u7684\u90ae\u7bb1/\u624b\u673a\uff0c\u4fee\u6539\u540e\u7684\u5e10\u53f7\u9700\u8981\u91cd\u65b0\u627e\u56de\u5bc6\u7801\u540e\u767b\u5f55\uff0c\u786e\u5b9a\u7ee7\u7eed\u5417\uff1f");
            object3 = d_03;
            d_03.f = object6;
            arrayList = new ArrayList<d_0>();
            arrayList.add(d_03);
            object3 = object4;
            object4.g.add(arrayList);
        }
        r_0.k.h.a((c_0)object4, (short)0);
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void g(byte[] object) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            short s2 = dataInputStream.readShort();
            short s3 = dataInputStream.readShort();
            byte by2 = dataInputStream.readByte();
            byte by3 = dataInputStream.readByte();
            String string = null;
            if (((Object)object).length >= 8) {
                string = new String((byte[])object, 6, ((Object)object).length - 6, "GBK");
            }
            r_0 r_02 = k;
            object = r_02.h;
            int n2 = ((i)object).i;
            r_02 = k;
            r_02.h.y();
            if (s2 > 0) {
                if (s2 == n2) {
                    Thread.sleep(100L);
                }
                r_02 = k;
                r_02.h.a((int)s2, s3, (int)by2, (int)by3, string);
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void h(byte[] object) {
        object = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream((InputStream)object);
        try {
            int n2;
            for (n2 = 1; n2 <= 12; ++n2) {
                r_0.k.h.e(n2, dataInputStream.readShort(), dataInputStream.readInt());
            }
            for (n2 = 1; n2 <= 20; ++n2) {
                r_0.k.h.a(n2, dataInputStream.readShort());
            }
            for (n2 = 1; n2 <= 3; ++n2) {
                r_0.k.h.j(n2, dataInputStream.readByte());
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            ((ByteArrayInputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void i(byte[] objectArray) {
        if (objectArray.length <= 0) {
            return;
        }
        try {
            objectArray = new String((byte[])objectArray, "GBK").split("\n");
        }
        catch (Exception exception) {
            return;
        }
        TreeMap<Integer, String[]> treeMap = new TreeMap<Integer, String[]>();
        for (int i2 = 0; i2 < objectArray.length; ++i2) {
            long l2;
            Object object = objectArray[i2].split(",");
            int n2 = Integer.parseInt(object[0]);
            short s2 = Short.parseShort(object[1]);
            int n3 = Integer.parseInt(object[2]);
            int n4 = Integer.parseInt(object[3]);
            long l3 = (long)Integer.parseInt(object[4]) * 1000L;
            if (l3 > 10000000L) {
                l3 += (long)r_0.k.r;
            }
            if ((l2 = (long)Integer.parseInt(object[5]) * 1000L) > 10000000L) {
                l2 += (long)r_0.k.r;
            }
            int n5 = Integer.parseInt(object[6]);
            String string = object[7];
            object = object[8];
            object = new o_0(n2, s2, (String)object, n3, n4, string, l3, l2, 0, 0, 0);
            while (treeMap.containsKey(n5)) {
                ++n5;
            }
            treeMap.put(n5, (String[])object);
        }
        for (Object object : treeMap.values()) {
            r_0.k.h.a((o_0)object);
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void j(byte[] byArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(byArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            if (byArray.length == 0) {
                r_0.k.h.e(1);
            } else {
                int n2 = byArray.length / 8;
                for (int i2 = 0; i2 < n2; ++i2) {
                    int n3 = dataInputStream.readInt();
                    int n4 = dataInputStream.readInt();
                    r_0.k.h.d(n3, n4);
                }
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void k(byte[] objectArray) {
        if (objectArray.length <= 0) {
            return;
        }
        try {
            objectArray = new String((byte[])objectArray, "GBK").split("\n");
        }
        catch (Exception exception) {
            return;
        }
        TreeMap<Integer, String[]> treeMap = new TreeMap<Integer, String[]>();
        for (int i2 = 0; i2 < objectArray.length; ++i2) {
            long l2;
            Object object = objectArray[i2].split(",");
            int n2 = Integer.parseInt(object[0]);
            short s2 = Short.parseShort(object[1]);
            int n3 = Integer.parseInt(object[2]);
            int n4 = Integer.parseInt(object[3]);
            int n5 = Integer.parseInt(object[4]);
            int n6 = Integer.parseInt(object[5]);
            long l3 = (long)Integer.parseInt(object[6]) * 1000L;
            if (l3 > 10000000L) {
                l3 += (long)r_0.k.r;
            }
            if ((l2 = (long)Integer.parseInt(object[7]) * 1000L) > 10000000L) {
                l2 += (long)r_0.k.r;
            }
            int n7 = Integer.parseInt(object[8]);
            object = object[9];
            object = new m_0(n2, s2, (String)object, n3, n4, n5, n6, l3, l2, 0, 0, 0);
            while (treeMap.containsKey(n7)) {
                ++n7;
            }
            treeMap.put(n7, (String[])object);
        }
        for (Object object : treeMap.values()) {
            r_0.k.h.a((m_0)object);
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void l(byte[] byArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(byArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            if (byArray.length == 0) {
                r_0.k.h.e(2);
            } else {
                int n2 = byArray.length / 5;
                for (int i2 = 0; i2 < n2; ++i2) {
                    int n3 = dataInputStream.readInt();
                    byte by2 = dataInputStream.readByte();
                    r_0.k.h.e(n3, by2);
                }
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void m(byte[] object) {
        DataInputStream dataInputStream;
        ByteArrayInputStream byteArrayInputStream;
        block12: {
            byteArrayInputStream = new ByteArrayInputStream((byte[])object);
            dataInputStream = new DataInputStream(byteArrayInputStream);
            try {
                if (((Object)object).length < 5) break block12;
                int n2 = dataInputStream.readInt();
                if (((Object)object).length == 5) {
                    byte by2 = dataInputStream.readByte();
                    r_0.k.h.f(n2, by2);
                    break block12;
                }
                if (((Object)object).length <= 8) {
                    byte by3 = dataInputStream.readByte();
                    byte by4 = dataInputStream.readByte();
                    r_0.k.h.c(n2, by3, by4);
                } else {
                    short s2 = dataInputStream.readShort();
                    byte by5 = dataInputStream.readByte();
                    object = new String(game.a.a((byte[])object, 7, ((Object)object).length), "GBK");
                    r_0.k.h.a(n2, s2, (int)by5, (String)object);
                }
            }
            catch (Exception exception) {
                try {
                    dataInputStream.close();
                    byteArrayInputStream.close();
                    return;
                }
                catch (Exception exception2) {
                    return;
                }
            }
            catch (Throwable throwable) {
                try {
                    dataInputStream.close();
                    byteArrayInputStream.close();
                    throw throwable;
                }
                catch (Exception exception) {}
                throw throwable;
            }
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void n(byte[] objectArray) {
        if (objectArray.length <= 0) {
            return;
        }
        try {
            objectArray = new String((byte[])objectArray, "GBK").split("\n");
        }
        catch (Exception exception) {
            return;
        }
        TreeMap<Integer, q_0> treeMap = new TreeMap<Integer, q_0>();
        for (int i2 = 0; i2 < objectArray.length; ++i2) {
            long l2;
            Object object = objectArray[i2].split(",");
            q_0 q_02 = new q_0();
            int n2 = Integer.parseInt(object[0]);
            q_0 q_03 = q_02;
            q_02.a = n2;
            boolean bl2 = object[1].equals("1");
            q_0 q_04 = q_02;
            q_02.b = bl2;
            long l3 = (long)Integer.parseInt(object[2]) * 1000L;
            if (l3 > 10000000L) {
                l3 += (long)r_0.k.r;
            }
            if ((l2 = (long)Integer.parseInt(object[3]) * 1000L) > 10000000L) {
                l2 += (long)r_0.k.r;
            }
            long l4 = l3;
            q_03 = q_02;
            q_02.d = l4;
            l4 = l2;
            q_03 = q_02;
            q_02.e = l4;
            int n3 = Integer.parseInt(object[4]);
            String string = object[5];
            q_03 = q_02;
            q_02.c = string;
            while (treeMap.containsKey(n3)) {
                ++n3;
            }
            treeMap.put(n3, q_02);
        }
        for (Object object : treeMap.values()) {
            r_0.k.h.a((q_0)object);
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void o(byte[] byArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(byArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            if (byArray.length == 0) {
                r_0.k.h.e(3);
            } else {
                int n2 = byArray.length / 5;
                for (int i2 = 0; i2 < n2; ++i2) {
                    int n3 = dataInputStream.readInt();
                    byte by2 = dataInputStream.readByte();
                    r_0.k.h.g(n3, by2);
                }
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void p(byte[] objectArray) {
        if (objectArray.length <= 0) {
            return;
        }
        try {
            objectArray = new String((byte[])objectArray, "GBK").split("\n");
        }
        catch (Exception exception) {
            return;
        }
        for (int i2 = 0; i2 < objectArray.length; ++i2) {
            String[] stringArray = objectArray[i2].split(",");
            ah ah2 = new ah();
            int n2 = Integer.parseInt(stringArray[0]);
            ah ah3 = ah2;
            ah2.a = n2;
            n2 = Integer.parseInt(stringArray[1]);
            ah3 = ah2;
            ah2.b = n2;
            String string = stringArray[2];
            ah3 = ah2;
            ah2.c = string;
            r_0.k.h.a(ah2);
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void q(byte[] byArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(byArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            if (byArray.length == 0) {
                r_0.k.h.e(4);
            } else {
                int n2 = byArray.length / 8;
                for (int i2 = 0; i2 < n2; ++i2) {
                    int n3 = dataInputStream.readInt();
                    int n4 = dataInputStream.readInt();
                    r_0.k.h.h(n3, n4);
                }
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void r(byte[] objectArray) {
        if (objectArray.length <= 0) {
            return;
        }
        try {
            objectArray = new String((byte[])objectArray, "GBK").split("\n");
        }
        catch (Exception exception) {
            return;
        }
        for (int i2 = 0; i2 < objectArray.length; ++i2) {
            String[] stringArray = objectArray[i2].split(",");
            f f2 = new f();
            int n2 = Short.parseShort(stringArray[0]);
            f f3 = f2;
            f2.a = n2;
            n2 = Integer.parseInt(stringArray[1]);
            f3 = f2;
            f2.b = n2;
            String string = stringArray[2];
            f3 = f2;
            f2.c = string;
            r_0.k.h.a(f2);
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void s(byte[] objectArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream((byte[])objectArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            if (objectArray.length == 0) {
                r_0.k.h.e(5);
            } else {
                objectArray = new short[objectArray.length / 2];
                for (int i2 = 0; i2 < objectArray.length; ++i2) {
                    objectArray[i2] = dataInputStream.readShort();
                }
                r_0.k.h.a((short[])objectArray);
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void t(byte[] objectArray) {
        if (objectArray.length <= 0) {
            return;
        }
        try {
            objectArray = new String((byte[])objectArray, "GBK").split("\n");
        }
        catch (Exception exception) {
            return;
        }
        for (int i2 = 0; i2 < objectArray.length; ++i2) {
            String[] stringArray = objectArray[i2].split(",");
            d d2 = new d();
            int n2 = Integer.parseInt(stringArray[0]);
            d d3 = d2;
            d2.a = n2;
            n2 = Integer.parseInt(stringArray[1]);
            d3 = d2;
            d2.b = n2;
            String string = stringArray[2];
            d3 = d2;
            d2.c = string;
            r_0.k.h.a(d2);
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void u(byte[] objectArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream((byte[])objectArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            if (objectArray.length == 0) {
                r_0.k.h.e(6);
            } else {
                objectArray = new int[objectArray.length / 4];
                for (int i2 = 0; i2 < objectArray.length; ++i2) {
                    objectArray[i2] = dataInputStream.readInt();
                }
                r_0.k.h.a((int[])objectArray);
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void v(byte[] objectArray) {
        if (objectArray.length <= 0) {
            return;
        }
        try {
            objectArray = new String((byte[])objectArray, "GBK").split("\n");
        }
        catch (Exception exception) {
            return;
        }
        for (int i2 = 0; i2 < objectArray.length; ++i2) {
            String[] stringArray = objectArray[i2].split(",");
            as as2 = new as();
            int n2 = Integer.parseInt(stringArray[0]);
            as as3 = as2;
            as2.a = n2;
            String string = stringArray[2];
            as3 = as2;
            as2.b = string;
            r_0.k.h.a(as2);
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void w(byte[] objectArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream((byte[])objectArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            if (objectArray.length == 0) {
                r_0.k.h.e(7);
            } else {
                objectArray = new int[objectArray.length];
                for (int i2 = 0; i2 < objectArray.length; ++i2) {
                    objectArray[i2] = dataInputStream.readByte();
                }
                r_0.k.h.b((int[])objectArray);
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void x(byte[] object) {
        object = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream((InputStream)object);
        try {
            int n2 = dataInputStream.readInt();
            byte by2 = dataInputStream.readByte();
            r_0.k.h.i(n2, by2);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            ((ByteArrayInputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void y(byte[] byArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(byArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            int n2 = dataInputStream.readInt();
            int n3 = dataInputStream.readInt();
            int n4 = dataInputStream.readInt();
            Short s2 = dataInputStream.readShort();
            byte by2 = dataInputStream.readByte();
            String string = "";
            if (byArray.length >= 17) {
                byArray = new byte[byArray.length - 15];
                dataInputStream.read(byArray);
                string = new String(byArray, "GBK");
            }
            r_0.k.h.a(n2, n3, n4, s2, (int)by2, string);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void z(byte[] object) {
        DataInputStream dataInputStream;
        ByteArrayInputStream byteArrayInputStream;
        block16: {
            byteArrayInputStream = new ByteArrayInputStream((byte[])object);
            dataInputStream = new DataInputStream(byteArrayInputStream);
            try {
                int n2 = dataInputStream.readInt();
                short s2 = dataInputStream.readShort();
                if (s2 < 8192) {
                    byte by2 = dataInputStream.readByte();
                    int n3 = dataInputStream.readInt();
                    int n4 = dataInputStream.readInt();
                    byte by3 = dataInputStream.readByte();
                    short s3 = dataInputStream.readShort();
                    short s4 = dataInputStream.readShort();
                    byte by4 = dataInputStream.readByte();
                    int n5 = dataInputStream.readInt();
                    short s5 = dataInputStream.readShort();
                    short s6 = dataInputStream.readShort();
                    short s7 = dataInputStream.readShort();
                    byte by5 = dataInputStream.readByte();
                    int n6 = (0xFFFF & dataInputStream.readShort()) * 10;
                    int n7 = (0xFFFF & dataInputStream.readShort()) * 10;
                    if ((by2 & 1) == 1) {
                        int n8 = dataInputStream.readInt();
                        int n9 = dataInputStream.readInt();
                        int n10 = dataInputStream.readInt();
                        r_0.k.h.b(n8, n9, n10);
                        object = new byte[((Object)object).length - 48];
                        dataInputStream.read((byte[])object);
                        object = new String((byte[])object, "GBK");
                    } else if (s2 <= 20) {
                        int n11 = dataInputStream.readInt();
                        l.put(n2, n11);
                        byte[] byArray = new byte[((Object)object).length - 40];
                        dataInputStream.read(byArray);
                        object = new String(byArray, "GBK");
                    } else {
                        byte[] byArray = new byte[((Object)object).length - 36];
                        dataInputStream.read(byArray);
                        object = new String(byArray, "GBK");
                    }
                    r_0.k.h.a(n2, s2, by2, (String)object, n3, n4, by3, s3, s4, by4, n5, s5, s6, s7, by5, n6, n7);
                    break block16;
                }
                if (s2 < 16384) {
                    byte by6 = dataInputStream.readByte();
                    byte by7 = dataInputStream.readByte();
                    byte by8 = dataInputStream.readByte();
                    int n12 = (0xFFFF & dataInputStream.readShort()) * 10;
                    int n13 = (0xFFFF & dataInputStream.readShort()) * 10;
                    short s8 = dataInputStream.readShort();
                    byte[] byArray = new byte[((Object)object).length - 15];
                    dataInputStream.read(byArray);
                    String string = new String(byArray, "GBK");
                    r_0.k.h.a(n2, s2, string, (int)by6, (int)by7, by8, n12, n13, s8);
                } else {
                    int n14 = dataInputStream.readInt();
                    byte by9 = dataInputStream.readByte();
                    byte[] byArray = new byte[2];
                    dataInputStream.read(byArray);
                    String string = new String(byArray, "GBK");
                    int n15 = (0xFFFF & dataInputStream.readShort()) * 10;
                    int n16 = (0xFFFF & dataInputStream.readShort()) * 10;
                    short s9 = dataInputStream.readShort();
                    byte[] byArray2 = new byte[((Object)object).length - 19];
                    dataInputStream.read(byArray2);
                    String string2 = new String(byArray2, "GBK");
                    r_0.k.h.a(n2, s2, string2, n14, (int)by9, string, n15, n16, s9);
                }
            }
            catch (Exception exception) {
                try {
                    dataInputStream.close();
                    byteArrayInputStream.close();
                    return;
                }
                catch (Exception exception2) {
                    return;
                }
            }
            catch (Throwable throwable) {
                try {
                    dataInputStream.close();
                    byteArrayInputStream.close();
                    throw throwable;
                }
                catch (Exception exception) {}
                throw throwable;
            }
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void A(byte[] byArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(byArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            for (int i2 = 0; i2 < byArray.length / 6; ++i2) {
                int n2 = dataInputStream.readInt();
                short s2 = dataInputStream.readShort();
                if (s2 > 0) {
                    r_0.k.h.a(n2, s2, 0);
                }
                r_0.k.h.l(n2);
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void B(byte[] byArray) {
        r_0.k.h.b(byArray);
    }

    /*
     * Unable to fully structure code
     */
    public static void C(byte[] var0) {
        block28: {
            block27: {
                block26: {
                    block25: {
                        var1_4 = new ByteArrayInputStream(var0);
                        var2_5 = new DataInputStream(var1_4);
                        var3_6 = var2_5.readInt();
                        var10_7 = r_0.k.h;
                        var4_12 = (h_0)var10_7.h.get(var3_6);
                        if (var4_12 == null) break block25;
                        var10_7 = var4_12;
                        if (var10_7.g < 8192) break block26;
                    }
                    try {
                        var2_5.close();
                        var1_4.close();
                        return;
                    }
                    catch (Exception v0) {
                        return;
                    }
                }
                var10_7 = var4_12;
                if (var10_7.g > 20) ** GOTO lbl33
                var5_14 = var2_5.readInt();
                if (!r_0.l.containsKey(var3_6) || (Integer)r_0.l.get(var3_6) < var5_14) break block27;
                try {
                    var2_5.close();
                    var1_4.close();
                    return;
                }
                catch (Exception v1) {
                    return;
                }
            }
            r_0.l.put(var3_6, var5_14);
lbl33:
            // 2 sources

            var5_15 = var2_5.readLong();
            var7_17 = var5_15 + (long)r_0.k.r;
            var5_16 = (65535 & var2_5.readShort()) * 10;
            var6_20 = (65535 & var2_5.readShort()) * 10;
            var9_21 = null;
            var10_7 = var4_12;
            v2 = var10_8 = var10_7.g <= 20 ? 20 : 16;
            if (var0.length == var10_8) {
                var4_13 = 0;
            } else {
                var4_13 = var2_5.readShort();
                var9_21 = new int[(var0.length - var10_8 - 2) / 2];
                for (var0_1 = 0; var0_1 < var9_21.length; ++var0_1) {
                    var9_21[var0_1] = (65535 & var2_5.readShort()) * 10;
                }
            }
            if (var9_21 == null) {
                r_0.k.h.a(var3_6, var5_16, var6_20, (List)null);
                break block28;
            }
            var0_2 = (int)(new Date().getTime() - var7_17);
            if (var0_2 <= 0) {
                var0_2 = 1;
            }
            var7_18 = var4_13 * var0_2 / 1000;
            var8_22 = 0;
            var10_8 = -1;
            for (var11_23 = 0; var11_23 < var9_21.length; var11_23 += 2) {
                var12_26 = var11_23 == 0 ? (int)Math.sqrt(Math.pow(var9_21[var11_23] - var5_16, 2.0) + Math.pow(var9_21[var11_23 + 1] - var6_20, 2.0)) : (int)Math.sqrt(Math.pow(var9_21[var11_23] - var9_21[var11_23 - 2], 2.0) + Math.pow(var9_21[var11_23 + 1] - var9_21[var11_23 - 1], 2.0));
                var8_22 += var12_26;
                if (var10_8 >= 0) continue;
                if (var12_26 == var7_18) {
                    var5_16 = var9_21[var11_23];
                    var6_20 = var9_21[var11_23 + 1];
                    var10_8 = var11_23 + 2;
                    continue;
                }
                if (var12_26 > var7_18) {
                    var5_16 += (var9_21[var11_23] - var5_16) * var7_18 / var12_26;
                    var6_20 += (var9_21[var11_23 + 1] - var6_20) * var7_18 / var12_26;
                    var10_8 = var11_23;
                    continue;
                }
                var7_18 -= var12_26;
            }
            if (var10_8 == -1 || var10_8 == var9_21.length) {
                var11_24 = new ArrayList<z_0>();
                var12_27 = new z_0();
                var8_22 = var8_22 * -20 / var4_13;
                var10_9 = var12_27;
                var12_27.a = var8_22;
                var8_22 = var4_13;
                var10_9 = var12_27;
                var12_27.c = var8_22;
                var11_24.add(var12_27);
                r_0.k.h.a(var3_6, var9_21[var9_21.length - 2], var9_21[var9_21.length - 1], var11_24);
                break block28;
            }
            var11_25 = new ArrayList<z_0>();
            for (var12_26 = var10_8; var12_26 < var9_21.length; var12_26 += 2) {
                var7_19 = new z_0();
                var8_22 = var9_21[var12_26];
                var10_10 = var7_19;
                var7_19.a = var8_22;
                var8_22 = var9_21[var12_26 + 1];
                var10_10 = var7_19;
                var7_19.b = var8_22;
                var8_22 = var4_13;
                var10_10 = var7_19;
                var7_19.c = var8_22;
                var11_25.add(var7_19);
            }
            var12_28 = new z_0();
            var8_22 = var0_2 / -50;
            var10_11 = var12_28;
            var12_28.a = var8_22;
            var8_22 = var4_13;
            var10_11 = var12_28;
            var12_28.c = var8_22;
            var11_25.add(var12_28);
            r_0.k.h.a(var3_6, var5_16, var6_20, var11_25);
        }
        try {
            var2_5.close();
            var1_4.close();
            return;
        }
        catch (Exception v3) {
            return;
        }
        catch (Exception v4) {
            try {
                var2_5.close();
                var1_4.close();
                return;
            }
            catch (Exception v5) {
                return;
            }
        }
        catch (Throwable var0_3) {
            try {
                var2_5.close();
                var1_4.close();
            }
            catch (Exception v6) {}
            throw var0_3;
        }
    }

    /*
     * Loose catch block
     */
    public static void D(byte[] object) {
        DataInputStream dataInputStream;
        block30: {
            int n2;
            Object object2;
            int n3;
            Object object3;
            int n4;
            block29: {
                block28: {
                    block27: {
                        object = new ByteArrayInputStream((byte[])object);
                        dataInputStream = new DataInputStream((InputStream)object);
                        n4 = dataInputStream.readInt();
                        object3 = r_0.k.h;
                        h_0 h_02 = (h_0)((i)object3).h.get(n4);
                        if (h_02 == null) break block27;
                        object3 = h_02;
                        if (((h_0)object3).g >= 8192) break block27;
                        object3 = h_02;
                        if ((((h_0)object3).f & 1) != 1) break block28;
                    }
                    try {
                        dataInputStream.close();
                        ((ByteArrayInputStream)object).close();
                        return;
                    }
                    catch (Exception exception) {
                        return;
                    }
                }
                n3 = dataInputStream.readInt();
                if (!l.containsKey(n4) || (Integer)l.get(n4) < n3) break block29;
                try {
                    dataInputStream.close();
                    ((ByteArrayInputStream)object).close();
                    return;
                }
                catch (Exception exception) {
                    return;
                }
            }
            l.put(n4, n3);
            long l2 = dataInputStream.readLong();
            long l3 = l2 + (long)r_0.k.r;
            n3 = (0xFFFF & dataInputStream.readShort()) * 10;
            int n5 = (0xFFFF & dataInputStream.readShort()) * 10;
            byte by2 = dataInputStream.readByte();
            if (by2 == 0) {
                r_0.k.h.a(n4, n3, n5, (List)null);
                break block30;
            }
            short s2 = dataInputStream.readShort();
            int n6 = (int)(new Date().getTime() - l3);
            if (n6 <= 0) {
                n6 = 1;
            }
            n6 = s2 * n6 / 1000;
            int n7 = 0;
            int n8 = 0;
            ArrayList<Object> arrayList = null;
            int n9 = n3;
            int n10 = n5;
            while ((object2 = r_0.k.h.b(n4, n9, n10, by2)) != null) {
                z_0 z_02;
                int n11 = (int)Math.sqrt(Math.pow(object2[0] - n9, 2.0) + Math.pow(object2[1] - n10, 2.0));
                if (arrayList != null) {
                    z_02 = new z_0();
                    n2 = object2[0];
                    object3 = z_02;
                    z_02.a = n2;
                    n2 = object2[1];
                    object3 = z_02;
                    z_02.b = n2;
                    n2 = s2;
                    object3 = z_02;
                    z_02.c = n2;
                    arrayList.add(z_02);
                    if ((n8 += n11) / s2 > 0) break;
                    n9 = object2[0];
                    n10 = object2[1];
                    continue;
                }
                if (n11 == n6) {
                    n3 = object2[0];
                    n5 = object2[1];
                    arrayList = new ArrayList();
                    n7 += n11;
                } else if (n11 > n6) {
                    n3 = (object2[0] - n9) * n6 / n11 + n9;
                    n5 = (object2[1] - n10) * n6 / n11 + n10;
                    arrayList = new ArrayList();
                    z_02 = new z_0();
                    n2 = object2[0];
                    object3 = z_02;
                    z_02.a = n2;
                    n2 = object2[1];
                    object3 = z_02;
                    z_02.b = n2;
                    n2 = s2;
                    object3 = z_02;
                    z_02.c = n2;
                    arrayList.add(z_02);
                    n7 += n6;
                    n8 = n11 - n6;
                } else {
                    n7 += n11;
                    n6 -= n11;
                }
                n9 = object2[0];
                n10 = object2[1];
            }
            if (arrayList == null) {
                if (n7 > 0) {
                    arrayList = new ArrayList<Object>();
                    z_0 z_03 = new z_0();
                    object2 = z_03;
                    n2 = n7 * -20 / s2;
                    object3 = z_03;
                    z_03.a = n2;
                    n2 = s2;
                    object3 = object2;
                    object2.c = n2;
                    arrayList.add(object2);
                    r_0.k.h.a(n4, n9, n10, arrayList);
                } else {
                    r_0.k.h.a(n4, n9, n10, (List)null);
                }
                break block30;
            }
            if (n7 > 0) {
                z_0 z_04 = new z_0();
                object2 = z_04;
                n2 = n7 * -20 / s2;
                object3 = z_04;
                z_04.a = n2;
                n2 = s2;
                object3 = object2;
                object2.c = n2;
                arrayList.add(object2);
            }
            r_0.k.h.a(n4, n3, n5, arrayList);
        }
        try {
            dataInputStream.close();
            ((ByteArrayInputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
            }
            catch (Exception exception) {}
            throw throwable;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void E(byte[] object) {
        object = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream((InputStream)object);
        try {
            int n2 = dataInputStream.readInt();
            int n3 = dataInputStream.readInt();
            int n4 = dataInputStream.readInt();
            r_0.k.h.f(n2, n3, n4);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            ((ByteArrayInputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void F(byte[] object) {
        object = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream((InputStream)object);
        try {
            int n2 = dataInputStream.readInt();
            short s2 = dataInputStream.readShort();
            r_0.k.h.c(n2, (int)s2);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            ((ByteArrayInputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void G(byte[] objectArray) {
        short s2;
        ArrayList<String[]> arrayList;
        Object[] objectArray2;
        Object object;
        Object object2;
        c_0 c_02;
        long l2;
        block15: {
            l2 = new Date().getTime();
            if (l2 - m < 3000L) {
                return;
            }
            if (objectArray.length < 8) {
                return;
            }
            c_02 = new c_0();
            int n2 = 5;
            object2 = c_02;
            c_02.b = n2;
            n2 = 15;
            object2 = c_02;
            c_02.c = n2;
            object = new d_0();
            objectArray2 = new String[]{Trans.b("\u8bf7\u9009\u62e9\u4f20\u9001\u5730\u70b9")};
            object2 = object;
            object.j = objectArray2;
            arrayList = new ArrayList<d_0>();
            arrayList.add((String[])object);
            object2 = c_02;
            object2.g.add(arrayList);
            s2 = 0;
            object = new ByteArrayInputStream((byte[])objectArray);
            arrayList = new DataInputStream((InputStream)object);
            try {
                s2 = ((DataInputStream)((Object)arrayList)).readShort();
            }
            catch (Exception exception) {
                try {
                    ((FilterInputStream)((Object)arrayList)).close();
                    object.close();
                }
                catch (Exception exception2) {}
                break block15;
            }
            catch (Throwable throwable) {
                try {
                    ((FilterInputStream)((Object)arrayList)).close();
                    object.close();
                    throw throwable;
                }
                catch (Exception exception) {}
                throw throwable;
            }
            try {
                ((FilterInputStream)((Object)arrayList)).close();
                object.close();
            }
            catch (Exception exception) {}
        }
        try {
            objectArray = new String((byte[])objectArray, 2, objectArray.length - 2, "GBK").split("\n");
        }
        catch (Exception exception) {
            return;
        }
        int i2 = 0;
        while (true) {
            if (i2 >= objectArray.length) {
                r_0.k.h.a(c_02, (short)0);
                m = l2;
                return;
            }
            object = ((String)objectArray[i2]).split(",");
            int n3 = Integer.parseInt(object[0]);
            String string = object[1];
            object = new d_0();
            int n4 = 264;
            object2 = object;
            object.a = n4;
            objectArray2 = new String[]{string};
            object2 = object;
            object.j = objectArray2;
            objectArray2 = new int[]{s2, n3};
            object2 = object;
            object.d = (int[])objectArray2;
            arrayList = new ArrayList<String[]>();
            arrayList.add((String[])object);
            object2 = c_02;
            object2.g.add(arrayList);
            ++i2;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void H(byte[] object) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            int n2 = dataInputStream.readInt();
            byte by2 = dataInputStream.readByte();
            int n3 = 7;
            short s2 = 0;
            short s3 = 0;
            short s4 = 0;
            if ((by2 & 2) == 2) {
                s2 = dataInputStream.readShort();
                n3 += 2;
            }
            if ((by2 & 4) == 4) {
                s3 = dataInputStream.readShort();
                n3 += 2;
            }
            if ((by2 & 8) == 8) {
                s4 = dataInputStream.readShort();
                n3 += 2;
            }
            short s5 = dataInputStream.readShort();
            object = new byte[((Object)object).length - n3];
            dataInputStream.read((byte[])object);
            object = new String((byte[])object, "GBK");
            r_0.k.h.a(++n, n2, (by2 & 1) == 1, s2, s3, s4, s5, (String)object);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void I(byte[] objectArray) {
        Object object;
        int nArray;
        ArrayList<aa> arrayList;
        short s2;
        short s3;
        short s4;
        short s5;
        short s6;
        int n2;
        int n3;
        int n4;
        int n5;
        short s7;
        int n6;
        short s8;
        short s9;
        HashSet<Integer> hashSet;
        short s10;
        ArrayList<String> arrayList2;
        String string;
        int n8;
        int n9;
        String[] stringArray;
        String[] stringArray2;
        block24: {
            if (objectArray.length < 10) {
                return;
            }
            stringArray2 = null;
            try {
                stringArray2 = new String((byte[])objectArray, "GBK").split("\r\n");
            }
            catch (Exception exception) {}
            ++n;
            objectArray = stringArray2[0].split("\n");
            stringArray = objectArray[0].split(",");
            n9 = Integer.parseInt(stringArray[0]);
            n8 = Integer.parseInt(stringArray[1]);
            string = stringArray[2];
            arrayList2 = new ArrayList<String>();
            if (stringArray.length >= 5) {
                for (int i2 = 3; i2 < stringArray.length; i2 += 2) {
                    s10 = Integer.parseInt(stringArray[i2]);
                    int s92 = Integer.parseInt(stringArray[i2 + 1]);
                    String s82 = r_0.k.h.d(s10);
                    if (s82 != null) {
                        arrayList2.add(s82 + (s92 == 0 ? Trans.b("\u5373\u5c06\u635f\u574f") : Trans.b("\u5df2\u635f\u574f")));
                    }
                    if (s92 <= 0) continue;
                    r_0.k.h.e(s10, -s92);
                }
            }
            hashSet = new HashSet<Integer>();
            for (s10 = 1; s10 < objectArray.length; ++s10) {
                stringArray = ((String)objectArray[s10]).split(",");
                int n7 = Integer.parseInt(stringArray[0]);
                int n10 = Integer.parseInt(stringArray[1]);
                r_0.k.h.m(n7, n10);
                if (n10 != 0) continue;
                hashSet.add(n7);
            }
            objectArray = stringArray2[1].split("\n");
            stringArray = objectArray[0].split(",");
            s10 = Short.parseShort(stringArray[0]);
            s9 = Short.parseShort(stringArray[1]);
            s8 = Short.parseShort(stringArray[2]);
            n6 = Integer.parseInt(stringArray[3]);
            s7 = 0;
            if (stringArray.length > 4) {
                s7 = Short.parseShort(stringArray[4]);
            }
            n5 = -1;
            n4 = 0;
            n3 = 0;
            n2 = 0;
            s6 = 0;
            s5 = 0;
            s4 = 0;
            s3 = 0;
            s2 = 0;
            if (objectArray.length > 1) {
                stringArray = ((String)objectArray[1]).split(",");
                n5 = Integer.parseInt(stringArray[0]);
                n4 = Integer.parseInt(stringArray[1]);
                s6 = Short.parseShort(stringArray[2]);
                s5 = Short.parseShort(stringArray[3]);
                n3 = Integer.parseInt(stringArray[4]);
                n2 = Integer.parseInt(stringArray[5]);
                if (stringArray.length > 6) {
                    s4 = Short.parseShort(stringArray[6]);
                    if (stringArray.length > 7) {
                        s3 = Short.parseShort(stringArray[7]);
                        if (stringArray.length > 8) {
                            s2 = Short.parseShort(stringArray[8]);
                        }
                    }
                }
            }
            arrayList = new ArrayList<aa>();
            if (stringArray2[2].length() <= 5) break block24;
            objectArray = stringArray2[2].split("\n");
            for (int i2 = 0; i2 < objectArray.length; ++i2) {
                aa arrayList4;
                block25: {
                    Object object2;
                    block27: {
                        block26: {
                            stringArray = ((String)objectArray[i2]).split(",");
                            arrayList4 = new aa();
                            nArray = Integer.parseInt(stringArray[0]);
                            object = arrayList4;
                            arrayList4.a = nArray;
                            nArray = Integer.parseInt(stringArray[1]);
                            object = arrayList4;
                            arrayList4.b = nArray;
                            nArray = Integer.parseInt(stringArray[2]);
                            object = arrayList4;
                            arrayList4.c = nArray;
                            nArray = Integer.parseInt(stringArray[3]);
                            object = arrayList4;
                            arrayList4.d = nArray;
                            if (stringArray.length <= 4) break block25;
                            object2 = r_0.k.h;
                            object = ((i)object2).q;
                            if (object == null) {
                                return;
                            }
                            nArray = Integer.parseInt(stringArray[4]);
                            aa aa2 = arrayList4;
                            object2 = aa2;
                            object2 = object;
                            if (aa2.a != ((h_0)object2).e) break block26;
                            object = arrayList4;
                            arrayList4.e = nArray;
                            break block25;
                        }
                        object2 = arrayList4;
                        if (!l.containsKey(((aa)object2).a)) break block27;
                        object2 = arrayList4;
                        if ((Integer)l.get(((aa)object2).a) >= nArray) break block25;
                    }
                    object2 = arrayList4;
                    l.put(((aa)object2).a, nArray);
                }
                arrayList.add(arrayList4);
            }
        }
        ArrayList<Object> arrayList3 = new ArrayList<Object>();
        if (stringArray2.length > 3 && stringArray2[3].length() > 1) {
            objectArray = stringArray2[3].split("\n");
            for (int i3 = 0; i3 < objectArray.length; ++i3) {
                stringArray = ((String)objectArray[i3]).split(",");
                object = new int[stringArray.length + 1];
                for (nArray = 0; nArray < stringArray.length; ++nArray) {
                    object[nArray] = Integer.parseInt(stringArray[nArray]);
                }
                if (hashSet.contains((int)object[0])) {
                    object[((Object)object).length - 1] = true;
                }
                arrayList3.add(object);
            }
        }
        ArrayList<int[]> arrayList4 = new ArrayList<int[]>();
        if (stringArray2.length > 4) {
            objectArray = stringArray2[4].split("\n");
            for (int i4 = 0; i4 < objectArray.length; ++i4) {
                stringArray = ((String)objectArray[i4]).split(",");
                int[] nArray2 = new int[stringArray.length];
                for (int i6 = 0; i6 < nArray2.length; ++i6) {
                    nArray2[i6] = Integer.parseInt(stringArray[i6]);
                }
                arrayList4.add(nArray2);
            }
        }
        r_0.k.h.a(n, n9, n8, string, s10, s9, s8, n6, s7, n5, n4, n3, n2, s6, s4, s3, s2, s5, arrayList, arrayList3, arrayList4, arrayList2);
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void J(byte[] object) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            int n2 = dataInputStream.readInt();
            object = new String((byte[])object, 4, ((Object)object).length - 4, "GBK");
            r_0.k.h.a(n2, (String)object);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Loose catch block
     */
    public static void K(byte[] byArray) {
        int n2;
        int n3;
        DataInputStream dataInputStream;
        ByteArrayInputStream byteArrayInputStream;
        block17: {
            block16: {
                byteArrayInputStream = new ByteArrayInputStream(byArray);
                dataInputStream = new DataInputStream(byteArrayInputStream);
                n3 = dataInputStream.readInt();
                if (byArray.length != 6) break block16;
                short s2 = dataInputStream.readShort();
                r_0.k.h.b(n3, s2);
                try {
                    dataInputStream.close();
                    byteArrayInputStream.close();
                    return;
                }
                catch (Exception exception) {
                    return;
                }
            }
            n2 = dataInputStream.readInt();
            if (byArray.length != 8) break block17;
            r_0.k.h.a(n3, n2, 0, (short)0, (short)0);
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception) {
                return;
            }
        }
        int n4 = dataInputStream.readInt();
        short s3 = dataInputStream.readShort();
        short s4 = 0;
        if (byArray.length >= 16) {
            s4 = dataInputStream.readShort();
        }
        r_0.k.h.a(n3, n2, n4, s3, s4);
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
            }
            catch (Exception exception) {}
            throw throwable;
        }
    }

    public static void L(byte[] byArray) {
        int n2 = 0xFF & byArray[1] | byArray[0] << 8 & 0xFF00;
        byte by2 = 0;
        if (byArray.length > 2) {
            by2 = byArray[2];
        }
        r_0.k.h.k(n2, by2);
    }

    /*
     * Loose catch block
     */
    public static void M(byte[] byArray) {
        short s2;
        DataInputStream dataInputStream;
        ByteArrayInputStream byteArrayInputStream;
        block12: {
            byteArrayInputStream = new ByteArrayInputStream(byArray);
            dataInputStream = new DataInputStream(byteArrayInputStream);
            s2 = dataInputStream.readShort();
            if (byArray.length != 2) break block12;
            az.a();
            az.a(s2);
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception) {
                return;
            }
        }
        int n2 = dataInputStream.readInt();
        int n3 = dataInputStream.readInt();
        int n4 = dataInputStream.readInt();
        r_0.k.h.a(s2, n2, n3, n4);
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
            }
            catch (Exception exception) {}
            throw throwable;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void N(byte[] byArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(byArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            int n2 = dataInputStream.readInt();
            short s2 = dataInputStream.readShort();
            byte by2 = 0;
            if (byArray.length > 6) {
                by2 = dataInputStream.readByte();
            }
            r_0.k.h.a(n2, s2, (int)by2);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void O(byte[] byArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(byArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            int n2 = dataInputStream.readInt();
            int n3 = dataInputStream.readInt();
            byte by2 = 0;
            int n4 = 0;
            if (byArray.length >= 9) {
                by2 = dataInputStream.readByte();
                if (byArray.length >= 10) {
                    n4 = dataInputStream.readByte();
                }
            }
            r_0.k.h.a(n2, n3, (int)by2, n4);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void P(byte[] object) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            int n2 = dataInputStream.readByte();
            int n3 = 1;
            short s2 = 0;
            if ((n2 & 0x20) == 32) {
                s2 = dataInputStream.readShort();
                n2 -= 32;
                n3 += 2;
            }
            if (n2 % 3 == 0) {
                int n4 = dataInputStream.readInt();
                object = new String((byte[])object, n3 += 4, ((Object)object).length - n3, "UTF-8");
                n3 = ((String)object).indexOf("\n");
                String string2 = ((String)object).substring(0, n3);
                object = ((String)object).substring(n3 + 1, ((String)object).length());
                object = ((String)object).replace("\r", "").replace("\n", " ");
                object = ((String)object).replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "_");
                r_0.k.h.t.a(n2, n4, string2, (String)object, s2);
            } else {
                int n5 = 0;
                if (n2 == 7 || n2 == 8) {
                    n5 = dataInputStream.readInt();
                    n3 += 4;
                }
                object = new String((byte[])object, n3, ((Object)object).length - n3, "GBK");
                n3 = ((String)object).indexOf("\n");
                String string3 = ((String)object).substring(0, n3);
                object = ((String)object).substring(n3 + 1, ((String)object).length());
                r_0.k.h.t.a(n2, n5, string3, (String)object, s2);
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void Q(byte[] object) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            int n2 = dataInputStream.readInt();
            int n3 = dataInputStream.readInt();
            object = new String((byte[])object, 8, ((Object)object).length - 8, "UTF-8");
            int n4 = ((String)object).indexOf("\n");
            Object object2 = ((String)object).substring(0, n4);
            object = ((String)object).substring(n4 + 1, ((String)object).length());
            object = ((String)object).replace("\r", "").replace("\n", " ");
            object = ((String)object).replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "_");
            String string = object2;
            object2 = object;
            String string3 = string;
            object = r_0.k.h.t;
            Display.getDefault().syncExec((Runnable)new v((s)object, n2, n3, string3, (String)object2));
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void R(byte[] object) {
        object = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream((InputStream)object);
        try {
            int n2 = dataInputStream.readInt();
            r_0.k.h.n(n2);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            ((ByteArrayInputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void S(byte[] object) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            int n2 = dataInputStream.readInt();
            if (((Object)object).length <= 4) {
                r_0.k.h.a(n2, 0, 0, (String)null);
            } else {
                int n3 = dataInputStream.readInt();
                int n4 = dataInputStream.readInt();
                object = new byte[((Object)object).length - 8];
                dataInputStream.read((byte[])object);
                object = new String((byte[])object, "GBK");
                r_0.k.h.a(n2, n3, n4, (String)object);
            }
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void T(byte[] object) {
        byte by2 = object[0];
        try {
            object = new String((byte[])object, 1, ((byte[])object).length - 1, "GBK");
            as_0.a().a((String)object, by2);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Unable to fully structure code
     * Could not resolve type clashes
     */
    public static void U(byte[] var0) {
        block37: {
            block36: {
                block35: {
                    var1_2 = new ByteArrayInputStream(var0 /* !! */ );
                    var2_3 = new DataInputStream(var1_2);
                    var3_4 = var2_3.readShort();
                    var4_6 = var2_3.readByte();
                    if ((var4_6 & 4) != 4) ** GOTO lbl18
                    var5_7 = r_0.k.h.a();
                    if (var5_7 == null || var5_7.size() <= 0) break block35;
                    try {
                        var2_3.close();
                        var1_2.close();
                        return;
                    }
                    catch (Exception v0) {
                        return;
                    }
                }
                var4_6 -= 4;
lbl18:
                // 2 sources

                var5_8 = var2_3.readInt();
                var6_9 = var2_3.readByte();
                var7_10 = var2_3.readByte();
                if (var0 /* !! */ .length >= 12) break block36;
                r_0.k.h.b();
                try {
                    var2_3.close();
                    var1_2.close();
                    return;
                }
                catch (Exception v1) {
                    return;
                }
            }
            var8_12 = new c_0();
            var17_13 = var5_8;
            var16_26 /* !! */  = var8_12;
            var8_12.a = var17_13;
            var17_13 = var6_9;
            var16_26 /* !! */  = var8_12;
            var8_12.b = var17_13;
            var17_13 = var7_10;
            var16_26 /* !! */  = var8_12;
            var8_12.c = var17_13;
            var0 /* !! */  = (byte[])new String(var0 /* !! */ , 9, var0 /* !! */ .length - 9, "GBK").split("\n");
            var5_8 = -1;
            var6_9 = 0;
            var7_11 = null;
            var9_27 = false;
            for (var10_28 = 0; var10_28 < var0 /* !! */ .length; ++var10_28) {
                var11_29 = new ArrayList<d_0>();
                var12_30 = var0 /* !! */ [var10_28].split("==");
                for (var13_31 = 0; var13_31 < var12_30.length; ++var13_31) {
                    var14_32 = var12_30[var13_31].split("\r");
                    var15_33 = new d_0();
                    var17_13 = Integer.parseInt(var14_32[0]);
                    var16_26 /* !! */  = var15_33;
                    var15_33.a = var17_13;
                    var16_26 /* !! */  = var15_33;
                    if ((var16_26 /* !! */ .a & 65536) > 0) {
                        var5_8 = var10_28;
                        var6_9 = var13_31;
                        var7_11 = var15_33;
                        var16_26 /* !! */  = var15_33;
                        if ((var16_26 /* !! */ .a & 262144) == 0) {
                            var9_27 = true;
                        }
                    }
                    if (!var14_32[1].equals("")) {
                        var16_26 /* !! */  = var14_32[1].split(",");
                        var17_14 = new int[var16_26 /* !! */ .length];
                        for (var18_34 = 0; var18_34 < var17_14.length; ++var18_34) {
                            var17_14[var18_34] = Integer.parseInt(var16_26 /* !! */ [var18_34]);
                        }
                        var16_26 /* !! */  = var15_33;
                        var15_33.d = var17_14;
                    }
                    if (!var14_32[2].equals("")) {
                        var17_15 = Integer.parseInt(var14_32[2]);
                        var16_26 /* !! */  = var15_33;
                        var15_33.c = var17_15;
                    }
                    if (!var14_32[3].equals("")) {
                        var17_16 = Integer.parseInt(var14_32[3]);
                        var16_26 /* !! */  = var15_33;
                        var15_33.b = var17_16;
                    }
                    if (!var14_32[4].equals("")) {
                        var17_17 = Short.parseShort(var14_32[4]);
                        var16_26 /* !! */  = var15_33;
                        var15_33.k = var17_17;
                    }
                    if (!var14_32[5].equals("")) {
                        var16_26 /* !! */  = var14_32[5].split(",");
                        var17_18 = new short[var16_26 /* !! */ .length];
                        for (var18_34 = 0; var18_34 < var17_18.length; ++var18_34) {
                            var17_18[var18_34] = Short.parseShort(var16_26 /* !! */ [var18_34]);
                        }
                        var16_26 /* !! */  = var15_33;
                        var15_33.l = var17_18;
                    }
                    if (!var14_32[6].equals("")) {
                        var17_19 = var14_32[6];
                        var16_26 /* !! */  = var15_33;
                        var15_33.e = var17_19;
                    }
                    if (!var14_32[7].equals("")) {
                        var17_20 = var14_32[7];
                        var16_26 /* !! */  = var15_33;
                        var15_33.f = var17_20;
                    }
                    if (!var14_32[8].equals("")) {
                        var17_21 = var14_32[8];
                        var16_26 /* !! */  = var15_33;
                        var15_33.g = var17_21;
                    }
                    if (!var14_32[9].equals("")) {
                        var17_22 = var14_32[9];
                        var16_26 /* !! */  = var15_33;
                        var15_33.h = var17_22;
                    }
                    if (!var14_32[10].equals("")) {
                        var17_23 = var14_32[10];
                        var16_26 /* !! */  = var15_33;
                        var15_33.i = var17_23;
                    }
                    var16_26 /* !! */  = new String[var14_32.length - 11];
                    for (var17_24 = 11; var17_24 < var14_32.length; ++var17_24) {
                        var16_26 /* !! */ [var17_24 - 11] = var14_32[var17_24];
                    }
                    var17_25 /* !! */  = var16_26 /* !! */ ;
                    var16_26 /* !! */  = var15_33;
                    var15_33.j = var17_25 /* !! */ ;
                    var11_29.add(var15_33);
                }
                var16_26 /* !! */  = var8_12;
                var16_26 /* !! */ .g.add(var11_29);
            }
            if (var4_6 == 2) {
                r_0.k.h.b();
            }
            if (var5_8 >= 0) {
                var17_13 = var5_8;
                var16_26 /* !! */  = var8_12;
                var8_12.d = var17_13;
                var17_13 = var6_9;
                var16_26 /* !! */  = var8_12;
                var8_12.e = var17_13;
            }
            r_0.k.h.a(var8_12, var3_4);
            if (var5_8 < 0 || var7_11 == null || !var9_27) break block37;
            r_0.k.h.a(r_0.k.b);
        }
        try {
            var2_3.close();
            var1_2.close();
            return;
        }
        catch (Exception v2) {
            return;
        }
        catch (Exception v3) {
            try {
                var3_5 = v3;
                v3.printStackTrace();
            }
            catch (Throwable var0_1) {
                try {
                    var2_3.close();
                    var1_2.close();
                }
                catch (Exception v4) {}
                throw var0_1;
            }
            try {
                var2_3.close();
                var1_2.close();
                return;
            }
            catch (Exception v5) {
                return;
            }
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void V(byte[] byArray) {
        ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(byArray);
        DataInputStream dataInputStream = new DataInputStream(byteArrayInputStream);
        try {
            int n2;
            int n3;
            int n4 = dataInputStream.readByte();
            short s2 = dataInputStream.readShort();
            l_0 l_02 = new l_0();
            int n5 = n4;
            Object object = l_02;
            l_02.d = n5;
            n5 = dataInputStream.readShort();
            object = l_02;
            l_02.e = n5;
            n5 = dataInputStream.readShort();
            object = l_02;
            l_02.f = n5;
            n5 = dataInputStream.readShort();
            object = l_02;
            l_02.g = n5;
            n5 = dataInputStream.readShort();
            object = l_02;
            l_02.h = n5;
            int n6 = 15;
            Object object2 = new ArrayList();
            while ((n3 = dataInputStream.readInt()) != 0) {
                n6 += 49;
                k_0 k_02 = new k_0();
                n2 = n3;
                object = k_02;
                k_02.a = n2;
                n2 = dataInputStream.readShort();
                object = k_02;
                k_02.c = (short)n2;
                n2 = dataInputStream.read();
                object = k_02;
                k_02.b = n2;
                n2 = dataInputStream.readShort();
                object = k_02;
                k_02.e = n2;
                n2 = dataInputStream.readShort();
                object = k_02;
                k_02.f = n2;
                n2 = dataInputStream.readShort();
                object = k_02;
                k_02.g = n2;
                n2 = dataInputStream.readShort();
                object = k_02;
                k_02.h = n2;
                n2 = dataInputStream.readInt();
                object = k_02;
                k_02.i = n2;
                n2 = dataInputStream.readInt();
                object = k_02;
                k_02.j = n2;
                n2 = dataInputStream.readShort();
                object = k_02;
                k_02.k = n2;
                n2 = dataInputStream.readShort();
                object = k_02;
                k_02.l = n2;
                n2 = dataInputStream.readShort();
                object = k_02;
                k_02.m = n2;
                n2 = dataInputStream.readShort();
                object = k_02;
                k_02.n = n2;
                n2 = dataInputStream.readShort();
                object = k_02;
                k_02.o = n2;
                n2 = dataInputStream.readInt();
                object = k_02;
                k_02.p = n2;
                n2 = dataInputStream.readInt();
                object = k_02;
                k_02.q = n2;
                n2 = dataInputStream.readInt();
                object = k_02;
                k_02.r = n2;
                n2 = dataInputStream.readInt();
                object = k_02;
                k_02.s = n2;
                ((ArrayList)object2).add(k_02);
            }
            Object object3 = object2;
            Object object4 = l_02;
            l_02.m = object3;
            if (n4 != 7) {
                int n7;
                short s3 = dataInputStream.readShort();
                object4 = l_02;
                l_02.i = s3;
                s3 = dataInputStream.readShort();
                object4 = l_02;
                l_02.j = s3;
                s3 = dataInputStream.readShort();
                object4 = l_02;
                l_02.k = s3;
                s3 = dataInputStream.readShort();
                object4 = l_02;
                l_02.l = s3;
                n6 += 12;
                object3 = new ArrayList();
                while ((n7 = dataInputStream.readInt()) != 0) {
                    n6 += 49;
                    object2 = new k_0();
                    n2 = n7;
                    object4 = object2;
                    ((k_0)object2).a = n2;
                    n2 = dataInputStream.readShort();
                    object4 = object2;
                    ((k_0)object2).c = (short)n2;
                    n2 = dataInputStream.read();
                    object4 = object2;
                    ((k_0)object2).b = n2;
                    n2 = dataInputStream.readShort();
                    object4 = object2;
                    ((k_0)object2).e = n2;
                    n2 = dataInputStream.readShort();
                    object4 = object2;
                    ((k_0)object2).f = n2;
                    n2 = dataInputStream.readShort();
                    object4 = object2;
                    ((k_0)object2).g = n2;
                    n2 = dataInputStream.readShort();
                    object4 = object2;
                    ((k_0)object2).h = n2;
                    n2 = dataInputStream.readInt();
                    object4 = object2;
                    ((k_0)object2).i = n2;
                    n2 = dataInputStream.readInt();
                    object4 = object2;
                    ((k_0)object2).j = n2;
                    n2 = dataInputStream.readShort();
                    object4 = object2;
                    ((k_0)object2).k = n2;
                    n2 = dataInputStream.readShort();
                    object4 = object2;
                    ((k_0)object2).l = n2;
                    n2 = dataInputStream.readShort();
                    object4 = object2;
                    ((k_0)object2).m = n2;
                    n2 = dataInputStream.readShort();
                    object4 = object2;
                    ((k_0)object2).n = n2;
                    n2 = dataInputStream.readShort();
                    object4 = object2;
                    ((k_0)object2).o = n2;
                    n2 = dataInputStream.readInt();
                    object4 = object2;
                    ((k_0)object2).p = n2;
                    n2 = dataInputStream.readInt();
                    object4 = object2;
                    ((k_0)object2).q = n2;
                    n2 = dataInputStream.readInt();
                    object4 = object2;
                    ((k_0)object2).r = n2;
                    n2 = dataInputStream.readInt();
                    object4 = object2;
                    ((k_0)object2).s = n2;
                    ((ArrayList)object3).add(object2);
                }
                object4 = l_02;
                l_02.n = object3;
            }
            object3 = new byte[byArray.length - n6];
            dataInputStream.read((byte[])object3);
            object2 = new String((byte[])object3, "GBK").split(",");
            object3 = object2[0];
            object4 = l_02;
            l_02.a = object3;
            object3 = object2[1];
            object4 = l_02;
            l_02.b = object3;
            int n8 = 0;
            while (true) {
                object4 = l_02;
                if (n8 >= object4.m.size()) break;
                object4 = l_02;
                String string = object2[n8 + 2];
                object4 = (k_0)object4.m.get(n8);
                ((k_0)object4.m.get(n8)).d = string;
                ++n8;
            }
            if (n4 != 7) {
                object4 = l_02;
                n8 = object4.m.size() + 3;
                object3 = object2[n8 - 1];
                object4 = l_02;
                l_02.c = object3;
                n4 = 0;
                while (true) {
                    object4 = l_02;
                    if (n4 >= object4.n.size()) break;
                    object4 = l_02;
                    String string = object2[n8 + n4];
                    object4 = (k_0)object4.n.get(n4);
                    ((k_0)object4.n.get(n4)).d = string;
                    ++n4;
                }
            }
            r_0.k.h.a(l_02, s2);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                byteArrayInputStream.close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            byteArrayInputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void W(byte[] object) {
        object = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream((InputStream)object);
        try {
            byte by2 = dataInputStream.readByte();
            short s2 = dataInputStream.readShort();
            r_0.k.h.c((int)by2, s2);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            ((ByteArrayInputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void a(int n2) {
        r_0 r_02 = k;
        r_02.c.writeAndFlush((Object)new byte[]{17, (byte)n2});
    }

    /*
     * WARNING - void declaration
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void a(int n2, int n3, int[] object, String string) {
        void var3_31;
        block79: {
            block80: {
                Object object2;
                block82: {
                    int n4;
                    block85: {
                        block86: {
                            block84: {
                                block83: {
                                    block81: {
                                        if (n3 == 0) {
                                            r_0 r_02 = k;
                                            r_02.c.writeAndFlush((Object)new byte[]{7});
                                            return;
                                        }
                                        if (n3 == 1) {
                                            try {
                                                ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
                                                DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
                                                dataOutputStream.write(4);
                                                dataOutputStream.writeShort(object[0]);
                                                dataOutputStream.write(var3_31.getBytes("GBK"));
                                                dataOutputStream.close();
                                                byte[] byArray = byteArrayOutputStream.toByteArray();
                                                byteArrayOutputStream.close();
                                                r_0 r_03 = k;
                                                r_03.c.writeAndFlush((Object)byArray);
                                                return;
                                            }
                                            catch (Exception exception) {
                                                return;
                                            }
                                        }
                                        if (n3 == 2) {
                                            try {
                                                ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
                                                DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
                                                if (object[0] > 0) {
                                                    dataOutputStream.write(6);
                                                    dataOutputStream.writeInt(object[0]);
                                                    dataOutputStream.close();
                                                } else {
                                                    dataOutputStream.write(8);
                                                }
                                                byte[] byArray = byteArrayOutputStream.toByteArray();
                                                byteArrayOutputStream.close();
                                                r_0 r_04 = k;
                                                r_04.c.writeAndFlush((Object)byArray);
                                                return;
                                            }
                                            catch (Exception exception) {
                                                return;
                                            }
                                        }
                                        if (n3 == 3) return;
                                        if (n3 != 11) break block79;
                                        if (object[0] > 1000) break block80;
                                        n4 = object[1];
                                        n3 = object[0];
                                        object2 = r_0.k.h;
                                        if (n3 != 0) break block81;
                                        ((i)object2).o = (((i)object2).o & 0xFFFFFFFE) + n4;
                                        break block82;
                                    }
                                    if (n3 != 1) break block83;
                                    ((i)object2).o = (((i)object2).o & 0xFFFFFFFD) + (n4 << 1);
                                    break block82;
                                }
                                if (n3 != 2) break block84;
                                ((i)object2).o = (((i)object2).o & 0xFFFFFFFB) + (n4 << 2);
                                break block82;
                            }
                            if (n3 != 3) break block85;
                            ((i)object2).o &= 0xFFFFFFE7;
                            if (n4 != 1) break block86;
                            ((i)object2).o += 8;
                            break block82;
                        }
                        if (n4 == 2) {
                            ((i)object2).o += 16;
                            break block82;
                        } else if (n4 == 3) {
                            ((i)object2).o += 24;
                        }
                        break block82;
                    }
                    if (n3 == 4) {
                        ((i)object2).o = (((i)object2).o & 0xFFFFFFDF) + (n4 << 5);
                    } else if (n3 == 5) {
                        ((i)object2).p = n4 == 1;
                    } else if (n3 == 6) {
                        ((i)object2).o = (((i)object2).o & 0xFFFFFFBF) + (n4 << 6);
                    } else if (n3 == 7) {
                        ((i)object2).o = (((i)object2).o & 0xFFFFFF7F) + (n4 << 7);
                    } else if (n3 == 8) {
                        ((i)object2).o = (((i)object2).o & 0xFFFFFEFF) + (n4 << 8);
                    } else if (n3 == 9) {
                        ((i)object2).o = (((i)object2).o & 0xFFFFFDFF) + (n4 << 9);
                    } else if (n3 == 13) {
                        ((i)object2).o = (((i)object2).o & 0xFFFFDFFF) + (n4 << 13);
                    } else if (n3 == 10) {
                        ((i)object2).o = (((i)object2).o & 0xFFFFFBFF) + (n4 << 10);
                    } else if (n3 == 14) {
                        ((i)object2).o = (((i)object2).o & 0xFFFFBFFF) + (n4 << 14);
                    } else if (n3 == 11) {
                        ((i)object2).o = (((i)object2).o & 0xFFFFF7FF) + (n4 << 11);
                    } else if (n3 == 12) {
                        ((i)object2).o = (((i)object2).o & 0xFFFFEFFF) + (n4 << 12);
                    } else if (n3 == 15) {
                        ((i)object2).o = (((i)object2).o & 0xFFFF7FFF) + (n4 << 15);
                    } else if (n3 == 16) {
                        ((i)object2).o = (((i)object2).o & 0xFFFEFFFF) + (n4 << 16);
                    } else if (n3 == 17) {
                        ((i)object2).o = (((i)object2).o & 0xFFFDFFFF) + n4 * 131072;
                    } else if (n3 == 18) {
                        ((i)object2).o = (((i)object2).o & 0xFFFBFFFF) + n4 * 262144;
                    }
                }
                Object object3 = new File("config/public.ini");
                int n5 = (int)((File)object3).length();
                byte[] byArray = new byte[n5];
                try {
                    object3 = new FileInputStream((File)object3);
                    ((InputStream)object3).read(byArray);
                    ((InputStream)object3).close();
                    object3 = new String(byArray, "GBK");
                    int n6 = ((String)object3).indexOf("turnSpeakType=");
                    object3 = n6 != -1 ? ((String)object3).substring(0, n6 + 14) + ((i)object2).o + ((String)object3).substring(((String)object3).indexOf("\r\n", n6 + 14), ((String)object3).length()) : (String)object3 + "turnSpeakType=" + ((i)object2).o + "\r\n";
                    int n7 = ((String)object3).indexOf("useSpeak=");
                    object3 = n7 != -1 ? ((String)object3).substring(0, n7 + 9) + (((i)object2).p ? "true" : "false") + ((String)object3).substring(((String)object3).indexOf("\r\n", n7 + 9), ((String)object3).length()) : (String)object3 + "useSpeak=" + (((i)object2).p ? "true" : "false") + "\r\n";
                    object2 = new FileOutputStream("config/public.ini");
                    ((FileOutputStream)object2).write(((String)object3).getBytes("GBK"));
                    ((FileOutputStream)object2).close();
                    return;
                }
                catch (Exception exception) {
                    return;
                }
            }
            if (object[0] != 1001) return;
            r_0 r_05 = k;
            r_05.c.writeAndFlush((Object)new byte[]{3});
            r_0.k.h.z = 0;
            r_0.k.h.A.cancel();
            r_0.k.h.A = null;
            r_0.k.h.y();
            r_0.k.h.x();
            r_0.k.h.u.clear();
            r_0.k.h.v = 0L;
            r_0.k.h.w = 0L;
            r_0.k.h.x = 0L;
            r_0.k.h.y = 0L;
            az.a().c(1);
            try {
                r_0.k.b.a(false);
                return;
            }
            catch (Exception exception) {
                return;
            }
        }
        if (n3 == 12) {
            void var2_28 = var3_31;
            n3 = object[0];
            s s2 = r_0.k.h.t;
            if (n3 <= 0) return;
            if (n3 > 12) {
                return;
            }
            s2.n.put(n3, var2_28);
            s2.a();
            return;
        }
        if (n3 == 13) {
            r_0.c(n2, object[0]);
            return;
        }
        if (n3 == 14) {
            r_0 r_06 = k;
            r_06.c.writeAndFlush((Object)new byte[]{32, (byte)object[0]});
            return;
        }
        if (n3 == 15) {
            r_0.a((short)object[0], 0, 0, object[1]);
            return;
        }
        if (n3 == 16) {
            if (object[0] % 2 == 0) {
                int n8 = object[1];
                n3 = object[0] / 2;
                s s3 = r_0.k.h.t;
                s3.h.put(n3, n8);
                s3.a();
                return;
            }
            int n9 = object[1];
            n3 = object[0] / 2;
            s s4 = r_0.k.h.t;
            s4.i.put(n3, n9);
            s4.a();
            return;
        }
        if (n3 == 17) {
            try {
                ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
                DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
                dataOutputStream.write(18);
                dataOutputStream.write(0);
                dataOutputStream.writeInt(object[0]);
                dataOutputStream.writeInt(object[1]);
                if (var3_31 != null && !var3_31.equals("")) {
                    dataOutputStream.write(var3_31.getBytes("UTF-8"));
                }
                dataOutputStream.close();
                byte[] byArray = byteArrayOutputStream.toByteArray();
                byteArrayOutputStream.close();
                r_0 r_07 = k;
                r_07.c.writeAndFlush((Object)byArray);
                return;
            }
            catch (Exception exception) {
                return;
            }
        }
        if (n3 == 18) {
            if (object[0] == 1) {
                if (object[1] == 0) {
                    r_0.k.h.a(object[2]);
                    return;
                }
                if (object[1] == 1) {
                    r_0.k.h.b(object[2]);
                    return;
                }
                if (object[1] == 2) {
                    r_0.k.h.a(object[2], object[3]);
                    return;
                }
                if (object[1] != 3 && object[1] != 4) {
                    if (object[1] != 5) return;
                    r_0.k.h.b(object[2], object[3]);
                    return;
                }
                r_0.k.h.a(object[2], object[1] - 3, object[3]);
                return;
            }
            if (object[0] == 2) {
                r_0.k.h.w = 0L;
            } else if (object[0] == 3) {
                r_0.k.h.x = 0L;
            } else if (object[0] == 4) {
                r_0.k.h.y = 0L;
            }
            try {
                ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
                DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
                dataOutputStream.write(37);
                dataOutputStream.write(5);
                dataOutputStream.writeInt(object[0] * 3 - 5);
                dataOutputStream.close();
                byte[] byArray = byteArrayOutputStream.toByteArray();
                byteArrayOutputStream.close();
                r_0 r_08 = k;
                r_08.c.writeAndFlush((Object)byArray);
                return;
            }
            catch (Exception exception) {
                return;
            }
        }
        if (n3 == 19) {
            try {
                ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
                DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
                dataOutputStream.write(37);
                if (object != null && ((int[])object).length > 0) {
                    dataOutputStream.write(object[0]);
                    for (n2 = 1; n2 < ((int[])object).length; ++n2) {
                        dataOutputStream.writeInt(object[n2]);
                    }
                }
                if (var3_31 != null) {
                    dataOutputStream.write(var3_31.getBytes("UTF-8"));
                }
                dataOutputStream.close();
                byte[] byArray = byteArrayOutputStream.toByteArray();
                byteArrayOutputStream.close();
                r_0 r_09 = k;
                r_09.c.writeAndFlush((Object)byArray);
                return;
            }
            catch (Exception exception) {
                return;
            }
        }
        if (n3 <= 20) return;
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(34);
            dataOutputStream.writeInt(n2);
            dataOutputStream.write(n3);
            if (object != null && ((int[])object).length > 0) {
                for (n2 = 0; n2 < ((int[])object).length; ++n2) {
                    dataOutputStream.writeInt(object[n2]);
                }
            }
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            r_0 r_010 = k;
            r_010.c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {}
    }

    public static void a(int n2, int n3, int[] nArray) {
        r_0.a(n2, n3, nArray, null);
    }

    public static void b(int n2, int n3, int[] nArray) {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(35);
            dataOutputStream.writeInt(n2);
            dataOutputStream.write(n3);
            if (nArray != null && nArray.length > 0) {
                for (n2 = 0; n2 < nArray.length; ++n2) {
                    dataOutputStream.writeInt(nArray[n2]);
                }
            }
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            r_0 r_02 = k;
            r_02.c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void a(int n2, int n3, int n4) {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(19);
            dataOutputStream.write(n2);
            dataOutputStream.writeInt(n3);
            dataOutputStream.writeInt(n4);
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            r_0 r_02 = k;
            r_02.c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void a(int n2, int n3, int n4, int n5) {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(9);
            if (n2 == 1) {
                dataOutputStream.write(n3);
                dataOutputStream.writeShort(n4);
                dataOutputStream.writeInt(n5);
            } else if (n2 == 2) {
                dataOutputStream.write(n3 + 12);
                dataOutputStream.writeShort(n4);
            } else {
                dataOutputStream.write(n3 + 32);
                dataOutputStream.write(n5);
            }
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            r_0 r_02 = k;
            r_02.c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void b(int n2, int n3, int n4) {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(18);
            dataOutputStream.write(n2);
            dataOutputStream.writeInt(n3);
            if (n2 > 0) {
                dataOutputStream.write(n4);
            } else {
                dataOutputStream.writeInt(n4);
            }
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            r_0 r_02 = k;
            r_02.c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void a(int n2, int n3) {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(20);
            dataOutputStream.write(n2);
            dataOutputStream.writeInt(n3);
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            r_0 r_02 = k;
            r_02.c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void a(long l2, int n2, int n3, Object[] objectArray, int n4, int n5, int n6) {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(11);
            dataOutputStream.writeInt(n4);
            dataOutputStream.writeInt(n5);
            dataOutputStream.writeLong(l2);
            dataOutputStream.writeInt(n2);
            dataOutputStream.writeInt(n3);
            if (n6 > 0) {
                dataOutputStream.writeShort((short)n6);
                if (objectArray != null) {
                    for (int i2 = 0; i2 < (objectArray.length >= 6 ? 6 : objectArray.length); ++i2) {
                        z_0 z_02;
                        z_0 z_03 = z_02 = (z_0)objectArray[i2];
                        dataOutputStream.writeShort((short)(z_03.a / 10));
                        z_03 = z_02;
                        dataOutputStream.writeShort((short)(z_03.b / 10));
                    }
                }
            }
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            r_0 r_02 = k;
            r_02.c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void a(long l2, int n2, int n3, int n4, int n5, int n6, int n7) {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream(1024);
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(12);
            dataOutputStream.writeInt(n5);
            dataOutputStream.writeInt(n6);
            dataOutputStream.writeLong(l2);
            dataOutputStream.writeInt(n2);
            dataOutputStream.writeInt(n3);
            dataOutputStream.write(n4);
            if (n4 > 0) {
                dataOutputStream.writeShort((short)n7);
            }
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            r_0 r_02 = k;
            r_02.c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void a(short s2, int n2, int n3, int n4, boolean bl2) {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(15);
            dataOutputStream.writeLong(new Date().getTime());
            dataOutputStream.writeShort(s2);
            dataOutputStream.write(n2);
            if (n4 != 0) {
                dataOutputStream.writeInt(n4);
            } else {
                dataOutputStream.write(n3);
            }
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            if (!bl2) {
                r_0 r_02 = k;
                r_02.c.write((Object)byArray);
                return;
            }
            r_0 r_03 = k;
            r_03.c.writeAndFlush((Object)byArray);
        }
        catch (Exception exception) {}
    }

    public static void a(short s2, int n2, int n3, int n4) {
        r_0.a(s2, n2, n3, n4, true);
    }

    public static void a(short s2) {
        try {
            Object object = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream((OutputStream)object);
            dataOutputStream.write(16);
            dataOutputStream.writeShort(s2);
            dataOutputStream.close();
            byte[] byArray = ((ByteArrayOutputStream)object).toByteArray();
            ((ByteArrayOutputStream)object).close();
            object = k;
            ((r_0)object).c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void a(int n2, String object) {
        long l2 = new Date().getTime();
        if (n2 == 0 && l2 - o < 3000L || n2 != 0 && l2 - o < 2000L) {
            as_0 as_02 = as_0.a();
            if (as_02 != null) {
                as_02.a(Trans.b("\u63d0\u4ea4\u592a\u5feb\u4e86\uff0c\u6d88\u606f\u53d1\u9001\u5931\u8d25\u3002"), 9);
            }
            return;
        }
        o = l2;
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(25);
            dataOutputStream.write(n2);
            dataOutputStream.write(((String)object).getBytes("UTF-8"));
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            object = k;
            ((r_0)object).c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void b(int n2, String object) {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(26);
            dataOutputStream.writeInt(n2);
            dataOutputStream.write(((String)object).getBytes("UTF-8"));
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            object = k;
            ((r_0)object).c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void b(int n2) {
        try {
            Object object = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream((OutputStream)object);
            dataOutputStream.write(28);
            dataOutputStream.writeInt(n2);
            dataOutputStream.close();
            byte[] byArray = ((ByteArrayOutputStream)object).toByteArray();
            ((ByteArrayOutputStream)object).close();
            object = k;
            ((r_0)object).c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void b(int n2, int n3) {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(29);
            dataOutputStream.writeInt(n2);
            dataOutputStream.write(n3);
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            r_0 r_02 = k;
            r_02.c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void b() {
        r_0 r_02 = k;
        r_02.c.writeAndFlush((Object)new byte[]{29});
    }

    public static void c() {
        if (++p > 2520) {
            p = 1;
        }
        r_0 r_02 = k;
        r_02.c.writeAndFlush((Object)new byte[]{29, 0, 0, 0, 0, (byte)p, (byte)(p >> 8)});
    }

    public static void d() {
        if (q++ % 2 == 0) {
            r_0 r_02 = k;
            r_02.c.writeAndFlush((Object)new byte[]{29, 0, 0, 0, 0, -3});
            return;
        }
        r_0 r_03 = k;
        r_03.c.writeAndFlush((Object)new byte[]{29, 0, 0, 0, 0, -4});
    }

    public static void e() {
        r_0 r_02 = k;
        r_02.c.writeAndFlush((Object)new byte[]{29, 0, 0, 0, 0, -1});
    }

    public static void f() {
        r_0 r_02 = k;
        r_02.c.writeAndFlush((Object)new byte[]{29, 0, 0, 0, 0, -2});
    }

    public static void c(int n2, int n3) {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(30);
            dataOutputStream.writeInt(n2);
            dataOutputStream.writeInt(n3);
            dataOutputStream.close();
            byte[] byArray = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            r_0 r_02 = k;
            r_02.c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void c(int n2) {
        try {
            Object object = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream((OutputStream)object);
            dataOutputStream.write(22);
            dataOutputStream.writeInt(n2);
            dataOutputStream.close();
            byte[] byArray = ((ByteArrayOutputStream)object).toByteArray();
            ((ByteArrayOutputStream)object).close();
            object = k;
            ((r_0)object).c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void d(int n2) {
        try {
            Object object = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream((OutputStream)object);
            dataOutputStream.write(23);
            if (n2 >= 0) {
                dataOutputStream.write(n2);
            }
            dataOutputStream.close();
            byte[] byArray = ((ByteArrayOutputStream)object).toByteArray();
            ((ByteArrayOutputStream)object).close();
            object = k;
            ((r_0)object).c.writeAndFlush((Object)byArray);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void g() {
        r_0 r_02 = k;
        r_02.c.writeAndFlush((Object)new byte[]{40});
    }

    public static void h() {
        try {
            Object object = new ByteArrayOutputStream();
            Object object2 = new DataOutputStream((OutputStream)object);
            ((DataOutputStream)object2).write(42);
            ((DataOutputStream)object2).writeLong(new Date().getTime());
            ((FilterOutputStream)object2).close();
            object2 = ((ByteArrayOutputStream)object).toByteArray();
            ((ByteArrayOutputStream)object).close();
            object = k;
            ((r_0)object).c.writeAndFlush(object2);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public static void X(byte[] object) {
        object = new ByteArrayInputStream((byte[])object);
        DataInputStream dataInputStream = new DataInputStream((InputStream)object);
        try {
            long l2 = dataInputStream.readLong();
            l2 = new Date().getTime() - l2;
            r_0.k.h.e.a(Trans.e(l2 + "\u6beb\u79d2"), 9);
        }
        catch (Exception exception) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                return;
            }
            catch (Exception exception2) {
                return;
            }
        }
        catch (Throwable throwable) {
            try {
                dataInputStream.close();
                ((ByteArrayInputStream)object).close();
                throw throwable;
            }
            catch (Exception exception) {}
            throw throwable;
        }
        try {
            dataInputStream.close();
            ((ByteArrayInputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void i() {
        r_0 r_02 = k;
        r_02.c.writeAndFlush((Object)new byte[]{44});
    }

    public r_0(Win win, i i2, byte by2, String string, byte[] byArray, boolean bl2, boolean bl3) {
        this.b = win;
        this.h = i2;
        this.s = by2;
        this.f = string;
        this.g = byArray;
        this.t = bl3 ? 2 : (bl2 ? 1 : 0);
    }

    public r_0(Win win, Shell shell, String string) {
        this.b = win;
        this.i = shell;
        this.f = string;
        this.j = 0;
    }

    public r_0(Win win, Shell shell, String string, byte[] byArray) {
        this.b = win;
        this.i = shell;
        this.f = string;
        this.g = byArray;
        this.j = 1;
    }

    public r_0(Win win, Shell shell, String string, byte by2) {
        this.b = win;
        this.i = shell;
        this.f = string;
        this.j = 2;
    }

    public final void j() {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream(1024);
            Object object = new DataOutputStream(byteArrayOutputStream);
            if (this.s == 0) {
                ((DataOutputStream)object).write(1);
            } else {
                ((DataOutputStream)object).write(2);
            }
            ((FilterOutputStream)object).write(game.a.g());
            ((DataOutputStream)object).writeInt((al_0.a[0] << 20) + 1025024 + al_0.a[2]);
            long l2 = new Date().getTime();
            ((DataOutputStream)object).writeLong(l2);
            ((DataOutputStream)object).write(this.t);
            if (this.s == 0) {
                ((FilterOutputStream)object).write(this.f.getBytes());
                ((DataOutputStream)object).write(10);
            }
            if (this.g.length > 20) {
                ((DataOutputStream)object).write(this.g, 0, 20);
            } else {
                ((FilterOutputStream)object).write(this.g);
            }
            ((FilterOutputStream)object).close();
            object = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            this.c.writeAndFlush(object);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public final void k() {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            Object object = new DataOutputStream(byteArrayOutputStream);
            ((DataOutputStream)object).write(0);
            ((DataOutputStream)object).write(0);
            ((FilterOutputStream)object).write(this.f.getBytes());
            ((FilterOutputStream)object).close();
            object = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            this.c.writeAndFlush(object);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void Y(byte[] object) {
        r_0 r_02 = k;
        byte by2 = object[0];
        object = r_02;
        byte by3 = by2;
        Shell shell = object.i;
        object = (Object)r_02.b;
        Display.getDefault().syncExec((Runnable)new dn_0((Win)((Object)object), by3, shell));
    }

    public static void Z(byte[] object) {
        r_0 r_02 = k;
        byte by2 = object[0];
        object = r_02;
        byte by3 = by2;
        Shell shell = object.i;
        object = (Object)r_02.b;
        Display.getDefault().syncExec((Runnable)new ec((Win)((Object)object), by3, shell));
    }

    public final void l() {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            Object object = new DataOutputStream(byteArrayOutputStream);
            ((DataOutputStream)object).write(10);
            ((DataOutputStream)object).write(0);
            ((FilterOutputStream)object).write(this.f.getBytes());
            ((FilterOutputStream)object).close();
            object = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            this.c.writeAndFlush(object);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public final void m() {
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            Object object = new DataOutputStream(byteArrayOutputStream);
            ((DataOutputStream)object).write(10);
            ((DataOutputStream)object).write(2);
            ((FilterOutputStream)object).write(this.f.getBytes());
            ((DataOutputStream)object).write(10);
            ((FilterOutputStream)object).write(this.g);
            ((FilterOutputStream)object).close();
            object = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            this.c.writeAndFlush(object);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public static void aa(byte[] object) {
        File file;
        if (object[0] == 0 && (file = new File("user/" + new String((byte[])object, 1, ((byte[])object).length - 1))).exists()) {
            file.delete();
        }
        r_0 r_02 = k;
        byte by2 = object[0];
        object = r_02;
        byte by3 = by2;
        Shell shell = object.i;
        object = (Object)r_02.b;
        Display.getDefault().syncExec((Runnable)new cd((Win)((Object)object), by3, shell));
    }

    public static void ab(byte[] object) {
        block11: {
            Shell shell;
            byte by2;
            block13: {
                block12: {
                    byte by3;
                    block10: {
                        by3 = object[0];
                        object = k;
                        if (by3 == 3) {
                            File file = new File("user/" + object.f);
                            if (file.exists()) {
                                file.delete();
                            }
                            object.b.a(Trans.b("\u4fee\u6539\u6210\u529f,\u9000\u51fa\u6e38\u620f"));
                            return;
                        }
                        if (by3 != 2) break block10;
                        byte by4 = by3;
                        Shell shell2 = object.i;
                        object = (Object)object.b;
                        r_0 r_02 = k;
                        if (r_02 != null) {
                            r_0 r_03 = r_02;
                            if (r_03.f != null) {
                                r_03 = r_02;
                                if (!r_03.f.equals("")) {
                                    Display.getDefault().syncExec((Runnable)new cr((Win)((Object)object), by4, shell2, r_02));
                                    return;
                                }
                            }
                        }
                        break block11;
                    }
                    by2 = by3;
                    shell = object.i;
                    object = (Object)object.b;
                    r_0 r_04 = k;
                    if (r_04 == null) break block12;
                    r_0 r_05 = r_04;
                    if (r_05.f == null) break block12;
                    r_05 = r_04;
                    if (!r_05.f.equals("")) break block13;
                }
                return;
            }
            Display.getDefault().syncExec((Runnable)new cb_0((Win)((Object)object), by2, shell));
        }
    }

    static {
        p = 0;
        q = 0;
    }
}

