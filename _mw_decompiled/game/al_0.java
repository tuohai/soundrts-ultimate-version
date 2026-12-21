/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.al;
import game.aq_0;
import game.ar_0;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FilterInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.Charset;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.zip.GZIPInputStream;
import java.util.zip.GZIPOutputStream;

/*
 * Renamed from game.aL
 */
public final class al_0 {
    private static byte[] d = new byte[]{8, 5, 13, 5, 97, 4, 63, 27};
    private static al_0 e = null;
    static int[] a;
    static ar_0 b;
    static aq_0 c;
    private HashMap f = new HashMap();
    private HashMap g = new HashMap();
    private HashMap h = new HashMap();
    private HashSet i = new HashSet();
    private HashMap j = new HashMap();

    public static void a(al_0 al_02) {
        e = al_02;
    }

    public static al_0 a() {
        return e;
    }

    public al_0() {
        int n2;
        Object object;
        aq_0 aq_02;
        int n3;
        String string;
        int n4;
        this.f.put("BACKSPACE", 8);
        this.f.put("TAB", 9);
        this.f.put("ENTER", 13);
        this.f.put("CAPSLOCK", 20);
        this.f.put("ESC", 27);
        this.f.put("SPACE", 32);
        this.f.put("PAGEUP", 33);
        this.f.put("PAGEDOWN", 34);
        this.f.put("END", 35);
        this.f.put("HOME", 36);
        this.f.put("LEFT", 37);
        this.f.put("UP", 38);
        this.f.put("RIGHT", 39);
        this.f.put("DOWN", 40);
        this.f.put("DEL", 46);
        this.f.put("NUM0", 48);
        this.f.put("NUM1", 49);
        this.f.put("NUM2", 50);
        this.f.put("NUM3", 51);
        this.f.put("NUM4", 52);
        this.f.put("NUM5", 53);
        this.f.put("NUM6", 54);
        this.f.put("NUM7", 55);
        this.f.put("NUM8", 56);
        this.f.put("NUM9", 57);
        this.f.put("A", 65);
        this.f.put("B", 66);
        this.f.put("C", 67);
        this.f.put("D", 68);
        this.f.put("E", 69);
        this.f.put("F", 70);
        this.f.put("G", 71);
        this.f.put("H", 72);
        this.f.put("I", 73);
        this.f.put("J", 74);
        this.f.put("K", 75);
        this.f.put("L", 76);
        this.f.put("M", 77);
        this.f.put("N", 78);
        this.f.put("O", 79);
        this.f.put("P", 80);
        this.f.put("Q", 81);
        this.f.put("R", 82);
        this.f.put("S", 83);
        this.f.put("T", 84);
        this.f.put("U", 85);
        this.f.put("V", 86);
        this.f.put("W", 87);
        this.f.put("X", 88);
        this.f.put("Y", 89);
        this.f.put("Z", 90);
        this.f.put("F1", 112);
        this.f.put("F2", 113);
        this.f.put("F3", 114);
        this.f.put("F4", 115);
        this.f.put("F5", 116);
        this.f.put("F6", 117);
        this.f.put("F7", 118);
        this.f.put("F8", 119);
        this.f.put("F9", 120);
        this.f.put("F10", 121);
        this.f.put("F11", 122);
        this.f.put("F12", 123);
        this.f.put("SEMICOLON", 186);
        this.f.put("EQUAL", 187);
        this.f.put("COMMA", 188);
        this.f.put("MINUS", 189);
        this.f.put("DOT", 190);
        this.f.put("SLASH", 191);
        this.f.put("BACKWOTE", 192);
        this.f.put("RCTRL", 163);
        this.f.put("LBRACKET", 219);
        this.f.put("BACKSLASH", 220);
        this.f.put("RBRACKET", 221);
        this.f.put("QUOTE", 222);
        this.f.put("ALT", 1024);
        this.f.put("SHIFT", 2048);
        this.f.put("LCTRL", 4096);
        this.f.put("NUMPAD0", 96);
        this.f.put("NUMPAD1", 97);
        this.f.put("NUMPAD2", 98);
        this.f.put("NUMPAD3", 99);
        this.f.put("NUMPAD4", 100);
        this.f.put("NUMPAD5", 101);
        this.f.put("NUMPAD6", 102);
        this.f.put("NUMPAD7", 103);
        this.f.put("NUMPAD8", 104);
        this.f.put("NUMPAD9", 105);
        this.f.put("MULTIPLY", 106);
        this.f.put("ADD", 107);
        this.f.put("SUBTRACT", 109);
        this.f.put("DIVIDE", 111);
        this.f.put("DECIMAL", 110);
        this.f.put("NUMLOCK", 144);
        this.f.put("ENTERPAD", 269);
        Object object2 = new File("config/input.ini");
        if (!((File)object2).exists()) {
            throw new IOException("input file err: not exists");
        }
        int n5 = (int)((File)object2).length();
        byte[] byArray = new byte[n5];
        object2 = new FileInputStream((File)object2);
        ((FileInputStream)object2).read(byArray);
        ((FileInputStream)object2).close();
        object2 = new String(byArray).split("\r\n");
        for (n4 = 0; n4 < ((String[])object2).length; ++n4) {
            int n6 = object2[n4].indexOf("=");
            if (n6 == -1) continue;
            string = object2[n4].substring(0, n6).trim();
            String[] stringArray = object2[n4].substring(n6 + 1, object2[n4].length()).trim().split("\\+");
            this.g.put(string, stringArray);
        }
        if (!this.g.containsKey("W_PET_HP")) {
            String[] stringArray = new String[((String[])this.g.get("W_SELF_HP")).length + 1];
            String[] stringArray2 = stringArray;
            stringArray[0] = "SHIFT";
            for (int i2 = 1; i2 < stringArray2.length; ++i2) {
                stringArray2[i2] = ((String[])this.g.get("W_SELF_HP"))[i2 - 1];
            }
            this.g.put("W_PET_HP", stringArray2);
        }
        if (!this.g.containsKey("W_AMOVE")) {
            String[] stringArray = new String[((String[])this.g.get("W_FOLLOW")).length + 1];
            String[] stringArray3 = stringArray;
            stringArray[0] = "SHIFT";
            for (int i3 = 1; i3 < stringArray3.length; ++i3) {
                stringArray3[i3] = ((String[])this.g.get("W_FOLLOW"))[i3 - 1];
            }
            this.g.put("W_AMOVE", stringArray3);
        }
        if (!this.g.containsKey("W_PRIVATE_CHAT_ROLE_UP")) {
            String[] stringArray = new String[]{"LCTRL", "ALT", "PAGEUP"};
            this.g.put("W_PRIVATE_CHAT_ROLE_UP", stringArray);
        }
        if (!this.g.containsKey("W_PRIVATE_CHAT_ROLE_DOWN")) {
            String[] stringArray = new String[]{"LCTRL", "ALT", "PAGEDOWN"};
            this.g.put("W_PRIVATE_CHAT_ROLE_DOWN", stringArray);
        }
        if (!this.g.containsKey("W_PRIVATE_CHAT_ROLE_HOME")) {
            String[] stringArray = new String[]{"LCTRL", "SHIFT", "ALT", "PAGEUP"};
            this.g.put("W_PRIVATE_CHAT_ROLE_HOME", stringArray);
        }
        if (!this.g.containsKey("W_PRIVATE_CHAT_ROLE_END")) {
            String[] stringArray = new String[]{"LCTRL", "SHIFT", "ALT", "PAGEDOWN"};
            this.g.put("W_PRIVATE_CHAT_ROLE_END", stringArray);
        }
        if (!this.g.containsKey("W_PRIVATE_CHAT_TO")) {
            String[] stringArray = new String[]{"ALT", "ENTER"};
            this.g.put("W_PRIVATE_CHAT_TO", stringArray);
        }
        if (!this.g.containsKey("W_WPTYPEUP")) {
            String[] stringArray = new String[]{"LCTRL", "ALT", "W_UP"};
            this.g.put("W_WPTYPEUP", stringArray);
        }
        if (!this.g.containsKey("W_WPTYPEDOWN")) {
            String[] stringArray = new String[]{"LCTRL", "ALT", "W_DOWN"};
            this.g.put("W_WPTYPEDOWN", stringArray);
        }
        if (!((File)(object2 = new File("config/sid.ini"))).exists()) {
            throw new IOException("sid file err: not exists");
        }
        int n7 = (int)((File)object2).length();
        byte[] byArray2 = new byte[n7];
        object2 = new FileInputStream((File)object2);
        ((FileInputStream)object2).read(byArray2);
        ((FileInputStream)object2).close();
        object2 = new String(byArray2).split("\r\n");
        for (n4 = 0; n4 < ((Object)object2).length; ++n4) {
            int n8 = ((String)object2[n4]).indexOf("=");
            if (n8 == -1) continue;
            string = ((String)object2[n4]).substring(0, n8).trim();
            int n9 = Integer.parseInt(((String)object2[n4]).substring(n8 + 1, ((String)object2[n4]).length()).trim());
            this.h.put(string, n9);
        }
        object2 = new File("config/bid.ini");
        if (((File)object2).exists()) {
            int n10 = (int)((File)object2).length();
            byte[] byArray3 = new byte[n10];
            object2 = new FileInputStream((File)object2);
            ((FileInputStream)object2).read(byArray3);
            ((FileInputStream)object2).close();
            object2 = new String(byArray3).split("\r\n");
            for (n4 = 0; n4 < ((Object)object2).length; ++n4) {
                if (!al.a((String)object2[n4])) continue;
                this.i.add(Integer.parseInt((String)object2[n4]));
            }
        }
        if (((File)(object2 = new File("config/breathe.ini"))).exists()) {
            int n11 = (int)((File)object2).length();
            byte[] byArray4 = new byte[n11];
            object2 = new FileInputStream((File)object2);
            ((FileInputStream)object2).read(byArray4);
            ((FileInputStream)object2).close();
            object2 = new String(byArray4).split("\r\n");
            for (n4 = 0; n4 < ((Object)object2).length; ++n4) {
                int n12 = ((String)object2[n4]).indexOf("=");
                if (n12 == -1) continue;
                short s2 = Short.parseShort(((String)object2[n4]).substring(0, n12).trim());
                int n13 = Integer.parseInt(((String)object2[n4]).substring(n12 + 1, ((String)object2[n4]).length()).trim());
                this.j.put(s2, n13);
            }
        }
        if (!((File)(object2 = new File("version/info.ini"))).exists()) {
            throw new IOException("serv file err: not exists");
        }
        int n14 = (int)((File)object2).length();
        Object object3 = new byte[n14];
        object2 = new FileInputStream((File)object2);
        ((FileInputStream)object2).read((byte[])object3);
        ((FileInputStream)object2).close();
        String string2 = new String((byte[])object3);
        if (string2.startsWith("ao29;j92@9(7lajdooj1+=aljowkzc,~\r\n")) {
            object2 = string2.split("\r\n\r\n");
        } else {
            String string3 = new String(al_0.b(object3));
            object3 = string3;
            object2 = string3.split("\r\n\r\n");
            String[] stringArray = object2[0].split("\\.");
            int[] nArray = new int[stringArray.length];
            for (int i4 = 0; i4 < nArray.length; ++i4) {
                nArray[i4] = Integer.parseInt(stringArray[i4]);
            }
            a = nArray;
        }
        object3 = ((String)object2[1]).split("\r\n");
        for (n3 = 0; n3 < ((byte[])object3).length; ++n3) {
            String[] stringArray = object3[n3].split(",");
            int n15 = Integer.parseInt(stringArray[0]);
            aq_02 = new aq_0();
            String string4 = stringArray[1];
            object = aq_02;
            aq_02.a = string4;
            n2 = Integer.parseInt(stringArray[2]);
            object = aq_02;
            aq_02.b = n2;
            object = b;
            if (!((ar_0)object).a.containsKey(n15)) {
                object = b;
                ((ar_0)object).a.put(n15, new ArrayList());
            }
            object = b;
            ((ArrayList)((ar_0)object).a.get(n15)).add(aq_02);
        }
        object3 = ((String)object2[2]).split("\r\n");
        for (n3 = 0; n3 < ((byte[])object3).length; ++n3) {
            String[] stringArray = object3[n3].split(",");
            int n16 = Integer.parseInt(stringArray[0]);
            aq_02 = new aq_0();
            String string5 = stringArray[1];
            object = aq_02;
            aq_02.a = string5;
            n2 = Integer.parseInt(stringArray[2]);
            object = aq_02;
            aq_02.b = n2;
            n2 = Integer.parseInt(stringArray[3]);
            object = aq_02;
            aq_02.c = n2;
            object = b;
            if (!((ar_0)object).b.containsKey(n16)) {
                object = b;
                ((ar_0)object).b.put(n16, new ArrayList());
            }
            object = b;
            ((ArrayList)((ar_0)object).b.get(n16)).add(aq_02);
        }
    }

    public final int a(String string) {
        if (this.f.containsKey(string)) {
            return (Integer)this.f.get(string);
        }
        String[] stringArray = (String[])this.g.get(string);
        int n2 = 0;
        for (int i2 = 0; i2 < stringArray.length; ++i2) {
            n2 += this.a(stringArray[i2].trim());
        }
        this.f.put(string, n2);
        return n2;
    }

    public static int b(String string) {
        if (e == null) {
            return 0;
        }
        if (al_0.e.h.get(string) != null) {
            return (Integer)al_0.e.h.get(string);
        }
        return 0;
    }

    public static boolean a(int n2) {
        if (e == null) {
            return false;
        }
        return al_0.e.i.contains(n2);
    }

    public static int a(short s2) {
        if (e == null) {
            return 0;
        }
        if (al_0.e.j.containsKey(s2)) {
            return (Integer)al_0.e.j.get(s2);
        }
        return 0;
    }

    public static String b(int n2) {
        if (n2 <= 0) {
            return "0" + Trans.b("\u79d2");
        }
        String string = "";
        if (n2 >= 3600) {
            string = n2 / 3600 + Trans.b("\u5c0f\u65f6");
            n2 %= 3600;
        }
        if (n2 >= 60) {
            string = string + n2 / 60 + Trans.b("\u5206");
            n2 %= 60;
        }
        if (n2 > 0) {
            string = string + n2 + Trans.b("\u79d2");
        }
        return string;
    }

    public static byte[] a(byte[] byArray) {
        ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
        GZIPOutputStream gZIPOutputStream = new GZIPOutputStream(byteArrayOutputStream);
        gZIPOutputStream.write(byArray);
        gZIPOutputStream.finish();
        gZIPOutputStream.close();
        byArray = byteArrayOutputStream.toByteArray();
        for (int i2 = 0; i2 < byArray.length; ++i2) {
            int n2 = i2;
            byArray[n2] = (byte)(byArray[n2] ^ d[i2 & 7]);
        }
        return byArray;
    }

    public static byte[] b(byte[] byArray) {
        int n2;
        byArray = (byte[])byArray.clone();
        for (int i2 = 0; i2 < byArray.length; ++i2) {
            int n3 = i2;
            byArray[n3] = (byte)(byArray[n3] ^ d[i2 & 7]);
        }
        InputStream inputStream = new ByteArrayInputStream(byArray);
        inputStream = new GZIPInputStream(inputStream);
        byte[] byArray2 = new byte[0x800000];
        byArray = new byte[8192];
        int n4 = 0;
        while ((n2 = ((FilterInputStream)inputStream).read(byArray)) > 0) {
            System.arraycopy(byArray, 0, byArray2, n4, n2);
            n4 += n2;
        }
        ((GZIPInputStream)inputStream).close();
        byArray = new byte[n4];
        System.arraycopy(byArray2, 0, byArray, 0, n4);
        return byArray;
    }

    static {
        Charset.defaultCharset();
        a = new int[]{0, 0, 0, 0, 0};
        b = new ar_0();
        c = null;
    }
}

