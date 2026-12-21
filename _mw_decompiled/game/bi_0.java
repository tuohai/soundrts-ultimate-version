/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Memory
 *  com.sun.jna.Native
 *  com.sun.jna.Pointer
 *  com.sun.jna.ptr.IntByReference
 */
package game;

import com.sun.jna.Memory;
import com.sun.jna.Native;
import com.sun.jna.Pointer;
import com.sun.jna.ptr.IntByReference;
import game.Trans;
import game.af;
import game.ap_0;
import game.bj_0;
import game.bk_0;
import game.bt_0;
import game.e_0;
import game.s_0;
import game.w_0;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashMap;
import java.util.concurrent.LinkedBlockingQueue;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.DataLine;
import javax.sound.sampled.Mixer;
import javax.sound.sampled.SourceDataLine;

/*
 * Renamed from game.bI
 */
public final class bi_0
implements Runnable {
    static final String a = new File("vv/").exists() ? "vv/" : "";
    private static AudioFormat q = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, 11025.0f, 16, 2, 4, 11025.0f, false);
    private static DataLine.Info r = new DataLine.Info(SourceDataLine.class, q);
    static volatile SourceDataLine b;
    static final LinkedBlockingQueue c;
    private Thread s = new bj_0(this);
    static volatile int d;
    static volatile int e;
    static volatile boolean f;
    static volatile long g;
    private volatile boolean t = false;
    private volatile boolean u = false;
    volatile boolean h = false;
    static final Memory i;
    private e_0 v;
    private int w;
    int j;
    ap_0 k = ap_0.INSTANCE;
    private HashMap x = new HashMap();
    private HashMap y = new HashMap();
    Thread l;
    private LinkedBlockingQueue z = new LinkedBlockingQueue();
    volatile float m = 1.0f;
    volatile float n = 1.0f;
    volatile float o = 0.0f;
    volatile float p = 0.0f;
    private int A = 393216;
    private bk_0 B = new bk_0();

    public bi_0(Mixer mixer) {
        Object object = new File(a + "ECI.INI");
        if (!((File)object).exists()) {
            throw new Exception("ini can't be found!");
        }
        String string = System.getProperty("user.dir") + (a.equals("") ? "" : "\\" + a.replace("/", ""));
        int n2 = (int)((File)object).length();
        Object object2 = new byte[n2];
        Object object3 = new FileInputStream((File)object);
        ((FileInputStream)object3).read((byte[])object2);
        ((FileInputStream)object3).close();
        String string2 = new String((byte[])object2, "GBK");
        object2 = string2;
        object3 = string2.substring(12, object2.indexOf("\r\n", 12) - 8);
        object2 = object2.replace((CharSequence)object3, string);
        object = new FileOutputStream((File)object);
        ((FileOutputStream)object).write(object2.getBytes("GBK"));
        ((FileOutputStream)object).close();
        if (new File("vv/").exists() && ((File)(object = new File("language/lang.txt"))).exists()) {
            int n3 = (int)((File)object).length();
            object2 = new byte[n3];
            object3 = new FileInputStream((File)object);
            ((FileInputStream)object3).read((byte[])object2);
            ((FileInputStream)object3).close();
            object = new String((byte[])object2);
            if (Trans.a.containsKey(object) && Trans.b.containsKey(object = (String)Trans.a.get(object))) {
                this.A = (Integer)Trans.b.get(object);
            }
        }
        b = mixer == null ? (SourceDataLine)AudioSystem.getLine(r) : (SourceDataLine)mixer.getLine(r);
        b.open(q, 8192);
        this.l = new Thread(this);
        this.l.start();
        while (!this.t) {
            Thread.sleep(1L);
        }
        this.s.start();
    }

    public bi_0() {
        this(null);
    }

    public static void a(Mixer mixer) {
        b.close();
        b = (SourceDataLine)mixer.getLine(r);
        b.open(q, 8192);
    }

    @Override
    public final void run() {
        int n2;
        this.j = s_0.INSTANCE.GetCurrentThreadId();
        w_0 w_02 = new w_0();
        this.k.PeekMessageA(w_02, null, 1024, 1024, 0);
        this.v = (e_0)Native.loadLibrary((String)(a + "eci"), e_0.class);
        Object object = new IntByReference();
        this.v.eciGetAvailableLanguages(null, (IntByReference)object);
        bt_0 bt_02 = new bt_0();
        bt_02.toArray(object.getValue());
        this.v.eciGetAvailableLanguages(bt_02, (IntByReference)object);
        this.w = this.v.eciNewEx(this.A);
        object = new int[]{6, 2, 7, 3, 1, 4, 5};
        for (n2 = 0; n2 < 7; ++n2) {
            this.x.put((int)object[n2], this.v.eciGetVoiceParam(this.w, 0, (int)object[n2]));
        }
        this.v.eciRegisterCallback(this.w, this.B, 0);
        this.v.eciSetOutputBuffer(this.w, 3300, (Pointer)i);
        this.v.eciSetParam(this.w, 1, 1);
        this.v.eciSetParam(this.w, 5, 2);
        this.v.eciSetParam(this.w, 3, 1);
        n2 = this.v.eciNewDict(this.w);
        this.v.eciSetDict(this.w, n2);
        this.v.eciLoadDict(this.w, n2, 1, a + "vv/root.dic");
        this.y.put(9, this.v.eciGetParam(this.w, 9));
        this.t = true;
        while (true) {
            this.k.GetMessageA(w_02, 0, 0, 0);
            this.k.TranslateMessage(w_02);
            if (w_02.message == 1025) {
                this.b();
                continue;
            }
            if (w_02.message == 1026) {
                f = false;
                g = 0L;
                this.v.eciStop(this.w);
                c.clear();
                b.stop();
                b.flush();
                continue;
            }
            if (w_02.message == 1027) {
                this.v.eciSetParam(this.w, w_02.lParam, w_02.wParam);
                this.y.put(w_02.lParam, w_02.wParam);
                this.u = true;
                continue;
            }
            if (w_02.message == 1028) {
                this.v.eciSetVoiceParam(this.w, 0, w_02.wParam, w_02.lParam);
                this.x.put(w_02.wParam, w_02.lParam);
                this.u = true;
                continue;
            }
            if (w_02.message == 1029) {
                this.v.eciCopyVoice(this.w, w_02.wParam, 0);
                for (n2 = 0; n2 < 7; ++n2) {
                    this.x.put((int)object[n2], this.v.eciGetVoiceParam(this.w, 0, (int)object[n2]));
                }
                this.u = true;
                continue;
            }
            if (w_02.message == 1030) {
                this.v.eciDelete(this.w);
                this.h = true;
                return;
            }
            this.k.DispatchMessageA(w_02);
        }
    }

    public final int a(int n2) {
        return (Integer)this.x.get(n2);
    }

    private void a(int n2, int n3) {
        this.k.PostThreadMessageA(this.j, 1028, n2, n3);
        while (!this.u) {
            try {
                Thread.sleep(1L);
            }
            catch (Exception exception) {}
        }
        this.u = false;
    }

    public final void b(int n2) {
        this.k.PostThreadMessageA(this.j, 1029, n2, 0);
        while (!this.u) {
            try {
                Thread.sleep(1L);
            }
            catch (Exception exception) {}
        }
        this.u = false;
    }

    private void b() {
        try {
            ArrayList arrayList = (ArrayList)this.z.take();
            for (int i2 = 0; i2 < arrayList.size(); ++i2) {
                Object object = (af)arrayList.get(i2);
                if (((af)object).a == 0) {
                    object = this;
                    b.start();
                    ((bi_0)object).v.eciSynthesize(((bi_0)object).w);
                    continue;
                }
                object = (af)arrayList.get(i2);
                if (((af)object).a == 1) {
                    object = (af)arrayList.get(i2);
                    String string = new String(((af)object).c.getBytes("GBK"));
                    object = this;
                    if (((bi_0)object).x.containsKey(6)) {
                        string = "`vs" + ((bi_0)object).x.get(6) + string;
                    }
                    ((bi_0)object).v.eciAddText(((bi_0)object).w, string);
                    continue;
                }
                object = (af)arrayList.get(i2);
                int n2 = ((af)object).b;
                object = this;
                ((bi_0)object).v.eciInsertIndex(((bi_0)object).w, n2);
            }
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public final synchronized void a(int n2, int n3, int n4, int n5, float f2, float f3, String object, int n6, float f4, float f5) {
        String string;
        try {
            Thread.sleep(2L);
        }
        catch (Exception exception) {}
        f = true;
        this.b(n2);
        this.a(7, n3);
        this.a(6, n4 * 5 / 2);
        this.a(2, n5);
        this.m = f2;
        this.n = f3;
        this.o = f4;
        this.p = f5;
        if (((String)object).startsWith(";")) {
            object = ((String)object).substring(1, ((String)object).length());
        }
        object = ((String)object).replace("\u89c9\u5f97\u5f88", "\u89c9\u5f97\u72e0").replace("_", "");
        object = ((String)object).replaceAll("[wW][eE][bB][hH][eE][sS][wW][aA][yY]", "").replace("`", "").replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "``$1 ");
        Object object2 = ((String)object).split("``");
        ArrayList<Object> arrayList = new ArrayList<Object>();
        af af2 = new af();
        int n7 = 1;
        object = af2;
        af2.a = n7;
        String string2 = "`da0 `pp0 `vv" + this.a(7) + " " + object2[0];
        object = af2;
        af2.c = string2;
        arrayList.add(af2);
        for (int i2 = 1; i2 < ((String[])object2).length; ++i2) {
            int n8 = object2[i2].indexOf(" ");
            Object object3 = object2[i2].substring(0, n8);
            String string3 = object2[i2].substring(n8 + 1, object2[i2].length());
            af af3 = new af();
            int n9 = 2;
            object = af3;
            af3.a = n9;
            n9 = Integer.parseInt((String)object3);
            object = af3;
            af3.b = n9;
            arrayList.add(af3);
            object3 = new af();
            n9 = 1;
            object = object3;
            ((af)object3).a = n9;
            string2 = "`da0 `pp0 `vv" + this.a(7) + " " + string3;
            object = object3;
            ((af)object3).c = string2;
            arrayList.add(object3);
        }
        af af4 = new af();
        int n10 = 2;
        object = af4;
        af4.a = n10;
        n10 = -3;
        object = af4;
        af4.b = n10;
        arrayList.add(af4);
        af af5 = new af();
        n10 = 1;
        object = af5;
        af5.a = n10;
        if (n6 != 8) {
            string = "`ts0";
            object = af5;
            af5.c = string;
        } else {
            string = "`p1`ts0";
            object = af5;
            af5.c = string;
        }
        arrayList.add(af5);
        af af6 = new af();
        arrayList.add(af6);
        try {
            this.z.put(arrayList);
            object2 = this;
            object2.k.PostThreadMessageA(object2.j, 1025, 0, 0);
            while (f) {
                Thread.sleep(10L);
            }
            return;
        }
        catch (Exception exception) {
            f = false;
            return;
        }
    }

    public static void a() {
        if (!f && g > 0L && g < new Date().getTime() - 500L) {
            b.stop();
            b.flush();
            g = 0L;
        }
    }

    static {
        c = new LinkedBlockingQueue();
        d = -1;
        e = -1;
        f = false;
        g = 0L;
        i = new Memory(6600L);
    }
}

