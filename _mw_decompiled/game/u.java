/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.s;

final class u
implements Runnable {
    private /* synthetic */ int a;
    private /* synthetic */ String b;
    private /* synthetic */ s c;

    u(s s2, int n2, String string) {
        this.c = s2;
        this.a = n2;
        this.b = string;
    }

    @Override
    public final void run() {
        if (this.c.d.getFocusIndex() <= this.a % 3) {
            if (this.c.e.getText().equals("")) {
                this.c.e.setText(this.b);
                return;
            }
            this.c.e.setText(this.c.e.getText() + "\r\n" + this.b);
        }
    }
}

