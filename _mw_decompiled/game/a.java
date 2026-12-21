/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.platform.win32.Kernel32
 *  com.sun.jna.platform.win32.User32
 *  com.sun.jna.platform.win32.WinDef$HINSTANCE
 *  com.sun.jna.platform.win32.WinDef$HMODULE
 *  com.sun.jna.platform.win32.WinUser$HHOOK
 *  com.sun.jna.platform.win32.WinUser$HOOKPROC
 *  com.sun.jna.platform.win32.WinUser$LowLevelKeyboardProc
 */
package game;

import com.sun.jna.platform.win32.Kernel32;
import com.sun.jna.platform.win32.User32;
import com.sun.jna.platform.win32.WinDef;
import com.sun.jna.platform.win32.WinUser;
import game.t_0;
import game.u_0;
import java.awt.Toolkit;
import java.awt.datatransfer.Clipboard;
import java.awt.datatransfer.DataFlavor;
import java.awt.datatransfer.StringSelection;
import java.awt.datatransfer.Transferable;
import java.net.InetAddress;
import java.net.NetworkInterface;
import java.security.Key;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.security.spec.KeySpec;
import javax.crypto.Cipher;
import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.DESKeySpec;

public class a {
    int a;
    int b;
    int c;
    int d;
    private static WinUser.HHOOK e;
    private static WinUser.LowLevelKeyboardProc f;
    private static User32 g;

    public static String a() {
        Object object = Toolkit.getDefaultToolkit().getSystemClipboard();
        if ((object = ((Clipboard)object).getContents(null)) != null && object.isDataFlavorSupported(DataFlavor.stringFlavor)) {
            return (String)object.getTransferData(DataFlavor.stringFlavor);
        }
        return null;
    }

    public static void a(String object) {
        Clipboard clipboard = Toolkit.getDefaultToolkit().getSystemClipboard();
        object = new StringSelection((String)object);
        clipboard.setContents((Transferable)object, null);
    }

    public static byte[] a(byte[] byArray, byte[] object) {
        try {
            SecureRandom secureRandom = new SecureRandom();
            object = new DESKeySpec((byte[])object);
            Object object2 = SecretKeyFactory.getInstance("DES");
            object = ((SecretKeyFactory)object2).generateSecret((KeySpec)object);
            object2 = Cipher.getInstance("DES");
            ((Cipher)object2).init(1, (Key)object, secureRandom);
            return ((Cipher)object2).doFinal(byArray);
        }
        catch (Throwable throwable) {
            Throwable throwable2 = throwable;
            throwable.printStackTrace();
            return null;
        }
    }

    public static void b() {
        if (game.a.d()) {
            g = User32.INSTANCE;
            WinDef.HMODULE hMODULE = Kernel32.INSTANCE.GetModuleHandle(null);
            f = new t_0();
            e = g.SetWindowsHookEx(13, (WinUser.HOOKPROC)f, (WinDef.HINSTANCE)hMODULE, 0);
            new Thread(new u_0()).start();
        }
    }

    public static void c() {
        if (game.a.d() && g != null) {
            g.UnhookWindowsHookEx(e);
        }
    }

    public static boolean d() {
        String string = System.getProperty("os.name").toLowerCase();
        return string.indexOf("win") >= 0;
    }

    static /* synthetic */ WinUser.HHOOK e() {
        return e;
    }

    static /* synthetic */ User32 f() {
        return g;
    }

    public static byte[] a(byte[] object) {
        MessageDigest messageDigest;
        try {
            messageDigest = MessageDigest.getInstance("MD5");
            messageDigest.update((byte[])object);
        }
        catch (Exception exception) {
            object = exception;
            exception.printStackTrace();
            return null;
        }
        return messageDigest.digest();
    }

    public static byte[] g() {
        Object object;
        byte[] byArray = new byte[512];
        int n2 = 0;
        try {
            object = InetAddress.getLocalHost().toString().getBytes();
            System.arraycopy(object, 0, byArray, 0, ((byte[])object).length);
            n2 = ((byte[])object).length;
            Object object2 = NetworkInterface.getNetworkInterfaces();
            while (object2.hasMoreElements()) {
                object = object2.nextElement().getHardwareAddress();
                if (object == null) continue;
                System.arraycopy(object, 0, byArray, n2, ((byte[])object).length);
                n2 += ((byte[])object).length;
            }
            InetAddress inetAddress = InetAddress.getLocalHost();
            object = inetAddress;
            object = NetworkInterface.getByInetAddress(inetAddress).getHardwareAddress();
            object2 = new StringBuilder();
            for (int i2 = 0; i2 < ((byte[])object).length; ++i2) {
                String string = Integer.toHexString(object[i2] & 0xFF);
                ((StringBuilder)object2).append(string.length() == 1 ? "0" + string : string);
            }
            object = ((StringBuilder)object2).toString().getBytes();
            System.arraycopy(object, 0, byArray, n2, ((byte[])object).length);
            n2 += ((byte[])object).length;
        }
        catch (Exception exception) {}
        object = new byte[n2];
        System.arraycopy(byArray, 0, object, 0, n2);
        object[0] = (byte)(object[0] | 0x61);
        return game.a.a(object);
    }

    public static byte[] a(byte[] byArray, int n2, int n3) {
        byte[] byArray2 = new byte[n3 - n2];
        System.arraycopy(byArray, n2, byArray2, 0, byArray2.length);
        return byArray2;
    }
}

