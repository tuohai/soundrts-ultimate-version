/*
 * Decompiled with CFR 0.152.
 */
package game;

import java.util.regex.Matcher;
import java.util.regex.Pattern;

public final class al {
    public static boolean a(String object, String string) {
        object = Pattern.compile((String)object);
        object = ((Pattern)object).matcher(string);
        return ((Matcher)object).matches();
    }

    public static boolean a(String string) {
        String string2 = "(0)|([1-9]\\d{0,8})|(1\\d{9})";
        return al.a("(0)|([1-9]\\d{0,8})|(1\\d{9})", string);
    }

    public static boolean b(String string) {
        String string2 = "\\w+([-.]\\w+)*@\\w+([-.]\\w+)*";
        return al.a("\\w+([-.]\\w+)*@\\w+([-.]\\w+)*", string);
    }

    public static boolean c(String string) {
        String string2 = "(^[1][3-9][\\d]{9})|(\\w+([-.]\\w+)*@\\w+([-.]\\w+)*)";
        return al.a("(^[1][3-9][\\d]{9})|(\\w+([-.]\\w+)*@\\w+([-.]\\w+)*)", string);
    }

    public static boolean d(String string) {
        String string2 = "[a-zA-Z]+|\\d+|(.)\\1+";
        boolean bl2 = al.a("[a-zA-Z]+|\\d+|(.)\\1+", string);
        bl2 = !bl2;
        return bl2;
    }

    public static boolean e(String string) {
        String string2 = ".*lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs.*";
        return al.a(".*lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs.*", string);
    }

    public static boolean f(String string) {
        String string2 = "[^#]+";
        return al.a("[^#]+", string);
    }

    public static boolean g(String object) {
        String string = "^[^\\d]*[1-9]0*$";
        string = object;
        object = "^[^\\d]*[1-9]0*$";
        object = Pattern.compile("^[^\\d]*[1-9]0*$", 34);
        object = ((Pattern)object).matcher(string);
        return ((Matcher)object).matches();
    }

    static {
        int[] nArray = new int[]{7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2};
    }
}

