/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.jacob.com.Dispatch
 *  game.Nn
 *  game.Trans
 *  game.Vv3
 *  game.Vv4
 *  game.aI
 *  game.aJ
 *  game.aT
 *  game.aU
 *  game.aZ
 *  game.al
 *  game.bD
 *  game.bF
 *  game.bH
 *  game.bI
 *  game.bL
 *  game.bT
 *  game.i
 */
package game;

import com.jacob.com.Dispatch;
import game.Nn;
import game.Trans;
import game.Vv3;
import game.Vv4;
import game.aI;
import game.aJ;
import game.aT;
import game.aU;
import game.aZ;
import game.al;
import game.bD;
import game.bF;
import game.bH;
import game.bI;
import game.bL;
import game.bT;
import game.i;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.concurrent.LinkedBlockingQueue;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.Mixer;

public final class aS
implements Runnable {
    private static aS z = null;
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
    bD h = null;
    bF i = null;
    bI j = null;
    bL k = null;
    Vv3 l = null;
    Vv4 m = null;
    aI n;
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
    private Thread L = new aT(this);
    private Thread M = new aU(this);
    int x = 0;
    int y = 0;

    public static void a(aS aS2) {
        z = aS2;
    }

    public static aS a() {
        return z;
    }

    public aS() {
        int n;
        Object object;
        bH bH2;
        int n2;
        Object object2;
        bH bH3 = new File("config/voice.ini");
        if (bH3.exists()) {
            int n3 = (int)bH3.length();
            object2 = new byte[n3];
            bH3 = new FileInputStream((File)bH3);
            bH3.read((byte[])object2);
            bH3.close();
            String string = new String((byte[])object2, "utf-8");
            bH3 = string.split("\r\n\r\n");
            if (((String[])bH3).length >= 2 && bH3[0].trim().length() > 0) {
                int n4 = bH3[0].indexOf("\r\n");
                if (n4 != -1) {
                    object2 = bH3[0].substring(0, n4);
                    for (n2 = 0; n2 < this.I.length; ++n2) {
                        if (!((String)object2).equals(new String(this.I[n2].getName().getBytes("ISO-8859-1")))) continue;
                        this.J = n2;
                        break;
                    }
                    this.C = bH3[0].substring(n4 + 2, bH3[0].length());
                } else {
                    this.C = bH3[0];
                }
                for (int j = 1; j < ((String[])bH3).length; ++j) {
                    String[] stringArray;
                    String[] stringArray2 = bH3[j].split("\r\n");
                    if (stringArray2.length != 2 || (stringArray = stringArray2[1].split(",")).length != 4) continue;
                    bH2 = new bH();
                    String string2 = stringArray2[0].substring(stringArray2[0].indexOf("_") + 1, stringArray2[0].length());
                    object = bH2;
                    bH2.e = string2;
                    n = Integer.parseInt(stringArray[0]);
                    object = bH2;
                    bH2.a = n;
                    n = Integer.parseInt(stringArray[1]);
                    object = bH2;
                    bH2.b = n;
                    n = Integer.parseInt(stringArray[2]);
                    object = bH2;
                    bH2.c = n;
                    n = Integer.parseInt(stringArray[3]);
                    object = bH2;
                    bH2.d = n;
                    this.A.put(stringArray2[0], bH2);
                }
            }
        }
        this.f = -1;
        if (!new File("vl").exists()) {
            this.h = null;
        } else {
            try {
                this.h = new bD(AudioSystem.getMixer(this.I[this.J]));
                this.G.put("Female", "\u751c\u751c");
                this.G.put("Ting-Ting", "\u5a77\u5a77");
                this.G.put("Mei-Jia", "\u7f8e\u4f73");
                this.G.put("Yu-Shu", "\u96e8\u6dd1");
                this.G.put("Li-Li", "\u5c0f\u4e3d");
                ArrayList arrayList = this.h.a();
                for (int j = 0; j < arrayList.size(); ++j) {
                    if (this.C.equals("0_" + (String)arrayList.get(j))) {
                        this.f = this.d.size();
                    }
                    if (this.A.containsKey("0_" + (String)arrayList.get(j))) {
                        this.d.add(this.A.get("0_" + (String)arrayList.get(j)));
                        continue;
                    }
                    bH3 = new bH();
                    String string = (String)arrayList.get(j);
                    object = bH3;
                    bH3.e = string;
                    n = 80;
                    object = bH3;
                    bH3.b = n;
                    n = 60;
                    object = bH3;
                    bH3.c = n;
                    this.d.add(bH3);
                    object = bH3;
                    this.A.put("0_" + object.e, bH3);
                }
            }
            catch (Exception exception) {
                this.h = null;
            }
        }
        try {
            this.j = new bI(AudioSystem.getMixer(this.I[this.J]));
            for (int j = 1; j <= 8; ++j) {
                this.b.put(this.E[j - 1], j);
                if (this.C.equals("1_" + this.E[j - 1])) {
                    this.f = this.d.size();
                }
                if (this.A.containsKey("1_" + this.E[j - 1])) {
                    this.d.add(this.A.get("1_" + this.E[j - 1]));
                    continue;
                }
                this.j.b(j);
                object2 = new bH();
                n = 1;
                object = object2;
                ((bH)object2).a = n;
                String string = this.E[j - 1];
                object = object2;
                ((bH)object2).e = string;
                n = this.j.a(7);
                object = object2;
                ((bH)object2).b = n;
                n = 30;
                object = object2;
                ((bH)object2).c = n;
                n = this.j.a(2);
                object = object2;
                ((bH)object2).d = n;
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
            for (int j = 1; j <= 8; ++j) {
                this.c.put(this.F[j - 1], j);
                if (this.C.equals("3_" + this.F[j - 1])) {
                    this.f = this.d.size();
                }
                if (this.A.containsKey("3_" + this.F[j - 1])) {
                    this.d.add(this.A.get("3_" + this.F[j - 1]));
                    continue;
                }
                this.l.b(j);
                object2 = new bH();
                n = 3;
                object = object2;
                ((bH)object2).a = n;
                String string = this.F[j - 1];
                object = object2;
                ((bH)object2).e = string;
                n = this.l.a(7);
                object = object2;
                ((bH)object2).b = n;
                n = 30;
                object = object2;
                ((bH)object2).c = n;
                n = this.l.a(2);
                object = object2;
                ((bH)object2).d = n;
                this.d.add(object2);
                object = object2;
                this.A.put("3_" + object.e, object2);
            }
        }
        catch (Exception exception) {
            this.l = null;
        }
        try {
            this.n = new aI();
            bH bH4 = this.n.c();
            for (int j = 0; j < ((String[])bH4).length; ++j) {
                if (!bH4[j].equals(new String(this.I[this.J].getName().getBytes("ISO-8859-1")))) continue;
                this.n.a(j);
                break;
            }
            object2 = this.n.b();
            this.H.put("Microsoft Lili - Chinese (China)", "Microsoft Lili");
            this.H.put("Girl XiaoKun", "\u5c0f\u6606");
            this.H.put("ScanSoft Mei-Ling_Full_22kHz", "\u7f8e\u7433");
            this.H.put("VW Hui", "\u6167\u6167");
            this.H.put("VW Liang", "\u5c0f\u4eae");
            this.H.put("VW Wang", "\u5c0f\u738b");
            for (int j = 0; j < ((Object)object2).length; ++j) {
                if (((String)object2[j]).indexOf("Mary") != -1 || ((String)object2[j]).indexOf("Mike") != -1 || ((String)object2[j]).indexOf("English") != -1 || ((String)object2[j]).indexOf("Tom") != -1 || ((String)object2[j]).indexOf("Julie") != -1 || ((String)object2[j]).indexOf("Paul") != -1 || ((String)object2[j]).indexOf("Daniel") != -1 || ((String)object2[j]).indexOf("Jennifer") != -1 || ((String)object2[j]).indexOf("Bridget") != -1 || ((String)object2[j]).indexOf("Kate") != -1) continue;
                if (this.C.equals("2_" + (String)object2[j])) {
                    this.f = this.d.size();
                }
                if (this.A.containsKey("2_" + (String)object2[j])) {
                    this.d.add(this.A.get("2_" + (String)object2[j]));
                    continue;
                }
                bH4 = new bH();
                n = 2;
                object = bH4;
                bH4.a = n;
                Object object3 = object2[j];
                object = bH4;
                bH4.e = object3;
                n = 90;
                object = bH4;
                bH4.b = n;
                n = 70;
                object = bH4;
                bH4.c = n;
                this.d.add(bH4);
                object = bH4;
                this.A.put("2_" + object.e, bH4);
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
        Object object4 = new File("config/voice2.ini");
        if (((File)object4).exists()) {
            int n5 = (int)((File)object4).length();
            object2 = new byte[n5];
            object4 = new FileInputStream((File)object4);
            ((FileInputStream)object4).read((byte[])object2);
            ((FileInputStream)object4).close();
            String string = new String((byte[])object2, "utf-8");
            object4 = string.split("\r\n\r\n");
            if (((String[])object4).length >= 2 && object4[0].trim().length() > 0) {
                int n6 = ((String)object4[0]).indexOf("\r\n");
                if (n6 != -1) {
                    object2 = ((String)object4[0]).substring(0, n6);
                    for (n2 = 0; n2 < this.I.length; ++n2) {
                        if (!((String)object2).equals(new String(this.I[n2].getName().getBytes("ISO-8859-1")))) continue;
                        this.K = n2;
                        break;
                    }
                    this.D = ((String)object4[0]).substring(n6 + 2, ((String)object4[0]).length());
                } else {
                    this.D = object4[0];
                }
                for (int j = 1; j < ((Object)object4).length; ++j) {
                    String[] stringArray;
                    String[] stringArray3 = ((String)object4[j]).split("\r\n");
                    if (stringArray3.length != 2 || (stringArray = stringArray3[1].split(",")).length != 4) continue;
                    bH2 = new bH();
                    String string3 = stringArray3[0].substring(stringArray3[0].indexOf("_") + 1, stringArray3[0].length());
                    object = bH2;
                    bH2.e = string3;
                    n = Integer.parseInt(stringArray[0]);
                    object = bH2;
                    bH2.a = n;
                    n = Integer.parseInt(stringArray[1]);
                    object = bH2;
                    bH2.b = n;
                    n = Integer.parseInt(stringArray[2]);
                    object = bH2;
                    bH2.c = n;
                    n = Integer.parseInt(stringArray[3]);
                    object = bH2;
                    bH2.d = n;
                    this.B.put(stringArray3[0], bH2);
                }
            }
        }
        this.g = -1;
        if (this.p == 0) {
            if (this.h != null) {
                try {
                    ArrayList arrayList = this.h.a();
                    for (int j = 0; j < arrayList.size(); ++j) {
                        if (this.D.equals("0_" + (String)arrayList.get(j))) {
                            this.g = this.e.size();
                        }
                        if (this.B.containsKey("0_" + (String)arrayList.get(j))) {
                            this.e.add(this.B.get("0_" + (String)arrayList.get(j)));
                            continue;
                        }
                        object4 = new bH();
                        String string = (String)arrayList.get(j);
                        object = object4;
                        ((bH)object4).e = string;
                        n = 80;
                        object = object4;
                        ((bH)object4).b = n;
                        n = 60;
                        object = object4;
                        ((bH)object4).c = n;
                        this.e.add(object4);
                        object = object4;
                        this.B.put("0_" + object.e, object4);
                    }
                }
                catch (Exception exception) {}
            }
            if (this.j != null) {
                for (int j = 1; j <= 8; ++j) {
                    if (this.D.equals("1_" + this.E[j - 1])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("1_" + this.E[j - 1])) {
                        this.e.add(this.B.get("1_" + this.E[j - 1]));
                        continue;
                    }
                    bH bH5 = new bH();
                    int n7 = 1;
                    object = bH5;
                    bH5.a = n7;
                    String string = this.E[j - 1];
                    object = bH5;
                    bH5.e = string;
                    this.e.add(bH5);
                    object = bH5;
                    this.B.put("1_" + object.e, bH5);
                }
            }
            if (this.l != null) {
                for (int j = 1; j <= 8; ++j) {
                    if (this.D.equals("3_" + this.F[j - 1])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("3_" + this.F[j - 1])) {
                        this.e.add(this.B.get("3_" + this.F[j - 1]));
                        continue;
                    }
                    bH bH6 = new bH();
                    int n8 = 3;
                    object = bH6;
                    bH6.a = n8;
                    String string = this.F[j - 1];
                    object = bH6;
                    bH6.e = string;
                    this.e.add(bH6);
                    object = bH6;
                    this.B.put("3_" + object.e, bH6);
                }
            }
            if (this.n != null) {
                String[] stringArray = this.n.b();
                for (int j = 0; j < stringArray.length; ++j) {
                    if (stringArray[j].indexOf("Mary") != -1 || stringArray[j].indexOf("Mike") != -1 || stringArray[j].indexOf("English") != -1 || stringArray[j].indexOf("Tom") != -1 || stringArray[j].indexOf("Julie") != -1 || stringArray[j].indexOf("Paul") != -1 || stringArray[j].indexOf("Daniel") != -1 || stringArray[j].indexOf("Jennifer") != -1 || stringArray[j].indexOf("Bridget") != -1 || stringArray[j].indexOf("Kate") != -1) continue;
                    if (this.D.equals("2_" + stringArray[j])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("2_" + stringArray[j])) {
                        this.e.add(this.B.get("2_" + stringArray[j]));
                        continue;
                    }
                    object4 = new bH();
                    int n9 = 2;
                    object = object4;
                    ((bH)object4).a = n9;
                    String string = stringArray[j];
                    object = object4;
                    ((bH)object4).e = string;
                    int n10 = 90;
                    object = object4;
                    ((bH)object4).b = n10;
                    n10 = 70;
                    object = object4;
                    ((bH)object4).c = n10;
                    this.e.add(object4);
                    object = object4;
                    this.B.put("2_" + object.e, object4);
                }
            }
        } else {
            if (!new File("vl").exists()) {
                this.i = null;
            } else {
                try {
                    this.i = new bF(AudioSystem.getMixer(this.I[this.K]));
                    ArrayList arrayList = this.i.a();
                    for (int j = 0; j < arrayList.size(); ++j) {
                        if (this.D.equals("0_" + (String)arrayList.get(j))) {
                            this.g = this.e.size();
                        }
                        if (this.B.containsKey("0_" + (String)arrayList.get(j))) {
                            this.e.add(this.B.get("0_" + (String)arrayList.get(j)));
                            continue;
                        }
                        object4 = new bH();
                        String string = (String)arrayList.get(j);
                        object = object4;
                        ((bH)object4).e = string;
                        n = 80;
                        object = object4;
                        ((bH)object4).b = n;
                        n = 60;
                        object = object4;
                        ((bH)object4).c = n;
                        this.e.add(object4);
                        object = object4;
                        this.B.put("0_" + object.e, object4);
                    }
                }
                catch (Exception exception) {
                    this.i = null;
                }
            }
            try {
                this.k = new bL(AudioSystem.getMixer(this.I[this.K]));
                for (int j = 1; j <= 8; ++j) {
                    if (this.D.equals("1_" + this.E[j - 1])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("1_" + this.E[j - 1])) {
                        this.e.add(this.B.get("1_" + this.E[j - 1]));
                        continue;
                    }
                    this.k.b(j);
                    bH bH7 = new bH();
                    n = 1;
                    object = bH7;
                    bH7.a = n;
                    String string = this.E[j - 1];
                    object = bH7;
                    bH7.e = string;
                    n = this.k.a(7);
                    object = bH7;
                    bH7.b = n;
                    n = 30;
                    object = bH7;
                    bH7.c = n;
                    n = this.k.a(2);
                    object = bH7;
                    bH7.d = n;
                    this.e.add(bH7);
                    object = bH7;
                    this.B.put("1_" + object.e, bH7);
                }
            }
            catch (Exception exception) {
                this.k = null;
            }
            try {
                this.m = new Vv4(AudioSystem.getMixer(this.I[this.K]));
                for (int j = 1; j <= 8; ++j) {
                    if (this.D.equals("3_" + this.F[j - 1])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("3_" + this.F[j - 1])) {
                        this.e.add(this.B.get("3_" + this.F[j - 1]));
                        continue;
                    }
                    this.m.b(j);
                    bH bH8 = new bH();
                    n = 3;
                    object = bH8;
                    bH8.a = n;
                    String string = this.F[j - 1];
                    object = bH8;
                    bH8.e = string;
                    n = this.m.a(7);
                    object = bH8;
                    bH8.b = n;
                    n = 30;
                    object = bH8;
                    bH8.c = n;
                    n = this.m.a(2);
                    object = bH8;
                    bH8.d = n;
                    this.e.add(bH8);
                    object = bH8;
                    this.B.put("3_" + object.e, bH8);
                }
            }
            catch (Exception exception) {
                this.m = null;
            }
            if (this.n != null) {
                String[] stringArray = this.n.b();
                for (int j = 0; j < stringArray.length; ++j) {
                    if (stringArray[j].indexOf("Mary") != -1 || stringArray[j].indexOf("Mike") != -1 || stringArray[j].indexOf("English") != -1 || stringArray[j].indexOf("Tom") != -1 || stringArray[j].indexOf("Julie") != -1 || stringArray[j].indexOf("Paul") != -1 || stringArray[j].indexOf("Daniel") != -1 || stringArray[j].indexOf("Jennifer") != -1 || stringArray[j].indexOf("Bridget") != -1 || stringArray[j].indexOf("Kate") != -1) continue;
                    if (this.D.equals("2_" + stringArray[j])) {
                        this.g = this.e.size();
                    }
                    if (this.B.containsKey("2_" + stringArray[j])) {
                        this.e.add(this.B.get("2_" + stringArray[j]));
                        continue;
                    }
                    object4 = new bH();
                    n = 2;
                    object = object4;
                    ((bH)object4).a = n;
                    String string = stringArray[j];
                    object = object4;
                    ((bH)object4).e = string;
                    n = 90;
                    object = object4;
                    ((bH)object4).b = n;
                    n = 70;
                    object = object4;
                    ((bH)object4).c = n;
                    this.e.add(object4);
                    object = object4;
                    this.B.put("2_" + object.e, object4);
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
        if (((File)(object4 = new File("config/autoTo.ini"))).exists()) {
            int n11 = (int)((File)object4).length();
            byte[] byArray = new byte[n11];
            object4 = new FileInputStream((File)object4);
            ((FileInputStream)object4).read(byArray);
            ((FileInputStream)object4).close();
            String string = new String(byArray, "utf-8").trim();
            if (al.a((String)string)) {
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
                aJ aJ2 = new aJ();
                int n = -2;
                aJ aJ3 = aJ2;
                aJ2.b = n;
                this.q.put(aJ2);
                return;
            }
        } else if (this.q.size() == 0 || this.r.size() == 0) {
            aJ aJ4 = new aJ();
            int n = -2;
            aJ aJ5 = aJ4;
            aJ4.b = n;
            if (this.q.size() == 0) {
                this.q.put(aJ4);
            }
            if (this.r.size() == 0) {
                this.r.put(aJ4);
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
                bH bH2 = (bH)this.A.get(object);
                StringBuilder stringBuilder2 = stringBuilder.append("\r\n\r\n").append((String)object).append("\r\n");
                bH bH3 = bH2;
                object = bH3;
                bH bH4 = bH2;
                object = bH4;
                bH bH5 = bH2;
                object = bH5;
                object = bH2;
                stringBuilder2.append(bH3.a).append(",").append(bH4.b).append(",").append(bH5.c).append(",").append(((bH)object).d);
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
                bH bH2 = (bH)this.B.get(object);
                StringBuilder stringBuilder2 = stringBuilder.append("\r\n\r\n").append((String)object).append("\r\n");
                bH bH3 = bH2;
                object = bH3;
                bH bH4 = bH2;
                object = bH4;
                bH bH5 = bH2;
                object = bH5;
                object = bH2;
                stringBuilder2.append(bH3.a).append(",").append(bH4.b).append(",").append(bH5.c).append(",").append(((bH)object).d);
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
    public final synchronized void a(aJ[] var1_1) {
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
                                        var6_2 = var4_10 = (aJ)var2_3[var3_7];
                                        var6_2 = var1_1[0];
                                        if (var4_10.b >= var6_2.b) continue;
                                        this.q.remove(var4_10);
                                    }
                                } else {
                                    var2_3 = this.r.toArray();
                                    for (var3_7 = 0; var3_7 < var2_3.length; ++var3_7) {
                                        var6_2 = var4_10 = (aJ)var2_3[var3_7];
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
                            var5_13 = (aJ)var3_8[var4_11];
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
                        var5_14 = (aJ)var3_9[var4_12];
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

    public final synchronized void a(int n, String string, int n2, float f, float f2) {
        if (string.trim().equals("")) {
            return;
        }
        if (f <= -100.0f) {
            f = -99.9f;
        } else if (f >= 100.0f) {
            f = 99.9f;
        }
        if (f2 <= -100.0f) {
            f2 = -99.9f;
        } else if (f2 >= 100.0f) {
            f2 = 99.9f;
        }
        aJ aJ2 = new aJ();
        int n3 = n % 2;
        aJ aJ3 = aJ2;
        aJ2.a = n3;
        if (n >= 2) {
            aJ2.f = 1;
        }
        String string2 = string;
        aJ3 = aJ2;
        aJ2.e = string2;
        int n4 = n2;
        aJ3 = aJ2;
        aJ2.b = n4;
        float f3 = f;
        aJ3 = aJ2;
        aJ2.c = f3;
        f3 = f2;
        aJ3 = aJ2;
        aJ2.d = f3;
        this.a(new aJ[]{aJ2});
    }

    public final synchronized void a(int n, String string, int n2) {
        this.a(n, string, n2, 0.0f, 0.0f);
    }

    public final synchronized void a(String string, int n) {
        this.a(0, string, n, 0.0f, 0.0f);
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
            bI bI2 = this.j;
            bI2.k.PostThreadMessageA(bI2.j, 1026, 0, 0);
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
            bL bL2 = this.k;
            bL2.j.PostThreadMessageA(bL2.i, 1026, 0, 0);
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
                                        v1 = var1_2 = (bH)this.d.get(this.f);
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
                    v6 = var1_3 = (bH)this.e.get(this.g);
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

    private synchronized void a(int n, boolean bl) {
        this.a(n, 0, true);
    }

    private synchronized void a(int n) {
        this.a(n, true);
    }

    private synchronized void b(int n, boolean bl) {
        this.a(n, 1, bl);
    }

    private synchronized void b(int n) {
        this.b(n, true);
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
            bD.a((Mixer)AudioSystem.getMixer(this.I[this.J]));
        }
        if (this.j != null) {
            bI.a((Mixer)AudioSystem.getMixer(this.I[this.J]));
        }
        if (this.l != null) {
            Vv3.a((Mixer)AudioSystem.getMixer(this.I[this.J]));
        }
        if (this.n != null) {
            String[] stringArray = this.n.c();
            int n = -1;
            for (int j = 0; j < stringArray.length; ++j) {
                if (!stringArray[j].equals(new String(this.I[this.J].getName().getBytes("ISO-8859-1")))) continue;
                this.n.a(j);
                n = j;
                break;
            }
            if (n == -1) {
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
            bF.a((Mixer)AudioSystem.getMixer(this.I[this.K]));
        }
        if (this.k != null) {
            bL.a((Mixer)AudioSystem.getMixer(this.I[this.K]));
        }
        if (this.m != null) {
            Vv4.a((Mixer)AudioSystem.getMixer(this.I[this.K]));
        }
        if (this.n != null) {
            String[] stringArray = this.n.c();
            int n = -1;
            for (int j = 0; j < stringArray.length; ++j) {
                if (!stringArray[j].equals(new String(this.I[this.K].getName().getBytes("ISO-8859-1")))) continue;
                this.n.a(j);
                n = j;
                break;
            }
            if (n == -1) {
                this.n.a(0);
            }
        }
        this.a(1, new String(this.I[this.K].getName().getBytes("ISO-8859-1")), 9);
        this.o();
    }

    public final synchronized void g() {
        aZ aZ2;
        aJ aJ2;
        int n;
        aJ aJ3;
        this.q.clear();
        if (this.p == 2) {
            this.r.clear();
        }
        this.w = true;
        try {
            aJ3 = new aJ();
            n = -1;
            aJ2 = aJ3;
            aJ3.b = n;
            this.q.put(aJ3);
            if (this.p == 2) {
                this.r.put(aJ3);
            }
        }
        catch (Exception exception) {}
        if (this.h != null) {
            aJ3 = this.h;
            if (bD.d != null) {
                bD.d.close();
                bD.d = null;
                if (aJ3.j != null) {
                    aZ2 = new aZ();
                    new aZ().pHandleData = aJ3.j.pHandleData;
                    aZ2.u32Check = aJ3.j.u32Check;
                    try {
                        aJ3.h.ve_ttsUnInitialize(aZ2);
                    }
                    catch (Exception exception) {}
                    aJ3.j = null;
                }
                aJ3.i.vplatform_ReleaseInterfaces(aJ3.k);
                aJ3.h = null;
                aJ3.i = null;
            }
        }
        if (this.j != null) {
            aJ3 = this.j;
            aJ3.k.PostThreadMessageA(aJ3.j, 1030, 0, 0);
            bI.c.clear();
            try {
                aZ2 = new bT();
                n = -2;
                aJ2 = aZ2;
                aZ2.a = n;
                bI.c.put(aZ2);
            }
            catch (Exception exception) {}
            while (!aJ3.h) {
                try {
                    Thread.sleep(1L);
                }
                catch (Exception exception) {}
            }
            try {
                aJ3.l.join();
            }
            catch (Exception exception) {}
            bI.b.stop();
            bI.b.flush();
            bI.b.close();
        }
        if (this.l != null) {
            this.l.b();
        }
        if (this.n != null) {
            aJ3 = this.n;
            Dispatch.putRef((Dispatch)aJ3.a, (String)"AudioOutputStream", null);
            aJ3.b = true;
        }
        if (this.i != null) {
            aJ3 = this.i;
            if (bF.d != null) {
                bF.d.close();
                bF.d = null;
                if (aJ3.j != null) {
                    aZ2 = new aZ();
                    new aZ().pHandleData = aJ3.j.pHandleData;
                    aZ2.u32Check = aJ3.j.u32Check;
                    try {
                        aJ3.h.ve_ttsUnInitialize(aZ2);
                    }
                    catch (Exception exception) {}
                    aJ3.j = null;
                }
                aJ3.i.vplatform_ReleaseInterfaces(aJ3.k);
                aJ3.h = null;
                aJ3.i = null;
            }
        }
        if (this.k != null) {
            aJ3 = this.k;
            aJ3.j.PostThreadMessageA(aJ3.i, 1030, 0, 0);
            bL.b.clear();
            try {
                aZ2 = new bT();
                n = -2;
                aJ2 = aZ2;
                aZ2.a = n;
                bL.b.put(aZ2);
            }
            catch (Exception exception) {}
            while (!aJ3.g) {
                try {
                    Thread.sleep(1L);
                }
                catch (Exception exception) {}
            }
            try {
                aJ3.k.join();
            }
            catch (Exception exception) {}
            bL.a.stop();
            bL.a.flush();
            bL.a.close();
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
                                var1_1 = (bH)this.d.get(this.f);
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
                                    this.a(0, Trans.e((String)(var2_2.b + "\u6700\u5927")), 9);
                                } else {
                                    var2_2 = var1_1;
                                    this.a(0, Trans.e((String)(var2_2.b + "\u589e\u5927")), 9);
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
                        this.a(0, Trans.e((String)(var2_3.c + "\u6700\u5feb")), 9);
                    } else {
                        var2_3 = var1_1;
                        this.a(0, Trans.e((String)(var2_3.c + "\u52a0\u5feb")), 9);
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
                this.a(0, Trans.e((String)(var2_4.d + "\u6700\u9ad8")), 9);
            } else {
                var2_4 = var1_1;
                this.a(0, Trans.e((String)(var2_4.d + "\u5347\u9ad8")), 9);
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
                                var1_1 = (bH)this.e.get(this.g);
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
                                    this.a(1, Trans.e((String)(var2_2.b + "\u6700\u5927")), 9);
                                } else {
                                    var2_2 = var1_1;
                                    this.a(1, Trans.e((String)(var2_2.b + "\u589e\u5927")), 9);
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
                        this.a(1, Trans.e((String)(var2_3.c + "\u6700\u5feb")), 9);
                    } else {
                        var2_3 = var1_1;
                        this.a(1, Trans.e((String)(var2_3.c + "\u52a0\u5feb")), 9);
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
                this.a(1, Trans.e((String)(var2_4.d + "\u6700\u9ad8")), 9);
            } else {
                var2_4 = var1_1;
                this.a(1, Trans.e((String)(var2_4.d + "\u5347\u9ad8")), 9);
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
                                var1_1 = (bH)this.d.get(this.f);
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
                                    this.a(0, Trans.e((String)(var2_2.b + "\u6700\u5c0f")), 9);
                                } else {
                                    var2_2 = var1_1;
                                    this.a(0, Trans.e((String)(var2_2.b + "\u51cf\u5c0f")), 9);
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
                        this.a(0, Trans.e((String)(var2_3.c + "\u6700\u6162")), 9);
                    } else {
                        var2_3 = var1_1;
                        this.a(0, Trans.e((String)(var2_3.c + "\u51cf\u6162")), 9);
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
                this.a(0, Trans.e((String)(var2_4.d + "\u6700\u4f4e")), 9);
            } else {
                var2_4 = var1_1;
                this.a(0, Trans.e((String)(var2_4.d + "\u964d\u4f4e")), 9);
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
                                var1_1 = (bH)this.e.get(this.g);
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
                                    this.a(1, Trans.e((String)(var2_2.b + "\u6700\u5c0f")), 9);
                                } else {
                                    var2_2 = var1_1;
                                    this.a(1, Trans.e((String)(var2_2.b + "\u51cf\u5c0f")), 9);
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
                        this.a(1, Trans.e((String)(var2_3.c + "\u6700\u6162")), 9);
                    } else {
                        var2_3 = var1_1;
                        this.a(1, Trans.e((String)(var2_3.c + "\u51cf\u6162")), 9);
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
                this.a(1, Trans.e((String)(var2_4.d + "\u6700\u4f4e")), 9);
            } else {
                var2_4 = var1_1;
                this.a(1, Trans.e((String)(var2_4.d + "\u964d\u4f4e")), 9);
            }
        }
        this.o();
    }

    public final String l() {
        return this.u;
    }
}

