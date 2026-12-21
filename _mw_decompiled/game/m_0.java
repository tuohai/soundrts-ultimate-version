/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.al_0;
import game.h_0;
import java.util.Calendar;
import java.util.Date;
import java.util.HashMap;

/*
 * Renamed from game.M
 */
public final class m_0
extends h_0 {
    int m;
    int n;
    int o;
    int p;
    long q;
    long r;
    private static HashMap s = new HashMap();
    private static HashMap t = new HashMap();

    public m_0(int n2, short s2, String string, int n3, int n4, int n5, int n6, long l2, long l3, int n7, int n8, short s3) {
        super(n2, s2, string);
        this.m = n3;
        this.n = n4;
        this.o = n5;
        this.p = n6;
        this.q = l2;
        this.r = l3;
        if (n7 > 0) {
            this.a(n7, n8, s3);
        }
    }

    @Override
    public final String h() {
        String string = (t.containsKey(this.p) ? (String)t.get(this.p) : "") + this.h + (s.containsKey(this.o) ? ";" + (String)s.get(this.o) : "");
        if (this.n == 1) {
            string = string + Trans.b("(\u7ed1\u5b9a)");
        } else if (this.n == 2) {
            string = string + Trans.b("(\u9501\u5b9a)");
        }
        long l2 = new Date().getTime();
        if (this.q > l2) {
            if (this.r > this.q) {
                Calendar calendar = Calendar.getInstance();
                calendar.setTimeInMillis(this.q);
                string = string + Trans.b(";\u53ef\u7528\u65f6\u95f4") + Trans.e(calendar.get(1) + "\u5e74" + (calendar.get(2) + 1) + "\u6708" + calendar.get(5) + "\u65e5; " + calendar.get(11) + "\u70b9" + calendar.get(12) + "\u5206" + calendar.get(13) + "\u79d2");
                calendar.setTimeInMillis(this.r);
                string = string + Trans.b("\u5230") + Trans.e(calendar.get(1) + "\u5e74" + (calendar.get(2) + 1) + "\u6708" + calendar.get(5) + "\u65e5; " + calendar.get(11) + "\u70b9" + calendar.get(12) + "\u5206" + calendar.get(13) + "\u79d2");
            } else {
                string = string + ";" + Trans.e(al_0.b((int)((this.q - l2) / 1000L)) + "\u540e\u53ef\u7528");
            }
        } else if (this.r > l2 - 3600000L) {
            string = string + ";" + Trans.e("\u5230\u671f\u5269\u4f59" + al_0.b((int)((this.r - l2) / 1000L)));
        }
        return string;
    }

    static {
        s.put(0, Trans.b("\u7c97\u7cd9"));
        s.put(1, Trans.b("\u666e\u901a"));
        s.put(2, Trans.b("\u7cbe\u826f"));
        s.put(3, Trans.b("\u5b8c\u7f8e"));
        s.put(4, Trans.b("\u73cd\u5947"));
        s.put(5, Trans.b("\u4f20\u8bf4"));
        t.put(5, Trans.b("\u7cbe\u54c1"));
        t.put(6, Trans.b("\u7cbe\u54c1"));
        t.put(7, Trans.b("\u7cbe\u54c1"));
        t.put(8, Trans.b("\u7edd\u54c1"));
        t.put(9, Trans.b("\u7edd\u54c1"));
        t.put(10, Trans.b("\u6781\u54c1"));
        t.put(11, Trans.b("\u4ed9\u5316"));
        t.put(12, Trans.b("\u795e\u4f51"));
    }
}

