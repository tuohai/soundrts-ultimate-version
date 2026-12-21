/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Win;
import game.af_0;
import game.ag_0;
import java.io.File;
import java.util.ArrayList;
import javax.sound.sampled.AudioFormat;
import javax.sound.sampled.AudioInputStream;
import javax.sound.sampled.AudioSystem;
import javax.sound.sampled.BooleanControl;
import javax.sound.sampled.DataLine;
import javax.sound.sampled.FloatControl;
import javax.sound.sampled.Mixer;
import javax.sound.sampled.SourceDataLine;

/*
 * Renamed from game.aE
 */
public final class ae_0
implements Runnable {
    private ArrayList b;
    private File c;
    private AudioFormat d;
    private DataLine.Info e;
    private AudioInputStream f;
    SourceDataLine a;
    private int g;
    private boolean h = false;
    private Mixer i;
    private volatile boolean j = false;

    public ae_0(ArrayList object, int n2, String string, float f2, int n3, int n4, Mixer mixer) {
        this.b = object;
        ((ArrayList)object).add(this);
        this.c = new File("music/" + n2 + string);
        this.f = AudioSystem.getAudioInputStream(this.c);
        this.d = ae_0.a(this.f.getFormat());
        this.e = new DataLine.Info(SourceDataLine.class, this.d);
        this.a = (SourceDataLine)mixer.getLine(this.e);
        if (this.a == null) {
            throw new Exception("Line is null. ");
        }
        this.a.open(this.d, 16384);
        this.a.start();
        this.f = AudioSystem.getAudioInputStream(this.d, this.f);
        this.g = 1;
        this.i = mixer;
        if (n4 > 0) {
            object = (FloatControl)this.a.getControl(FloatControl.Type.MASTER_GAIN);
            ((FloatControl)object).setValue(-50.0f);
        } else if (f2 != 0.0f) {
            object = (FloatControl)this.a.getControl(FloatControl.Type.MASTER_GAIN);
            ((FloatControl)object).setValue(f2);
        }
        Win.d.execute(this);
        if (n4 > 0) {
            this.h = true;
            Win.d.execute(new af_0(this, f2, n4));
        }
    }

    private static AudioFormat a(AudioFormat audioFormat) {
        int n2 = audioFormat.getChannels();
        float f2 = audioFormat.getSampleRate();
        return new AudioFormat(AudioFormat.Encoding.PCM_SIGNED, f2, 16, n2, n2 << 1, f2, false);
    }

    public final synchronized void a(Mixer mixer) {
        this.i = mixer;
        this.g |= 2;
    }

    public final void a(boolean bl2) {
        this.j = bl2;
        if (this.a != null) {
            ((BooleanControl)this.a.getControl(BooleanControl.Type.MUTE)).setValue(bl2);
        }
    }

    public final void a(float f2) {
        FloatControl floatControl = (FloatControl)this.a.getControl(FloatControl.Type.MASTER_GAIN);
        floatControl.setValue(f2);
    }

    public final void a(float f2, int n2) {
        FloatControl floatControl = (FloatControl)this.a.getControl(FloatControl.Type.MASTER_GAIN);
        while (this.h) {
            floatControl.setValue(floatControl.getValue() + 0.1f);
            if (floatControl.getValue() >= f2) break;
            try {
                Thread.sleep(n2);
            }
            catch (Exception exception) {}
        }
    }

    public final void a(int n2) {
        Win.d.execute(new ag_0(this, n2));
    }

    @Override
    public final void run() {
        byte[] byArray = new byte[2048];
        try {
            while (true) {
                int n2;
                if ((n2 = this.f.read(byArray, 0, 2048)) != -1) {
                    this.a.write(byArray, 0, n2);
                    if (this.g == 2 || this.g == 3) {
                        this.a.drain();
                        float f2 = ((FloatControl)this.a.getControl(FloatControl.Type.MASTER_GAIN)).getValue();
                        this.a.stop();
                        this.a.flush();
                        this.a.close();
                        this.a = (SourceDataLine)this.i.getLine(this.e);
                        this.a.open(this.d, 16384);
                        ((BooleanControl)this.a.getControl(BooleanControl.Type.MUTE)).setValue(this.j);
                        ((FloatControl)this.a.getControl(FloatControl.Type.MASTER_GAIN)).setValue(f2);
                        this.a.start();
                        this.g -= this.g & 2;
                    }
                    if (this.g != 4) continue;
                }
                this.f.close();
                if (this.g == 1) {
                    Object object = this;
                    object = AudioSystem.getAudioInputStream(((ae_0)object).c);
                    AudioFormat audioFormat = ae_0.a(((AudioInputStream)object).getFormat());
                    this.f = AudioSystem.getAudioInputStream(audioFormat, (AudioInputStream)object);
                    continue;
                }
                break;
            }
        }
        catch (Exception exception) {
            try {
                this.f.close();
            }
            catch (Exception exception2) {}
        }
        this.b.remove(this);
        this.a.stop();
        this.a.flush();
        this.a.close();
    }

    static /* synthetic */ boolean a(ae_0 ae_02, boolean bl2) {
        ae_02.h = false;
        return false;
    }

    static /* synthetic */ int a(ae_0 ae_02, int n2) {
        ae_02.g = 4;
        return 4;
    }
}

