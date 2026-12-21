/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Memory
 *  com.sun.jna.Native
 *  com.sun.jna.Pointer
 */
package game;

import com.sun.jna.Memory;
import com.sun.jna.Native;
import com.sun.jna.Pointer;
import game.af;
import game.ap_0;
import game.bT;
import game.bo_0;
import game.bp_0;
import game.bq_0;
import game.e_0;
import game.s_0;
import game.w_0;
import java.io.File;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashMap;
import java.util.concurrent.LinkedBlockingQueue;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.DataLine;
import javax.sound.sampled.Mixer;
import javax.sound.sampled.SourceDataLine;

public class Vv3
implements Runnable {
    private static AudioFormat l = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, 11025.0f, 16, 2, 4, 11025.0f, false);
    private static DataLine.Info m = new DataLine.Info(SourceDataLine.class, l);
    static volatile SourceDataLine a;
    static final LinkedBlockingQueue b;
    private Thread n = new bo_0(this);
    static volatile int c;
    static volatile int d;
    static volatile boolean e;
    static volatile long f;
    private volatile boolean o = false;
    private volatile boolean p = false;
    private volatile boolean q = false;
    static final Memory g;
    private e_0 r;
    private int s;
    private int t;
    private ap_0 u = ap_0.INSTANCE;
    private HashMap v = new HashMap();
    private HashMap w = new HashMap();
    private Thread x;
    private LinkedBlockingQueue y = new LinkedBlockingQueue();
    volatile float h = 1.0f;
    volatile float i = 1.0f;
    volatile float j = 0.0f;
    volatile float k = 0.0f;
    private bq_0 z = new bq_0();

    public Vv3(Mixer mixer) {
        if (!new File("vv2/ECI.dll").exists()) {
            throw new Exception("vv2 path err");
        }
        a = mixer == null ? (SourceDataLine)AudioSystem.getLine(m) : (SourceDataLine)mixer.getLine(m);
        a.open(l, 8192);
        this.x = new Thread(this);
        this.x.start();
        while (!this.o) {
            Thread.sleep(1L);
        }
        if (this.s == 0) {
            throw new Exception("ibmvvtts err");
        }
        this.n.start();
    }

    public Vv3() {
        this(null);
    }

    public static void a(Mixer mixer) {
        a.close();
        a = (SourceDataLine)mixer.getLine(m);
        a.open(l, 8192);
    }

    /*
     * Unable to fully structure code
     */
    @Override
    public void run() {
        this.t = s_0.INSTANCE.GetCurrentThreadId();
        var1_1 = new w_0();
        this.u.PeekMessageA(var1_1, null, 1024, 1024, 0);
        this.r = (e_0)Native.loadLibrary((String)"vv2/eci", e_0.class);
        this.s = this.r.eciNew();
        if (this.s == 0) {
            this.o = true;
            return;
        }
        var2_2 = new int[]{6, 2, 7, 3};
        for (var3_3 = 0; var3_3 < 4; ++var3_3) {
            this.v.put(var2_2[var3_3], this.r.eciGetVoiceParam(this.s, 0, var2_2[var3_3]));
        }
        this.r.eciRegisterCallback(this.s, this.z, 0);
        this.r.eciSetParam(this.s, 4, 2);
        this.w.put(9, this.r.eciGetParam(this.s, 9));
        this.r.eciSetOutputBuffer(this.s, 3300, (Pointer)Vv3.g);
        var3_3 = this.r.eciNewDict(this.s);
        this.r.eciSetDict(this.s, var3_3);
        this.r.eciLoadDict(this.s, var3_3, 1, "vv2/root.dic");
        this.w.put(9, this.r.eciGetParam(this.s, 9));
        this.o = true;
        while (true) lbl-1000:
        // 8 sources

        {
            this.u.GetMessageA(var1_1, 0, 0, 0);
            this.u.TranslateMessage(var1_1);
            if (var1_1.message == 1025) {
                var3_4 = this;
                try {
                    var4_5 = (ArrayList)var3_4.y.take();
                    var5_6 = 0;
                    while (true) {
                        if (var5_6 >= var4_5.size()) ** GOTO lbl-1000
                        var6_7 = (af)var4_5.get(var5_6);
                        if (var6_7.a == 0) {
                            var6_7 = var3_4;
                            Vv3.a.start();
                            var6_7.r.eciSynthesize(var6_7.s);
                        } else {
                            var6_7 = (af)var4_5.get(var5_6);
                            if (var6_7.a == 1) {
                                var6_7 = (af)var4_5.get(var5_6);
                                var7_8 = new String(var6_7.c.getBytes("GBK"));
                                var6_7 = var3_4;
                                var7_8 = var7_8.replace("`p1", "");
                                var6_7.r.eciAddText(var6_7.s, var7_8);
                            } else {
                                var6_7 = (af)var4_5.get(var5_6);
                                var7_9 = var6_7.b;
                                var6_7 = var3_4;
                                var6_7.r.eciInsertIndex(var6_7.s, var7_9);
                            }
                        }
                        ++var5_6;
                    }
                }
                catch (Exception v0) {}
                continue;
            }
            if (var1_1.message == 1026) {
                Vv3.e = false;
                Vv3.f = 0L;
                this.r.eciStop(this.s);
                Vv3.b.clear();
                Vv3.a.stop();
                Vv3.a.flush();
                continue;
            }
            if (var1_1.message == 1027) {
                this.r.eciSetParam(this.s, var1_1.lParam, var1_1.wParam);
                this.w.put(var1_1.lParam, var1_1.wParam);
                this.p = true;
                continue;
            }
            if (var1_1.message == 1028) {
                this.r.eciSetVoiceParam(this.s, 0, var1_1.wParam, var1_1.lParam);
                this.v.put(var1_1.wParam, var1_1.lParam);
                this.p = true;
                continue;
            }
            if (var1_1.message == 1029) {
                this.r.eciCopyVoice(this.s, var1_1.wParam, 0);
                for (var3_3 = 0; var3_3 < 4; ++var3_3) {
                    this.v.put(var2_2[var3_3], this.r.eciGetVoiceParam(this.s, 0, var2_2[var3_3]));
                }
                this.p = true;
                continue;
            }
            if (var1_1.message == 1030) {
                this.r.eciDelete(this.s);
                this.q = true;
                return;
            }
            this.u.DispatchMessageA(var1_1);
        }
    }

    public final void a() {
        this.u.PostThreadMessageA(this.t, 1026, 0, 0);
    }

    public final void b() {
        this.u.PostThreadMessageA(this.t, 1030, 0, 0);
        b.clear();
        try {
            bT bT2 = new bT();
            int n2 = -2;
            bT bT3 = bT2;
            bT2.a = n2;
            b.put(bT2);
        }
        catch (Exception exception) {}
        while (!this.q) {
            try {
                Thread.sleep(1L);
            }
            catch (Exception exception) {}
        }
        try {
            this.x.join();
        }
        catch (Exception exception) {}
        a.stop();
        a.flush();
        a.close();
    }

    public final int a(int n2) {
        return (Integer)this.v.get(n2);
    }

    private void a(int n2, int n3) {
        this.u.PostThreadMessageA(this.t, 1028, n2, n3);
        while (!this.p) {
            try {
                Thread.sleep(1L);
            }
            catch (Exception exception) {}
        }
        this.p = false;
    }

    public final void b(int n2) {
        this.u.PostThreadMessageA(this.t, 1029, n2, 0);
        while (!this.p) {
            try {
                Thread.sleep(1L);
            }
            catch (Exception exception) {}
        }
        this.p = false;
    }

    public final synchronized void a(int n2, int n3, int n4, int n5, float f2, float f3, String object, float f4, float f5) {
        try {
            Thread.sleep(2L);
        }
        catch (Exception exception) {}
        e = true;
        this.b(n2);
        this.a(7, n3);
        this.a(6, n4 * 5 / 2);
        this.a(2, n5);
        this.h = f2;
        this.i = f3;
        this.j = f4;
        this.k = f5;
        if (((String)object).startsWith(";")) {
            object = ((String)object).substring(1, ((String)object).length());
        }
        object = ((String)object).replace("\u89c9\u5f97\u5f88", "\u89c9\u5f97\u72e0").replace("_", "");
        object = ((String)object).replaceAll("[wW][eE][bB][hH][eE][sS][wW][aA][yY]", "").replace("`", "").replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "``$1 ");
        Object object2 = ((String)object).split("``");
        ArrayList<Object> arrayList = new ArrayList<Object>();
        af af2 = new af();
        int n6 = 1;
        object = af2;
        af2.a = n6;
        String string = object2[0];
        object = af2;
        af2.c = string;
        arrayList.add(af2);
        for (int i2 = 1; i2 < ((String[])object2).length; ++i2) {
            int n7 = object2[i2].indexOf(" ");
            Object object3 = object2[i2].substring(0, n7);
            String string2 = object2[i2].substring(n7 + 1, object2[i2].length());
            af af3 = new af();
            int n8 = 2;
            object = af3;
            af3.a = n8;
            n8 = Integer.parseInt((String)object3);
            object = af3;
            af3.b = n8;
            arrayList.add(af3);
            object3 = new af();
            n8 = 1;
            object = object3;
            ((af)object3).a = n8;
            string = string2;
            object = object3;
            ((af)object3).c = string;
            arrayList.add(object3);
        }
        af af4 = new af();
        int n9 = 2;
        object = af4;
        af4.a = n9;
        n9 = -3;
        object = af4;
        af4.b = n9;
        arrayList.add(af4);
        af af5 = new af();
        n9 = 1;
        object = af5;
        af5.a = n9;
        String string3 = "`p1";
        object = af5;
        af5.c = string3;
        arrayList.add(af5);
        af af6 = new af();
        arrayList.add(af6);
        try {
            this.y.put(arrayList);
            object2 = this;
            object2.u.PostThreadMessageA(object2.t, 1025, 0, 0);
            while (e) {
                Thread.sleep(10L);
            }
            return;
        }
        catch (Exception exception) {
            e = false;
            return;
        }
    }

    public static void c() {
        if (!e && f > 0L && f < new Date().getTime() - 500L) {
            a.stop();
            a.flush();
            f = 0L;
        }
    }

    public static void main(String[] object) {
        object = new Vv3();
        ((Vv3)object).a(6, 100);
        new bp_0((Vv3)object).start();
        ((Vv3)object).a(1, 100, 40, 69, 1.0f, 1.0f, "\u5927\uff0c\u8349\uff0c\u5e15\uff0c\u624b", 0.0f, 0.0f);
    }

    static {
        b = new LinkedBlockingQueue();
        c = -1;
        d = -1;
        e = false;
        f = 0L;
        g = new Memory(6600L);
    }
}

