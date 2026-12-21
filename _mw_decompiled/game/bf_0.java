/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Memory
 *  com.sun.jna.Native
 *  com.sun.jna.StringArray
 *  com.sun.jna.WString
 *  com.sun.jna.ptr.ShortByReference
 */
package game;

import com.sun.jna.Memory;
import com.sun.jna.Native;
import com.sun.jna.StringArray;
import com.sun.jna.WString;
import com.sun.jna.ptr.ShortByReference;
import game.ai;
import game.ay_0;
import game.az_0;
import game.bb_0;
import game.bd;
import game.be;
import game.bf;
import game.bg_0;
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

/*
 * Renamed from game.bF
 */
public final class bf_0 {
    static final Memory a = new Memory(8192L);
    static final bf b = new bf();
    static final bf[] c = (bf[])b.toArray(100);
    private static AudioFormat q = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, 22050.0f, 16, 2, 4, 22050.0f, false);
    private static DataLine.Info r = new DataLine.Info(SourceDataLine.class, q);
    static volatile SourceDataLine d;
    static volatile az_0 e;
    static volatile long f;
    static boolean g;
    bu h;
    ai i;
    ay_0 j;
    bb_0 k;
    private HashMap s = new HashMap();
    volatile int l = 0;
    volatile float m = 1.0f;
    volatile float n = 1.0f;
    volatile float o = 0.0f;
    volatile float p = 0.0f;
    private bg_0 t = new bg_0(this);

    public bf_0(Mixer mixer) {
        if (System.getProperty("os.name").toUpperCase().indexOf("XP") != -1) {
            this.h = (bu)Native.loadLibrary((String)"vl/ve_xp", bu.class);
            this.i = (ai)Native.loadLibrary((String)"vl/nuan_platform_xp", ai.class);
        } else {
            this.h = (bu)Native.loadLibrary((String)"vl/ve", bu.class);
            this.i = (ai)Native.loadLibrary((String)"vl/nuan_platform", ai.class);
        }
        this.k = new bb_0();
        this.k.fmtVersion = (short)1312;
        this.k.pBinBrokerInfo = null;
        bq bq2 = new bq();
        new bq().fmtVersion = (short)512;
        bq2.licenseToken = null;
        bq2.u16NbrOfDataInstall = 1;
        String[] stringArray = new String[]{"vl"};
        bq2.apDataInstall = new StringArray(stringArray, true);
        bq2.pDatPtr_Table = null;
        int n2 = this.i.vplatform_GetInterfaces(this.k, bq2);
        if (n2 != 0) {
            throw new Exception("pdll init err\uff1a " + Integer.toHexString(n2));
        }
        this.j = new ay_0();
        n2 = this.h.ve_ttsInitialize(this.k, this.j);
        if (n2 != 0) {
            throw new Exception("vdll init err\uff1a " + Integer.toHexString(n2));
        }
        d = mixer == null ? (SourceDataLine)AudioSystem.getLine(r) : (SourceDataLine)mixer.getLine(r);
        d.open(q, 16384);
    }

    public bf_0() {
        this(null);
    }

    public static void a(Mixer mixer) {
        d.close();
        d = (SourceDataLine)mixer.getLine(r);
        d.open(q, 16384);
    }

    public final ArrayList a() {
        ArrayList<String> arrayList = new ArrayList<String>();
        az_0 az_02 = new az_0();
        new az_0().pHandleData = this.j.pHandleData;
        az_02.u32Check = this.j.u32Check;
        ShortByReference shortByReference = new ShortByReference();
        int n2 = this.h.ve_ttsGetLanguageList(az_02, null, shortByReference);
        if (n2 != 0) {
            throw new Exception("get languages err1\uff1a " + Integer.toHexString(n2));
        }
        be[] beArray = new be[shortByReference.getValue()];
        n2 = this.h.ve_ttsGetLanguageList(az_02, beArray, shortByReference);
        if (n2 != 0) {
            throw new Exception("get languages err2\uff1a " + Integer.toHexString(n2));
        }
        for (int i2 = 0; i2 < beArray.length; ++i2) {
            String string = bf_0.a(beArray[i2].szLanguage);
            n2 = this.h.ve_ttsGetVoiceList(az_02, string, 0, null, shortByReference);
            if (n2 != 0) {
                throw new Exception("get voices err1\uff1a " + Integer.toHexString(n2));
            }
            bm[] bmArray = new bm[shortByReference.getValue()];
            n2 = this.h.ve_ttsGetVoiceList(az_02, string, 0, bmArray, shortByReference);
            if (n2 != 0) {
                throw new Exception("get voices err2\uff1a " + Integer.toHexString(n2));
            }
            for (n2 = 0; n2 < shortByReference.getValue(); ++n2) {
                string = bf_0.a(bmArray[n2].szVoiceName);
                arrayList.add(string);
            }
        }
        return arrayList;
    }

    private void a(az_0 az_02, String string, int[][] nArray) {
        int n2;
        bk[] bkArray = new bk();
        bkArray = (bk[])bkArray.toArray(string == null || string.equals("") ? nArray.length : nArray.length + 1);
        for (n2 = 0; n2 < bkArray.length; ++n2) {
            if (string != null && !string.equals("")) {
                if (n2 == 0) {
                    byte[] byArray = string.getBytes();
                    bkArray[0].ID = 8;
                    System.arraycopy(byArray, 0, bkArray[0].uValue, 0, byArray.length);
                    continue;
                }
                bkArray[n2].ID = nArray[n2 - 1][0];
                bkArray[n2].uValue[0] = (byte)(nArray[n2 - 1][1] % 256);
                bkArray[n2].uValue[1] = (byte)(nArray[n2 - 1][1] / 256);
                continue;
            }
            bkArray[n2].ID = nArray[n2][0];
            bkArray[n2].uValue[0] = (byte)(nArray[n2][1] % 256);
            bkArray[n2].uValue[1] = (byte)(nArray[n2][1] / 256);
        }
        n2 = this.h.ve_ttsSetParamList(az_02, bkArray, (short)bkArray.length);
        if (n2 != 0) {
            throw new Exception("set params err\uff1a " + Integer.toHexString(n2));
        }
    }

    private void a(String string, int[][] nArray) {
        if (this.s.containsKey(string)) {
            this.a((az_0)((Object)this.s.get(string)), null, nArray);
        }
    }

    public final void a(String object, int n2, int n3, int n4, float f2, float f3, String string, int n5, float f4, float f5) {
        try {
            az_0 az_02;
            String string2 = object;
            bf_0 bf_02 = this;
            if (bf_02.s.containsKey(string2)) {
                az_02 = (az_0)((Object)bf_02.s.get(string2));
            } else {
                Object object2 = new ay_0();
                az_0 az_03 = new az_0();
                new az_0().pHandleData = bf_02.j.pHandleData;
                az_03.u32Check = bf_02.j.u32Check;
                int n6 = bf_02.h.ve_ttsOpen(az_03, bf_02.k.hHeap, bf_02.k.hLog, (ay_0)((Object)object2), null);
                if (n6 != 0) {
                    throw new Exception("open err\uff1a " + Integer.toHexString(n6));
                }
                az_0 az_04 = new az_0();
                new az_0().pHandleData = object2.pHandleData;
                az_04.u32Check = object2.u32Check;
                object2 = new int[][]{{12, 1}, {13, 12}, {5, 1}, {14, 1}, {11, 1}};
                bf_02.a(az_04, string2, (int[][])object2);
                object2 = new bj();
                new bj().pfOutNotify = bf_02.t;
                n6 = bf_02.h.ve_ttsSetOutDevice(az_04, (bj)((Object)object2));
                if (n6 != 0) {
                    throw new Exception("set outDevice err\uff1a " + Integer.toHexString(n6));
                }
                bf_02.s.put(string2, az_04);
                az_02 = az_04;
            }
            e = az_02;
        }
        catch (Exception exception) {
            return;
        }
        try {
            int[][] nArrayArray = new int[][]{{2, n2}, {3, n3 <= 50 ? n3 + 50 : (n3 - 50) * 6 + 100}, {4, n4 <= 50 ? n4 + 50 : (n4 - 50 << 1) + 100}};
            this.a((String)object, nArrayArray);
        }
        catch (Exception exception) {
            return;
        }
        this.m = f2;
        this.n = f3;
        this.l = n5;
        this.o = f4;
        this.p = f5;
        string = string.replace("\u001b", "").replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "\u001b\\\\mrk=$1\\\\") + "\u001b\\mrk=-3\\";
        new WString(string);
        object = new bd();
        new bd().eTextFormat = 0;
        ((bd)((Object)object)).ulTextLength = string.length() << 1;
        ((bd)((Object)object)).szInText = new WString(string);
        g = false;
        d.start();
        this.h.ve_ttsProcessText2Speech(e, (bd)((Object)object));
        e = null;
        f = new Date().getTime();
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
        int n2;
        for (n2 = 0; n2 < byArray.length && byArray[n2] != 0; ++n2) {
        }
        return new String(byArray, 0, n2);
    }

    static {
        f = 0L;
        g = false;
    }
}

