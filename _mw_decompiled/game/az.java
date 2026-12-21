/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Win;
import game.aa_0;
import game.ab_0;
import game.ad;
import game.ae_0;
import game.ah_0;
import game.aj;
import game.ak_0;
import game.al_0;
import game.at;
import game.au;
import game.av;
import game.aw;
import game.g;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.util.ArrayList;
import java.util.Random;
import java.util.TimerTask;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.BooleanControl;
import javax.sound.sampled.DataLine;
import javax.sound.sampled.Mixer;
import javax.sound.sampled.SourceDataLine;

public final class az {
    public static az a = null;
    static final Mixer.Info[] b = AudioSystem.getMixerInfo();
    int c = 0;
    private final ArrayList f = new ArrayList();
    private final ArrayList g = new ArrayList();
    private volatile boolean h = false;
    private int i = 100;
    private int j = 100;
    private float k = 0.21f;
    private volatile boolean l = false;
    private av m;
    public au d;
    private aw n;
    public ad e;

    public static void a(az az2) {
        a = az2;
    }

    public static az a() {
        return a;
    }

    public az() {
        Object object = new File("config/sound.ini");
        if (((File)object).exists()) {
            int n2 = (int)((File)object).length();
            byte[] byArray = new byte[n2];
            object = new FileInputStream((File)object);
            ((FileInputStream)object).read(byArray);
            ((FileInputStream)object).close();
            object = new String(byArray, "utf-8");
            int n3 = ((String)object).indexOf(",");
            if (n3 != -1) {
                int n4 = Integer.parseInt(((String)object).substring(0, n3));
                if (n4 >= 0 && n4 <= 100) {
                    this.i = n4;
                }
                if ((n4 = ((String)object).indexOf(",", n3 + 1)) != -1) {
                    if ((n3 = Integer.parseInt(((String)object).substring(n3 + 1, n4))) >= 0 && n3 <= 100) {
                        this.j = n3;
                    }
                    n3 = n4;
                }
                String string = ((String)object).substring(n3 + 1, ((String)object).length());
                for (int i2 = 0; i2 < b.length; ++i2) {
                    if (!string.equals(new String(b[i2].getName().getBytes("ISO-8859-1")))) continue;
                    this.c = i2;
                    break;
                }
            }
        }
        this.m = new av(9);
        this.d = new au();
        this.n = new aw(this.d);
        this.e = new ad();
    }

    private void g() {
        try {
            String string = this.i + "," + this.j + "," + new String(b[this.c].getName().getBytes("ISO-8859-1"));
            FileOutputStream fileOutputStream = new FileOutputStream("config/sound.ini");
            fileOutputStream.write(string.getBytes("utf-8"));
            fileOutputStream.close();
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public final synchronized String b() {
        int n2;
        do {
            this.c = (this.c + 1) % b.length;
        } while (b[this.c].getDescription().indexOf("Playback") == -1);
        Mixer mixer = AudioSystem.getMixer(b[this.c]);
        for (n2 = this.g.size() - 1; n2 >= 0; --n2) {
            at at2 = (at)this.g.get(n2);
            int n3 = at2.d | 2;
            at2 = (at)this.g.get(n2);
            ((at)this.g.get(n2)).d = n3;
        }
        for (n2 = this.f.size() - 1; n2 >= 0; --n2) {
            ((ae_0)this.f.get(n2)).a(mixer);
        }
        this.g();
        return new String(b[this.c].getName().getBytes("ISO-8859-1"));
    }

    private ak_0 d(int n2) {
        int n3 = n2;
        n2 = 1;
        int n4 = n3;
        az az2 = this;
        return az2.n.a(n4, 1);
    }

    public static void a(at at2) {
        at at3 = at2;
        if (at3.b <= 0) {
            return;
        }
        at3 = at2;
        if (at3.d == 1) {
            at at4;
            at3 = at2;
            if (at4.f > 10.0f) {
                at3 = at2;
                int n2 = (int)at3.f / 10000;
                if (n2 == 0) {
                    n2 = 0;
                } else {
                    Random random = new Random();
                    n2 = 10 * (int)((double)n2 * random.nextDouble());
                }
                Win.b.schedule((TimerTask)new aj(at2, n2), 0L, 1L);
                return;
            }
        }
        Win.d.execute(new aa_0(at2));
    }

    public static void a(int n2) {
        at at2 = new at();
        int n3 = n2;
        at at3 = at2;
        at2.b = n3;
        az.a(at2);
    }

    public final synchronized void a(boolean bl2) {
        int n2;
        this.l = bl2;
        for (n2 = this.g.size() - 1; n2 >= 0; --n2) {
            Object object = (at)this.g.get(n2);
            object = ((at)object).g;
            if (object == null) continue;
            ((BooleanControl)object.getControl(BooleanControl.Type.MUTE)).setValue(bl2);
        }
        for (n2 = this.f.size() - 1; n2 >= 0; --n2) {
            ((ae_0)this.f.get(n2)).a(bl2);
        }
    }

    public final void a(int n2, int n3) {
        this.a(n2, 1, this.i);
    }

    public final void a(int n2, int n3, int n4) {
        int n5;
        if (n3 != 2 && n3 != 5) {
            for (n5 = this.f.size() - 1; n5 >= 0; --n5) {
                ((ae_0)this.f.get(n5)).a(n3 % 3 == 1 ? 5 : 0);
            }
        }
        try {
            String string;
            n5 = this.e.a(n2);
            if (n5 == 0) {
                string = ".ab";
            } else if (new File("music/" + n2 + ".ogg").exists()) {
                string = ".ogg";
            } else if (new File("music/" + n2 + ".mp3").exists()) {
                string = ".mp3";
            } else if (new File("music/" + n2 + ".wav").exists()) {
                string = ".wav";
            } else {
                return;
            }
            if (n4 <= 0) {
                new ae_0(this.f, n2, string, -50.0f, 1, n3 >= 3 ? 2 : 0, AudioSystem.getMixer(b[this.c]));
                return;
            }
            new ae_0(this.f, n2, string, (float)(n4 - 100) * this.k, 1, n3 >= 3 ? 2 : 0, AudioSystem.getMixer(b[this.c]));
        }
        catch (Exception exception) {}
    }

    public final void b(int n2) {
        for (n2 = 0; n2 < this.f.size(); ++n2) {
            ((ae_0)this.f.get(n2)).a(-40.0f * this.k);
        }
    }

    public final int c() {
        if (this.i <= 95) {
            this.i += 5;
            this.e(this.i);
        }
        return this.i;
    }

    public final int d() {
        if (this.i >= 5) {
            this.i -= 5;
            System.out.println("\u524d" + this.i);
            this.e(this.i);
            System.out.println("\u540e" + this.i);
        }
        return this.i;
    }

    private void e(int n2) {
        this.i = n2;
        for (int i2 = 0; i2 < this.f.size(); ++i2) {
            if (n2 > 0) {
                ((ae_0)this.f.get(i2)).a((float)(n2 - 100) * this.k);
                continue;
            }
            ((ae_0)this.f.get(i2)).a(-50.0f);
        }
        this.g();
    }

    public final void c(int n2) {
        for (n2 = this.f.size() - 1; n2 >= 0; --n2) {
            ((ae_0)this.f.get(n2)).a(5);
        }
    }

    public final int e() {
        if (this.j <= 95) {
            this.j += 5;
            this.f(this.j);
        }
        return this.j;
    }

    public final int f() {
        if (this.j >= 5) {
            this.j -= 5;
            this.f(this.j);
        }
        return this.j;
    }

    private void f(int n2) {
        this.j = n2;
        this.g();
    }

    public final void a(float f2, float f3, g[] gArray) {
        Win.d.execute(new ab_0(this, f3, f2, gArray));
    }

    /*
     * WARNING - Removed try catching itself - possible behaviour change.
     */
    static /* synthetic */ void a(az az2, at at2) {
        Object object;
        block47: {
            SourceDataLine sourceDataLine;
            ak_0 ak_02;
            block49: {
                block48: {
                    object = at2;
                    az2.m.a(((at)object).e);
                    object = at2;
                    ak_02 = az2.d(((at)object).b);
                    if (ak_02 == null) break block48;
                    object = ak_02;
                    if (((ak_0)object).a != -2) break block49;
                }
                return;
            }
            ak_0 ak_03 = ak_02;
            object = ak_03;
            object = ak_02;
            AudioFormat audioFormat = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, ak_03.d, 16, 2, 4, ((ak_0)object).d, false);
            DataLine.Info info = new DataLine.Info(SourceDataLine.class, audioFormat);
            try {
                sourceDataLine = (SourceDataLine)AudioSystem.getMixer(b[az2.c]).getLine(info);
                if (sourceDataLine == null) {
                    object = at2;
                    az2.n.a(((at)object).b);
                    return;
                }
                SourceDataLine sourceDataLine2 = sourceDataLine;
                object = at2;
                at2.g = sourceDataLine2;
                object = at2;
                if (!al_0.a(((at)object).b)) {
                    sourceDataLine.open(audioFormat, 16384);
                } else {
                    sourceDataLine.open(audioFormat, 65536);
                }
            }
            catch (Exception exception) {
                object = at2;
                az2.n.a(((at)object).b);
                return;
            }
            Object object2 = az2;
            synchronized (object2) {
                az2.g.add(at2);
                ((BooleanControl)sourceDataLine.getControl(BooleanControl.Type.MUTE)).setValue(az2.l);
            }
            sourceDataLine.start();
            object = at2;
            object2 = ((at)object).a;
            int[] nArray = new int[1024];
            byte[] byArray = new byte[2048];
            do {
                boolean bl2;
                block51: {
                    block50: {
                        int n2;
                        object = at2;
                        if (((at)object).g.isOpen()) {
                            boolean cfr_ignored_0 = az2.h;
                        }
                        object = at2;
                        int n3 = ((at)object).d;
                        if (n3 == 4) break block47;
                        object = object2;
                        float f2 = ((ah_0)object).a;
                        object = object2;
                        float f3 = ((ah_0)object).b;
                        float f4 = 0.0f;
                        float f5 = 0.0f;
                        if (f2 >= -100.0f && f2 <= 100.0f && f3 >= -100.0f && f3 <= 100.0f) {
                            float f6;
                            f5 = f3 >= -5.0f && f3 <= 5.0f ? 1.0f : (float)((Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)((Math.abs(f3) - 5.0f) / 95.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) * 0.9 + 0.1);
                            double d2 = 1.2 + Math.pow(f3, 2.0) / 2000.0;
                            f4 = (f6 > 0.0f ? (float)(Math.sqrt((Math.pow(d2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(d2, 2.0) - Math.pow((double)(Math.abs(f2 *= (200.0f - Math.abs(f3)) / 200.0f) / 100.0f) - Math.sqrt((Math.pow(d2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f5;
                            f5 = (f2 < 0.0f ? (float)(Math.sqrt((Math.pow(d2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(d2, 2.0) - Math.pow((double)(Math.abs(f2) / 100.0f) - Math.sqrt((Math.pow(d2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f5;
                        }
                        object = at2;
                        int n4 = ((at)object).c;
                        object = at2;
                        f2 = ((at)object).f * (float)az2.j / 100.0f;
                        int n5 = 0;
                        bl2 = false;
                        object = ak_02;
                        if (((ak_0)object).a >= 0) {
                            object = ak_02;
                            if (((ak_0)object).a - n4 > 0) {
                                object = ak_02;
                                if (((ak_0)object).a - n4 <= 512) {
                                    object = ak_02;
                                    n5 = ((ak_0)object).a - n4;
                                    n2 = n4 + n5;
                                    object = at2;
                                    at2.c = n2;
                                } else {
                                    n5 = 512;
                                    n2 = n4 + 512;
                                    object = at2;
                                    at2.c = n2;
                                }
                            }
                        } else {
                            object = ak_02;
                            if (((ak_0)object).a == -1) {
                                object = ak_02;
                                if (((ak_0)object).b.length - n4 <= 512 && (n3 == 0 || n3 == 2)) {
                                    object = ak_02;
                                    n5 = ((ak_0)object).b.length - n4;
                                    bl2 = true;
                                } else {
                                    n5 = 512;
                                    object = ak_02;
                                    n2 = (n4 + 512) % ((ak_0)object).b.length;
                                    object = at2;
                                    at2.c = n2;
                                }
                            }
                        }
                        if (n5 > 0) {
                            if (f3 <= -10.0f) {
                                for (n2 = 0; n2 < n5; ++n2) {
                                    ak_0 ak_04 = ak_02;
                                    object = ak_04;
                                    object = ak_02;
                                    nArray[n2 << 1] = (int)((float)ak_04.b[(n4 + n2) % ((ak_0)object).b.length] * f4 * f2);
                                    ak_0 ak_05 = ak_02;
                                    object = ak_05;
                                    object = ak_02;
                                    nArray[(n2 << 1) + 1] = (int)((float)ak_05.b[(n4 + n2) % ((ak_0)object).b.length] * f5 * f2);
                                }
                            } else if (f3 >= 10.0f) {
                                for (n2 = 0; n2 < n5; ++n2) {
                                    ak_0 ak_06 = ak_02;
                                    object = ak_06;
                                    object = ak_02;
                                    nArray[n2 << 1] = (int)((float)ak_06.c[(n4 + n2) % ((ak_0)object).c.length] * f4 * f2);
                                    ak_0 ak_07 = ak_02;
                                    object = ak_07;
                                    object = ak_02;
                                    nArray[(n2 << 1) + 1] = (int)((float)ak_07.c[(n4 + n2) % ((ak_0)object).c.length] * f5 * f2);
                                }
                            } else {
                                for (n2 = 0; n2 < n5; ++n2) {
                                    ak_0 ak_08 = ak_02;
                                    object = ak_08;
                                    ak_0 ak_09 = ak_02;
                                    object = ak_09;
                                    ak_0 ak_010 = ak_02;
                                    object = ak_010;
                                    object = ak_02;
                                    nArray[n2 << 1] = (int)(((float)ak_08.b[(n4 + n2) % ak_09.b.length] * (10.0f - f3) / 20.0f + (float)ak_010.c[(n4 + n2) % ((ak_0)object).c.length] * (f3 + 10.0f) / 20.0f) * f4 * f2);
                                    ak_0 ak_011 = ak_02;
                                    object = ak_011;
                                    ak_0 ak_012 = ak_02;
                                    object = ak_012;
                                    ak_0 ak_013 = ak_02;
                                    object = ak_013;
                                    object = ak_02;
                                    nArray[(n2 << 1) + 1] = (int)(((float)ak_011.b[(n4 + n2) % ak_012.b.length] * (10.0f - f3) / 20.0f + (float)ak_013.c[(n4 + n2) % ((ak_0)object).c.length] * (f3 + 10.0f) / 20.0f) * f5 * f2);
                                }
                            }
                            n3 = n5 << 1;
                            for (n2 = 0; n2 < n3; ++n2) {
                                byArray[n2 << 1] = (byte)nArray[n2];
                                byArray[(n2 << 1) + 1] = (byte)(nArray[n2] >= 0 ? nArray[n2] / 256 : (nArray[n2] - 255) / 256);
                            }
                            object = at2;
                            ((at)object).g.write(byArray, 0, n3 << 1);
                        }
                        object = ak_02;
                        if (((ak_0)object).a >= 0) {
                            try {
                                Thread.sleep(1L);
                            }
                            catch (Exception exception) {}
                        }
                        object = at2;
                        if (((at)object).d == 2) break block50;
                        object = at2;
                        if (((at)object).d != 3) break block51;
                    }
                    object = at2;
                    ((at)object).g.drain();
                    object = at2;
                    ((at)object).g.stop();
                    object = at2;
                    ((at)object).g.flush();
                    object = at2;
                    ((at)object).g.close();
                    try {
                        SourceDataLine sourceDataLine3 = (SourceDataLine)AudioSystem.getMixer(b[az2.c]).getLine(info);
                        object = at2;
                        at2.g = sourceDataLine3;
                        object = at2;
                        if (!al_0.a(((at)object).b)) {
                            object = at2;
                            ((at)object).g.open(audioFormat, 16384);
                        } else {
                            object = at2;
                            ((at)object).g.open(audioFormat, 65536);
                        }
                    }
                    catch (Exception exception) {
                        try {
                            SourceDataLine sourceDataLine4 = (SourceDataLine)AudioSystem.getLine(info);
                            object = at2;
                            at2.g = sourceDataLine4;
                            object = at2;
                            ((at)object).g.open(audioFormat, 16384);
                        }
                        catch (Exception exception2) {}
                    }
                    object = at2;
                    ((BooleanControl)((at)object).g.getControl(BooleanControl.Type.MUTE)).setValue(az2.l);
                    object = at2;
                    ((at)object).g.start();
                    at at3 = at2;
                    object = at3;
                    object = at2;
                    int n6 = at3.d - (((at)object).d & 2);
                    object = at2;
                    at2.d = n6;
                }
                object = at2;
                if (((at)object).d == 4) break block47;
                if (bl2) break;
                object = ak_02;
            } while (((ak_0)object).a != -2);
            object = at2;
            ((at)object).g.drain();
        }
        az az3 = az2;
        synchronized (az3) {
            az2.g.remove(at2);
        }
        int n7 = 4;
        object = at2;
        at2.d = n7;
        object = at2;
        ((at)object).g.stop();
        object = at2;
        ((at)object).g.flush();
        object = at2;
        ((at)object).g.close();
        object = at2;
        az2.n.a(((at)object).b);
        object = at2;
        az2.m.b(((at)object).e);
    }

    /*
     * WARNING - Removed try catching itself - possible behaviour change.
     */
    static /* synthetic */ void b(az az2, at at2) {
        block31: {
            Object object;
            block30: {
                Object object2;
                SourceDataLine sourceDataLine;
                object = at2;
                az2.m.a(((at)object).e);
                object = at2;
                ak_0 ak_02 = az2.d(((at)object).b);
                if (ak_02 == null) break block31;
                ak_0 ak_03 = ak_02;
                object = ak_03;
                object = ak_02;
                AudioFormat audioFormat = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, ak_03.d, 16, 2, 4, ((ak_0)object).d, false);
                DataLine.Info info = new DataLine.Info(SourceDataLine.class, audioFormat);
                try {
                    sourceDataLine = (SourceDataLine)AudioSystem.getMixer(b[az2.c]).getLine(info);
                    if (sourceDataLine == null) {
                        object = at2;
                        az2.n.a(((at)object).b);
                        return;
                    }
                    object2 = sourceDataLine;
                    object = at2;
                    at2.g = object2;
                    sourceDataLine.open(audioFormat, 65536);
                }
                catch (Exception exception) {
                    object = at2;
                    az2.n.a(((at)object).b);
                    return;
                }
                object2 = az2;
                synchronized (object2) {
                    az2.g.add(at2);
                    ((BooleanControl)sourceDataLine.getControl(BooleanControl.Type.MUTE)).setValue(az2.l);
                }
                int[] nArray = new int[1024];
                byte[] byArray = new byte[2048];
                sourceDataLine.start();
                do {
                    boolean bl2;
                    block33: {
                        int n2;
                        block32: {
                            object = at2;
                            if (((at)object).g.isOpen()) {
                                boolean cfr_ignored_0 = az2.h;
                            }
                            object = at2;
                            n2 = ((at)object).d;
                            if (n2 == 4) break block30;
                            object = at2;
                            int n3 = ((at)object).c;
                            object = at2;
                            float f2 = ((at)object).f * (float)az2.j / 100.0f;
                            int n4 = 0;
                            bl2 = false;
                            object = ak_02;
                            if (((ak_0)object).a >= 0) {
                                object = ak_02;
                                if (((ak_0)object).a - n3 > 0) {
                                    object = ak_02;
                                    if (((ak_0)object).a - n3 <= 512) {
                                        object = ak_02;
                                        n4 = ((ak_0)object).a - n3;
                                        n2 = n3 + n4;
                                        object = at2;
                                        at2.c = n2;
                                    } else {
                                        n4 = 512;
                                        n2 = n3 + 512;
                                        object = at2;
                                        at2.c = n2;
                                    }
                                }
                            } else {
                                object = ak_02;
                                if (((ak_0)object).a == -1) {
                                    object = ak_02;
                                    if (((ak_0)object).b.length - n3 <= 512 && (n2 == 0 || n2 == 2)) {
                                        object = ak_02;
                                        n4 = ((ak_0)object).b.length - n3;
                                        bl2 = true;
                                    } else {
                                        n4 = 512;
                                        object = ak_02;
                                        n2 = (n3 + 512) % ((ak_0)object).b.length;
                                        object = at2;
                                        at2.c = n2;
                                    }
                                }
                            }
                            if (n4 > 0) {
                                for (n2 = 0; n2 < n4; ++n2) {
                                    ak_0 ak_04 = ak_02;
                                    object = ak_04;
                                    object = ak_02;
                                    nArray[n2 << 1] = (int)((float)ak_04.b[(n3 + n2) % ((ak_0)object).b.length] * f2);
                                    ak_0 ak_05 = ak_02;
                                    object = ak_05;
                                    object = ak_02;
                                    nArray[(n2 << 1) + 1] = (int)((float)ak_05.c[(n3 + n2) % ((ak_0)object).b.length] * f2);
                                }
                                n3 = n4 << 1;
                                for (n2 = 0; n2 < n3; ++n2) {
                                    byArray[n2 << 1] = (byte)nArray[n2];
                                    byArray[(n2 << 1) + 1] = (byte)(nArray[n2] >= 0 ? nArray[n2] / 256 : (nArray[n2] - 255) / 256);
                                }
                                object = at2;
                                ((at)object).g.write(byArray, 0, n3 << 1);
                            }
                            object = ak_02;
                            if (((ak_0)object).a >= 0) {
                                try {
                                    Thread.sleep(1L);
                                }
                                catch (Exception exception) {}
                            }
                            object = at2;
                            if (((at)object).d == 2) break block32;
                            object = at2;
                            if (((at)object).d != 3) break block33;
                        }
                        object = at2;
                        ((at)object).g.drain();
                        object = at2;
                        ((at)object).g.stop();
                        object = at2;
                        ((at)object).g.flush();
                        object = at2;
                        ((at)object).g.close();
                        try {
                            SourceDataLine sourceDataLine2 = (SourceDataLine)AudioSystem.getMixer(b[az2.c]).getLine(info);
                            object = at2;
                            at2.g = sourceDataLine2;
                            object = at2;
                            ((at)object).g.open(audioFormat, 65536);
                        }
                        catch (Exception exception) {
                            try {
                                SourceDataLine sourceDataLine3 = (SourceDataLine)AudioSystem.getLine(info);
                                object = at2;
                                at2.g = sourceDataLine3;
                                object = at2;
                                ((at)object).g.open(audioFormat, 16384);
                            }
                            catch (Exception exception2) {}
                        }
                        object = at2;
                        ((BooleanControl)((at)object).g.getControl(BooleanControl.Type.MUTE)).setValue(az2.l);
                        object = at2;
                        ((at)object).g.start();
                        at at3 = at2;
                        object = at3;
                        object = at2;
                        n2 = at3.d - (((at)object).d & 2);
                        object = at2;
                        at2.d = n2;
                    }
                    object = at2;
                    if (((at)object).d == 4) break block30;
                    if (bl2) break;
                    object = ak_02;
                } while (((ak_0)object).a != -2);
                object = at2;
                ((at)object).g.drain();
            }
            az az3 = az2;
            synchronized (az3) {
                az2.g.remove(at2);
            }
            int n5 = 4;
            object = at2;
            at2.d = n5;
            object = at2;
            ((at)object).g.stop();
            object = at2;
            ((at)object).g.flush();
            object = at2;
            ((at)object).g.close();
            object = at2;
            az2.n.a(((at)object).b);
            object = at2;
            az2.m.b(((at)object).e);
        }
    }

    static /* synthetic */ int b(az az2) {
        return az2.j;
    }

    static /* synthetic */ boolean c(az az2) {
        return az2.l;
    }
}

