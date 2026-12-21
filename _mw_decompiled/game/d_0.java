/*
 * Decompiled with CFR 0.152.
 */
package game;

/*
 * Renamed from game.D
 */
public final class d_0 {
    int a;
    int b = 1;
    int c;
    int[] d;
    String e;
    String f;
    String g;
    String h;
    String i;
    String[] j;
    short k;
    short[] l;

    public final void a(int n2) {
        this.a = n2;
    }

    public final void a(int[] nArray) {
        this.d = nArray;
    }

    public final String a() {
        return this.a(this.e);
    }

    public final String b() {
        return this.a(this.g);
    }

    public final String c() {
        return this.a(this.h);
    }

    public final String d() {
        return this.a(this.i);
    }

    public final void a(String[] stringArray) {
        this.j = stringArray;
    }

    public final String b(int n2) {
        return this.a(this.j[n2]);
    }

    public final String a(String string) {
        int n2;
        if (string == null) {
            return null;
        }
        int n3 = string.indexOf("{0,");
        if (n3 != -1) {
            n2 = string.indexOf("}", n3);
            string = string.substring(0, n3) + this.d[Integer.parseInt(string.substring(n3 + 3, n2))] + string.substring(n2 + 1, string.length());
        }
        if ((n3 = string.indexOf("{1,")) != -1) {
            n2 = string.indexOf("}", n3);
            int n4 = Integer.parseInt(string.substring(n3 + 3, n2));
            string = n4 == 0 ? string.substring(0, n3) + this.c + string.substring(n2 + 1, string.length()) : (n4 == 1 ? string.substring(0, n3) + this.d[this.d.length - 1] * this.b + string.substring(n2 + 1, string.length()) : string.substring(0, n3) + (this.c - this.d[this.d.length - 1] * this.b) + string.substring(n2 + 1, string.length()));
        }
        return string;
    }
}

