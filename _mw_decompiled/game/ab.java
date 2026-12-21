/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.ah_0;
import game.am;
import game.am_0;
import game.an_0;
import game.at;
import game.az;
import game.i;
import game.p_0;
import game.z_0;
import java.util.HashMap;
import java.util.TimerTask;

public final class ab
extends TimerTask {
    private am a;

    public ab(am am2) {
        this.a = am2;
    }

    @Override
    public final void run() {
        block20: {
            block21: {
                Object object;
                Object object2;
                Object object3;
                am am2;
                Object object4;
                block24: {
                    an_0 an_02;
                    block22: {
                        block23: {
                            if (!this.a.P) {
                                return;
                            }
                            if ((this.a.L & 1) == 1) {
                                int n2;
                                z_0 z_02 = (z_0)this.a.p.peek();
                                if (z_02 == null) {
                                    return;
                                }
                                object4 = z_02;
                                if (((z_0)object4).c > 0) {
                                    object4 = z_02;
                                    n2 = ((z_0)object4).c;
                                } else {
                                    n2 = this.a.d.o()[1] * 7 / 10;
                                }
                                int n3 = n2;
                                this.a.B += 1.0f * (float)n3 / (float)this.a.x / 1000.0f;
                            } else if (this.a.L == 2) {
                                this.a.B += 1.0f * (float)this.a.d.o()[1] / (float)this.a.x / 1000.0f;
                            } else {
                                return;
                            }
                            if (!(this.a.B >= 1.0f)) break block20;
                            am2 = this.a;
                            if ((am2.f & 0x20) == 32) break block21;
                            an_02 = null;
                            try {
                                object4 = am2.d;
                                object4 = (p_0)((HashMap)((i)object4).k.get((am2.j + 500) / 1000)).get((am2.i + 500) / 1000);
                                an_02 = am2.d.r(((p_0)object4).a);
                            }
                            catch (Exception exception) {}
                            if (an_02 == null) break block21;
                            object4 = an_02;
                            if (((an_0)object4).b == 1) break block21;
                            ++am2.Q;
                            if (am2.y > 0) {
                                if (am2.R++ == 0) {
                                    am2.S = am2.u <= 10 ? am2.u : am2.u % 10 + (int)((double)(am2.u / 10 + 1) * am2.E.nextDouble());
                                    object3 = new at();
                                    short s2 = am2.y;
                                    object4 = object3;
                                    ((at)object3).b = s2;
                                    ah_0 ah_02 = am2.c;
                                    object4 = object3;
                                    ((at)object3).a = ah_02;
                                    if ((am2.f & 1) == 1) {
                                        float f2 = 1.3f;
                                        object4 = object3;
                                        ((at)object3).f = f2;
                                    }
                                    az.a((at)object3);
                                }
                                if (am2.R == am2.S) {
                                    am2.R = 0;
                                }
                            }
                            if (am2.t > 10) break block22;
                            object4 = an_02;
                            if (!((an_0)object4).d.containsKey(am2.t)) break block23;
                            object4 = an_02;
                            object3 = (int[])((an_0)object4).d.get(am2.t);
                            break block24;
                        }
                        if (am2.t == 6) break block21;
                        object4 = an_02;
                        object3 = (int[])((an_0)object4).d.get(0);
                        break block24;
                    }
                    object2 = am2.d.s(am2.t);
                    if (object2 == null) break block21;
                    am_0 am_02 = object2;
                    object4 = am_02;
                    object4 = an_02;
                    int[] nArray = (int[])am_02.a.get(((an_0)object4).a);
                    object3 = nArray;
                    if (nArray == null) break block21;
                }
                object2 = new at();
                if (object3[0] == false) {
                    object = object3[am2.Q % (((Object)object3).length - 1) + 1];
                    object4 = object2;
                    ((at)object2).b = (int)object;
                } else {
                    int n4 = (int)((double)(((Object)object3).length - 1) * am2.E.nextDouble());
                    object = object3[n4 + 1];
                    object4 = object2;
                    ((at)object2).b = (int)object;
                }
                ah_0 ah_03 = am2.c;
                object4 = object2;
                ((at)object2).a = ah_03;
                if ((am2.f & 1) == 1) {
                    float f3 = 1.3f;
                    object4 = object2;
                    ((at)object2).f = f3;
                }
                az.a((at)object2);
            }
            this.a.B -= 1.0f;
        }
    }
}

