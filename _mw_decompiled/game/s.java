/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Display
 *  org.eclipse.swt.widgets.List
 *  org.eclipse.swt.widgets.Shell
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.Trans;
import game.ah_0;
import game.al_0;
import game.as_0;
import game.az;
import game.h_0;
import game.i;
import game.r;
import game.r_0;
import game.t;
import game.u;
import game.w;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.FilterOutputStream;
import java.io.InputStream;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.Date;
import java.util.HashMap;
import java.util.Iterator;
import java.util.LinkedHashMap;
import java.util.LinkedList;
import java.util.ListIterator;
import java.util.Map;
import java.util.zip.DeflaterOutputStream;
import java.util.zip.GZIPInputStream;
import java.util.zip.GZIPOutputStream;
import org.eclipse.swt.widgets.Display;
import org.eclipse.swt.widgets.List;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

public final class s {
    private static byte[] p = new byte[]{57, 18, 113, 5, 34, 27, 63, 72};
    private static byte[] q = new byte[]{57, 18, 113, 5, 34, 27, 63, 72};
    public static LinkedHashMap a = new LinkedHashMap();
    private az r;
    as_0 b;
    private i s;
    List c = null;
    List d = null;
    Text e = null;
    Text f = null;
    private int t;
    private int u = 0;
    int g;
    HashMap h = new HashMap();
    HashMap i = new HashMap();
    private HashMap v = new HashMap();
    private HashMap w = new HashMap();
    private HashMap x = new HashMap();
    LinkedList j = new LinkedList();
    HashMap k = new HashMap();
    HashMap l = new HashMap();
    HashMap m = new HashMap();
    private ArrayList y = new ArrayList();
    private ArrayList z = new ArrayList();
    private int A = -1;
    private int B = -1;
    private int C;
    HashMap n = new HashMap();
    boolean o = true;
    private ArrayList D = new ArrayList();
    private int E = -1;
    private LinkedHashMap F = null;

    public s(i i2, boolean bl2) {
        this.r = az.a();
        this.b = as_0.a();
        this.s = i2;
        this.o = bl2;
        a.clear();
        a.put(Trans.b("\u4e16\u754c"), 0);
        a.put(Trans.b("\u5730\u56fe"), 1);
        a.put(Trans.b("\u9644\u8fd1"), 2);
        a.put(Trans.b("\u5e2e\u6d3e"), 3);
        a.put(Trans.b("\u961f\u4f0d"), 4);
        if ((i2.o & 0x80000) != 0) {
            a.put(Trans.b("\u56fd\u9645"), 5);
        }
        a.put(Trans.b("\u79c1\u6709"), 6);
    }

    public final void a(int n2) {
        int n3;
        Object[] objectArray;
        Object object;
        if (n2 == this.t) {
            return;
        }
        game.s.q[0] = (byte)(p[0] ^ (byte)n2);
        game.s.q[4] = (byte)(p[4] ^ (byte)(n2 >> 8));
        this.t = n2;
        this.g = 0;
        this.h.clear();
        this.i.clear();
        this.v.clear();
        this.w.clear();
        this.x.clear();
        this.j.clear();
        this.k.clear();
        this.l.clear();
        this.m.clear();
        this.y.clear();
        this.z.clear();
        this.D.clear();
        this.A = -1;
        this.B = -1;
        this.E = -1;
        this.n.clear();
        String[] stringArray = null;
        Object object2 = new File("users/" + n2 + ".gz");
        if (((File)object2).exists()) {
            try {
                int n4;
                int n5 = (int)((File)object2).length();
                byte[] byArray = new byte[n5];
                object2 = new FileInputStream((File)object2);
                ((FileInputStream)object2).read(byArray);
                ((FileInputStream)object2).close();
                for (int i2 = 0; i2 < n5; i2 += 8) {
                    int n6 = i2;
                    byArray[n6] = (byte)(byArray[n6] ^ q[i2 >> 3 & 7]);
                }
                ByteArrayInputStream byteArrayInputStream = new ByteArrayInputStream(byArray);
                object = new GZIPInputStream(byteArrayInputStream);
                object2 = new byte[524288];
                objectArray = new byte[1024];
                n3 = 0;
                while ((n4 = ((GZIPInputStream)object).read((byte[])objectArray, 0, 1024)) != -1) {
                    System.arraycopy(objectArray, 0, object2, n3, n4);
                    n3 += n4;
                }
                ((GZIPInputStream)object).close();
                byteArrayInputStream.close();
                stringArray = new String((byte[])object2, 0, n3).split("\r\n\r\n");
            }
            catch (Exception exception) {}
        }
        if (stringArray != null && stringArray[0].length() > 2) {
            objectArray = stringArray[0].split("\r\n");
            for (n3 = 0; n3 < objectArray.length; ++n3) {
                String[] stringArray2 = objectArray[n3].split(",");
                int n7 = Integer.parseInt(stringArray2[0]);
                int n8 = Integer.parseInt(stringArray2[1]);
                int n9 = Integer.parseInt(stringArray2[2]);
                this.h.put(n7, n8);
                this.i.put(n7, n9);
            }
        }
        if (!this.h.containsKey(0)) {
            this.h.put(0, 1);
        }
        if (!this.h.containsKey(1)) {
            this.h.put(1, 1);
        }
        if (stringArray != null && stringArray[1].length() > 2) {
            objectArray = stringArray[1].split("\r\n");
            for (n3 = 0; n3 < objectArray.length; ++n3) {
                int n10 = objectArray[n3].indexOf(",");
                int n11 = Integer.parseInt(objectArray[n3].substring(0, n10));
                object = objectArray[n3].substring(n10 + 1, objectArray[n3].length());
                this.n.put(n11, object);
            }
        }
        if (stringArray != null && stringArray[2].length() > 2) {
            objectArray = stringArray[2].split("\r\n");
            for (n3 = 0; n3 < objectArray.length; ++n3) {
                String[] stringArray3 = objectArray[n3].split(",");
                int n12 = Integer.parseInt(stringArray3[0]);
                this.j.add(n12);
                this.k.put(n12, stringArray3[1]);
            }
        }
        if (this.j.size() > 0) {
            this.C = (Integer)this.j.peekFirst();
        }
        if (stringArray != null && stringArray[3].length() > 2) {
            objectArray = stringArray[3].split("\r\n");
            for (n3 = 0; n3 < objectArray.length; ++n3) {
                String[] stringArray4 = objectArray[n3].split(",");
                int n13 = Integer.parseInt(stringArray4[0]);
                object = stringArray4[1];
                this.l.put(n13, object);
            }
        }
    }

    /*
     * WARNING - void declaration
     */
    public final synchronized void a() {
        StringBuilder stringBuilder = new StringBuilder(512);
        Object object2 = a.values().iterator();
        while (object2.hasNext()) {
            int n2 = (Integer)object2.next();
            stringBuilder.append(n2);
            if (this.h.containsKey(n2)) {
                stringBuilder.append(",").append(this.h.get(n2));
            } else {
                stringBuilder.append(",0");
            }
            if (this.i.containsKey(n2)) {
                stringBuilder.append(",").append(this.i.get(n2));
            } else {
                stringBuilder.append(",0");
            }
            stringBuilder.append("\r\n");
        }
        if (this.n.size() == 0) {
            stringBuilder.append("\r\n0\r\n");
        } else {
            for (Map.Entry i2 : this.n.entrySet()) {
                int n3 = (Integer)i2.getKey();
                String object3 = (String)i2.getValue();
                stringBuilder.append("\r\n").append(n3).append(",").append(object3);
            }
            stringBuilder.append("\r\n");
        }
        if (this.j.size() == 0) {
            stringBuilder.append("\r\n0\r\n");
        } else {
            object2 = this.j.iterator();
            while (object2.hasNext()) {
                int n4 = (Integer)object2.next();
                String string = this.k.containsKey(n4) ? (String)this.k.get(n4) : "" + n4;
                stringBuilder.append("\r\n").append(n4).append(",").append(string);
            }
            stringBuilder.append("\r\n");
        }
        if (this.l.size() == 0) {
            stringBuilder.append("\r\n0");
        } else {
            for (Map.Entry entry : this.l.entrySet()) {
                int n5 = (Integer)entry.getKey();
                String string = (String)entry.getValue();
                stringBuilder.append("\r\n").append(n5).append(",").append(string);
            }
        }
        byte[] byArray = stringBuilder.toString().getBytes();
        try {
            void var4_19;
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            object2 = new GZIPOutputStream(byteArrayOutputStream);
            ((FilterOutputStream)object2).write(byArray);
            ((GZIPOutputStream)object2).finish();
            ((DeflaterOutputStream)object2).close();
            byArray = byteArrayOutputStream.toByteArray();
            boolean bl2 = false;
            while (var4_19 < byArray.length) {
                void v0 = var4_19;
                byArray[v0] = (byte)(byArray[v0] ^ q[var4_19 >> 3 & 7]);
                var4_19 += 8;
            }
            FileOutputStream fileOutputStream = new FileOutputStream("users/" + this.t + ".gz");
            fileOutputStream.write(byArray);
            fileOutputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public final void a(boolean bl2) {
        this.o = bl2;
        Object object = new File("config/public.ini");
        int n2 = (int)((File)object).length();
        byte[] byArray = new byte[n2];
        try {
            object = new FileInputStream((File)object);
            ((InputStream)object).read(byArray);
            ((InputStream)object).close();
            object = new String(byArray);
            int n3 = ((String)object).indexOf("closeAfterSendMsg=");
            object = n3 != -1 ? ((String)object).substring(0, n3 + 18) + (bl2 ? "true" : "false") + ((String)object).substring(((String)object).indexOf("\r\n", n3 + 18), ((String)object).length()) : (String)object + "closeAfterSendMsg=" + (bl2 ? "true" : "false") + "\r\n";
            FileOutputStream fileOutputStream = new FileOutputStream("config/public.ini");
            fileOutputStream.write(((String)object).getBytes());
            fileOutputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public final void b() {
        int n2 = -1;
        String string = "";
        boolean bl2 = false;
        for (Map.Entry entry : a.entrySet()) {
            String string2 = (String)entry.getKey();
            int n3 = (Integer)entry.getValue();
            if (n3 == this.g && n2 != -1) {
                this.g = n2;
                this.b.a(string + Trans.b("\u9891\u9053"), 9);
                bl2 = true;
                break;
            }
            n2 = n3;
            string = string2;
        }
        if (!bl2) {
            this.g = n2;
            this.b.a(string + Trans.b("\u9891\u9053"), 9);
        }
        if ((this.s.o & 0x4000) == 0) {
            this.A = -1;
        }
    }

    public final void c() {
        int n2 = -1;
        String string = "";
        Iterator iterator = a.entrySet().iterator();
        while (iterator.hasNext()) {
            Map.Entry entry = iterator.next();
            String string2 = (String)entry.getKey();
            int n3 = (Integer)entry.getValue();
            if (n2 == -1) {
                n2 = n3;
                string = string2;
            }
            if (n3 != this.g) continue;
            if (iterator.hasNext()) {
                Map.Entry entry2 = iterator.next();
                string = (String)entry2.getKey();
                n2 = (Integer)entry2.getValue();
            }
            this.g = n2;
            this.b.a(string + Trans.b("\u9891\u9053"), 9);
            break;
        }
        if ((this.s.o & 0x4000) == 0) {
            this.A = -1;
        }
    }

    public final void b(int n2) {
        String string = (String)this.n.get(n2);
        if (string.startsWith("/0")) {
            this.s.B();
            string = string.substring(2, string.length()).trim();
            if (!string.equals("")) {
                r_0.a(4, string);
                return;
            }
        } else if (string.startsWith("/1")) {
            this.s.A();
            string = string.substring(2, string.length()).trim();
            if (!string.equals("")) {
                r_0.a(4, string);
                return;
            }
        } else if (string.startsWith("/2")) {
            r_0.b(0);
            string = string.substring(2, string.length()).trim();
            if (!string.equals("")) {
                r_0.a(4, string);
                return;
            }
        } else {
            if (string.startsWith("/3")) {
                this.s.m(1);
                return;
            }
            if (string.startsWith("/4")) {
                this.s.m(2);
                return;
            }
            if (string.startsWith("/5")) {
                this.s.m(3);
                return;
            }
            if (string.startsWith("/6")) {
                r_0.c();
                return;
            }
            if (string.startsWith("/7")) {
                r_0.e();
                return;
            }
            if (string.startsWith("/8")) {
                r_0.f();
                return;
            }
            if (string.startsWith("/9")) {
                r_0.d();
                return;
            }
            if (this.g < 2 || this.g > 4 || !this.n.containsKey(n2)) {
                return;
            }
            r_0.a(this.g, string);
        }
    }

    public final ArrayList d() {
        if (this.l == null || this.l.size() == 0) {
            return null;
        }
        ArrayList<String> arrayList = new ArrayList<String>();
        for (Map.Entry entry : this.l.entrySet()) {
            int n2 = (Integer)entry.getKey();
            String object = (String)entry.getValue();
            arrayList.add(object + "(" + n2 + ")");
        }
        return arrayList;
    }

    private ArrayList y() {
        if (this.j == null || this.j.size() == 0) {
            return null;
        }
        ArrayList<String> arrayList = new ArrayList<String>();
        int n2 = 0;
        ListIterator listIterator = this.j.listIterator();
        while (listIterator.hasNext()) {
            int n3 = (Integer)listIterator.next();
            String string = this.k.containsKey(n3) ? (String)this.k.get(n3) : "" + n3;
            string = string;
            if (this.m.containsKey(n3)) {
                r r2 = (r)((ArrayList)this.m.get(n3)).get(((ArrayList)this.m.get(n3)).size() - 1);
                string = string + " " + r2.e;
            }
            arrayList.add(string);
            if (++n2 != 100) continue;
        }
        return arrayList;
    }

    public final synchronized void c(int n2) {
        if (this.c != null) {
            this.c.remove(n2);
            this.j.remove(n2);
            this.a();
        }
    }

    public final void a(int n2, int n3, String string, String string2, short s2) {
        Display.getDefault().syncExec((Runnable)new t(this, n2, n3, string, string2, s2));
    }

    public final synchronized void b(int n2, int n3, String string, String string2, short s2) {
        Object object;
        String string3;
        if (this.v().containsKey(n3)) {
            return;
        }
        long l2 = new Date().getTime();
        if (s2 > 0) {
            az.a(s2);
        }
        r r2 = new r();
        int n4 = n2;
        Object object2 = r2;
        r2.b = n4;
        n4 = n3;
        object2 = r2;
        r2.a = n4;
        String string4 = string;
        object2 = r2;
        r2.d = string4;
        string4 = string2;
        object2 = r2;
        r2.e = string4;
        long l3 = l2;
        object2 = r2;
        r2.c = l3;
        if (!this.v.containsKey(n2 / 3)) {
            this.v.put(n2 / 3, new ArrayList());
        }
        ((ArrayList)this.v.get(n2 / 3)).add(r2);
        if (n2 % 3 > 0) {
            if (!this.w.containsKey(n2 / 3)) {
                this.w.put(n2 / 3, new ArrayList());
            }
            ((ArrayList)this.w.get(n2 / 3)).add(r2);
            if (n2 % 3 == 2) {
                if (!this.x.containsKey(n2 / 3)) {
                    this.x.put(n2 / 3, new ArrayList());
                }
                ((ArrayList)this.x.get(n2 / 3)).add(r2);
            }
        }
        if (!this.h.containsKey(n2 / 3) || (Integer)this.h.get(n2 / 3) == 0 || (Integer)this.h.get(n2 / 3) == 1 && n2 % 3 > 0 || (Integer)this.h.get(n2 / 3) == 2 && n2 % 3 == 2) {
            string3 = n2 <= 2 ? "" : game.s.e(n2);
            if (n2 % 3 == 0) {
                string3 = string3 + string;
            } else if (n2 % 3 == 1) {
                string3 = string3 + Trans.b("\u7cfb\u7edf");
                if (string != null && !string.equals("")) {
                    string3 = string3 + ";" + string;
                }
            } else {
                string3 = string3 + Trans.b("\u5e7f\u64ad");
                if (string != null && !string.equals("")) {
                    string3 = string3 + ";" + string;
                }
            }
            string3 = string3 + ";" + string2;
            object2 = this.s;
            object = (h_0)((i)object2).h.get(n3);
            if (object != null && (n2 == 6 || n2 >= 12 && n2 <= 14)) {
                string3 = "lzs0lzs" + al_0.b("LOCAL_MSG") + "lzs1lzs" + string3;
                if ((this.s.o & 0x800) == 0) {
                    object2 = object;
                    ah_0 ah_02 = ((h_0)object2).c;
                    object2 = ah_02;
                    object2 = object;
                    object2 = ((h_0)object2).c;
                    this.b.a(0, string3, n2 % 3, ah_02.a, ((ah_0)object2).b);
                } else {
                    object2 = object;
                    ah_0 ah_03 = ((h_0)object2).c;
                    object2 = ah_03;
                    object2 = object;
                    object2 = ((h_0)object2).c;
                    this.b.a(1, string3, n2 % 3, ah_03.a, ((ah_0)object2).b);
                }
            } else if ((this.s.o & 0x800) == 0) {
                this.b.a(string3, n2 % 3);
            } else {
                this.b.a(1, string3, n2 % 3);
            }
        }
        if (!this.i.containsKey(n2 / 3) || (Integer)this.i.get(n2 / 3) == 0 || (Integer)this.i.get(n2 / 3) == 1 && n2 % 3 > 0 || (Integer)this.i.get(n2 / 3) == 2 && n2 % 3 == 2) {
            this.y.add(r2);
        }
        if (this.u == 1 && this.g == n2 / 3 && this.c != null && this.e != null) {
            if (n2 % 3 == 0) {
                string3 = string + "(" + n3 + ") ";
            } else if (n2 % 3 == 1) {
                string3 = Trans.b("\u7cfb\u7edf");
                if (string != null && !string.equals("")) {
                    string3 = string3 + "(" + string + ")";
                }
                string3 = string3 + " ";
            } else {
                string3 = Trans.b("\u5e7f\u64ad");
                if (string != null && !string.equals("")) {
                    string3 = string3 + "(" + string + ")";
                }
                string3 = string3 + " ";
            }
            object = Calendar.getInstance();
            ((Calendar)object).setTimeInMillis(l2);
            String string5 = string3 + ((Calendar)object).get(1) + "/" + (((Calendar)object).get(2) + 1) + "/" + ((Calendar)object).get(5) + " " + ((Calendar)object).get(11) + ":" + ((Calendar)object).get(12) + ":" + ((Calendar)object).get(13) + "\r\n" + string2;
            Display.getDefault().syncExec((Runnable)new u(this, n2, string5));
        }
    }

    public final synchronized void a(int n2, int n3, String string, String string2) {
        if (this.v().containsKey(n2)) {
            return;
        }
        if (this.l.containsKey(n2)) {
            return;
        }
        long l2 = new Date().getTime();
        r r2 = new r();
        int n4 = n2;
        r r3 = r2;
        r2.b = n4;
        n4 = n3;
        r3 = r2;
        r2.a = n4;
        String string3 = string;
        r3 = r2;
        r2.d = string3;
        string3 = string2;
        r3 = r2;
        r2.e = string3;
        long l3 = l2;
        r3 = r2;
        r2.c = l3;
        this.z.add(r2);
        az.a(al_0.b("PRIVATE_MSG"));
        if ((this.s.o & 0x800) == 0) {
            this.b.a(Trans.e("\u79c1\u804a" + string + ":") + string2, 0);
        } else {
            this.b.a(1, Trans.e("\u79c1\u804a" + string + ":") + string2, 0);
        }
        this.k.put(n3, string);
        if (n3 > 0) {
            if (!this.m.containsKey(n2)) {
                this.m.put(n2, new ArrayList());
            }
            ((ArrayList)this.m.get(n2)).add(r2);
        }
        if (this.u != 2 || this.c == null) {
            this.j.remove((Object)n2);
            this.j.addFirst(n2);
            this.a();
            return;
        }
        Display.getDefault().syncExec((Runnable)new w(this, n2, n3, string, l2, string2));
    }

    public final synchronized void a(String object) {
        long l2 = new Date().getTime();
        r r2 = new r();
        String string = object;
        object = r2;
        r2.e = string;
        long l3 = l2;
        object = r2;
        r2.c = l3;
        this.D.add(r2);
    }

    public final synchronized void a(List object, List object2, Text text) {
        this.c = object;
        this.d = object2;
        this.e = text;
        this.u = 1;
        object = object2.getFocusIndex() == 0 ? (ArrayList)this.v.get(this.g) : (object2.getFocusIndex() == 1 ? (ArrayList)this.w.get(this.g) : (ArrayList)this.x.get(this.g));
        if (object == null) {
            text.setText("");
            return;
        }
        object2 = new StringBuilder();
        int n2 = ((ArrayList)object).size() > 1000 ? ((ArrayList)object).size() - 1000 : 0;
        for (int i2 = n2; i2 < ((ArrayList)object).size(); ++i2) {
            if (i2 > n2) {
                ((StringBuilder)object2).append("\r\n");
            }
            r r2 = (r)((ArrayList)object).get(i2);
            if (r2.b % 3 == 0) {
                r r3 = (r)((ArrayList)object).get(i2);
                r2 = r3;
                r2 = (r)((ArrayList)object).get(i2);
                ((StringBuilder)object2).append(r3.d).append("(").append(r2.a).append(") ");
            } else {
                r2 = (r)((ArrayList)object).get(i2);
                if (r2.b % 3 == 1) {
                    ((StringBuilder)object2).append(Trans.b("\u7cfb\u7edf"));
                    r2 = (r)((ArrayList)object).get(i2);
                    if (r2.d != null) {
                        r2 = (r)((ArrayList)object).get(i2);
                        if (!r2.d.equals("")) {
                            r2 = (r)((ArrayList)object).get(i2);
                            ((StringBuilder)object2).append("(").append(r2.d).append(")");
                        }
                    }
                    ((StringBuilder)object2).append(" ");
                } else {
                    ((StringBuilder)object2).append(Trans.b("\u5e7f\u64ad"));
                    r2 = (r)((ArrayList)object).get(i2);
                    if (r2.d != null) {
                        r2 = (r)((ArrayList)object).get(i2);
                        if (!r2.d.equals("")) {
                            r2 = (r)((ArrayList)object).get(i2);
                            ((StringBuilder)object2).append("(").append(r2.d).append(")");
                        }
                    }
                    ((StringBuilder)object2).append(" ");
                }
            }
            Calendar calendar = Calendar.getInstance();
            r2 = (r)((ArrayList)object).get(i2);
            calendar.setTimeInMillis(r2.c);
            r2 = (r)((ArrayList)object).get(i2);
            ((StringBuilder)object2).append(calendar.get(1)).append("/").append(calendar.get(2) + 1).append("/").append(calendar.get(5)).append(" ").append(calendar.get(11)).append(":").append(calendar.get(12)).append(":").append(calendar.get(13)).append("\r\n").append(r2.e);
        }
        text.setText(((StringBuilder)object2).toString());
    }

    public final synchronized void a(List list, Text text, Text text2, int n2, Shell shell) {
        this.a(list, text, text2, n2, shell, 0);
    }

    public final synchronized void a(List object, Text text, Text object2, int n2, Shell object3, int n3) {
        this.c = object;
        this.e = text;
        this.f = object2;
        this.u = 2;
        if (n2 == -1) {
            if (this.j.size() == 0) {
                if (n3 <= 0) {
                    object3.setText(Trans.b("\u597d\u53cb\u804a\u5929"));
                    return;
                }
                text.setText("");
                object2.setText(n3 + "(" + n3 + ")");
                object3.setText(n3 + "(" + n3 + ")" + Trans.b(" - \u804a\u5929"));
                return;
            }
            ArrayList arrayList = this.y();
            for (int i2 = 0; i2 < arrayList.size(); ++i2) {
                object.add((String)arrayList.get(i2));
            }
            if (n3 <= 0) {
                if (!this.k.containsKey(this.j.get(0))) {
                    object3.setText(Trans.b("\u597d\u53cb\u804a\u5929"));
                    return;
                }
            } else if (!this.k.containsKey(n3)) {
                text.setText("");
                object2.setText(n3 + "(" + n3 + ")");
                object3.setText(n3 + "(" + n3 + ")" + Trans.b(" - \u804a\u5929"));
                return;
            }
            if (n3 <= 0) {
                n2 = 0;
                object.select(0);
            }
        }
        int n4 = n3 <= 0 ? (Integer)this.j.get(n2) : n3;
        String string = this.k.containsKey(n4) ? (String)this.k.get(n4) : "" + n4;
        object2.setText(string + "(" + n4 + ")");
        object3.setText(string + "(" + n4 + ")" + Trans.b(" - \u804a\u5929"));
        if (!this.m.containsKey(n4)) {
            text.setText("");
            return;
        }
        object = (ArrayList)this.m.get(n4);
        object2 = new StringBuilder();
        for (n2 = 0; n2 < ((ArrayList)object).size(); ++n2) {
            if (n2 > 0) {
                ((StringBuilder)object2).append("\r\n");
            }
            r r2 = (r)((ArrayList)object).get(n2);
            r r3 = r2;
            r3 = (r)((ArrayList)object).get(n2);
            ((StringBuilder)object2).append(r2.d).append("(").append(r3.a).append(") ");
            object3 = Calendar.getInstance();
            r3 = (r)((ArrayList)object).get(n2);
            ((Calendar)object3).setTimeInMillis(r3.c);
            r3 = (r)((ArrayList)object).get(n2);
            ((StringBuilder)object2).append(((Calendar)object3).get(1)).append("/").append(((Calendar)object3).get(2) + 1).append("/").append(((Calendar)object3).get(5)).append(" ").append(((Calendar)object3).get(11)).append(":").append(((Calendar)object3).get(12)).append(":").append(((Calendar)object3).get(13)).append("\r\n").append(r3.e);
        }
        text.setText(((StringBuilder)object2).toString());
    }

    public final synchronized void a(List list, Text text, Text object, Shell shell) {
        this.c = list;
        this.e = text;
        this.f = object;
        this.u = 2;
        if (this.j == null || this.j.size() == 0) {
            return;
        }
        int n2 = 0;
        Object object2 = "";
        Object object3 = this.j.listIterator();
        while (object3.hasNext()) {
            n2 = (Integer)object3.next();
            object2 = this.k.containsKey(n2) ? (String)this.k.get(n2) : "" + n2;
            object2 = (String)object2 + "(" + n2 + ")";
            if (object.getText().equals(object2)) continue;
        }
        if (n2 == 0) {
            return;
        }
        object.setText((String)object2);
        shell.setText((String)object2 + Trans.b(" - \u804a\u5929"));
        if (!this.m.containsKey(n2)) {
            text.setText("");
            return;
        }
        ArrayList arrayList = (ArrayList)this.m.get(n2);
        object = new StringBuilder();
        for (int i2 = 0; i2 < arrayList.size(); ++i2) {
            if (i2 > 0) {
                ((StringBuilder)object).append("\r\n");
            }
            r r2 = (r)arrayList.get(i2);
            object3 = r2;
            object3 = (r)arrayList.get(i2);
            ((StringBuilder)object).append(r2.d).append("(").append(((r)object3).a).append(") ");
            object2 = Calendar.getInstance();
            object3 = (r)arrayList.get(i2);
            ((Calendar)object2).setTimeInMillis(((r)object3).c);
            object3 = (r)arrayList.get(i2);
            ((StringBuilder)object).append(((Calendar)object2).get(1)).append("/").append(((Calendar)object2).get(2) + 1).append("/").append(((Calendar)object2).get(5)).append(" ").append(((Calendar)object2).get(11)).append(":").append(((Calendar)object2).get(12)).append(":").append(((Calendar)object2).get(13)).append("\r\n").append(((r)object3).e);
        }
        text.setText(((StringBuilder)object).toString());
    }

    public final synchronized void b(List list, Text text, Text object, Shell object2) {
        CharSequence charSequence;
        this.c = list;
        this.e = text;
        this.f = object;
        this.u = 2;
        if (this.j == null || this.j.size() == 0) {
            return;
        }
        int n2 = 0;
        String string = "";
        ListIterator listIterator = this.j.listIterator();
        while (listIterator.hasNext()) {
            int n3 = (Integer)listIterator.next();
            charSequence = this.k.containsKey(n3) ? (String)this.k.get(n3) : "" + n3;
            charSequence = (String)charSequence + "(" + n3 + ")";
            if (object.getText().equals(charSequence)) break;
            n2 = n3;
            string = charSequence;
        }
        if (n2 == 0) {
            return;
        }
        object.setText(string);
        object2.setText(string + Trans.b(" - \u804a\u5929"));
        if (!this.m.containsKey(n2)) {
            text.setText("");
            return;
        }
        ArrayList arrayList = (ArrayList)this.m.get(n2);
        charSequence = new StringBuilder();
        for (n2 = 0; n2 < arrayList.size(); ++n2) {
            if (n2 > 0) {
                ((StringBuilder)charSequence).append("\r\n");
            }
            r r2 = (r)arrayList.get(n2);
            object2 = r2;
            object2 = (r)arrayList.get(n2);
            ((StringBuilder)charSequence).append(r2.d).append("(").append(object2.a).append(") ");
            object = Calendar.getInstance();
            object2 = (r)arrayList.get(n2);
            ((Calendar)object).setTimeInMillis(object2.c);
            object2 = (r)arrayList.get(n2);
            ((StringBuilder)charSequence).append(((Calendar)object).get(1)).append("/").append(((Calendar)object).get(2) + 1).append("/").append(((Calendar)object).get(5)).append(" ").append(((Calendar)object).get(11)).append(":").append(((Calendar)object).get(12)).append(":").append(((Calendar)object).get(13)).append("\r\n").append(object2.e);
        }
        text.setText(((StringBuilder)charSequence).toString());
    }

    public final synchronized void c(List list, Text text, Text object, Shell object2) {
        CharSequence charSequence;
        this.c = list;
        this.e = text;
        this.f = object;
        this.u = 2;
        if (this.j == null || this.j.size() == 0) {
            return;
        }
        int n2 = 0;
        String string = "";
        ListIterator listIterator = this.j.listIterator();
        while (listIterator.hasNext()) {
            int n3 = (Integer)listIterator.next();
            charSequence = this.k.containsKey(n3) ? (String)this.k.get(n3) : "" + n3;
            charSequence = (String)charSequence + "(" + n3 + ")";
            if (n2 == 0) {
                n2 = n3;
                string = charSequence;
            }
            if (!object.getText().equals(charSequence)) continue;
            if (!listIterator.hasNext()) {
                return;
            }
            n2 = (Integer)listIterator.next();
            string = this.k.containsKey(n2) ? (String)this.k.get(n2) : "" + n2;
            string = string + "(" + n2 + ")";
            break;
        }
        if (n2 == 0) {
            return;
        }
        object.setText(string);
        object2.setText(string + Trans.b(" - \u804a\u5929"));
        if (!this.m.containsKey(n2)) {
            text.setText("");
            return;
        }
        ArrayList arrayList = (ArrayList)this.m.get(n2);
        charSequence = new StringBuilder();
        for (n2 = 0; n2 < arrayList.size(); ++n2) {
            if (n2 > 0) {
                ((StringBuilder)charSequence).append("\r\n");
            }
            r r2 = (r)arrayList.get(n2);
            object2 = r2;
            object2 = (r)arrayList.get(n2);
            ((StringBuilder)charSequence).append(r2.d).append("(").append(object2.a).append(") ");
            object = Calendar.getInstance();
            object2 = (r)arrayList.get(n2);
            ((Calendar)object).setTimeInMillis(object2.c);
            object2 = (r)arrayList.get(n2);
            ((StringBuilder)charSequence).append(((Calendar)object).get(1)).append("/").append(((Calendar)object).get(2) + 1).append("/").append(((Calendar)object).get(5)).append(" ").append(((Calendar)object).get(11)).append(":").append(((Calendar)object).get(12)).append(":").append(((Calendar)object).get(13)).append("\r\n").append(object2.e);
        }
        text.setText(((StringBuilder)charSequence).toString());
    }

    public final synchronized void d(List object, Text text, Text object2, Shell shell) {
        this.c = object;
        this.e = text;
        this.f = object2;
        this.u = 2;
        if (this.j == null || this.j.size() == 0) {
            return;
        }
        object = (Integer)this.j.peekLast();
        if (object == null) {
            return;
        }
        int n2 = (Integer)object;
        if (n2 == 0) {
            return;
        }
        Object object3 = this.k.containsKey(n2) ? (String)this.k.get(n2) : "" + n2;
        object3 = (String)object3 + "(" + n2 + ")";
        object2.setText((String)object3);
        shell.setText((String)object3 + Trans.b(" - \u804a\u5929"));
        if (!this.m.containsKey(n2)) {
            text.setText("");
            return;
        }
        ArrayList arrayList = (ArrayList)this.m.get(n2);
        object2 = new StringBuilder();
        for (int i2 = 0; i2 < arrayList.size(); ++i2) {
            if (i2 > 0) {
                ((StringBuilder)object2).append("\r\n");
            }
            r r2 = (r)arrayList.get(i2);
            r r3 = r2;
            r3 = (r)arrayList.get(i2);
            ((StringBuilder)object2).append(r2.d).append("(").append(r3.a).append(") ");
            object3 = Calendar.getInstance();
            r3 = (r)arrayList.get(i2);
            ((Calendar)object3).setTimeInMillis(r3.c);
            r3 = (r)arrayList.get(i2);
            ((StringBuilder)object2).append(((Calendar)object3).get(1)).append("/").append(((Calendar)object3).get(2) + 1).append("/").append(((Calendar)object3).get(5)).append(" ").append(((Calendar)object3).get(11)).append(":").append(((Calendar)object3).get(12)).append(":").append(((Calendar)object3).get(13)).append("\r\n").append(r3.e);
        }
        text.setText(((StringBuilder)object2).toString());
    }

    public final synchronized void e(List object, Text text, Text object2, Shell shell) {
        this.c = object;
        this.e = text;
        this.f = object2;
        this.u = 2;
        if (this.j == null || this.j.size() == 0) {
            return;
        }
        object = (Integer)this.j.peekFirst();
        if (object == null) {
            return;
        }
        int n2 = (Integer)object;
        if (n2 == 0) {
            return;
        }
        Object object3 = this.k.containsKey(n2) ? (String)this.k.get(n2) : "" + n2;
        object3 = (String)object3 + "(" + n2 + ")";
        object2.setText((String)object3);
        shell.setText((String)object3 + Trans.b(" - \u804a\u5929"));
        if (!this.m.containsKey(n2)) {
            text.setText("");
            return;
        }
        ArrayList arrayList = (ArrayList)this.m.get(n2);
        object2 = new StringBuilder();
        for (int i2 = 0; i2 < arrayList.size(); ++i2) {
            if (i2 > 0) {
                ((StringBuilder)object2).append("\r\n");
            }
            r r2 = (r)arrayList.get(i2);
            r r3 = r2;
            r3 = (r)arrayList.get(i2);
            ((StringBuilder)object2).append(r2.d).append("(").append(r3.a).append(") ");
            object3 = Calendar.getInstance();
            r3 = (r)arrayList.get(i2);
            ((Calendar)object3).setTimeInMillis(r3.c);
            r3 = (r)arrayList.get(i2);
            ((StringBuilder)object2).append(((Calendar)object3).get(1)).append("/").append(((Calendar)object3).get(2) + 1).append("/").append(((Calendar)object3).get(5)).append(" ").append(((Calendar)object3).get(11)).append(":").append(((Calendar)object3).get(12)).append(":").append(((Calendar)object3).get(13)).append("\r\n").append(r3.e);
        }
        text.setText(((StringBuilder)object2).toString());
    }

    public final synchronized void e() {
        this.c = null;
        this.d = null;
        this.e = null;
        this.f = null;
        this.u = 0;
    }

    public final synchronized void d(int n2) {
        if (!this.k.containsKey(n2)) {
            this.k.put(n2, "" + n2);
        }
        if (this.u == 2 && this.c != null) {
            this.j.remove((Object)n2);
            this.j.addFirst(n2);
            n2 = 0;
            ListIterator listIterator = this.j.listIterator();
            while (listIterator.hasNext()) {
                int n3 = (Integer)listIterator.next();
                String string = this.k.containsKey(n3) ? (String)this.k.get(n3) : "" + n3;
                string = string;
                if (this.m.containsKey(n3)) {
                    r r2 = (r)((ArrayList)this.m.get(n3)).get(((ArrayList)this.m.get(n3)).size() - 1);
                    string = string + " " + r2.e;
                }
                this.c.add(string);
                if (++n2 != 100) continue;
            }
            this.c.select(0);
        }
    }

    public final void f() {
        ArrayList arrayList = (this.s.o & 0x4000) == 16384 ? this.y : (!this.i.containsKey(this.g) || (Integer)this.i.get(this.g) == 0 ? (ArrayList)this.v.get(this.g) : ((Integer)this.i.get(this.g) == 1 ? (ArrayList)this.w.get(this.g) : (ArrayList)this.x.get(this.g)));
        if (arrayList.size() == 0) {
            return;
        }
        if (arrayList.size() <= 2) {
            this.A = 0;
        } else if (this.A == -1 || this.A > arrayList.size() - 1) {
            this.A = arrayList.size() - 2;
        } else if (this.A > 0) {
            --this.A;
        }
        this.a((r)arrayList.get(this.A));
    }

    public final void g() {
        ArrayList arrayList = (this.s.o & 0x4000) == 16384 ? this.y : (!this.i.containsKey(this.g) || (Integer)this.i.get(this.g) == 0 ? (ArrayList)this.v.get(this.g) : ((Integer)this.i.get(this.g) == 1 ? (ArrayList)this.w.get(this.g) : (ArrayList)this.x.get(this.g)));
        if (arrayList.size() == 0) {
            return;
        }
        if (this.A == -1) {
            this.a((r)arrayList.get(arrayList.size() - 1));
            return;
        }
        if (this.A >= arrayList.size() - 2) {
            this.A = -1;
            this.a((r)arrayList.get(arrayList.size() - 1));
            return;
        }
        ++this.A;
        this.a((r)arrayList.get(this.A));
    }

    public final void h() {
        ArrayList arrayList = (this.s.o & 0x4000) == 16384 ? this.y : (!this.i.containsKey(this.g) || (Integer)this.i.get(this.g) == 0 ? (ArrayList)this.v.get(this.g) : ((Integer)this.i.get(this.g) == 1 ? (ArrayList)this.w.get(this.g) : (ArrayList)this.x.get(this.g)));
        if (arrayList.size() == 0) {
            return;
        }
        this.A = 0;
        this.a((r)arrayList.get(this.A));
    }

    public final void i() {
        ArrayList arrayList = (this.s.o & 0x4000) == 16384 ? this.y : (!this.i.containsKey(this.g) || (Integer)this.i.get(this.g) == 0 ? (ArrayList)this.v.get(this.g) : ((Integer)this.i.get(this.g) == 1 ? (ArrayList)this.w.get(this.g) : (ArrayList)this.x.get(this.g)));
        if (arrayList.size() == 0) {
            return;
        }
        this.A = -1;
        this.a((r)arrayList.get(arrayList.size() - 1));
    }

    private void a(r r2) {
        String string;
        r r3 = r2;
        this.s.B = r3.a;
        if ((this.s.o & 0x4000) == 16384) {
            r3 = r2;
            string = game.s.e(r3.b);
        } else {
            string = "";
        }
        r3 = r2;
        if (r3.b % 3 == 0) {
            r3 = r2;
            string = string + r3.d;
        } else {
            r3 = r2;
            if (r3.b % 3 == 1) {
                string = string + Trans.b("\u7cfb\u7edf");
                r3 = r2;
                if (r3.d != null) {
                    r3 = r2;
                    if (!r3.d.equals("")) {
                        r3 = r2;
                        string = string + ";" + r3.d;
                    }
                }
            } else {
                string = string + Trans.b("\u5e7f\u64ad");
                r3 = r2;
                if (r3.d != null) {
                    r3 = r2;
                    if (!r3.d.equals("")) {
                        r3 = r2;
                        string = string + ";" + r3.d;
                    }
                }
            }
        }
        r3 = r2;
        string = string + ";" + r3.e;
        this.b.a(string, 9);
    }

    public final void j() {
        String string;
        if (this.C == 0 || !this.m.containsKey(this.C)) {
            return;
        }
        Object object = (ArrayList)this.m.get(this.C);
        if (((ArrayList)object).size() == 0) {
            return;
        }
        this.s.B = this.C;
        if (((ArrayList)object).size() <= 2) {
            this.B = 0;
        } else if (this.B == -1 || this.B > ((ArrayList)object).size() - 1) {
            this.B = ((ArrayList)object).size() - 2;
        } else if (this.B > 0) {
            --this.B;
        }
        object = (r)((ArrayList)object).get(this.B);
        StringBuilder stringBuilder = new StringBuilder();
        Object object2 = object;
        if (((r)object2).a == this.t) {
            string = Trans.b("\u6211\u8bf4:");
        } else {
            object2 = object;
            string = Trans.e(((r)object2).d + "\u8bf4:");
        }
        object2 = object;
        this.b.a(stringBuilder.append(string).append(((r)object2).e).toString(), 9);
    }

    public final void k() {
        String string;
        if (this.C == 0 || !this.m.containsKey(this.C)) {
            return;
        }
        Object object = (ArrayList)this.m.get(this.C);
        if (((ArrayList)object).size() == 0) {
            return;
        }
        this.s.B = this.C;
        if (this.B == -1) {
            String string2;
            object = (r)((ArrayList)object).get(((ArrayList)object).size() - 1);
            StringBuilder stringBuilder = new StringBuilder();
            Object object2 = object;
            if (((r)object2).a == this.t) {
                string2 = Trans.b("\u6211\u8bf4:");
            } else {
                object2 = object;
                string2 = Trans.e(((r)object2).d + "\u8bf4:");
            }
            object2 = object;
            this.b.a(stringBuilder.append(string2).append(((r)object2).e).toString(), 9);
            return;
        }
        if (this.B >= ((ArrayList)object).size() - 2) {
            String string3;
            this.B = -1;
            object = (r)((ArrayList)object).get(((ArrayList)object).size() - 1);
            StringBuilder stringBuilder = new StringBuilder();
            Object object3 = object;
            if (((r)object3).a == this.t) {
                string3 = Trans.b("\u6211\u8bf4:");
            } else {
                object3 = object;
                string3 = Trans.e(((r)object3).d + "\u8bf4:");
            }
            object3 = object;
            this.b.a(stringBuilder.append(string3).append(((r)object3).e).toString(), 9);
            return;
        }
        ++this.B;
        object = (r)((ArrayList)object).get(this.B);
        StringBuilder stringBuilder = new StringBuilder();
        Object object4 = object;
        if (((r)object4).a == this.t) {
            string = Trans.b("\u6211\u8bf4:");
        } else {
            object4 = object;
            string = Trans.e(((r)object4).d + "\u8bf4:");
        }
        object4 = object;
        this.b.a(stringBuilder.append(string).append(((r)object4).e).toString(), 9);
    }

    public final void l() {
        String string;
        if (this.C == 0 || !this.m.containsKey(this.C)) {
            return;
        }
        Object object = (ArrayList)this.m.get(this.C);
        if (((ArrayList)object).size() == 0) {
            return;
        }
        this.s.B = this.C;
        this.B = 0;
        object = (r)((ArrayList)object).get(this.B);
        StringBuilder stringBuilder = new StringBuilder();
        Object object2 = object;
        if (((r)object2).a == this.t) {
            string = Trans.b("\u6211\u8bf4:");
        } else {
            object2 = object;
            string = Trans.e(((r)object2).d + "\u8bf4:");
        }
        object2 = object;
        this.b.a(stringBuilder.append(string).append(((r)object2).e).toString(), 9);
    }

    public final void m() {
        String string;
        if (this.C == 0 || !this.m.containsKey(this.C)) {
            return;
        }
        Object object = (ArrayList)this.m.get(this.C);
        if (((ArrayList)object).size() == 0) {
            return;
        }
        this.s.B = this.C;
        this.B = -1;
        object = (r)((ArrayList)object).get(((ArrayList)object).size() - 1);
        StringBuilder stringBuilder = new StringBuilder();
        Object object2 = object;
        if (((r)object2).a == this.t) {
            string = Trans.b("\u6211\u8bf4:");
        } else {
            object2 = object;
            string = Trans.e(((r)object2).d + "\u8bf4:");
        }
        object2 = object;
        this.b.a(stringBuilder.append(string).append(((r)object2).e).toString(), 9);
    }

    public final void n() {
        Object object;
        if (this.j == null || this.j.size() == 0) {
            return;
        }
        int n2 = 0;
        if (this.C == 0) {
            n2 = (Integer)this.j.peekFirst();
        } else {
            object = this.j.listIterator();
            while (object.hasNext()) {
                int n3 = (Integer)object.next();
                if (this.C != n3) continue;
                if (!object.hasNext()) {
                    n2 = n3;
                    break;
                }
                n2 = (Integer)object.next();
                break;
            }
        }
        if (n2 == 0) {
            return;
        }
        this.s.B = this.C = n2;
        Object object2 = object = this.k.containsKey(n2) ? (String)this.k.get(n2) : Trans.e("\u89d2\u8272" + n2);
        if (this.m.containsKey(n2)) {
            r r2 = (r)((ArrayList)this.m.get(n2)).get(((ArrayList)this.m.get(n2)).size() - 1);
            object = (String)object + ": " + r2.e;
        }
        this.b.a((String)object, 9);
    }

    public final void o() {
        Object object;
        if (this.j == null || this.j.size() == 0) {
            return;
        }
        int n2 = 0;
        if (this.C == 0) {
            n2 = (Integer)this.j.peekFirst();
        } else {
            object = this.j.listIterator();
            while (object.hasNext()) {
                int n3 = (Integer)object.next();
                if (this.C == n3) {
                    if (n2 != 0) break;
                    n2 = n3;
                    break;
                }
                n2 = n3;
            }
        }
        if (n2 == 0) {
            return;
        }
        this.s.B = this.C = n2;
        Object object2 = object = this.k.containsKey(n2) ? (String)this.k.get(n2) : Trans.e("\u89d2\u8272" + n2);
        if (this.m.containsKey(n2)) {
            r r2 = (r)((ArrayList)this.m.get(n2)).get(((ArrayList)this.m.get(n2)).size() - 1);
            object = (String)object + ": " + r2.e;
        }
        this.b.a((String)object, 9);
    }

    public final void p() {
        String string;
        if (this.j == null || this.j.size() == 0) {
            return;
        }
        Integer n2 = (Integer)this.j.peekLast();
        if (n2 == null) {
            return;
        }
        int n3 = n2;
        if (n3 == 0) {
            return;
        }
        this.s.B = this.C = n3;
        String string2 = string = this.k.containsKey(n3) ? (String)this.k.get(n3) : Trans.e("\u89d2\u8272" + n3);
        if (this.m.containsKey(n3)) {
            r r2 = (r)((ArrayList)this.m.get(n3)).get(((ArrayList)this.m.get(n3)).size() - 1);
            string = string + ": " + r2.e;
        }
        this.b.a(string, 9);
    }

    public final void q() {
        String string;
        if (this.j == null || this.j.size() == 0) {
            return;
        }
        Integer n2 = (Integer)this.j.peekFirst();
        if (n2 == null) {
            return;
        }
        int n3 = n2;
        if (n3 == 0) {
            return;
        }
        this.s.B = this.C = n3;
        String string2 = string = this.k.containsKey(n3) ? (String)this.k.get(n3) : Trans.e("\u89d2\u8272" + n3);
        if (this.m.containsKey(n3)) {
            r r2 = (r)((ArrayList)this.m.get(n3)).get(((ArrayList)this.m.get(n3)).size() - 1);
            string = string + ": " + r2.e;
        }
        this.b.a(string, 9);
    }

    public final void r() {
        if (this.D.size() == 0) {
            return;
        }
        if (this.D.size() <= 2) {
            this.E = 0;
        } else if (this.E == -1 || this.E > this.D.size() - 1) {
            this.E = this.D.size() - 2;
        } else if (this.E > 0) {
            --this.E;
        }
        r r2 = (r)this.D.get(this.E);
        this.b.a(r2.e, 9);
    }

    public final void s() {
        if (this.D.size() == 0) {
            return;
        }
        if (this.E == -1) {
            r r2 = (r)this.D.get(this.D.size() - 1);
            this.b.a(r2.e, 9);
            return;
        }
        if (this.E >= this.D.size() - 2) {
            this.E = -1;
            r r3 = (r)this.D.get(this.D.size() - 1);
            this.b.a(r3.e, 9);
            return;
        }
        ++this.E;
        r r4 = (r)this.D.get(this.E);
        this.b.a(r4.e, 9);
    }

    public final void t() {
        if (this.D.size() == 0) {
            return;
        }
        this.E = 0;
        r r2 = (r)this.D.get(this.E);
        this.b.a(r2.e, 9);
    }

    public final void u() {
        if (this.D.size() == 0) {
            return;
        }
        this.E = -1;
        r r2 = (r)this.D.get(this.D.size() - 1);
        this.b.a(r2.e, 9);
    }

    public final LinkedHashMap v() {
        if (this.F != null) {
            return this.F;
        }
        this.F = new LinkedHashMap();
        Object object = new File("config/blacklist.txt");
        if (!object.exists()) {
            return this.F;
        }
        try {
            int n2 = (int)object.length();
            byte[] byArray = new byte[n2];
            object = new FileInputStream((File)object);
            object.read(byArray);
            object.close();
            object = new String(byArray, "UTF-8").split("\r\n");
            for (int i2 = 0; i2 < ((String[])object).length; ++i2) {
                int n3;
                int n4 = object[i2].indexOf(",");
                if (n4 == -1 || (n3 = Integer.parseInt(object[i2].substring(0, n4))) <= 0) continue;
                this.F.put(n3, object[i2].substring(n4 + 1, object[i2].length()));
            }
        }
        catch (Exception exception) {}
        return this.F;
    }

    public final void a(int n2, String string) {
        LinkedHashMap linkedHashMap = this.v();
        linkedHashMap.put(n2, string);
        this.w();
    }

    public final void w() {
        LinkedHashMap linkedHashMap = this.v();
        String string = "";
        for (Map.Entry entry : linkedHashMap.entrySet()) {
            int n2 = (Integer)entry.getKey();
            String object = (String)entry.getValue();
            string = string + n2 + "," + object + "\r\n";
        }
        try {
            FileOutputStream fileOutputStream = new FileOutputStream("config/blacklist.txt");
            fileOutputStream.write(string.getBytes("UTF-8"));
            fileOutputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    private static String e(int n2) {
        n2 /= 3;
        for (Map.Entry entry : a.entrySet()) {
            String string = (String)entry.getKey();
            int n3 = (Integer)entry.getValue();
            if (n3 != n2) continue;
            return string;
        }
        return "";
    }

    public final int x() {
        int n2 = 0;
        Iterator iterator = a.values().iterator();
        while (iterator.hasNext()) {
            int n3 = (Integer)iterator.next();
            if (n3 == this.g) {
                return n2;
            }
            ++n2;
        }
        return 0;
    }
}

