/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.al_0;
import game.h_0;
import java.util.Calendar;
import java.util.Date;

/*
 * Renamed from game.O
 */
public final class o_0
extends h_0 {
    int m;
    int n;
    private String q;
    long o;
    long p;

    public o_0(int n2, short s2, String string, int n3, int n4, String string2, long l2, long l3, int n5, int n6, short s3) {
        super(n2, s2, string);
        this.m = n3;
        this.n = n4;
        this.q = string2;
        this.o = l2;
        this.p = l3;
        if (n5 > 0) {
            this.a(n5, n6, s3);
        }
    }

    @Override
    public final String h() {
        String string = !this.q.equals("\u65e0") ? this.m + this.q + this.h : this.m + this.h;
        if (this.n == 1) {
            string = string + Trans.b("(\u9650\u5236)");
        } else if (this.n == 2) {
            string = string + Trans.b("(\u9501\u5b9a)");
        }
        long l2 = new Date().getTime();
        if (this.o > l2) {
            if (this.p > this.o) {
                Calendar calendar = Calendar.getInstance();
                calendar.setTimeInMillis(this.o);
                string = string + Trans.b(";\u53ef\u7528\u65f6\u95f4") + Trans.e(calendar.get(1) + "\u5e74" + (calendar.get(2) + 1) + "\u6708" + calendar.get(5) + "\u65e5; " + calendar.get(11) + "\u70b9" + calendar.get(12) + "\u5206" + calendar.get(13) + "\u79d2");
                calendar.setTimeInMillis(this.p);
                string = string + Trans.b("\u5230") + Trans.e(calendar.get(1) + "\u5e74" + (calendar.get(2) + 1) + "\u6708" + calendar.get(5) + "\u65e5; " + calendar.get(11) + "\u70b9" + calendar.get(12) + "\u5206" + calendar.get(13) + "\u79d2");
            } else {
                string = string + ";" + Trans.e(al_0.b((int)((this.o - l2) / 1000L)) + "\u540e\u53ef\u7528");
            }
        } else if (this.p > l2 - 3600000L) {
            string = string + ";" + Trans.e("\u5230\u671f\u5269\u4f59" + al_0.b((int)((this.p - l2) / 1000L)));
        }
        return string;
    }

    public final String i() {
        String string = !this.q.equals("\u65e0") ? this.h + this.m + this.q : this.h + this.m;
        if (this.n == 1) {
            string = string + Trans.b("(\u9650\u5236)");
        } else if (this.n == 2) {
            string = string + Trans.b("(\u9501\u5b9a)");
        }
        long l2 = new Date().getTime();
        if (this.o > l2) {
            if (this.p > this.o) {
                Calendar calendar = Calendar.getInstance();
                calendar.setTimeInMillis(this.o);
                string = string + Trans.b(";\u53ef\u7528\u65f6\u95f4") + Trans.e(calendar.get(1) + "\u5e74" + (calendar.get(2) + 1) + "\u6708" + calendar.get(5) + "\u65e5; " + calendar.get(11) + "\u70b9" + calendar.get(12) + "\u5206" + calendar.get(13) + "\u79d2");
                calendar.setTimeInMillis(this.p);
                string = string + Trans.b("\u5230") + Trans.e(calendar.get(1) + "\u5e74" + (calendar.get(2) + 1) + "\u6708" + calendar.get(5) + "\u65e5; " + calendar.get(11) + "\u70b9" + calendar.get(12) + "\u5206" + calendar.get(13) + "\u79d2");
            } else {
                string = string + ";" + Trans.e(al_0.b((int)((this.o - l2) / 1000L)) + "\u540e\u53ef\u7528");
            }
        } else if (this.p > l2 - 3600000L) {
            string = string + ";" + Trans.e("\u5230\u671f\u5269\u4f59" + al_0.b((int)((this.p - l2) / 1000L)));
        }
        return string;
    }
}

