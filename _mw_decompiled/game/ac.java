/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.as_0;
import game.e;
import game.i;
import java.util.ArrayList;
import java.util.TimerTask;

public final class ac
extends TimerTask {
    private i a;
    private int b;
    private String c;

    public ac(i i2, int n2, String string) {
        this.a = i2;
        this.b = n2;
        this.c = string;
    }

    @Override
    public final void run() {
        if (this.a.C.containsKey(this.b)) {
            Object object;
            e e2;
            e e3 = e2 = (e)this.a.C.get(this.b);
            if (e2.c == null) {
                ArrayList arrayList = new ArrayList();
                object = e2;
                e2.c = arrayList;
            }
            object = this.c.split("\n");
            for (int i2 = 0; i2 < ((String[])object).length; ++i2) {
                e3 = e2;
                e3.c.add(object[i2]);
            }
            return;
        }
        String[] stringArray = this.c.split("\n");
        if ((this.a.o & 0x1000) == 0) {
            for (int i3 = 0; i3 < stringArray.length; ++i3) {
                as_0.a().a(stringArray[i3], 0);
                this.a.t.a(stringArray[i3]);
            }
            return;
        }
        for (int i4 = 0; i4 < stringArray.length; ++i4) {
            as_0.a().a(1, stringArray[i4], 0);
            this.a.t.a(stringArray[i4]);
        }
    }
}

