/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Native
 *  com.sun.jna.platform.win32.WinUser
 *  com.sun.jna.win32.StdCallLibrary
 */
package game;

import com.sun.jna.Native;
import com.sun.jna.platform.win32.WinUser;
import com.sun.jna.win32.StdCallLibrary;
import game.w_0;

/*
 * Renamed from game.aP
 */
interface ap_0
extends StdCallLibrary {
    public static final ap_0 INSTANCE = (ap_0)Native.loadLibrary((String)"user32", ap_0.class);

    public int FindWindowA(String var1, String var2);

    public boolean PeekMessageA(w_0 var1, WinUser var2, int var3, int var4, int var5);

    public int GetMessageA(w_0 var1, int var2, int var3, int var4);

    public boolean TranslateMessage(w_0 var1);

    public void DispatchMessageA(w_0 var1);

    public void PostThreadMessageA(int var1, int var2, int var3, int var4);
}

