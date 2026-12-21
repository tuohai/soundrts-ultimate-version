/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.platform.win32.WinDef$LRESULT
 *  com.sun.jna.platform.win32.WinDef$WPARAM
 *  com.sun.jna.platform.win32.WinUser$KBDLLHOOKSTRUCT
 *  com.sun.jna.platform.win32.WinUser$LowLevelKeyboardProc
 */
package game;

import com.sun.jna.platform.win32.WinDef;
import com.sun.jna.platform.win32.WinUser;
import game.Win;
import game.a;

/*
 * Renamed from game.T
 */
final class t_0
implements WinUser.LowLevelKeyboardProc {
    t_0() {
    }

    public final WinDef.LRESULT callback(int n2, WinDef.WPARAM wPARAM, WinUser.KBDLLHOOKSTRUCT kBDLLHOOKSTRUCT) {
        if (n2 >= 0 && Win.a(kBDLLHOOKSTRUCT.flags, kBDLLHOOKSTRUCT.scanCode, kBDLLHOOKSTRUCT.vkCode) == 1) {
            return new WinDef.LRESULT(1L);
        }
        return a.f().CallNextHookEx(a.e(), n2, wPARAM, kBDLLHOOKSTRUCT.getPointer());
    }
}

