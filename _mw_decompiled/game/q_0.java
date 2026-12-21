/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Trans;
import game.al_0;
import java.util.Calendar;
import java.util.Date;

/*
 * Renamed from game.Q
 */
public final class q_0 {
    int a;
    boolean b;
    String c;
    long d;
    long e;

    public final String a() {
        String string = this.c;
        long l2 = new Date().getTime();
        if (this.d > l2) {
            if (this.e > this.d) {
                Calendar calendar = Calendar.getInstance();
                calendar.setTimeInMillis(this.d);
                string = string + Trans.b(";\u53ef\u7528\u65f6\u95f4") + Trans.e(calendar.get(1) + "\u5e74" + (calendar.get(2) + 1) + "\u6708" + calendar.get(5) + "\u65e5; " + calendar.get(11) + "\u70b9" + calendar.get(12) + "\u5206" + calendar.get(13) + "\u79d2");
                calendar.setTimeInMillis(this.e);
                string = string + Trans.b("\u5230") + Trans.e(calendar.get(1) + "\u5e74" + (calendar.get(2) + 1) + "\u6708" + calendar.get(5) + "\u65e5; " + calendar.get(11) + "\u70b9" + calendar.get(12) + "\u5206" + calendar.get(13) + "\u79d2");
            } else {
                string = string + ";" + Trans.e(al_0.b((int)((this.d - l2) / 1000L)) + "\u540e\u53ef\u7528");
            }
        } else if (this.e > l2 - 3600000L) {
            string = string + ";" + Trans.e("\u5230\u671f\u5269\u4f59" + al_0.b((int)((this.e - l2) / 1000L)));
        }
        return string;
    }
}

