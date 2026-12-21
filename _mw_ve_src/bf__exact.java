/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Memory
 *  com.sun.jna.Native
 *  com.sun.jna.StringArray
 *  com.sun.jna.WString
 *  com.sun.jna.ptr.ShortByReference
 *  game.aY
 *  game.aZ
 *  game.ai
 *  game.bG
 *  game.bb
 *  game.bd
 *  game.be
 *  game.bf
 *  game.bj
 *  game.bk
 *  game.bm
 *  game.bq
 *  game.bu
 */
package game;

import com.sun.jna.Memory;
import com.sun.jna.Native;
import com.sun.jna.StringArray;
import com.sun.jna.WString;
import com.sun.jna.ptr.ShortByReference;
import game.aY;
import game.aZ;
import game.ai;
import game.bG;
import game.bb;
import game.bd;
import game.be;
import game.bf;
import game.bj;
import game.bk;
import game.bm;
import game.bq;
import game.bu;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashMap;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.DataLine;
import javax.sound.sampled.Mixer;
import javax.sound.sampled.SourceDataLine;

public final class bF {
    static final Memory a = new Memory(8192L);
    static final bf b = new bf();
    static final bf[] c = (bf[])b.toArray(100);
    private static AudioFormat q = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, 22050.0f, 16, 2, 4, 22050.0f, false);
    private static DataLine.Info r = new DataLine.Info(SourceDataLine.class, q);
    static volatile SourceDataLine d;
    static volatile aZ e;
    static volatile long f;
    static boolean g;
    bu h;
    ai i;
    aY j;
    bb k;
    private HashMap s = new HashMap();
    volatile int l = 0;
    volatile float m = 1.0f;
    volatile float n = 1.0f;
    volatile float o = 0.0f;
    volatile float p = 0.0f;
    private bG t = new bG(this);

    public bF(Mixer mixer) {
        if (System.getProperty("os.name").toUpperCase().indexOf("XP") != -1) {
            this.h = (bu)Native.loadLibrary((String)"vl/ve_xp", bu.class);
            this.i = (ai)Native.loadLibrary((String)"vl/nuan_platform_xp", ai.class);
        } else {
            this.h = (bu)Native.loadLibrary((String)"vl/ve", bu.class);
            this.i = (ai)Native.loadLibrary((String)"vl/nuan_platform", ai.class);
        }
        this.k = new bb();
        this.k.fmtVersion = (short)1312;
        this.k.pBinBrokerInfo = null;
        bq bq2 = new bq();
        new bq().fmtVersion = (short)512;
        bq2.licenseToken = null;
        bq2.u16NbrOfDataInstall = 1;
        String[] stringArray = new String[]{"vl"};
        bq2.apDataInstall = new StringArray(stringArray, true);
        bq2.pDatPtr_Table = null;
        int n = this.i.vplatform_GetInterfaces(this.k, bq2);
        if (n != 0) {
            throw new Exception("pdll init err\uff1a " + Integer.toHexString(n));
        }
        this.j = new aY();
        n = this.h.ve_ttsInitialize(this.k, this.j);
        if (n != 0) {
            throw new Exception("vdll init err\uff1a " + Integer.toHexString(n));
        }
        d = mixer == null ? (SourceDataLine)AudioSystem.getLine(r) : (SourceDataLine)mixer.getLine(r);
        d.open(q, 16384);
    }

    public bF() {
        this(null);
    }

    public static void a(Mixer mixer) {
        d.close();
        d = (SourceDataLine)mixer.getLine(r);
        d.open(q, 16384);
    }

    public final ArrayList a() {
        ArrayList<String> arrayList = new ArrayList<String>();
        aZ aZ2 = new aZ();
        new aZ().pHandleData = this.j.pHandleData;
        aZ2.u32Check = this.j.u32Check;
        ShortByReference shortByReference = new ShortByReference();
        int n = this.h.ve_ttsGetLanguageList(aZ2, null, shortByReference);
        if (n != 0) {
            throw new Exception("get languages err1\uff1a " + Integer.toHexString(n));
        }
        be[] beArray = new be[shortByReference.getValue()];
        n = this.h.ve_ttsGetLanguageList(aZ2, beArray, shortByReference);
        if (n != 0) {
            throw new Exception("get languages err2\uff1a " + Integer.toHexString(n));
        }
        for (int i = 0; i < beArray.length; ++i) {
            String string = bF.a(beArray[i].szLanguage);
            n = this.h.ve_ttsGetVoiceList(aZ2, string, 0, null, shortByReference);
            if (n != 0) {
                throw new Exception("get voices err1\uff1a " + Integer.toHexString(n));
            }
            bm[] bmArray = new bm[shortByReference.getValue()];
            n = this.h.ve_ttsGetVoiceList(aZ2, string, 0, bmArray, shortByReference);
            if (n != 0) {
                throw new Exception("get voices err2\uff1a " + Integer.toHexString(n));
            }
            for (n = 0; n < shortByReference.getValue(); ++n) {
                string = bF.a(bmArray[n].szVoiceName);
                arrayList.add(string);
            }
        }
        return arrayList;
    }

    private void a(aZ aZ2, String string, int[][] nArray) {
        int n;
        bk[] bkArray = new bk();
        bkArray = (bk[])bkArray.toArray(string == null || string.equals("") ? nArray.length : nArray.length + 1);
        for (n = 0; n < bkArray.length; ++n) {
            if (string != null && !string.equals("")) {
                if (n == 0) {
                    byte[] byArray = string.getBytes();
                    bkArray[0].ID = 8;
                    System.arraycopy(byArray, 0, bkArray[0].uValue, 0, byArray.length);
                    continue;
                }
                bkArray[n].ID = nArray[n - 1][0];
                bkArray[n].uValue[0] = (byte)(nArray[n - 1][1] % 256);
                bkArray[n].uValue[1] = (byte)(nArray[n - 1][1] / 256);
                continue;
            }
            bkArray[n].ID = nArray[n][0];
            bkArray[n].uValue[0] = (byte)(nArray[n][1] % 256);
            bkArray[n].uValue[1] = (byte)(nArray[n][1] / 256);
        }
        n = this.h.ve_ttsSetParamList(aZ2, bkArray, (short)bkArray.length);
        if (n != 0) {
            throw new Exception("set params err\uff1a " + Integer.toHexString(n));
        }
    }

    private void a(String string, int[][] nArray) {
        if (this.s.containsKey(string)) {
            this.a((aZ)this.s.get(string), null, nArray);
        }
    }

    public final void a(String string, int n, int n2, int n3, float f, float f2, String string2, int n4, float f3, float f4) {
        try {
            aZ aZ2;
            String string3 = string;
            bF bF2 = this;
            if (bF2.s.containsKey(string3)) {
                aZ2 = (aZ)bF2.s.get(string3);
            } else {
                Object object = new aY();
                aZ aZ3 = new aZ();
                new aZ().pHandleData = bF2.j.pHandleData;
                aZ3.u32Check = bF2.j.u32Check;
                int n5 = bF2.h.ve_ttsOpen(aZ3, bF2.k.hHeap, bF2.k.hLog, object, null);
                if (n5 != 0) {
                    throw new Exception("open err\uff1a " + Integer.toHexString(n5));
                }
                aZ aZ4 = new aZ();
                new aZ().pHandleData = object.pHandleData;
                aZ4.u32Check = object.u32Check;
                object = new int[][]{{12, 1}, {13, 12}, {5, 1}, {14, 1}, {11, 1}};
                bF2.a(aZ4, string3, (int[][])object);
                object = new bj();
                new bj().pfOutNotify = bF2.t;
                n5 = bF2.h.ve_ttsSetOutDevice(aZ4, (bj)object);
                if (n5 != 0) {
                    throw new Exception("set outDevice err\uff1a " + Integer.toHexString(n5));
                }
                bF2.s.put(string3, aZ4);
                aZ2 = aZ4;
            }
            e = aZ2;
        }
        catch (Exception exception) {
            return;
        }
        try {
            int[][] nArrayArray = new int[][]{{2, n}, {3, n2 <= 50 ? n2 + 50 : (n2 - 50) * 6 + 100}, {4, n3 <= 50 ? n3 + 50 : (n3 - 50 << 1) + 100}};
            this.a(string, nArrayArray);
        }
        catch (Exception exception) {
            return;
        }
        this.m = f;
        this.n = f2;
        this.l = n4;
        this.o = f3;
        this.p = f4;
        string2 = string2.replace("\u001b", "").replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "\u001b\\\\mrk=$1\\\\") + "\u001b\\mrk=-3\\";
        new WString(string2);
        string = new bd();
        new bd().eTextFormat = 0;
        ((bd)string).ulTextLength = string2.length() << 1;
        ((bd)string).szInText = new WString(string2);
        g = false;
        d.start();
        this.h.ve_ttsProcessText2Speech(e, (bd)string);
        e = null;
        bF.f = new Date().getTime();
    }

    public final void b() {
        if (e != null) {
            try {
                this.h.ve_ttsStop(e);
            }
            catch (Exception exception) {}
            if (d != null) {
                try {
                    d.stop();
                    d.flush();
                }
                catch (Exception exception) {}
            }
            g = false;
        }
    }

    public static void c() {
        if (e == null && f > 0L && f < new Date().getTime() - 500L) {
            d.stop();
            d.flush();
            f = 0L;
        }
    }

    private static String a(byte[] byArray) {
        int n;
        for (n = 0; n < byArray.length && byArray[n] != 0; ++n) {
        }
        return new String(byArray, 0, n);
    }

    static {
        f = 0L;
        g = false;
    }
}

