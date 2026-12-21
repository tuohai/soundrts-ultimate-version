/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Memory
 *  com.sun.jna.Native
 *  com.sun.jna.StringArray
 *  com.sun.jna.ptr.ShortByReference
 *  game.aY
 *  game.aZ
 *  game.ai
 *  game.bE
 *  game.bb
 *  game.be
 *  game.bf
 *  game.bk
 *  game.bm
 *  game.bq
 *  game.bu
 */
package game;

import com.sun.jna.Memory;
import com.sun.jna.Native;
import com.sun.jna.StringArray;
import com.sun.jna.ptr.ShortByReference;
import game.aY;
import game.aZ;
import game.ai;
import game.bE;
import game.bb;
import game.be;
import game.bf;
import game.bk;
import game.bm;
import game.bq;
import game.bu;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.util.ArrayList;
import java.util.Date;
import java.util.HashMap;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.DataLine;
import javax.sound.sampled.Mixer;
import javax.sound.sampled.SourceDataLine;

public final class bD {
    static final Memory a = new Memory(8192L);
    static final bf b = new bf();
    static final bf[] c = (bf[])b.toArray(100);
    private static AudioFormat s = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, 22050.0f, 16, 2, 4, 22050.0f, false);
    private static DataLine.Info t = new DataLine.Info(SourceDataLine.class, s);
    static volatile SourceDataLine d;
    static volatile aZ e;
    static volatile long f;
    static boolean g;
    bu h;
    ai i;
    aY j;
    bb k;
    HashMap l = new HashMap();
    volatile int m = 0;
    volatile float n = 1.0f;
    volatile float o = 1.0f;
    volatile float p = 0.0f;
    volatile float q = 0.0f;
    bE r = new bE(this);

    public bD(Mixer mixer) {
        Object[] objectArray;
        if (System.getProperty("os.name").toUpperCase().indexOf("XP") != -1) {
            File file = new File("vl/xphdr");
            objectArray = file.listFiles();
            for (int i = 0; i < objectArray.length; ++i) {
                String string;
                Object object;
                if (!objectArray[i].isDirectory() || !((File)(object = new File("vl/xphdr/" + (string = objectArray[i].getName()) + "/xp.hdr"))).exists()) continue;
                int n = (int)((File)object).length();
                byte[] byArray = new byte[n];
                object = new FileInputStream((File)object);
                ((FileInputStream)object).read(byArray);
                ((FileInputStream)object).close();
                object = new File("vl/" + string);
                boolean bl = false;
                object = ((File)object).listFiles();
                for (int j = 0; j < ((File[])object).length; ++j) {
                    if (!object[j].getName().endsWith("hdr")) continue;
                    object = new FileOutputStream(object[j]);
                    ((FileOutputStream)object).write(byArray);
                    ((FileOutputStream)object).close();
                    bl = true;
                    break;
                }
                if (bl) continue;
                FileOutputStream fileOutputStream = new FileOutputStream("vl/" + string + "/xp.hdr");
                fileOutputStream.write(byArray);
                fileOutputStream.close();
            }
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
        objectArray = new String[]{"vl"};
        bq2.apDataInstall = new StringArray((String[])objectArray, true);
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
        d = mixer == null ? (SourceDataLine)AudioSystem.getLine(t) : (SourceDataLine)mixer.getLine(t);
        d.open(s, 16384);
    }

    public bD() {
        this(null);
    }

    public static void a(Mixer mixer) {
        d.close();
        d = (SourceDataLine)mixer.getLine(t);
        d.open(s, 16384);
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
            String string = bD.a(beArray[i].szLanguage);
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
                string = bD.a(bmArray[n].szVoiceName);
                arrayList.add(string);
            }
        }
        return arrayList;
    }

    public final void a(aZ aZ2, String string, int[][] nArray) {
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

