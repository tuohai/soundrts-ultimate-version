/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.WString
 *  com.sun.jna.win32.StdCallLibrary
 */
package game;

import com.sun.jna.WString;
import com.sun.jna.win32.StdCallLibrary;

interface ae
extends StdCallLibrary {
    public int nvdaController_testIfRunning();

    public void nvdaController_speakText(WString var1);

    public void nvdaController_cancelSpeech();
}

