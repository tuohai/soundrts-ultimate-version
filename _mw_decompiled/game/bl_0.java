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
import game.bi_0;
import game.bm_0;
import game.bn_0;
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
 * Renamed from game.bL
 */
public final class bl_0
implements Runnable {
    private static AudioFormat p = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, 11025.0f, 16, 2, 4, 11025.0f, false);
    private static DataLine.Info q = new DataLine.Info(SourceDataLine.class, p);
    static volatile SourceDataLine a;
    static final LinkedBlockingQueue b;
    private Thread r = new bm_0(this);
    static volatile int c;
    static volatile int d;
    static volatile boolean e;
    static volatile long f;
    private volatile boolean s = false;
    private volatile boolean t = false;
    volatile boolean g = false;
    static final Memory h;
    private e_0 u;
    private int v;
    int i;
    ap_0 j = ap_0.INSTANCE;
    private HashMap w = new HashMap();
    private HashMap x = new HashMap();
    Thread k;
    private LinkedBlockingQueue y = new LinkedBlockingQueue();
    volatile float l = 1.0f;
    volatile float m = 1.0f;
    volatile float n = 0.0f;
    volatile float o = 0.0f;
    private int z = 393216;
    private bn_0 A = new bn_0();

    public bl_0(Mixer mixer) {
        Object object = new File(bi_0.a + "ECI.INI");
        if (!((File)object).exists()) {
            throw new Exception("ini can't be found!");
        }
        String string = System.getProperty("user.dir") + (bi_0.a.equals("") ? "" : "\\" + bi_0.a.replace("/", ""));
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
                this.z = (Integer)Trans.b.get(object);
            }
        }
        a = mixer == null ? (SourceDataLine)AudioSystem.getLine(q) : (SourceDataLine)mixer.getLine(q);
        a.open(p, 8192);
        this.k = new Thread(this);
        this.k.start();
        while (!this.s) {
            Thread.sleep(1L);
        }
        this.r.start();
    }

    public bl_0() {
        this(null);
    }

    public static void a(Mixer mixer) {
        a.close();
        a = (SourceDataLine)mixer.getLine(q);
        a.open(p, 8192);
    }

    @Override
    public final void run() {
        int n2;
        this.i = s_0.INSTANCE.GetCurrentThreadId();
        w_0 w_02 = new w_0();
        this.j.PeekMessageA(w_02, null, 1024, 1024, 0);
        this.u = (e_0)Native.loadLibrary((String)(bi_0.a + "eci"), e_0.class);
        Object object = new IntByReference();
        this.u.eciGetAvailableLanguages(null, (IntByReference)object);
        bt_0 bt_02 = new bt_0();
        bt_02.toArray(object.getValue());
        this.u.eciGetAvailableLanguages(bt_02, (IntByReference)object);
        this.v = this.u.eciNewEx(this.z);
        object = new int[]{6, 2, 7, 3, 1, 4, 5};
        for (n2 = 0; n2 < 7; ++n2) {
            this.w.put((int)object[n2], this.u.eciGetVoiceParam(this.v, 0, (int)object[n2]));
        }
        this.u.eciRegisterCallback(this.v, this.A, 0);
        this.u.eciSetOutputBuffer(this.v, 3300, (Pointer)h);
        this.u.eciSetParam(this.v, 1, 1);
        this.u.eciSetParam(this.v, 5, 2);
        this.u.eciSetParam(this.v, 3, 1);
        n2 = this.u.eciNewDict(this.v);
        this.u.eciSetDict(this.v, n2);
        this.u.eciLoadDict(this.v, n2, 1, "root.dic");
        this.x.put(9, this.u.eciGetParam(this.v, 9));
        this.s = true;
        while (true) {
            this.j.GetMessageA(w_02, 0, 0, 0);
            this.j.TranslateMessage(w_02);
            if (w_02.message == 1025) {
                this.b();
                continue;
            }
            if (w_02.message == 1026) {
                e = false;
                f = 0L;
                this.u.eciStop(this.v);
                b.clear();
                a.stop();
                a.flush();
                continue;
            }
            if (w_02.message == 1027) {
                this.u.eciSetParam(this.v, w_02.lParam, w_02.wParam);
                this.x.put(w_02.lParam, w_02.wParam);
                this.t = true;
                continue;
            }
            if (w_02.message == 1028) {
                this.u.eciSetVoiceParam(this.v, 0, w_02.wParam, w_02.lParam);
                this.w.put(w_02.wParam, w_02.lParam);
                this.t = true;
                continue;
            }
            if (w_02.message == 1029) {
                this.u.eciCopyVoice(this.v, w_02.wParam, 0);
                for (n2 = 0; n2 < 7; ++n2) {
                    this.w.put((int)object[n2], this.u.eciGetVoiceParam(this.v, 0, (int)object[n2]));
                }
                this.t = true;
                continue;
            }
            if (w_02.message == 1030) {
                this.u.eciDelete(this.v);
                this.g = true;
                return;
            }
            this.j.DispatchMessageA(w_02);
        }
    }

    public final int a(int n2) {
        return (Integer)this.w.get(n2);
    }

    private void a(int n2, int n3) {
        this.j.PostThreadMessageA(this.i, 1028, n2, n3);
        while (!this.t) {
            try {
                Thread.sleep(1L);
            }
            catch (Exception exception) {}
        }
        this.t = false;
    }

    public final void b(int n2) {
        this.j.PostThreadMessageA(this.i, 1029, n2, 0);
        while (!this.t) {
            try {
                Thread.sleep(1L);
            }
            catch (Exception exception) {}
        }
        this.t = false;
    }

    private void b() {
        try {
            ArrayList arrayList = (ArrayList)this.y.take();
            for (int i2 = 0; i2 < arrayList.size(); ++i2) {
                Object object = (af)arrayList.get(i2);
                if (((af)object).a == 0) {
                    object = this;
                    a.start();
                    ((bl_0)object).u.eciSynthesize(((bl_0)object).v);
                    continue;
                }
                object = (af)arrayList.get(i2);
                if (((af)object).a == 1) {
                    object = (af)arrayList.get(i2);
                    String string = new String(((af)object).c.getBytes("GBK"));
                    object = this;
                    if (((bl_0)object).w.containsKey(6)) {
                        string = "`vs" + ((bl_0)object).w.get(6) + string;
                    }
                    ((bl_0)object).u.eciAddText(((bl_0)object).v, string);
                    continue;
                }
                object = (af)arrayList.get(i2);
                int n2 = ((af)object).b;
                object = this;
                ((bl_0)object).u.eciInsertIndex(((bl_0)object).v, n2);
            }
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public final void a(int n2, int n3, int n4, int n5, float f2, float f3, String object, int n6, float f4, float f5) {
        String string;
        try {
            Thread.sleep(2L);
        }
        catch (Exception exception) {}
        e = true;
        this.b(n2);
        this.a(7, n3);
        this.a(6, n4 * 5 / 2);
        this.a(2, n5);
        this.l = f2;
        this.m = f3;
        this.n = f4;
        this.o = f5;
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
            this.y.put(arrayList);
            object2 = this;
            object2.j.PostThreadMessageA(object2.i, 1025, 0, 0);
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

    public static void a() {
        if (!e && f > 0L && f < new Date().getTime() - 500L) {
            a.stop();
            a.flush();
            f = 0L;
        }
    }

    static {
        b = new LinkedBlockingQueue();
        c = -1;
        d = -1;
        e = false;
        f = 0L;
        h = new Memory(6600L);
    }
}

