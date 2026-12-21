/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.Win;
import game.r;
import game.s;
import game.x;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.ListIterator;

final class w
implements Runnable {
    private /* synthetic */ int b;
    private /* synthetic */ int c;
    private /* synthetic */ String d;
    private /* synthetic */ long e;
    private /* synthetic */ String f;
    final /* synthetic */ s a;

    w(s s2, int n2, int n3, String string, long l2, String string2) {
        this.a = s2;
        this.b = n2;
        this.c = n3;
        this.d = string;
        this.e = l2;
        this.f = string2;
    }

    @Override
    public final void run() {
        r r2;
        CharSequence charSequence;
        int n2;
        if (this.a.c.getItemCount() > 0) {
            n2 = (Integer)this.a.j.get(this.a.c.getFocusIndex());
            this.a.c.removeAll();
        } else {
            n2 = this.b;
        }
        this.a.j.remove((Object)this.b);
        this.a.j.addFirst(this.b);
        int n3 = 0;
        ListIterator listIterator = this.a.j.listIterator();
        while (listIterator.hasNext()) {
            int n4 = (Integer)listIterator.next();
            charSequence = this.a.k.containsKey(n4) ? (String)this.a.k.get(n4) : "" + n4;
            String string = charSequence;
            ++n3;
            if (this.a.m.containsKey(n4)) {
                r2 = (r)((ArrayList)this.a.m.get(n4)).get(((ArrayList)this.a.m.get(n4)).size() - 1);
                string = string + " " + r2.e;
            }
            this.a.c.add(string);
            if (n4 != n2) continue;
            this.a.c.select(n3);
        }
        Win.d.execute(new x(this));
        if (n2 == this.b) {
            ArrayList arrayList = (ArrayList)this.a.m.get(this.b);
            charSequence = new StringBuilder();
            if (arrayList != null) {
                for (int i2 = 0; i2 < arrayList.size(); ++i2) {
                    if (i2 > 0) {
                        ((StringBuilder)charSequence).append("\r\n");
                    }
                    r r3 = (r)arrayList.get(i2);
                    r2 = r3;
                    r2 = (r)arrayList.get(i2);
                    ((StringBuilder)charSequence).append(r3.d).append("(").append(r2.a).append(") ");
                    Calendar calendar = Calendar.getInstance();
                    r2 = (r)arrayList.get(i2);
                    calendar.setTimeInMillis(r2.c);
                    r2 = (r)arrayList.get(i2);
                    ((StringBuilder)charSequence).append(calendar.get(1)).append("/").append(calendar.get(2) + 1).append("/").append(calendar.get(5)).append(" ").append(calendar.get(11)).append(":").append(calendar.get(12)).append(":").append(calendar.get(13)).append("\r\n").append(r2.e);
                }
            }
            String string = ((StringBuilder)charSequence).toString();
            if (this.c == 0) {
                String string2 = this.d + "(" + this.c + ") ";
                Calendar calendar = Calendar.getInstance();
                calendar.setTimeInMillis(this.e);
                string2 = string2 + calendar.get(1) + "/" + (calendar.get(2) + 1) + "/" + calendar.get(5) + " " + calendar.get(11) + ":" + calendar.get(12) + ":" + calendar.get(13) + "\r\n" + this.f;
                string = string.equals("") ? string2 : string + "\r\n" + string2;
            }
            this.a.e.setText(string);
            if (this.c == this.b) {
                this.a.f.setText(this.d + "(" + this.c + ")");
            }
        }
    }
}

