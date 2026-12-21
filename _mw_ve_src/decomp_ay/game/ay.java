/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  game.aK
 *  game.aw
 */
package game;

import game.aK;
import game.aw;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioInputStream;
import javax.sound.sampled.AudioSystem;

final class ay
implements Runnable {
    private /* synthetic */ AudioFormat a;
    private /* synthetic */ AudioInputStream b;
    private /* synthetic */ aK c;
    private /* synthetic */ aw d;

    ay(aw aw2, AudioFormat audioFormat, AudioInputStream audioInputStream, aK aK2) {
        this.d = aw2;
        this.a = audioFormat;
        this.b = audioInputStream;
        this.c = aK2;
    }

    @Override
    public final void run() {
        try {
            short[] sArray;
            aK aK2;
            AudioInputStream audioInputStream = AudioSystem.getAudioInputStream(this.a, this.b);
            if (this.a.getChannels() == 2) {
                short[] sArray2;
                int n;
                byte[] byArray = new byte[8192];
                int n2 = 0;
                while ((n = audioInputStream.read(byArray, 0, 8192)) != -1) {
                    aK2 = this.c;
                    if (aK2.b.length < n2 + (n >> 2)) {
                        aK2 = this.c;
                        short[] sArray3 = new short[aK2.b.length + 262144];
                        aK2 = this.c;
                        sArray2 = new short[aK2.c.length + 262144];
                        aK2 = this.c;
                        System.arraycopy(aK2.b, 0, sArray3, 0, n2);
                        aK2 = this.c;
                        System.arraycopy(aK2.c, 0, sArray2, 0, n2);
                        short[] sArray4 = sArray3;
                        aK2 = this.c;
                        this.c.b = sArray4;
                        sArray4 = sArray2;
                        aK2 = this.c;
                        this.c.c = sArray4;
                    }
                    for (int i = 0; i < n; i += 4) {
                        aK2 = this.c;
                        aK2.b[n2 + (i >> 2)] = (short)(256 * byArray[i + 1] | 0xFF & byArray[i]);
                        aK2 = this.c;
                        aK2.c[n2 + (i >> 2)] = (short)(256 * byArray[i + 3] | 0xFF & byArray[i + 2]);
                    }
                    int n3 = n2 += n >> 2;
                    aK2 = this.c;
                    this.c.a = n3;
                }
                short[] sArray5 = new short[n2];
                sArray2 = new short[n2];
                aK2 = this.c;
                System.arraycopy(aK2.b, 0, sArray5, 0, n2);
                aK2 = this.c;
                System.arraycopy(aK2.c, 0, sArray2, 0, n2);
                sArray = sArray5;
                aK2 = this.c;
                this.c.b = sArray;
                sArray = sArray2;
                aK2 = this.c;
                this.c.c = sArray;
            } else {
                int n;
                aK2 = this.c;
                short[] sArray6 = aK2.b;
                aK2 = this.c;
                this.c.c = sArray6;
                byte[] byArray = new byte[8192];
                int n4 = 0;
                while ((n = audioInputStream.read(byArray, 0, 8192)) != -1) {
                    aK2 = this.c;
                    if (aK2.b.length < n4 + (n >> 1)) {
                        aK2 = this.c;
                        short[] sArray7 = new short[aK2.b.length + 262144];
                        aK2 = this.c;
                        System.arraycopy(aK2.b, 0, sArray7, 0, n4);
                        short[] sArray8 = sArray7;
                        aK2 = this.c;
                        this.c.b = sArray8;
                        sArray8 = sArray7;
                        aK2 = this.c;
                        this.c.c = sArray8;
                    }
                    for (int i = 0; i < n; i += 2) {
                        aK2 = this.c;
                        aK2.b[n4 + (i >> 1)] = (short)(256 * byArray[i + 1] | 0xFF & byArray[i]);
                    }
                    int n5 = n4 += n >> 1;
                    aK2 = this.c;
                    this.c.a = n5;
                }
                short[] sArray9 = new short[n4];
                aK2 = this.c;
                System.arraycopy(aK2.b, 0, sArray9, 0, n4);
                sArray = sArray9;
                aK2 = this.c;
                this.c.b = sArray;
                sArray = sArray9;
                aK2 = this.c;
                this.c.c = sArray;
            }
            int n = -1;
            aK2 = this.c;
            this.c.a = n;
            audioInputStream.close();
            this.b.close();
            aK2 = this.c;
            this.d.b(aK2.b.length);
            return;
        }
        catch (Exception exception) {
            int n = -2;
            aK aK3 = this.c;
            this.c.a = n;
            return;
        }
    }
}

