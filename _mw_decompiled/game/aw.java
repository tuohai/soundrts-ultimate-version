/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Win;
import game.ak_0;
import game.au;
import game.ax;
import game.ay;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.util.Date;
import java.util.HashMap;
import java.util.Iterator;
import java.util.concurrent.LinkedBlockingQueue;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioInputStream;
import javax.sound.sampled.AudioSystem;

public final class aw
implements Runnable {
    private au b;
    private LinkedBlockingQueue c;
    boolean a = false;
    private HashMap d = new HashMap();
    private int e = 0;
    private Thread f = new ax(this);

    public aw(au au2) {
        this.b = au2;
        this.c = new LinkedBlockingQueue();
        new Thread(this).start();
        this.f.start();
    }

    @Override
    public final void run() {
        while (true) {
            try {
                while (true) {
                    int n2;
                    if ((n2 = ((Integer)this.c.take()).intValue()) == -1) {
                        return;
                    }
                    this.a(n2, 1);
                }
            }
            catch (Exception exception) {
                continue;
            }
            break;
        }
    }

    public final synchronized ak_0 a(int n2, int n3) {
        if (this.d.containsKey(n2)) {
            ak_0 ak_02 = (ak_0)this.d.get(n2);
            if (n3 == 1) {
                ak_0 ak_03 = ak_02;
                int n4 = ak_03.e + 1;
                ak_03 = ak_02;
                ak_02.e = n4;
            } else if (n3 == 2) {
                int n5 = 9999;
                ak_0 ak_04 = ak_02;
                ak_02.e = n5;
            }
            return ak_02;
        }
        Object object = this.b.a(n2);
        if (object != null && ((byte[])object).length <= 1) {
            return null;
        }
        try {
            if (object != null) {
                object = AudioSystem.getAudioInputStream(new ByteArrayInputStream((byte[])object));
            } else {
                File file = new File("sound/" + n2 + ".wav");
                object = file;
                if (!file.exists()) {
                    File file2 = new File("sound/" + n2 + ".ogg");
                    object = file2;
                    if (!file2.exists()) {
                        File file3 = new File("sound/" + n2 + ".mp3");
                        object = file3;
                        if (!file3.exists()) {
                            return null;
                        }
                    }
                }
                object = AudioSystem.getAudioInputStream((File)object);
            }
            int n6 = n3;
            int n7 = n2;
            byte[] byArray = object;
            aw aw2 = this;
            AudioFormat audioFormat = byArray.getFormat();
            int n8 = audioFormat.getChannels();
            float f2 = audioFormat.getSampleRate();
            AudioFormat audioFormat2 = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, f2, 16, n8, n8 << 1, f2, false);
            ak_0 ak_05 = new ak_0(audioFormat2.getSampleRate());
            if (n6 == 1) {
                int n9 = 1;
                ak_0 ak_06 = ak_05;
                ak_05.e = n9;
            } else if (n6 == 2) {
                int n10 = 9999;
                ak_0 ak_07 = ak_05;
                ak_05.e = n10;
            }
            aw2.d.put(n7, ak_05);
            Win.d.execute(new ay(aw2, audioFormat2, (AudioInputStream)byArray, ak_05));
            return ak_05;
        }
        catch (Exception exception) {
            return null;
        }
    }

    public final synchronized void a(int n2) {
        if (this.d.containsKey(n2)) {
            ak_0 ak_02 = (ak_0)this.d.get(n2);
            if (ak_02.e > 0) {
                ak_02 = (ak_0)this.d.get(n2);
                if (ak_02.e < 9999) {
                    ak_02 = (ak_0)this.d.get(n2);
                    int n3 = ak_02.e - 1;
                    ak_02 = (ak_0)this.d.get(n2);
                    ((ak_0)this.d.get(n2)).e = n3;
                    long l2 = new Date().getTime();
                    ak_0 ak_03 = (ak_0)this.d.get(n2);
                    ((ak_0)this.d.get(n2)).f = l2;
                }
            }
        }
    }

    public final synchronized void a() {
        if (this.e < 0x2000000) {
            return;
        }
        long l2 = this.e < 0x3200000 ? new Date().getTime() - 1800000L : (this.e < 0x4000000 ? new Date().getTime() - 600000L : new Date().getTime() - 300000L);
        Iterator iterator = this.d.values().iterator();
        while (iterator.hasNext()) {
            ak_0 ak_02;
            ak_0 ak_03;
            block6: {
                block5: {
                    ak_02 = ak_03 = (ak_0)iterator.next();
                    if (ak_03.e != 0) break block5;
                    ak_02 = ak_03;
                    if (ak_02.f < l2) break block6;
                }
                ak_02 = ak_03;
                if (ak_02.a != -2) continue;
            }
            iterator.remove();
            ak_02 = ak_03;
            this.e -= ak_02.b.length;
        }
    }

    public final synchronized void b(int n2) {
        this.e += n2;
    }
}

