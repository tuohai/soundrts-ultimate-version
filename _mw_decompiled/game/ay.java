/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.ak_0;
import game.aw;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioInputStream;
import javax.sound.sampled.AudioSystem;

final class ay
implements Runnable {
    private /* synthetic */ AudioFormat a;
    private /* synthetic */ AudioInputStream b;
    private /* synthetic */ ak_0 c;
    private /* synthetic */ aw d;

    ay(aw aw2, AudioFormat audioFormat, AudioInputStream audioInputStream, ak_0 ak_02) {
        this.d = aw2;
        this.a = audioFormat;
        this.b = audioInputStream;
        this.c = ak_02;
    }

    @Override
    public final void run() {
        try {
            short[] sArray;
            ak_0 ak_02;
            AudioInputStream audioInputStream = AudioSystem.getAudioInputStream(this.a, this.b);
            if (this.a.getChannels() == 2) {
                short[] sArray2;
                int n2;
                byte[] byArray = new byte[8192];
                int n3 = 0;
                while ((n2 = audioInputStream.read(byArray, 0, 8192)) != -1) {
                    ak_02 = this.c;
                    if (ak_02.b.length < n3 + (n2 >> 2)) {
                        ak_02 = this.c;
                        short[] sArray3 = new short[ak_02.b.length + 262144];
                        ak_02 = this.c;
                        sArray2 = new short[ak_02.c.length + 262144];
                        ak_02 = this.c;
                        System.arraycopy(ak_02.b, 0, sArray3, 0, n3);
                        ak_02 = this.c;
                        System.arraycopy(ak_02.c, 0, sArray2, 0, n3);
                        short[] sArray4 = sArray3;
                        ak_02 = this.c;
                        this.c.b = sArray4;
                        sArray4 = sArray2;
                        ak_02 = this.c;
                        this.c.c = sArray4;
                    }
                    for (int i2 = 0; i2 < n2; i2 += 4) {
                        ak_02 = this.c;
                        ak_02.b[n3 + (i2 >> 2)] = (short)(256 * byArray[i2 + 1] | 0xFF & byArray[i2]);
                        ak_02 = this.c;
                        ak_02.c[n3 + (i2 >> 2)] = (short)(256 * byArray[i2 + 3] | 0xFF & byArray[i2 + 2]);
                    }
                    int n4 = n3 += n2 >> 2;
                    ak_02 = this.c;
                    this.c.a = n4;
                }
                short[] sArray5 = new short[n3];
                sArray2 = new short[n3];
                ak_02 = this.c;
                System.arraycopy(ak_02.b, 0, sArray5, 0, n3);
                ak_02 = this.c;
                System.arraycopy(ak_02.c, 0, sArray2, 0, n3);
                sArray = sArray5;
                ak_02 = this.c;
                this.c.b = sArray;
                sArray = sArray2;
                ak_02 = this.c;
                this.c.c = sArray;
            } else {
                int n5;
                ak_02 = this.c;
                short[] sArray6 = ak_02.b;
                ak_02 = this.c;
                this.c.c = sArray6;
                byte[] byArray = new byte[8192];
                int n6 = 0;
                while ((n5 = audioInputStream.read(byArray, 0, 8192)) != -1) {
                    ak_02 = this.c;
                    if (ak_02.b.length < n6 + (n5 >> 1)) {
                        ak_02 = this.c;
                        short[] sArray7 = new short[ak_02.b.length + 262144];
                        ak_02 = this.c;
                        System.arraycopy(ak_02.b, 0, sArray7, 0, n6);
                        short[] sArray8 = sArray7;
                        ak_02 = this.c;
                        this.c.b = sArray8;
                        sArray8 = sArray7;
                        ak_02 = this.c;
                        this.c.c = sArray8;
                    }
                    for (int i3 = 0; i3 < n5; i3 += 2) {
                        ak_02 = this.c;
                        ak_02.b[n6 + (i3 >> 1)] = (short)(256 * byArray[i3 + 1] | 0xFF & byArray[i3]);
                    }
                    int n7 = n6 += n5 >> 1;
                    ak_02 = this.c;
                    this.c.a = n7;
                }
                short[] sArray9 = new short[n6];
                ak_02 = this.c;
                System.arraycopy(ak_02.b, 0, sArray9, 0, n6);
                sArray = sArray9;
                ak_02 = this.c;
                this.c.b = sArray;
                sArray = sArray9;
                ak_02 = this.c;
                this.c.c = sArray;
            }
            int n8 = -1;
            ak_02 = this.c;
            this.c.a = n8;
            audioInputStream.close();
            this.b.close();
            ak_02 = this.c;
            this.d.b(ak_02.b.length);
            return;
        }
        catch (Exception exception) {
            int n9 = -2;
            ak_0 ak_03 = this.c;
            this.c.a = n9;
            return;
        }
    }
}

