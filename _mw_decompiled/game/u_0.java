/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.platform.win32.WinUser$MSG
 */
package game;

import com.sun.jna.platform.win32.WinUser;
import game.a;

/*
 * Renamed from game.U
 */
final class u_0
implements Runnable {
    u_0() {
    }

    @Override
    public final void run() {
        int n2;
        WinUser.MSG mSG = new WinUser.MSG();
        while ((n2 = a.f().GetMessage(mSG, null, 0, 0)) != 0 && n2 != -1) {
            a.f().TranslateMessage(mSG);
            a.f().DispatchMessage(mSG);
        }
        a.f().UnhookWindowsHookEx(a.e());
    }
}

