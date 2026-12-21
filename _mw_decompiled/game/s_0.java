/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Native
 *  com.sun.jna.Pointer
 *  com.sun.jna.win32.StdCallLibrary
 */
package game;

import com.sun.jna.Native;
import com.sun.jna.Pointer;
import com.sun.jna.win32.StdCallLibrary;

/*
 * Renamed from game.S
 */
interface s_0
extends StdCallLibrary {
    public static final s_0 INSTANCE = (s_0)Native.loadLibrary((String)"kernel32", s_0.class);

    public int GetCurrentThreadId();

    public Pointer GlobalAlloc(int var1, int var2);
}

