/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.az;
import game.g;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.BooleanControl;
import javax.sound.sampled.DataLine;
import javax.sound.sampled.SourceDataLine;

/*
 * Renamed from game.aB
 */
final class ab_0
implements Runnable {
    private /* synthetic */ float a;
    private /* synthetic */ float b;
    private /* synthetic */ g[] c;
    private /* synthetic */ az d;

    ab_0(az az2, float f2, float f3, g[] gArray) {
        this.d = az2;
        this.a = f2;
        this.b = f3;
        this.c = gArray;
    }

    @Override
    public final void run() {
        int n2;
        int n3;
        g g2;
        float f2;
        float f3 = this.a >= -5.0f && this.a <= 5.0f ? 1.0f : (float)((Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(1.2, 2.0) - Math.pow((double)((Math.abs(this.a) - 5.0f) / 95.0f) - Math.sqrt((Math.pow(1.2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) * 0.7 + 0.3);
        double d2 = 1.2 + Math.pow(this.a, 2.0) / 2000.0;
        float f4 = this.b * (200.0f - Math.abs(this.a)) / 200.0f;
        float f5 = (f2 > 0.0f ? (float)(Math.sqrt((Math.pow(d2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(d2, 2.0) - Math.pow((double)(Math.abs(f4) / 100.0f) - Math.sqrt((Math.pow(d2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f3;
        float f6 = (f4 < 0.0f ? (float)(Math.sqrt((Math.pow(d2, 2.0) - 0.5) / 2.0) + 0.5 - Math.sqrt(Math.pow(d2, 2.0) - Math.pow((double)(Math.abs(f4) / 100.0f) - Math.sqrt((Math.pow(d2, 2.0) - 0.5) / 2.0) - 0.5, 2.0))) : 1.0f) * f3;
        int n4 = 0;
        for (int i2 = 0; i2 < this.c.length; ++i2) {
            g2 = this.c[i2];
            n4 += g2.b * 441 / 10;
        }
        double[] dArray = new double[n4];
        n4 = 0;
        for (int i3 = 0; i3 < this.c.length; ++i3) {
            double d3;
            g2 = this.c[i3];
            n3 = g2.b * 441 / 10;
            g g3 = this.c[i3];
            if (g3.d) {
                g2 = this.c[i3];
                d3 = (double)g2.a * Math.pow(4.0, (100.0f - this.a) / 100.0f) / 4.0;
            } else {
                g2 = this.c[i3];
                d3 = g2.a;
            }
            for (n2 = 0; n2 < n3; ++n2) {
                double d4 = Math.PI * (double)n2 * d3 / 22050.0;
                int n5 = 0;
                while (true) {
                    g2 = this.c[i3];
                    if (n5 >= g2.c.length) break;
                    int n6 = n4 + n2;
                    g2 = this.c[i3];
                    dArray[n6] = dArray[n6] + Math.sin(d4 * (double)(n5 + 1)) * (double)g2.c[n5];
                    ++n5;
                }
                if (n2 <= 60) {
                    dArray[n4 + n2] = dArray[n4 + n2] * (double)n2 / 60.0;
                    continue;
                }
                if (n3 - n2 > 100) continue;
                dArray[n4 + n2] = dArray[n4 + n2] * (double)(n3 - n2) / 100.0;
            }
            n4 += n3;
        }
        byte[] byArray = new byte[dArray.length << 2];
        for (n3 = 0; n3 < dArray.length; ++n3) {
            short s2 = (short)(dArray[n3] * (double)f5 * (double)az.b(this.d) / 128.0);
            short s3 = (short)(dArray[n3] * (double)f6 * (double)az.b(this.d) / 128.0);
            byArray[n3 << 2] = (byte)s2;
            byArray[(n3 << 2) + 1] = (byte)(s2 >= 0 ? s2 / 256 : (s2 - 255) / 256);
            byArray[(n3 << 2) + 2] = (byte)s3;
            byArray[(n3 << 2) + 3] = (byte)(s3 >= 0 ? s3 / 256 : (s3 - 255) / 256);
        }
        try {
            AudioFormat audioFormat = new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, 44100.0f, 16, 2, 4, 44100.0f, false);
            DataLine.Info info = new DataLine.Info(SourceDataLine.class, audioFormat);
            SourceDataLine sourceDataLine = (SourceDataLine)AudioSystem.getMixer(az.b[this.d.c]).getLine(info);
            if (sourceDataLine != null) {
                sourceDataLine.open(audioFormat, 16384);
                sourceDataLine.start();
                n2 = 0;
                while (true) {
                    ((BooleanControl)sourceDataLine.getControl(BooleanControl.Type.MUTE)).setValue(az.c(this.d));
                    if (byArray.length - n2 <= 2048) break;
                    sourceDataLine.write(byArray, n2, 2048);
                    n2 += 2048;
                }
                sourceDataLine.write(byArray, n2, byArray.length - n2);
                sourceDataLine.drain();
                sourceDataLine.stop();
                sourceDataLine.flush();
                sourceDataLine.close();
            }
            return;
        }
        catch (Exception exception) {
            return;
        }
    }
}

