/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Pointer
 *  com.sun.jna.ptr.IntByReference
 *  com.sun.jna.win32.StdCallLibrary
 */
package game;

import com.sun.jna.Pointer;
import com.sun.jna.ptr.IntByReference;
import com.sun.jna.win32.StdCallLibrary;
import game.bt_0;
import game.g_0;

/*
 * Renamed from game.E
 */
interface e_0
extends StdCallLibrary {
    public void eciGetAvailableLanguages(bt_0 var1, IntByReference var2);

    public int eciNew();

    public int eciNewEx(int var1);

    public int eciGetVoiceParam(int var1, int var2, int var3);

    public void eciRegisterCallback(int var1, g_0 var2, int var3);

    public void eciSetOutputBuffer(int var1, int var2, Pointer var3);

    public void eciSetParam(int var1, int var2, int var3);

    public int eciNewDict(int var1);

    public void eciSetDict(int var1, int var2);

    public void eciLoadDict(int var1, int var2, int var3, String var4);

    public int eciGetParam(int var1, int var2);

    public void eciStop(int var1);

    public void eciSetVoiceParam(int var1, int var2, int var3, int var4);

    public void eciCopyVoice(int var1, int var2, int var3);

    public void eciAddText(int var1, String var2);

    public void eciDelete(int var1);

    public void eciInsertIndex(int var1, int var2);

    public void eciSynthesize(int var1);
}

