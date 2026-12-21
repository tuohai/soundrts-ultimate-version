/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.jacob.com.Dispatch
 */
package game;

import com.jacob.com.Dispatch;
import game.Nn;
import game.Trans;
import game.Vv3;
import game.Vv4;
import game.ai_0;
import game.aj_0;
import game.al;
import game.at_0;
import game.au_0;
import game.az_0;
import game.bT;
import game.bd_0;
import game.bf_0;
import game.bh_0;
import game.bi_0;
import game.bl_0;
import game.i;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.concurrent.LinkedBlockingQueue;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.Mixer;

/*
 * Renamed from game.aS
 */
public final class as_0
implements Runnable {
    private static as_0 z = null;
    i a;
    private HashMap A = new HashMap();
    private HashMap B = new HashMap();
    private String C = "";
    private String D = "";
    final HashMap b = new HashMap();
    final HashMap c = new HashMap();
    private String[] E = new String[]{"Reed", "Shelley", "Bobby", "Rocko", "Glen", "Sandy", "Grandma", "Grandpa"};
    private String[] F = new String[]{"Adult Male 1", "Adult Female 1", "Child 1", "Adult Male 2", "Adult Male 3", "Adult Female 2", "Elderly Female 1", "Elderly Male 1"};
    private HashMap G = new HashMap();
    private HashMap H = new HashMap();
    ArrayList d = new ArrayList();
    ArrayList e = new ArrayList();
    int f;
    int g;
    bd_0 h = null;
    bf_0 i = null;
    bi_0 j = null;
    bl_0 k = null;
    Vv3 l = null;
    Vv4 m = null;
    ai_0 n;
    Nn o;
    private Mixer.Info[] I = AudioSystem.getMixerInfo();
    private int J = 0;
    private int K = 0;
    int p = 2;
    LinkedBlockingQueue q;
    LinkedBlockingQueue r;
    int s;
    int t;
    String u = "";
    int v = 0;
    boolean w = false;
    private Thread L = new at_0(this);
    private Thread M = new au_0(this);
    int x = 0;
    int y = 0;

    public static void a(as_0 as_02) {
        z = as_02;
    }

    public static as_0 a() {
        return z;
    }

    public as_0() {
        int n2;
        Object object;
        bh_0 bh_02;
        int n3;
        Object object2;
        Object object3 = new File("config/voice.ini");
        if (object3.exists()) {
            int n4 = (int)object3.length();
            object2 = new byte[n4];
            object3 = new FileInputStream((File)object3);
            object3.read((byte[])object2);
            object3.close();
            String string = new String((byte[])object2, "utf-8");
            object3 = string.split("\r\n\r\n");
            if (((String[])object3).length >= 2 && object3[0].trim().length() > 0) {
                int n5 = object3[0].indexOf("\r\n");
                if (n5 != -1) {
                    object2 = object3[0].substring(0, n5);
                    for (n3 = 0; n3 < this.I.length; ++n3) {
                        if (!((String)object2).equals(new String(this.I[n3].getName().getBytes("ISO-8859-1")))) continue;
                        this.J = n3;
                        break;
                    }
                    this.C = object3[0].substring(n5 + 2, object3[0].length());
                } else {
                    this.C = object3[0];
                }
                for (int i2 = 1; i2 < ((String[])object3).length; ++i2) {
                    String[] stringArray;
                    String[] stringArray2 = object3[i2].split("\r\n");
                    if (stringArray2.length != 2 || (stringArray = stringArray2[1].split(",")).length != 4) continue;
                    bh_02 = new bh_0();
                    String string2 = stringArray2[0].substring(stringArray2[0].indexOf("_") + 1, stringArray2[0].length());
                    object = bh_02;
                    bh_02.e = string2;
                    n2 = Integer.parseInt(stringArray[0]);
                    object = bh_02;
                    bh_02.a = n2;
                    n2 = Integer.parseInt(stringArray[1]);
                    object = bh_02;
                    bh_02.b = n2;
                    n2 = Integer.parseInt(stringArray[2]);
                    object = bh_02;
                    bh_02.c = n2;
                    n2 = Integer.parseInt(stringArray[3]);
                    object = bh_02;
                    bh_02.d = n2;
                    this.A.put(stringArray2[0], bh_02);
                }
            }
        }
        this.f = -1;
        if (!new File("vl").exists()) {
            this.h = null;
        } else {
            try {
                this.h = new bd_0(AudioSystem.getMixer(this.I[this.J]));
                this.G.put("Female", "\u751c\u751c");
                this.G.put("Ting-Ting", "\u5a77\u5a77");
                this.G.put("Mei-Jia", "\u7f8e\u4f73");
                this.G.put("Yu-Shu", "\u96e8\u6dd1");
                this.G.put("Li-Li", "\u5c0f\u4e3d");
                ArrayList arrayList = this.h.a();
                for (int i3 = 0; i3 < arrayList.size(); ++i3) {
                    if (this.C.equals("0_" + (String)arrayList.get(i3))) {
                        this.f = this.d.size();
                    }
                    if (this.A.containsKey("0_" + (String)arrayList.get(i3))) {
                        this.d.add(this.A.get("0_" + (String)arrayList.get(i3)));
                        continue;
                    }
                    object3 = new bh_0();
                    String string = (String)arrayList.get(i3);
                    object = object3;
                    object3.e = string;
                    n2 = 80;
                    object = object3;
                    object3.b = n2;
                    n2 = 60;
                    object = object3;
                    object3.c = n2;
                    this.d.add(object3);
                    object = object3;
                    this.A.put("0_" + object3.e, object3);
                }
            }
            catch (Exception exception) {
                this.h = null;
            }
        }
        try {
            this.j = new bi_0(AudioSystem.getMixer(this.I[this.J]));
            for (int i4 = 1; i4 <= 8; ++i4) {
                this.b.put(this.E[i4 - 1], i4);
                if (this.C.equals("1_" + this.E[i4 - 1])) {
                    this.f = this.d.size();
                }
                if (this.A.containsKey("1_" + this.E[i4 - 1])) {
                    this.d.add(this.A.get("1_" + this.E[i4 - 1]));
                    continue;
                }
                this.j.b(i4);
                object2 = new bh_0();
                n2 = 1;
                object = object2;
                ((bh_0)object2).a = n2;
                String string = this.E[i4 - 1];
                object = object2;
                ((bh_0)object2).e = string;
                n2 = this.j.a(7);
                object = object2;
                ((bh_0)object2).b = n2;
                n2 = 30;
                object = object2;
                ((bh_0)object2).c = n2;
                n2 = this.j.a(2);
                object = object2;
                ((bh_0)object2).d = n2;
                this.d.add(object2);
                object = object2;
                this.A.put("1_" + object.e, object2);
            }
        }
        catch (Exception exception) {
            this.j = null;
        }
        try {
            this.l = new Vv3(AudioSystem.getMixer(this.I[this.J]));
            for (int i5 = 1; i5 <= 8; ++i5) {
                this.c.put(this.F[i5 - 1], i5);
                if (this.C.equals("3_" + this.F[i5 - 1])) {
                    this.f = this.d.size();
                }
                if (this.A.containsKey("3_" + this.F[i5 - 1])) {
                    this.d.add(this.A.get("3_" + this.F[i5 - 1]));
                    continue;
                }
                this.l.b(i5);
                object2 = new bh_0();
                n2 = 3;
                object = object2;
                ((bh_0)object2).a = n2;
                String string = this.F[i5 - 1];
                object = object2;
                ((bh_0)object2).e = string;
                n2 = this.l.a(7);
                object = object2;
                ((bh_0)object2).b = n2;
                n2 = 30;
                object = object2;
                ((bh_0)object2).c = n2;
                n2 = this.l.a(2);
                object = object2;
                ((bh_0)object2).d = n2;
                this.d.add(object2);
                object = object2;
                this.A.put("3_" + object.e, object2);
            }
        }
        catch (Exception exception) {
            this.l = null;
        }
        try {
            this.n = new ai_0();
            Object object4 = this.n.c();
            for (int i6 = 0; i6 < ((String[])object4).length; ++i6) {
                if (!object4[i6].equals(new String(this.I[this.J].getName().getBytes("ISO-8859-1")))) continue;
                this.n.a(i6);
                break;
            }
            object2 = this.n.b();
            this.H.put("Microsoft Lili - Chinese (China)", "Microsoft Lili");
            this.H.put("Girl XiaoKun", "\u5c0f\u6606");
            this.H.put("ScanSoft Mei-Ling_Full_22kHz", "\u7f8e\u7433");
            this.H.put("VW Hui", "\u6167\u6167");
            this.H.put("VW Liang", "\u5c0f\u4eae");
            this.H.put("VW Wang", "\u5c0f\u738b");
            for (int i7 = 0; i7 < ((Object)object2).length; ++i7) {
                if (((String)object2[i7]).indexOf("Mary") != -1 || ((String)object2[i7]).indexOf("Mike") != -1 || ((String)object2[i7]).indexOf("English") != -1 || ((String)object2[i7]).indexOf("Tom") != -1 || ((String)object2[i7]).indexOf("Julie") != -1 || ((String)object2[i7]).indexOf("Paul") != -1 || ((String)object2[i7]).indexOf("Daniel") != -1 || ((String)object2[i7]).indexOf("Jennifer") != -1 || ((String)object2[i7]).indexOf("Bridget") != -1 || ((String)object2[i7]).indexOf("Kate") != -1) continue;
                if (this.C.equals("2_" + (String)object2[i7])) {
                    this.f = this.d.size();
                }
                if (this.A.containsKey("2_" + (String)object2[i7])) {
                    this.d.add(this.A.get("2_" + (String)object2[i7]));
                    continue;
                }
                object4 = new bh_0();
                n2 = 2;
                object = object4;
                object4.a = n2;
                Object object5 = object2[i7];
                object = object4;
                object4.e = object5;
                n2 = 90;
                object = object4;
                object4.b = n2;
                n2 = 70;
                object = object4;
                object4.c = n2;
                this.d.add(object4);
                object = object4;
                this.A.put("2_" + object4.e, object4);
            }
        }
        catch (Exception exception) {
            this.n = null;
        }
        if (this.f != -1) {
            --this.f;
        }
        this.q = new LinkedBlockingQueue();
        this.L.start();
        this.b(0, false);
        Object object6 = new File("config/voice2.ini");
        if (((File)object6).exists()) {
            int n6 = (int)((File)object6).length();
            object2 = new byte[n6];
            object6 = new FileInputStream((File)object6);
            ((FileInputStream)object6).read((byte[])object2);
            ((FileInputStream)object6).close();
            String string = new String((byte[])object2, "utf-8");
            object6 = string.split("\r\n\r\n");
            if (((String[])object6).length >= 2 && object6[0].trim().length() > 0) {
                int n7 = ((String)object6[0]).indexOf("\r\n");
                if (n7 != -1) {
                    object2 = ((String)object6[0]).substring(0, n7);
                    for (n3 = 0; n3 < this.I.length; ++n3) {
                        if (!((String)object2).equals(new String(this.I[n3].getName().getBytes("ISO-8859-1")))) continue;
                        this.K = n3;
                        break;
                    }
                    this.D = ((String)object6[0]).substring(n7 + 2, ((String)object6[0]).length());
                } else {
                    this.D = object6[0];
                }
                for (int i8 = 1; i8 < ((Object)object6).length; ++i8) {
                    String[] stringArray;
                    String[] stringArray3 = ((String)object6[i8]).split("\r\n");
                    if (stringArray3.length != 2 || (stringArray = stringArray3[1].split(",")).length != 4) continue;
                    bh_02 = new bh_0();
                    String string3 = stringArray3[0].substring(stringArray3[0].indexOf("_") + 1, stringArray3[0].length());
                    object = bh_02;
                    bh_02.e = string3;
                    n2 = Integer.parseInt(stringArray[0]);
                    object = bh_02;
                    bh_02.a = n2;
                    n2 = Integer.parseInt(stringArray[1]);
                    object = bh_02;
                    bh_02.b = n2;
                    n2 = Integer.parseInt(stringArray[2]);
                    object = bh_02;
                    bh_02.c = n2;
                    n2 = Integer.parseInt(stringArray[3]);
                    object = bh_02;
                    bh_02.d = n2;
                    this.B.put(stringArray3[0], bh_02);
                }
            }
        }
        this.g = -1;
        if (this.p == 0) {
            if (this.h != null) {
                try {
                    ArrayList arrayList = this.h.a();
                    for (int i9 = 0; i9 < arrayList.size(); ++i9) {
                        if (this.D.equals("0_" + (String)arrayList.get(i9))) {
                            this.g = this.e.size();
                        }
                        if (this.B.containsKey("0_" + (String)arrayList.get(i9))) {
                            this.e.add(this.B.get("0_" + (String)arrayList.get(i9)));
                            continue;
                        }
                        object6 = new bh_0();
                        String string = (String)arrayList.get(i9);
                        object = object6;
                        ((bh_0)object6).e = string;
                        n2 = 80;
                        object = object6;
                        ((bh_0)object6).b = n2;
                        n2 = 60;
                        object = object6;
                        ((bh_0)object6).c = n2;
                        this.e.add(object6);
                        object = object6;
                        this.B.put("0_" + object.e, object6);
                    }
                }
                catch (Exception exception) {}
            }
            if (this.j != null) {
                for (int i10 = 1; i10 <= 8; ++i10) {
                    if (this.D.equals("1_" + this.E[i10 - 1])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("1_" + this.E[i10 - 1])) {
                        this.e.add(this.B.get("1_" + this.E[i10 - 1]));
                        continue;
                    }
                    bh_0 bh_03 = new bh_0();
                    int n8 = 1;
                    object = bh_03;
                    bh_03.a = n8;
                    String string = this.E[i10 - 1];
                    object = bh_03;
                    bh_03.e = string;
                    this.e.add(bh_03);
                    object = bh_03;
                    this.B.put("1_" + object.e, bh_03);
                }
            }
            if (this.l != null) {
                for (int i11 = 1; i11 <= 8; ++i11) {
                    if (this.D.equals("3_" + this.F[i11 - 1])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("3_" + this.F[i11 - 1])) {
                        this.e.add(this.B.get("3_" + this.F[i11 - 1]));
                        continue;
                    }
                    bh_0 bh_04 = new bh_0();
                    int n9 = 3;
                    object = bh_04;
                    bh_04.a = n9;
                    String string = this.F[i11 - 1];
                    object = bh_04;
                    bh_04.e = string;
                    this.e.add(bh_04);
                    object = bh_04;
                    this.B.put("3_" + object.e, bh_04);
                }
            }
            if (this.n != null) {
                String[] stringArray = this.n.b();
                for (int i12 = 0; i12 < stringArray.length; ++i12) {
                    if (stringArray[i12].indexOf("Mary") != -1 || stringArray[i12].indexOf("Mike") != -1 || stringArray[i12].indexOf("English") != -1 || stringArray[i12].indexOf("Tom") != -1 || stringArray[i12].indexOf("Julie") != -1 || stringArray[i12].indexOf("Paul") != -1 || stringArray[i12].indexOf("Daniel") != -1 || stringArray[i12].indexOf("Jennifer") != -1 || stringArray[i12].indexOf("Bridget") != -1 || stringArray[i12].indexOf("Kate") != -1) continue;
                    if (this.D.equals("2_" + stringArray[i12])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("2_" + stringArray[i12])) {
                        this.e.add(this.B.get("2_" + stringArray[i12]));
                        continue;
                    }
                    object6 = new bh_0();
                    int n10 = 2;
                    object = object6;
                    ((bh_0)object6).a = n10;
                    String string = stringArray[i12];
                    object = object6;
                    ((bh_0)object6).e = string;
                    int n11 = 90;
                    object = object6;
                    ((bh_0)object6).b = n11;
                    n11 = 70;
                    object = object6;
                    ((bh_0)object6).c = n11;
                    this.e.add(object6);
                    object = object6;
                    this.B.put("2_" + object.e, object6);
                }
            }
        } else {
            if (!new File("vl").exists()) {
                this.i = null;
            } else {
                try {
                    this.i = new bf_0(AudioSystem.getMixer(this.I[this.K]));
                    ArrayList arrayList = this.i.a();
                    for (int i13 = 0; i13 < arrayList.size(); ++i13) {
                        if (this.D.equals("0_" + (String)arrayList.get(i13))) {
                            this.g = this.e.size();
                        }
                        if (this.B.containsKey("0_" + (String)arrayList.get(i13))) {
                            this.e.add(this.B.get("0_" + (String)arrayList.get(i13)));
                            continue;
                        }
                        object6 = new bh_0();
                        String string = (String)arrayList.get(i13);
                        object = object6;
                        ((bh_0)object6).e = string;
                        n2 = 80;
                        object = object6;
                        ((bh_0)object6).b = n2;
                        n2 = 60;
                        object = object6;
                        ((bh_0)object6).c = n2;
                        this.e.add(object6);
                        object = object6;
                        this.B.put("0_" + object.e, object6);
                    }
                }
                catch (Exception exception) {
                    this.i = null;
                }
            }
            try {
                this.k = new bl_0(AudioSystem.getMixer(this.I[this.K]));
                for (int i14 = 1; i14 <= 8; ++i14) {
                    if (this.D.equals("1_" + this.E[i14 - 1])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("1_" + this.E[i14 - 1])) {
                        this.e.add(this.B.get("1_" + this.E[i14 - 1]));
                        continue;
                    }
                    this.k.b(i14);
                    bh_0 bh_05 = new bh_0();
                    n2 = 1;
                    object = bh_05;
                    bh_05.a = n2;
                    String string = this.E[i14 - 1];
                    object = bh_05;
                    bh_05.e = string;
                    n2 = this.k.a(7);
                    object = bh_05;
                    bh_05.b = n2;
                    n2 = 30;
                    object = bh_05;
                    bh_05.c = n2;
                    n2 = this.k.a(2);
                    object = bh_05;
                    bh_05.d = n2;
                    this.e.add(bh_05);
                    object = bh_05;
                    this.B.put("1_" + object.e, bh_05);
                }
            }
            catch (Exception exception) {
                this.k = null;
            }
            try {
                this.m = new Vv4(AudioSystem.getMixer(this.I[this.K]));
                for (int i15 = 1; i15 <= 8; ++i15) {
                    if (this.D.equals("3_" + this.F[i15 - 1])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("3_" + this.F[i15 - 1])) {
                        this.e.add(this.B.get("3_" + this.F[i15 - 1]));
                        continue;
                    }
                    this.m.b(i15);
                    bh_0 bh_06 = new bh_0();
                    n2 = 3;
                    object = bh_06;
                    bh_06.a = n2;
                    String string = this.F[i15 - 1];
                    object = bh_06;
                    bh_06.e = string;
                    n2 = this.m.a(7);
                    object = bh_06;
                    bh_06.b = n2;
                    n2 = 30;
                    object = bh_06;
                    bh_06.c = n2;
                    n2 = this.m.a(2);
                    object = bh_06;
                    bh_06.d = n2;
                    this.e.add(bh_06);
                    object = bh_06;
                    this.B.put("3_" + object.e, bh_06);
                }
            }
            catch (Exception exception) {
                this.m = null;
            }
            if (this.n != null) {
                String[] stringArray = this.n.b();
                for (int i16 = 0; i16 < stringArray.length; ++i16) {
                    if (stringArray[i16].indexOf("Mary") != -1 || stringArray[i16].indexOf("Mike") != -1 || stringArray[i16].indexOf("English") != -1 || stringArray[i16].indexOf("Tom") != -1 || stringArray[i16].indexOf("Julie") != -1 || stringArray[i16].indexOf("Paul") != -1 || stringArray[i16].indexOf("Daniel") != -1 || stringArray[i16].indexOf("Jennifer") != -1 || stringArray[i16].indexOf("Bridget") != -1 || stringArray[i16].indexOf("Kate") != -1) continue;
                    if (this.D.equals("2_" + stringArray[i16])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("2_" + stringArray[i16])) {
                        this.e.add(this.B.get("2_" + stringArray[i16]));
                        continue;
                    }
                    object6 = new bh_0();
                    n2 = 2;
                    object = object6;
                    ((bh_0)object6).a = n2;
                    String string = stringArray[i16];
                    object = object6;
                    ((bh_0)object6).e = string;
                    n2 = 90;
                    object = object6;
                    ((bh_0)object6).b = n2;
                    n2 = 70;
                    object = object6;
                    ((bh_0)object6).c = n2;
                    this.e.add(object6);
                    object = object6;
                    this.B.put("2_" + object.e, object6);
                }
            }
        }
        if (this.g != -1) {
            --this.g;
        }
        if (this.p == 2) {
            this.r = new LinkedBlockingQueue();
            this.M.start();
        }
        if (((File)(object6 = new File("config/autoTo.ini"))).exists()) {
            int n12 = (int)((File)object6).length();
            byte[] byArray = new byte[n12];
            object6 = new FileInputStream((File)object6);
            ((FileInputStream)object6).read(byArray);
            ((FileInputStream)object6).close();
            String string = new String(byArray, "utf-8").trim();
            if (al.a(string)) {
                this.v = Integer.parseInt(string);
            }
        }
        this.b(1, false);
        new Thread(this).start();
    }

    @Override
    public final void run() {
        while (!this.w) {
            try {
                this.m();
                Thread.sleep(500L);
            }
            catch (Exception exception) {}
        }
    }

    private synchronized void m() {
        if (this.p < 2) {
            if (this.q.size() == 0) {
                aj_0 aj_02 = new aj_0();
                int n2 = -2;
                aj_0 aj_03 = aj_02;
                aj_02.b = n2;
                this.q.put(aj_02);
                return;
            }
        } else if (this.q.size() == 0 || this.r.size() == 0) {
            aj_0 aj_04 = new aj_0();
            int n3 = -2;
            aj_0 aj_05 = aj_04;
            aj_04.b = n3;
            if (this.q.size() == 0) {
                this.q.put(aj_04);
            }
            if (this.r.size() == 0) {
                this.r.put(aj_04);
            }
        }
    }

    private void n() {
        try {
            Object object;
            StringBuilder stringBuilder = new StringBuilder(new String(this.I[this.J].getName().getBytes("ISO-8859-1")));
            stringBuilder.append("\r\n").append(this.C);
            Object object2 = this.A.keySet();
            object2 = object2.iterator();
            while (object2.hasNext()) {
                object = (String)object2.next();
                bh_0 bh_02 = (bh_0)this.A.get(object);
                StringBuilder stringBuilder2 = stringBuilder.append("\r\n\r\n").append((String)object).append("\r\n");
                bh_0 bh_03 = bh_02;
                object = bh_03;
                bh_0 bh_04 = bh_02;
                object = bh_04;
                bh_0 bh_05 = bh_02;
                object = bh_05;
                object = bh_02;
                stringBuilder2.append(bh_03.a).append(",").append(bh_04.b).append(",").append(bh_05.c).append(",").append(((bh_0)object).d);
            }
            object = new FileOutputStream("config/voice.ini");
            ((FileOutputStream)object).write(stringBuilder.toString().getBytes("utf-8"));
            ((FileOutputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    private void o() {
        try {
            Object object;
            StringBuilder stringBuilder = new StringBuilder(new String(this.I[this.K].getName().getBytes("ISO-8859-1")));
            stringBuilder.append("\r\n").append(this.D);
            Object object2 = this.B.keySet();
            object2 = object2.iterator();
            while (object2.hasNext()) {
                object = (String)object2.next();
                bh_0 bh_02 = (bh_0)this.B.get(object);
                StringBuilder stringBuilder2 = stringBuilder.append("\r\n\r\n").append((String)object).append("\r\n");
                bh_0 bh_03 = bh_02;
                object = bh_03;
                bh_0 bh_04 = bh_02;
                object = bh_04;
                bh_0 bh_05 = bh_02;
                object = bh_05;
                object = bh_02;
                stringBuilder2.append(bh_03.a).append(",").append(bh_04.b).append(",").append(bh_05.c).append(",").append(((bh_0)object).d);
            }
            object = new FileOutputStream("config/voice2.ini");
            ((FileOutputStream)object).write(stringBuilder.toString().getBytes("utf-8"));
            ((FileOutputStream)object).close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    /*
     * Unable to fully structure code
     */
    public final synchronized void a(aj_0[] var1_1) {
        block74: {
            block73: {
                block69: {
                    block72: {
                        block71: {
                            block70: {
                                block68: {
                                    var6_2 = var1_1[0];
                                    if (var6_2.b < 8) break block68;
                                    if (this.p == 0) {
                                        this.b();
                                    } else if (this.p == 1) {
                                        this.b();
                                        this.p();
                                    } else {
                                        var6_2 = var1_1[0];
                                        if (var6_2.a == 0) {
                                            this.b();
                                        } else {
                                            this.c();
                                        }
                                    }
                                    break block69;
                                }
                                var6_2 = var1_1[0];
                                if (var6_2.b <= 3) break block70;
                                if (this.p < 2) ** GOTO lbl-1000
                                var6_2 = var1_1[0];
                                if (var6_2.a == 0) lbl-1000:
                                // 2 sources

                                {
                                    var2_3 = this.q.toArray();
                                    for (var3_7 = 0; var3_7 < var2_3.length; ++var3_7) {
                                        var6_2 = var4_10 = (aj_0)var2_3[var3_7];
                                        var6_2 = var1_1[0];
                                        if (var4_10.b >= var6_2.b) continue;
                                        this.q.remove(var4_10);
                                    }
                                } else {
                                    var2_3 = this.r.toArray();
                                    for (var3_7 = 0; var3_7 < var2_3.length; ++var3_7) {
                                        var6_2 = var4_10 = (aj_0)var2_3[var3_7];
                                        var6_2 = var1_1[0];
                                        if (var4_10.b >= var6_2.b) continue;
                                        this.r.remove(var4_10);
                                    }
                                }
                                if (this.p == 0) {
                                    var6_2 = var1_1[0];
                                    if (this.s < var6_2.b) {
                                        try {
                                            Thread.sleep(5L);
                                        }
                                        catch (Exception v0) {}
                                        this.d();
                                    }
                                } else if (this.p == 1) {
                                    var6_2 = var1_1[0];
                                    if (this.s < var6_2.b) {
                                        try {
                                            Thread.sleep(5L);
                                        }
                                        catch (Exception v1) {}
                                        this.d();
                                        this.p();
                                    }
                                } else {
                                    var6_2 = var1_1[0];
                                    if (var6_2.a == 0) {
                                        var6_2 = var1_1[0];
                                        if (this.s < var6_2.b) {
                                            try {
                                                Thread.sleep(5L);
                                            }
                                            catch (Exception v2) {}
                                            this.d();
                                        }
                                    } else {
                                        var6_2 = var1_1[0];
                                        if (this.t < var6_2.b) {
                                            try {
                                                Thread.sleep(5L);
                                            }
                                            catch (Exception v3) {}
                                            this.p();
                                        }
                                    }
                                }
                                break block69;
                            }
                            var6_2 = var1_1[0];
                            if (var6_2.b <= 0) break block69;
                            var2_4 = 0;
                            if (this.p < 2) break block71;
                            var6_2 = var1_1[0];
                            if (var6_2.a != 0) break block72;
                        }
                        var3_8 = this.q.toArray();
                        this.q.clear();
                        for (var4_11 = 0; var4_11 < var3_8.length; ++var4_11) {
                            var5_13 = (aj_0)var3_8[var4_11];
                            if (var2_4 == 0) {
                                v4 = var5_13;
                                var6_2 = v4;
                                var6_2 = var1_1[0];
                                if (v4.b < var6_2.b) {
                                    for (var2_4 = 0; var2_4 < var1_1.length; ++var2_4) {
                                        try {
                                            this.q.put(var1_1[var2_4]);
                                            continue;
                                        }
                                        catch (Exception v5) {}
                                    }
                                    var2_4 = 1;
                                }
                            }
                            try {
                                this.q.put(var5_13);
                                continue;
                            }
                            catch (Exception v6) {}
                        }
                        if (var2_4 == 0) {
                            for (var4_11 = 0; var4_11 < var1_1.length; ++var4_11) {
                                try {
                                    this.q.put(var1_1[var4_11]);
                                    continue;
                                }
                                catch (Exception v7) {}
                            }
                        }
                        return;
                    }
                    var3_9 = this.r.toArray();
                    this.r.clear();
                    for (var4_12 = 0; var4_12 < var3_9.length; ++var4_12) {
                        var5_14 = (aj_0)var3_9[var4_12];
                        if (var2_4 == 0) {
                            v8 = var5_14;
                            var6_2 = v8;
                            var6_2 = var1_1[0];
                            if (v8.b < var6_2.b) {
                                for (var2_4 = 0; var2_4 < var1_1.length; ++var2_4) {
                                    try {
                                        this.r.put(var1_1[var2_4]);
                                        continue;
                                    }
                                    catch (Exception v9) {}
                                }
                                var2_4 = 1;
                            }
                        }
                        try {
                            this.r.put(var5_14);
                            continue;
                        }
                        catch (Exception v10) {}
                    }
                    if (var2_4 == 0) {
                        for (var4_12 = 0; var4_12 < var1_1.length; ++var4_12) {
                            try {
                                this.r.put(var1_1[var4_12]);
                                continue;
                            }
                            catch (Exception v11) {}
                        }
                    }
                    return;
                }
                if (this.p < 2) break block73;
                var6_2 = var1_1[0];
                if (var6_2.a != 0) break block74;
            }
            for (var2_5 = 0; var2_5 < var1_1.length; ++var2_5) {
                try {
                    this.q.put(var1_1[var2_5]);
                    continue;
                }
                catch (Exception v12) {}
            }
            return;
        }
        for (var2_6 = 0; var2_6 < var1_1.length; ++var2_6) {
            try {
                this.r.put(var1_1[var2_6]);
                continue;
            }
            catch (Exception v13) {}
        }
    }

    public final synchronized void a(int n2, String string, int n3, float f2, float f3) {
        if (string.trim().equals("")) {
            return;
        }
        if (f2 <= -100.0f) {
            f2 = -99.9f;
        } else if (f2 >= 100.0f) {
            f2 = 99.9f;
        }
        if (f3 <= -100.0f) {
            f3 = -99.9f;
        } else if (f3 >= 100.0f) {
            f3 = 99.9f;
        }
        aj_0 aj_02 = new aj_0();
        int n4 = n2 % 2;
        aj_0 aj_03 = aj_02;
        aj_02.a = n4;
        if (n2 >= 2) {
            aj_02.f = 1;
        }
        String string2 = string;
        aj_03 = aj_02;
        aj_02.e = string2;
        int n5 = n3;
        aj_03 = aj_02;
        aj_02.b = n5;
        float f4 = f2;
        aj_03 = aj_02;
        aj_02.c = f4;
        f4 = f3;
        aj_03 = aj_02;
        aj_02.d = f4;
        this.a(new aj_0[]{aj_02});
    }

    public final synchronized void a(int n2, String string, int n3) {
        this.a(n2, string, n3, 0.0f, 0.0f);
    }

    public final synchronized void a(String string, int n2) {
        this.a(0, string, n2, 0.0f, 0.0f);
    }

    public final synchronized void b() {
        this.q.clear();
        try {
            Thread.sleep(5L);
        }
        catch (Exception exception) {}
        this.d();
    }

    public final synchronized void c() {
        if (this.p == 2) {
            this.r.clear();
        }
        try {
            Thread.sleep(5L);
        }
        catch (Exception exception) {}
        if (this.p == 0) {
            this.d();
            return;
        }
        this.p();
    }

    public final void d() {
        if (this.o != null && (this.a.o & 0x10000) > 0) {
            this.o.a();
            return;
        }
        if (this.C.startsWith("0_")) {
            this.h.b();
            return;
        }
        if (this.C.startsWith("1_")) {
            bi_0 bi_02 = this.j;
            bi_02.k.PostThreadMessageA(bi_02.j, 1026, 0, 0);
            return;
        }
        if (this.C.startsWith("2_")) {
            this.n.a();
            return;
        }
        this.l.a();
    }

    private void p() {
        if (this.o != null && (this.a.o & 0x20000) > 0) {
            this.o.a();
            return;
        }
        if (this.D.startsWith("0_")) {
            this.i.b();
            return;
        }
        if (this.D.startsWith("1_")) {
            bl_0 bl_02 = this.k;
            bl_02.j.PostThreadMessageA(bl_02.i, 1026, 0, 0);
            return;
        }
        if (this.D.startsWith("2_")) {
            this.n.a();
            return;
        }
        Vv4 vv4 = this.m;
        vv4.i.PostThreadMessageA(vv4.h, 1026, 0, 0);
    }

    /*
     * Unable to fully structure code
     */
    private synchronized void a(int var1_1, int var2_4, boolean var3_7) {
        block15: {
            block19: {
                block18: {
                    block12: {
                        block13: {
                            block17: {
                                block16: {
                                    block14: {
                                        try {
                                            this.b();
                                            if (this.p > 0) {
                                                this.c();
                                            }
                                        }
                                        catch (Exception v0) {}
                                        if (var1_1 != 0) break block12;
                                        this.f = var2_4 == 0 ? (this.f == 0 ? this.d.size() - 1 : this.f - 1) : (this.f + 1) % this.d.size();
                                        v1 = var1_2 = (bh_0)this.d.get(this.f);
                                        var2_5 = v1;
                                        var2_5 = var1_2;
                                        this.C = v1.a + "_" + var2_5.e;
                                        this.n();
                                        if (!var3_7) break block13;
                                        var2_5 = var1_2;
                                        if (var2_5.a != 0) break block14;
                                        var2_5 = var1_2;
                                        if (this.G.containsKey(var2_5.e)) {
                                            var2_5 = var1_2;
                                            v2 = (String)this.G.get(var2_5.e);
                                        } else {
                                            var2_5 = var1_2;
                                            v2 = var2_5.e;
                                        }
                                        this.a(0, v2, 9);
                                        break block15;
                                    }
                                    var2_5 = var1_2;
                                    if (var2_5.a != 1) break block16;
                                    v3 = this;
                                    v4 = 0;
                                    ** GOTO lbl-1000
                                }
                                var2_5 = var1_2;
                                if (var2_5.a != 3) break block17;
                                v3 = this;
                                v4 = 0;
                                ** GOTO lbl-1000
                            }
                            v3 = this;
                            v4 = 0;
                            var2_5 = var1_2;
                            if (this.H.containsKey(var2_5.e)) {
                                var2_5 = var1_2;
                                v5 = (String)this.H.get(var2_5.e);
                            } else lbl-1000:
                            // 3 sources

                            {
                                var2_5 = var1_2;
                                v5 = var2_5.e;
                            }
                            v3.a(v4, v5, 9);
                        }
                        return;
                    }
                    this.g = var2_4 == 0 ? (this.g == 0 ? this.e.size() - 1 : this.g - 1) : (this.g + 1) % this.e.size();
                    v6 = var1_3 = (bh_0)this.e.get(this.g);
                    var2_6 = v6;
                    var2_6 = var1_3;
                    this.D = v6.a + "_" + var2_6.e;
                    this.o();
                    if (!var3_7) break block15;
                    var2_6 = var1_3;
                    if (var2_6.a == 0) {
                        var2_6 = var1_3;
                        if (this.G.containsKey(var2_6.e)) {
                            var2_6 = var1_3;
                            v7 = (String)this.G.get(var2_6.e);
                        } else {
                            var2_6 = var1_3;
                            v7 = var2_6.e;
                        }
                        this.a(1, v7, 9);
                        return;
                    }
                    var2_6 = var1_3;
                    if (var2_6.a != 1) break block18;
                    v8 = this;
                    v9 = 1;
                    ** GOTO lbl-1000
                }
                var2_6 = var1_3;
                if (var2_6.a != 3) break block19;
                v8 = this;
                v9 = 1;
                ** GOTO lbl-1000
            }
            v8 = this;
            v9 = 1;
            var2_6 = var1_3;
            if (this.H.containsKey(var2_6.e)) {
                var2_6 = var1_3;
                v10 = (String)this.H.get(var2_6.e);
            } else lbl-1000:
            // 3 sources

            {
                var2_6 = var1_3;
                v10 = var2_6.e;
            }
            v8.a(v9, v10, 9);
        }
    }

    private synchronized void a(int n2, boolean bl2) {
        this.a(n2, 0, true);
    }

    private synchronized void a(int n2) {
        this.a(n2, true);
    }

    private synchronized void b(int n2, boolean bl2) {
        this.a(n2, 1, bl2);
    }

    private synchronized void b(int n2) {
        this.b(n2, true);
    }

    public final synchronized void e() {
        this.b();
        if (this.p > 0) {
            this.p();
        }
        do {
            this.J = (this.J + 1) % this.I.length;
        } while (this.I[this.J].getDescription().indexOf("Playback") == -1);
        if (this.h != null) {
            bd_0.a(AudioSystem.getMixer(this.I[this.J]));
        }
        if (this.j != null) {
            bi_0.a(AudioSystem.getMixer(this.I[this.J]));
        }
        if (this.l != null) {
            Vv3.a(AudioSystem.getMixer(this.I[this.J]));
        }
        if (this.n != null) {
            String[] stringArray = this.n.c();
            int n2 = -1;
            for (int i2 = 0; i2 < stringArray.length; ++i2) {
                if (!stringArray[i2].equals(new String(this.I[this.J].getName().getBytes("ISO-8859-1")))) continue;
                this.n.a(i2);
                n2 = i2;
                break;
            }
            if (n2 == -1) {
                this.n.a(0);
            }
        }
        this.a(0, new String(this.I[this.J].getName().getBytes("ISO-8859-1")), 9);
        this.n();
    }

    public final synchronized void f() {
        if (this.p == 0) {
            return;
        }
        this.b();
        this.p();
        do {
            this.K = (this.K + 1) % this.I.length;
        } while (this.I[this.K].getDescription().indexOf("Playback") == -1);
        if (this.i != null) {
            bf_0.a(AudioSystem.getMixer(this.I[this.K]));
        }
        if (this.k != null) {
            bl_0.a(AudioSystem.getMixer(this.I[this.K]));
        }
        if (this.m != null) {
            Vv4.a(AudioSystem.getMixer(this.I[this.K]));
        }
        if (this.n != null) {
            String[] stringArray = this.n.c();
            int n2 = -1;
            for (int i2 = 0; i2 < stringArray.length; ++i2) {
                if (!stringArray[i2].equals(new String(this.I[this.K].getName().getBytes("ISO-8859-1")))) continue;
                this.n.a(i2);
                n2 = i2;
                break;
            }
            if (n2 == -1) {
                this.n.a(0);
            }
        }
        this.a(1, new String(this.I[this.K].getName().getBytes("ISO-8859-1")), 9);
        this.o();
    }

    public final synchronized void g() {
        Object object;
        Object object2;
        int n2;
        Object object3;
        this.q.clear();
        if (this.p == 2) {
            this.r.clear();
        }
        this.w = true;
        try {
            object3 = new aj_0();
            n2 = -1;
            object2 = object3;
            ((aj_0)object3).b = n2;
            this.q.put(object3);
            if (this.p == 2) {
                this.r.put(object3);
            }
        }
        catch (Exception exception) {}
        if (this.h != null) {
            object3 = this.h;
            if (bd_0.d != null) {
                bd_0.d.close();
                bd_0.d = null;
                if (((bd_0)object3).j != null) {
                    object = new az_0();
                    new az_0().pHandleData = ((bd_0)object3).j.pHandleData;
                    object.u32Check = ((bd_0)object3).j.u32Check;
                    try {
                        ((bd_0)object3).h.ve_ttsUnInitialize((az_0)((Object)object));
                    }
                    catch (Exception exception) {}
                    ((bd_0)object3).j = null;
                }
                ((bd_0)object3).i.vplatform_ReleaseInterfaces(((bd_0)object3).k);
                ((bd_0)object3).h = null;
                ((bd_0)object3).i = null;
            }
        }
        if (this.j != null) {
            object3 = this.j;
            ((bi_0)object3).k.PostThreadMessageA(((bi_0)object3).j, 1030, 0, 0);
            bi_0.c.clear();
            try {
                object = new bT();
                n2 = -2;
                object2 = object;
                ((bT)object).a = n2;
                bi_0.c.put(object);
            }
            catch (Exception exception) {}
            while (!((bi_0)object3).h) {
                try {
                    Thread.sleep(1L);
                }
                catch (Exception exception) {}
            }
            try {
                ((bi_0)object3).l.join();
            }
            catch (Exception exception) {}
            bi_0.b.stop();
            bi_0.b.flush();
            bi_0.b.close();
        }
        if (this.l != null) {
            this.l.b();
        }
        if (this.n != null) {
            object3 = this.n;
            Dispatch.putRef((Dispatch)((ai_0)object3).a, (String)"AudioOutputStream", null);
            ((ai_0)object3).b = true;
        }
        if (this.i != null) {
            object3 = this.i;
            if (bf_0.d != null) {
                bf_0.d.close();
                bf_0.d = null;
                if (((bf_0)object3).j != null) {
                    object = new az_0();
                    new az_0().pHandleData = ((bf_0)object3).j.pHandleData;
                    object.u32Check = ((bf_0)object3).j.u32Check;
                    try {
                        ((bf_0)object3).h.ve_ttsUnInitialize((az_0)((Object)object));
                    }
                    catch (Exception exception) {}
                    ((bf_0)object3).j = null;
                }
                ((bf_0)object3).i.vplatform_ReleaseInterfaces(((bf_0)object3).k);
                ((bf_0)object3).h = null;
                ((bf_0)object3).i = null;
            }
        }
        if (this.k != null) {
            object3 = this.k;
            ((bl_0)object3).j.PostThreadMessageA(((bl_0)object3).i, 1030, 0, 0);
            bl_0.b.clear();
            try {
                object = new bT();
                n2 = -2;
                object2 = object;
                ((bT)object).a = n2;
                bl_0.b.put(object);
            }
            catch (Exception exception) {}
            while (!((bl_0)object3).g) {
                try {
                    Thread.sleep(1L);
                }
                catch (Exception exception) {}
            }
            try {
                ((bl_0)object3).k.join();
            }
            catch (Exception exception) {}
            bl_0.a.stop();
            bl_0.a.flush();
            bl_0.a.close();
        }
        if (this.m != null) {
            this.m.a();
        }
    }

    /*
     * Unable to fully structure code
     */
    public final synchronized void h() {
        block16: {
            block20: {
                block17: {
                    block18: {
                        block19: {
                            block15: {
                                if (this.x == 3) {
                                    while (true) {
                                        try {
                                            this.b(0);
                                            return;
                                        }
                                        catch (Exception v0) {
                                            continue;
                                        }
                                        break;
                                    }
                                }
                                var1_1 = (bh_0)this.d.get(this.f);
                                if (this.x != 0) break block15;
                                var2_2 = var1_1;
                                if (var2_2.b < 100) {
                                    var2_2 = var1_1;
                                    var3_5 = var2_2.b + 1;
                                    var2_2 = var1_1;
                                    var1_1.b = var3_5;
                                }
                                var2_2 = var1_1;
                                if (var2_2.b == 100) {
                                    var2_2 = var1_1;
                                    this.a(0, Trans.e(var2_2.b + "\u6700\u5927"), 9);
                                } else {
                                    var2_2 = var1_1;
                                    this.a(0, Trans.e(var2_2.b + "\u589e\u5927"), 9);
                                }
                                break block16;
                            }
                            if (this.x != 1) break block17;
                            var2_3 = var1_1;
                            if (var2_3.c >= 100) break block18;
                            var2_3 = var1_1;
                            if (var2_3.a != 0) break block19;
                            var2_3 = var1_1;
                            var3_6 = var2_3.c + 1;
                            var2_3 = var1_1;
                            var1_1.c = var3_6;
                            break block18;
                        }
                        var2_3 = var1_1;
                        if (var2_3.a == 1) ** GOTO lbl-1000
                        var2_3 = var1_1;
                        if (var2_3.a == 3) lbl-1000:
                        // 2 sources

                        {
                            var2_3 = var1_1;
                            var3_7 = var2_3.c + 2;
                            var2_3 = var1_1;
                            var1_1.c = var3_7;
                        } else {
                            var2_3 = var1_1;
                            var3_8 = (var2_3.c / 5 + 1) * 5;
                            var2_3 = var1_1;
                            var1_1.c = var3_8;
                        }
                    }
                    var2_3 = var1_1;
                    if (var2_3.c == 100) {
                        var2_3 = var1_1;
                        this.a(0, Trans.e(var2_3.c + "\u6700\u5feb"), 9);
                    } else {
                        var2_3 = var1_1;
                        this.a(0, Trans.e(var2_3.c + "\u52a0\u5feb"), 9);
                    }
                    break block16;
                }
                var2_4 = var1_1;
                if (var2_4.d >= 100) break block20;
                var2_4 = var1_1;
                if (var2_4.a <= 1) ** GOTO lbl-1000
                var2_4 = var1_1;
                if (var2_4.a == 3) lbl-1000:
                // 2 sources

                {
                    var2_4 = var1_1;
                    var3_9 = var2_4.d + 1;
                    var2_4 = var1_1;
                    var1_1.d = var3_9;
                } else {
                    var2_4 = var1_1;
                    var3_10 = (var2_4.d / 5 + 1) * 5;
                    var2_4 = var1_1;
                    var1_1.d = var3_10;
                }
            }
            var2_4 = var1_1;
            if (var2_4.d == 100) {
                var2_4 = var1_1;
                this.a(0, Trans.e(var2_4.d + "\u6700\u9ad8"), 9);
            } else {
                var2_4 = var1_1;
                this.a(0, Trans.e(var2_4.d + "\u5347\u9ad8"), 9);
            }
        }
        this.n();
    }

    /*
     * Unable to fully structure code
     */
    public final synchronized void i() {
        block16: {
            block20: {
                block17: {
                    block18: {
                        block19: {
                            block15: {
                                if (this.y == 3) {
                                    while (true) {
                                        try {
                                            this.b(1);
                                            return;
                                        }
                                        catch (Exception v0) {
                                            continue;
                                        }
                                        break;
                                    }
                                }
                                var1_1 = (bh_0)this.e.get(this.g);
                                if (this.y != 0) break block15;
                                var2_2 = var1_1;
                                if (var2_2.b < 100) {
                                    var2_2 = var1_1;
                                    var3_5 = var2_2.b + 1;
                                    var2_2 = var1_1;
                                    var1_1.b = var3_5;
                                }
                                var2_2 = var1_1;
                                if (var2_2.b == 100) {
                                    var2_2 = var1_1;
                                    this.a(1, Trans.e(var2_2.b + "\u6700\u5927"), 9);
                                } else {
                                    var2_2 = var1_1;
                                    this.a(1, Trans.e(var2_2.b + "\u589e\u5927"), 9);
                                }
                                break block16;
                            }
                            if (this.y != 1) break block17;
                            var2_3 = var1_1;
                            if (var2_3.c >= 100) break block18;
                            var2_3 = var1_1;
                            if (var2_3.a != 0) break block19;
                            var2_3 = var1_1;
                            var3_6 = var2_3.c + 1;
                            var2_3 = var1_1;
                            var1_1.c = var3_6;
                            break block18;
                        }
                        var2_3 = var1_1;
                        if (var2_3.a == 1) ** GOTO lbl-1000
                        var2_3 = var1_1;
                        if (var2_3.a == 3) lbl-1000:
                        // 2 sources

                        {
                            var2_3 = var1_1;
                            var3_7 = var2_3.c + 2;
                            var2_3 = var1_1;
                            var1_1.c = var3_7;
                        } else {
                            var2_3 = var1_1;
                            var3_8 = (var2_3.c / 5 + 1) * 5;
                            var2_3 = var1_1;
                            var1_1.c = var3_8;
                        }
                    }
                    var2_3 = var1_1;
                    if (var2_3.c == 100) {
                        var2_3 = var1_1;
                        this.a(1, Trans.e(var2_3.c + "\u6700\u5feb"), 9);
                    } else {
                        var2_3 = var1_1;
                        this.a(1, Trans.e(var2_3.c + "\u52a0\u5feb"), 9);
                    }
                    break block16;
                }
                var2_4 = var1_1;
                if (var2_4.d >= 100) break block20;
                var2_4 = var1_1;
                if (var2_4.a <= 1) ** GOTO lbl-1000
                var2_4 = var1_1;
                if (var2_4.a == 3) lbl-1000:
                // 2 sources

                {
                    var2_4 = var1_1;
                    var3_9 = var2_4.d + 1;
                    var2_4 = var1_1;
                    var1_1.d = var3_9;
                } else {
                    var2_4 = var1_1;
                    var3_10 = (var2_4.d / 5 + 1) * 5;
                    var2_4 = var1_1;
                    var1_1.d = var3_10;
                }
            }
            var2_4 = var1_1;
            if (var2_4.d == 100) {
                var2_4 = var1_1;
                this.a(1, Trans.e(var2_4.d + "\u6700\u9ad8"), 9);
            } else {
                var2_4 = var1_1;
                this.a(1, Trans.e(var2_4.d + "\u5347\u9ad8"), 9);
            }
        }
        this.o();
    }

    /*
     * Unable to fully structure code
     */
    public final synchronized void j() {
        block16: {
            block20: {
                block17: {
                    block18: {
                        block19: {
                            block15: {
                                if (this.x == 3) {
                                    while (true) {
                                        try {
                                            this.a(0);
                                            return;
                                        }
                                        catch (Exception v0) {
                                            continue;
                                        }
                                        break;
                                    }
                                }
                                var1_1 = (bh_0)this.d.get(this.f);
                                if (this.x != 0) break block15;
                                var2_2 = var1_1;
                                if (var2_2.b > 20) {
                                    var2_2 = var1_1;
                                    var3_5 = var2_2.b - 1;
                                    var2_2 = var1_1;
                                    var1_1.b = var3_5;
                                }
                                var2_2 = var1_1;
                                if (var2_2.b == 20) {
                                    var2_2 = var1_1;
                                    this.a(0, Trans.e(var2_2.b + "\u6700\u5c0f"), 9);
                                } else {
                                    var2_2 = var1_1;
                                    this.a(0, Trans.e(var2_2.b + "\u51cf\u5c0f"), 9);
                                }
                                break block16;
                            }
                            if (this.x != 1) break block17;
                            var2_3 = var1_1;
                            if (var2_3.c <= 0) break block18;
                            var2_3 = var1_1;
                            if (var2_3.a != 0) break block19;
                            var2_3 = var1_1;
                            var3_6 = var2_3.c - 1;
                            var2_3 = var1_1;
                            var1_1.c = var3_6;
                            break block18;
                        }
                        var2_3 = var1_1;
                        if (var2_3.a == 1) ** GOTO lbl-1000
                        var2_3 = var1_1;
                        if (var2_3.a == 3) lbl-1000:
                        // 2 sources

                        {
                            var2_3 = var1_1;
                            var3_7 = var2_3.c - 2;
                            var2_3 = var1_1;
                            var1_1.c = var3_7;
                        } else {
                            var2_3 = var1_1;
                            var3_8 = (var2_3.c / 5 - 1) * 5;
                            var2_3 = var1_1;
                            var1_1.c = var3_8;
                        }
                    }
                    var2_3 = var1_1;
                    if (var2_3.c == 0) {
                        var2_3 = var1_1;
                        this.a(0, Trans.e(var2_3.c + "\u6700\u6162"), 9);
                    } else {
                        var2_3 = var1_1;
                        this.a(0, Trans.e(var2_3.c + "\u51cf\u6162"), 9);
                    }
                    break block16;
                }
                var2_4 = var1_1;
                if (var2_4.d <= 0) break block20;
                var2_4 = var1_1;
                if (var2_4.a <= 1) ** GOTO lbl-1000
                var2_4 = var1_1;
                if (var2_4.a == 3) lbl-1000:
                // 2 sources

                {
                    var2_4 = var1_1;
                    var3_9 = var2_4.d - 1;
                    var2_4 = var1_1;
                    var1_1.d = var3_9;
                } else {
                    var2_4 = var1_1;
                    var3_10 = (var2_4.d / 5 - 1) * 5;
                    var2_4 = var1_1;
                    var1_1.d = var3_10;
                }
            }
            var2_4 = var1_1;
            if (var2_4.d == 0) {
                var2_4 = var1_1;
                this.a(0, Trans.e(var2_4.d + "\u6700\u4f4e"), 9);
            } else {
                var2_4 = var1_1;
                this.a(0, Trans.e(var2_4.d + "\u964d\u4f4e"), 9);
            }
        }
        this.n();
    }

    /*
     * Unable to fully structure code
     */
    public final synchronized void k() {
        block16: {
            block20: {
                block17: {
                    block18: {
                        block19: {
                            block15: {
                                if (this.y == 3) {
                                    while (true) {
                                        try {
                                            this.a(1);
                                            return;
                                        }
                                        catch (Exception v0) {
                                            continue;
                                        }
                                        break;
                                    }
                                }
                                var1_1 = (bh_0)this.e.get(this.g);
                                if (this.y != 0) break block15;
                                var2_2 = var1_1;
                                if (var2_2.b > 20) {
                                    var2_2 = var1_1;
                                    var3_5 = var2_2.b - 1;
                                    var2_2 = var1_1;
                                    var1_1.b = var3_5;
                                }
                                var2_2 = var1_1;
                                if (var2_2.b == 20) {
                                    var2_2 = var1_1;
                                    this.a(1, Trans.e(var2_2.b + "\u6700\u5c0f"), 9);
                                } else {
                                    var2_2 = var1_1;
                                    this.a(1, Trans.e(var2_2.b + "\u51cf\u5c0f"), 9);
                                }
                                break block16;
                            }
                            if (this.y != 1) break block17;
                            var2_3 = var1_1;
                            if (var2_3.c <= 0) break block18;
                            var2_3 = var1_1;
                            if (var2_3.a != 0) break block19;
                            var2_3 = var1_1;
                            var3_6 = var2_3.c - 1;
                            var2_3 = var1_1;
                            var1_1.c = var3_6;
                            break block18;
                        }
                        var2_3 = var1_1;
                        if (var2_3.a == 1) ** GOTO lbl-1000
                        var2_3 = var1_1;
                        if (var2_3.a == 3) lbl-1000:
                        // 2 sources

                        {
                            var2_3 = var1_1;
                            var3_7 = var2_3.c - 2;
                            var2_3 = var1_1;
                            var1_1.c = var3_7;
                        } else {
                            var2_3 = var1_1;
                            var3_8 = (var2_3.c / 5 - 1) * 5;
                            var2_3 = var1_1;
                            var1_1.c = var3_8;
                        }
                    }
                    var2_3 = var1_1;
                    if (var2_3.c == 0) {
                        var2_3 = var1_1;
                        this.a(1, Trans.e(var2_3.c + "\u6700\u6162"), 9);
                    } else {
                        var2_3 = var1_1;
                        this.a(1, Trans.e(var2_3.c + "\u51cf\u6162"), 9);
                    }
                    break block16;
                }
                var2_4 = var1_1;
                if (var2_4.d <= 0) break block20;
                var2_4 = var1_1;
                if (var2_4.a <= 1) ** GOTO lbl-1000
                var2_4 = var1_1;
                if (var2_4.a == 3) lbl-1000:
                // 2 sources

                {
                    var2_4 = var1_1;
                    var3_9 = var2_4.d - 1;
                    var2_4 = var1_1;
                    var1_1.d = var3_9;
                } else {
                    var2_4 = var1_1;
                    var3_10 = (var2_4.d / 5 - 1) * 5;
                    var2_4 = var1_1;
                    var1_1.d = var3_10;
                }
            }
            var2_4 = var1_1;
            if (var2_4.d == 0) {
                var2_4 = var1_1;
                this.a(1, Trans.e(var2_4.d + "\u6700\u4f4e"), 9);
            } else {
                var2_4 = var1_1;
                this.a(1, Trans.e(var2_4.d + "\u964d\u4f4e"), 9);
            }
        }
        this.o();
    }

    public final String l() {
        return this.u;
    }
}

