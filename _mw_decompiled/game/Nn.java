/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Native
 *  com.sun.jna.WString
 */
package game;

import com.sun.jna.Native;
import com.sun.jna.WString;
import game.ae;
import java.io.File;

public class Nn {
    private static volatile boolean a = false;
    private ae b;

    public Nn() {
        if (!new File("nvdaControllerClient32.dll").exists()) {
            throw new Exception("nn dll path err");
        }
        this.b = (ae)Native.loadLibrary((String)"nvdaControllerClient32", ae.class);
        if (this.b == null || this.b.nvdaController_testIfRunning() != 0) {
            throw new Exception("nn err");
        }
    }

    public final void a() {
        this.b.nvdaController_cancelSpeech();
    }

    public final synchronized void a(String string) {
        this.b.nvdaController_speakText(new WString(string));
    }

    public static void main(String[] object) {
        object = new Nn();
        Thread.sleep(1000L);
        ((Nn)object).a("about \u6211\u4eec\u662f\u4eba");
    }
}

