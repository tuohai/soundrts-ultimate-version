/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Memory
 *  com.sun.jna.Native
 *  com.sun.jna.StringArray
 *  com.sun.jna.ptr.ShortByReference
 */
package game;

import com.sun.jna.Memory;
import com.sun.jna.Native;
import com.sun.jna.StringArray;
import com.sun.jna.ptr.ShortByReference;
import game.ai;
import game.ay_0;
import game.az_0;
import game.bb_0;
import game.be;
import game.be_0;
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

/*
 * Renamed from game.bD
 */
public final class bd_0 {
    static final Memory a = new Memory(8192L);
    static final bf b = new bf();
    static final bf[] c = (bf[])b.toArray(100);
    private static AudioFormat s = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, 22050.0f, 16, 2, 4, 22050.0f, false);
    private static DataLine.Info t = new DataLine.Info(SourceDataLine.class, s);
    static volatile SourceDataLine d;
    static volatile az_0 e;
    static volatile long f;
    static boolean g;
    bu h;
    ai i;
    ay_0 j;
    bb_0 k;
    HashMap l = new HashMap();
    volatile int m = 0;
    volatile float n = 1.0f;
    volatile float o = 1.0f;
    volatile float p = 0.0f;
    volatile float q = 0.0f;
    be_0 r = new be_0(this);

    public bd_0(Mixer mixer) {
        Object[] objectArray;
        if (System.getProperty("os.name").toUpperCase().indexOf("XP") != -1) {
            File file = new File("vl/xphdr");
            objectArray = file.listFiles();
            for (int i2 = 0; i2 < objectArray.length; ++i2) {
                String string;
                Object object;
                if (!objectArray[i2].isDirectory() || !((File)(object = new File("vl/xphdr/" + (string = objectArray[i2].getName()) + "/xp.hdr"))).exists()) continue;
                int n2 = (int)((File)object).length();
                byte[] byArray = new byte[n2];
                object = new FileInputStream((File)object);
                ((FileInputStream)object).read(byArray);
                ((FileInputStream)object).close();
                object = new File("vl/" + string);
                boolean bl2 = false;
                object = ((File)object).listFiles();
                for (int i3 = 0; i3 < ((File[])object).length; ++i3) {
                    if (!object[i3].getName().endsWith("hdr")) continue;
                    object = new FileOutputStream(object[i3]);
                    ((FileOutputStream)object).write(byArray);
                    ((FileOutputStream)object).close();
                    bl2 = true;
                    break;
                }
                if (bl2) continue;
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
        this.k = new bb_0();
        this.k.fmtVersion = (short)1312;
        this.k.pBinBrokerInfo = null;
        bq bq2 = new bq();
        new bq().fmtVersion = (short)512;
        bq2.licenseToken = null;
        bq2.u16NbrOfDataInstall = 1;
        objectArray = new String[]{"vl"};
        bq2.apDataInstall = new StringArray((String[])objectArray, true);
        bq2.pDatPtr_Table = null;
        int n3 = this.i.vplatform_GetInterfaces(this.k, bq2);
        if (n3 != 0) {
            throw new Exception("pdll init err\uff1a " + Integer.toHexString(n3));
        }
        this.j = new ay_0();
        n3 = this.h.ve_ttsInitialize(this.k, this.j);
        if (n3 != 0) {
            throw new Exception("vdll init err\uff1a " + Integer.toHexString(n3));
        }
        d = mixer == null ? (SourceDataLine)AudioSystem.getLine(t) : (SourceDataLine)mixer.getLine(t);
        d.open(s, 16384);
    }

    public bd_0() {
        this(null);
    }

    public static void a(Mixer mixer) {
        d.close();
        d = (SourceDataLine)mixer.getLine(t);
        d.open(s, 16384);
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
            String string = bd_0.a(beArray[i2].szLanguage);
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
                string = bd_0.a(bmArray[n2].szVoiceName);
                arrayList.add(string);
            }
        }
        return arrayList;
    }

    public final void a(az_0 az_02, String string, int[][] nArray) {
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

