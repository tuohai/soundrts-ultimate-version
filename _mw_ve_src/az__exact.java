/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  game.Win
 *  game.aA
 *  game.aB
 *  game.aE
 *  game.aK
 *  game.aL
 *  game.ad
 *  game.aj
 *  game.at
 *  game.au
 *  game.av
 *  game.aw
 *  game.g
 */
package game;

import game.Win;
import game.aA;
import game.aB;
import game.aE;
import game.aK;
import game.aL;
import game.ad;
import game.aj;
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
            int n = (int)((File)object).length();
            byte[] byArray = new byte[n];
            object = new FileInputStream((File)object);
            ((FileInputStream)object).read(byArray);
            ((FileInputStream)object).close();
            object = new String(byArray, "utf-8");
            int n2 = ((String)object).indexOf(",");
            if (n2 != -1) {
                int n3 = Integer.parseInt(((String)object).substring(0, n2));
                if (n3 >= 0 && n3 <= 100) {
                    this.i = n3;
                }
                if ((n3 = ((String)object).indexOf(",", n2 + 1)) != -1) {
                    if ((n2 = Integer.parseInt(((String)object).substring(n2 + 1, n3))) >= 0 && n2 <= 100) {
                        this.j = n2;
                    }
                    n2 = n3;
                }
                String string = ((String)object).substring(n2 + 1, ((String)object).length());
                for (int i = 0; i < b.length; ++i) {
                    if (!string.equals(new String(b[i].getName().getBytes("ISO-8859-1")))) continue;
                    this.c = i;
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
        int n;
        do {
            this.c = (this.c + 1) % b.length;
        } while (b[this.c].getDescription().indexOf("Playback") == -1);
        Mixer mixer = AudioSystem.getMixer(b[this.c]);
        for (n = this.g.size() - 1; n >= 0; --n) {
            at at2 = (at)this.g.get(n);
            int n2 = at2.d | 2;
            at2 = (at)this.g.get(n);
            ((at)this.g.get(n)).d = n2;
        }
        for (n = this.f.size() - 1; n >= 0; --n) {
            ((aE)this.f.get(n)).a(mixer);
        }
        this.g();
        return new String(b[this.c].getName().getBytes("ISO-8859-1"));
    }

    private aK d(int n) {
        int n2 = n;
        n = 1;
        int n3 = n2;
        az az2 = this;
        return az2.n.a(n3, 1);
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
                int n = (int)at3.f / 10000;
                if (n == 0) {
                    n = 0;
                } else {
                    Random random = new Random();
                    n = 10 * (int)((double)n * random.nextDouble());
                }
                Win.b.schedule((TimerTask)new aj(at2, n), 0L, 1L);
                return;
            }
        }
        Win.d.execute((Runnable)new aA(at2));
    }

    public static void a(int n) {
        at at2 = new at();
        int n2 = n;
        at at3 = at2;
        at2.b = n2;
        az.a(at2);
    }

    public final synchronized void a(boolean bl) {
        int n;
        this.l = bl;
        for (n = this.g.size() - 1; n >= 0; --n) {
            Object object = (at)this.g.get(n);
            object = ((at)object).g;
            if (object == null) continue;
            ((BooleanControl)object.getControl(BooleanControl.Type.MUTE)).setValue(bl);
        }
        for (n = this.f.size() - 1; n >= 0; --n) {
            ((aE)this.f.get(n)).a(bl);
        }
    }

    public final void a(int n, int n2) {
        this.a(n, 1, this.i);
    }

    public final void a(int n, int n2, int n3) {
        int n4;
        if (n2 != 2 && n2 != 5) {
            for (n4 = this.f.size() - 1; n4 >= 0; --n4) {
                ((aE)this.f.get(n4)).a(n2 % 3 == 1 ? 5 : 0);
            }
        }
        try {
            String string;
            n4 = this.e.a(n);
            if (n4 == 0) {
                string = ".ab";
            } else if (new File("music/" + n + ".ogg").exists()) {
                string = ".ogg";
            } else if (new File("music/" + n + ".mp3").exists()) {
                string = ".mp3";
            } else if (new File("music/" + n + ".wav").exists()) {
                string = ".wav";
            } else {
                return;
            }
            if (n3 <= 0) {
                new aE(this.f, n, string, -50.0f, 1, n2 >= 3 ? 2 : 0, AudioSystem.getMixer(b[this.c]));
                return;
            }
            new aE(this.f, n, string, (float)(n3 - 100) * this.k, 1, n2 >= 3 ? 2 : 0, AudioSystem.getMixer(b[this.c]));
        }
        catch (Exception exception) {}
    }

    public final void b(int n) {
        for (n = 0; n < this.f.size(); ++n) {
            ((aE)this.f.get(n)).a(-40.0f * this.k);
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

    private void e(int n) {
        this.i = n;
        for (int i = 0; i < this.f.size(); ++i) {
            if (n > 0) {
                ((aE)this.f.get(i)).a((float)(n - 100) * this.k);
                continue;
            }
            ((aE)this.f.get(i)).a(-50.0f);
        }
        this.g();
    }

    public final void c(int n) {
        for (n = this.f.size() - 1; n >= 0; --n) {
            ((aE)this.f.get(n)).a(5);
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

    private void f(int n) {
        this.j = n;
        this.g();
    }

    public final void a(float f, float f2, g[] gArray) {
        Win.d.execute((Runnable)new aB(this, f2, f, gArray));
    }

    /*
     * WARNING - Removed try catching itself - possible behaviour change.
     */
    static /* synthetic */ void a(az az2, at at2) {
        Object object;
        block47: {
            SourceDataLine sourceDataLine;
            aK aK2;
            block49: {
                block48: {
                    object = at2;
                    az2.m.a(object.e);
                    object = at2;
                    aK2 = az2.d(object.b);
                    if (aK2 == null) break block48;
                    object = aK2;
                    if (object.a != -2) break block49;
                }
                return;
            }
            aK aK3 = aK2;
            object = aK3;
            object = aK2;
            AudioFormat audioFormat = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, aK3.d, 16, 2, 4, object.d, false);
            DataLine.Info info = new DataLine.Info(SourceDataLine.class, audioFormat);
            try {
                sourceDataLine = (SourceDataLine)AudioSystem.getMixer(b[az2.c]).getLine(info);
                if (sourceDataLine == null) {
                    object = at2;
                    az2.n.a(object.b);
                    return;
                }
                SourceDataLine sourceDataLine2 = sourceDataLine;
                object = at2;
                at2.g = sourceDataLine2;
                object = at2;
                if (!aL.a((int)object.b)) {
                    sourceDataLine.open(audioFormat, 16384);
                } else {
                    sourceDataLine.open(audioFormat, 65536);
                }
            }
            catch (Exception exception) {
                object = at2;
                az2.n.a(object.b);
                return;
            }
            az az3 = az2;
            synchronized (az3) {
                az2.g.add(at2);
                ((BooleanControl)sourceDataLine.getControl(BooleanControl.Type.MUTE)).setValue(az2.l);
            }
            sourceDataLine.start();
            object = at2;
            az3 = object.a;
            int[] nArray = new int[1024];
            byte[] byArray = new byte[2048];
            do {
                boolean bl;
                block51: {
                    block50: {
                        int n;
                        object = at2;
                        if (object.g.isOpen()) {
                            boolean cfr_ignored_0 = az2.h;
                        }
                        object = at2;
                        int n2 = object.d;
                        if (n2 == 4) break block47;
                        object = az3;
                        float f = object.a;
                        object = az3;
                        float f2 = object.b;
                        float f3 = 0.0f;
                        float f4 = 0.0f;
                        if (f >= -100.0f && f <= 100.0f && f2 >= -100.0f && f2 <= 100.0f) {
                            float f5;
                            f4 = f2 >= -5.0f && f2 <= 5.0f ? 1.0f : (float)((Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)((Math.abs(f2) - 5.0f) / 95.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) * 0.9 + 0.1);
                            double d = 1.2 + Math.pow(f2, 2.0) / 2000.0;
                            f3 = (f5 > 0.0f ? (float)(Math.sqrt((Math.pow(d, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(d, 2.0) - Math.pow((double)(Math.abs(f *= (200.0f - Math.abs(f2)) / 200.0f) / 100.0f) - Math.sqrt((Math.pow(d, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f4;
                            f4 = (f < 0.0f ? (float)(Math.sqrt((Math.pow(d, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(d, 2.0) - Math.pow((double)(Math.abs(f) / 100.0f) - Math.sqrt((Math.pow(d, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f4;
                        }
                        object = at2;
                        int n3 = object.c;
                        object = at2;
                        f = object.f * (float)az2.j / 100.0f;
                        int n4 = 0;
                        bl = false;
                        object = aK2;
                        if (object.a >= 0) {
                            object = aK2;
                            if (object.a - n3 > 0) {
                                object = aK2;
                                if (object.a - n3 <= 512) {
                                    object = aK2;
                                    n4 = object.a - n3;
                                    n = n3 + n4;
                                    object = at2;
                                    at2.c = n;
                                } else {
                                    n4 = 512;
                                    n = n3 + 512;
                                    object = at2;
                                    at2.c = n;
                                }
                            }
                        } else {
                            object = aK2;
                            if (object.a == -1) {
                                object = aK2;
                                if (object.b.length - n3 <= 512 && (n2 == 0 || n2 == 2)) {
                                    object = aK2;
                                    n4 = object.b.length - n3;
                                    bl = true;
                                } else {
                                    n4 = 512;
                                    object = aK2;
                                    n = (n3 + 512) % object.b.length;
                                    object = at2;
                                    at2.c = n;
                                }
                            }
                        }
                        if (n4 > 0) {
                            if (f2 <= -10.0f) {
                                for (n = 0; n < n4; ++n) {
                                    aK aK4 = aK2;
                                    object = aK4;
                                    object = aK2;
                                    nArray[n << 1] = (int)((float)aK4.b[(n3 + n) % object.b.length] * f3 * f);
                                    aK aK5 = aK2;
                                    object = aK5;
                                    object = aK2;
                                    nArray[(n << 1) + 1] = (int)((float)aK5.b[(n3 + n) % object.b.length] * f4 * f);
                                }
                            } else if (f2 >= 10.0f) {
                                for (n = 0; n < n4; ++n) {
                                    aK aK6 = aK2;
                                    object = aK6;
                                    object = aK2;
                                    nArray[n << 1] = (int)((float)aK6.c[(n3 + n) % object.c.length] * f3 * f);
                                    aK aK7 = aK2;
                                    object = aK7;
                                    object = aK2;
                                    nArray[(n << 1) + 1] = (int)((float)aK7.c[(n3 + n) % object.c.length] * f4 * f);
                                }
                            } else {
                                for (n = 0; n < n4; ++n) {
                                    aK aK8 = aK2;
                                    object = aK8;
                                    aK aK9 = aK2;
                                    object = aK9;
                                    aK aK10 = aK2;
                                    object = aK10;
                                    object = aK2;
                                    nArray[n << 1] = (int)(((float)aK8.b[(n3 + n) % aK9.b.length] * (10.0f - f2) / 20.0f + (float)aK10.c[(n3 + n) % object.c.length] * (f2 + 10.0f) / 20.0f) * f3 * f);
                                    aK aK11 = aK2;
                                    object = aK11;
                                    aK aK12 = aK2;
                                    object = aK12;
                                    aK aK13 = aK2;
                                    object = aK13;
                                    object = aK2;
                                    nArray[(n << 1) + 1] = (int)(((float)aK11.b[(n3 + n) % aK12.b.length] * (10.0f - f2) / 20.0f + (float)aK13.c[(n3 + n) % object.c.length] * (f2 + 10.0f) / 20.0f) * f4 * f);
                                }
                            }
                            n2 = n4 << 1;
                            for (n = 0; n < n2; ++n) {
                                byArray[n << 1] = (byte)nArray[n];
                                byArray[(n << 1) + 1] = (byte)(nArray[n] >= 0 ? nArray[n] / 256 : (nArray[n] - 255) / 256);
                            }
                            object = at2;
                            object.g.write(byArray, 0, n2 << 1);
                        }
                        object = aK2;
                        if (object.a >= 0) {
                            try {
                                Thread.sleep(1L);
                            }
                            catch (Exception exception) {}
                        }
                        object = at2;
                        if (object.d == 2) break block50;
                        object = at2;
                        if (object.d != 3) break block51;
                    }
                    object = at2;
                    object.g.drain();
                    object = at2;
                    object.g.stop();
                    object = at2;
                    object.g.flush();
                    object = at2;
                    object.g.close();
                    try {
                        SourceDataLine sourceDataLine3 = (SourceDataLine)AudioSystem.getMixer(b[az2.c]).getLine(info);
                        object = at2;
                        at2.g = sourceDataLine3;
                        object = at2;
                        if (!aL.a((int)object.b)) {
                            object = at2;
                            object.g.open(audioFormat, 16384);
                        } else {
                            object = at2;
                            object.g.open(audioFormat, 65536);
                        }
                    }
                    catch (Exception exception) {
                        try {
                            SourceDataLine sourceDataLine4 = (SourceDataLine)AudioSystem.getLine(info);
                            object = at2;
                            at2.g = sourceDataLine4;
                            object = at2;
                            object.g.open(audioFormat, 16384);
                        }
                        catch (Exception exception2) {}
                    }
                    object = at2;
                    ((BooleanControl)object.g.getControl(BooleanControl.Type.MUTE)).setValue(az2.l);
                    object = at2;
                    object.g.start();
                    at at3 = at2;
                    object = at3;
                    object = at2;
                    int n = at3.d - (object.d & 2);
                    object = at2;
                    at2.d = n;
                }
                object = at2;
                if (object.d == 4) break block47;
                if (bl) break;
                object = aK2;
            } while (object.a != -2);
            object = at2;
            object.g.drain();
        }
        az az4 = az2;
        synchronized (az4) {
            az2.g.remove(at2);
        }
        int n = 4;
        object = at2;
        at2.d = n;
        object = at2;
        object.g.stop();
        object = at2;
        object.g.flush();
        object = at2;
        object.g.close();
        object = at2;
        az2.n.a(object.b);
        object = at2;
        az2.m.b(object.e);
    }

    /*
     * WARNING - Removed try catching itself - possible behaviour change.
     */
    static /* synthetic */ void b(az az2, at at2) {
        block31: {
            at at3;
            block30: {
                Object object;
                SourceDataLine sourceDataLine;
                at3 = at2;
                az2.m.a(at3.e);
                at3 = at2;
                aK aK2 = az2.d(at3.b);
                if (aK2 == null) break block31;
                aK aK3 = aK2;
                at3 = aK3;
                at3 = aK2;
                AudioFormat audioFormat = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, aK3.d, 16, 2, 4, at3.d, false);
                DataLine.Info info = new DataLine.Info(SourceDataLine.class, audioFormat);
                try {
                    sourceDataLine = (SourceDataLine)AudioSystem.getMixer(b[az2.c]).getLine(info);
                    if (sourceDataLine == null) {
                        at3 = at2;
                        az2.n.a(at3.b);
                        return;
                    }
                    object = sourceDataLine;
                    at3 = at2;
                    at2.g = object;
                    sourceDataLine.open(audioFormat, 65536);
                }
                catch (Exception exception) {
                    at3 = at2;
                    az2.n.a(at3.b);
                    return;
                }
                object = az2;
                synchronized (object) {
                    az2.g.add(at2);
                    ((BooleanControl)sourceDataLine.getControl(BooleanControl.Type.MUTE)).setValue(az2.l);
                }
                int[] nArray = new int[1024];
                byte[] byArray = new byte[2048];
                sourceDataLine.start();
                do {
                    boolean bl;
                    block33: {
                        int n;
                        block32: {
                            at3 = at2;
                            if (at3.g.isOpen()) {
                                boolean cfr_ignored_0 = az2.h;
                            }
                            at3 = at2;
                            n = at3.d;
                            if (n == 4) break block30;
                            at3 = at2;
                            int n2 = at3.c;
                            at3 = at2;
                            float f = at3.f * (float)az2.j / 100.0f;
                            int n3 = 0;
                            bl = false;
                            at3 = aK2;
                            if (at3.a >= 0) {
                                at3 = aK2;
                                if (at3.a - n2 > 0) {
                                    at3 = aK2;
                                    if (at3.a - n2 <= 512) {
                                        at3 = aK2;
                                        n3 = at3.a - n2;
                                        n = n2 + n3;
                                        at3 = at2;
                                        at2.c = n;
                                    } else {
                                        n3 = 512;
                                        n = n2 + 512;
                                        at3 = at2;
                                        at2.c = n;
                                    }
                                }
                            } else {
                                at3 = aK2;
                                if (at3.a == -1) {
                                    at3 = aK2;
                                    if (at3.b.length - n2 <= 512 && (n == 0 || n == 2)) {
                                        at3 = aK2;
                                        n3 = at3.b.length - n2;
                                        bl = true;
                                    } else {
                                        n3 = 512;
                                        at3 = aK2;
                                        n = (n2 + 512) % at3.b.length;
                                        at3 = at2;
                                        at2.c = n;
                                    }
                                }
                            }
                            if (n3 > 0) {
                                for (n = 0; n < n3; ++n) {
                                    aK aK4 = aK2;
                                    at3 = aK4;
                                    at3 = aK2;
                                    nArray[n << 1] = (int)((float)aK4.b[(n2 + n) % at3.b.length] * f);
                                    aK aK5 = aK2;
                                    at3 = aK5;
                                    at3 = aK2;
                                    nArray[(n << 1) + 1] = (int)((float)aK5.c[(n2 + n) % at3.b.length] * f);
                                }
                                n2 = n3 << 1;
                                for (n = 0; n < n2; ++n) {
                                    byArray[n << 1] = (byte)nArray[n];
                                    byArray[(n << 1) + 1] = (byte)(nArray[n] >= 0 ? nArray[n] / 256 : (nArray[n] - 255) / 256);
                                }
                                at3 = at2;
                                at3.g.write(byArray, 0, n2 << 1);
                            }
                            at3 = aK2;
                            if (at3.a >= 0) {
                                try {
                                    Thread.sleep(1L);
                                }
                                catch (Exception exception) {}
                            }
                            at3 = at2;
                            if (at3.d == 2) break block32;
                            at3 = at2;
                            if (at3.d != 3) break block33;
                        }
                        at3 = at2;
                        at3.g.drain();
                        at3 = at2;
                        at3.g.stop();
                        at3 = at2;
                        at3.g.flush();
                        at3 = at2;
                        at3.g.close();
                        try {
                            SourceDataLine sourceDataLine2 = (SourceDataLine)AudioSystem.getMixer(b[az2.c]).getLine(info);
                            at3 = at2;
                            at2.g = sourceDataLine2;
                            at3 = at2;
                            at3.g.open(audioFormat, 65536);
                        }
                        catch (Exception exception) {
                            try {
                                SourceDataLine sourceDataLine3 = (SourceDataLine)AudioSystem.getLine(info);
                                at3 = at2;
                                at2.g = sourceDataLine3;
                                at3 = at2;
                                at3.g.open(audioFormat, 16384);
                            }
                            catch (Exception exception2) {}
                        }
                        at3 = at2;
                        ((BooleanControl)at3.g.getControl(BooleanControl.Type.MUTE)).setValue(az2.l);
                        at3 = at2;
                        at3.g.start();
                        at at4 = at2;
                        at3 = at4;
                        at3 = at2;
                        n = at4.d - (at3.d & 2);
                        at3 = at2;
                        at2.d = n;
                    }
                    at3 = at2;
                    if (at3.d == 4) break block30;
                    if (bl) break;
                    at3 = aK2;
                } while (at3.a != -2);
                at3 = at2;
                at3.g.drain();
            }
            az az3 = az2;
            synchronized (az3) {
                az2.g.remove(at2);
            }
            int n = 4;
            at3 = at2;
            at2.d = n;
            at3 = at2;
            at3.g.stop();
            at3 = at2;
            at3.g.flush();
            at3 = at2;
            at3.g.close();
            at3 = at2;
            az2.n.a(at3.b);
            at3 = at2;
            az2.m.b(at3.e);
        }
    }

    static /* synthetic */ int b(az az2) {
        return az2.j;
    }

    static /* synthetic */ boolean c(az az2) {
        return az2.l;
    }
}

