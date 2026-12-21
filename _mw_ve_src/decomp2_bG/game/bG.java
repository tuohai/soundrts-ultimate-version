/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Pointer
 *  game.F
 *  game.aW
 *  game.aZ
 *  game.bF
 *  game.br
 */
package game;

import com.sun.jna.Pointer;
import game.F;
import game.aW;
import game.aZ;
import game.bF;
import game.br;
import java.util.Date;

public final class bG
implements F {
    private /* synthetic */ bF a;

    public bG(bF bF2) {
        this.a = bF2;
    }

    public final int v(aZ aZ2, Pointer pointer, aW object, Pointer pointer2) {
        try {
            int n = object.eMessage;
            if (bF.e == null && n != 2) {
                return -2147481593;
            }
            pointer = object.pParam;
            if (n == 8) {
                pointer.pOutPcmBuf = bF.a;
                pointer.ulPcmBufLen = 8192;
                pointer.pMrkList = bF.b.getPointer();
                pointer.ulMrkListLen = 4000;
                return 0;
            }
            if (n == 16) {
                if (pointer.ulPcmBufLen > 0) {
                    short[] sArray = pointer.pOutPcmBuf.getShortArray(0L, pointer.ulPcmBufLen / 2);
                    object = new byte[sArray.length << 2];
                    for (int i = 0; i < sArray.length; ++i) {
                        short s = (short)((float)sArray[i] * this.a.m);
                        short s2 = (short)((float)sArray[i] * this.a.n);
                        object[i << 2] = (aW)((byte)s);
                        object[(i << 2) + 1] = (aW)((byte)(s >= 0 ? s / 256 : (s - 255) / 256));
                        object[(i << 2) + 2] = (aW)((byte)s2);
                        object[(i << 2) + 3] = (aW)((byte)(s2 >= 0 ? s2 / 256 : (s2 - 255) / 256));
                    }
                    bF.d.write((byte[])object, 0, ((aW)object).length);
                }
                for (int i = 0; i < pointer.ulMrkListLen; ++i) {
                    bF.c[i].read();
                    if (bF.c[i].eMrkType != 8) continue;
                    if (bF.c[i].ulMrkId == -3 && this.a.l == 8) {
                        this.a.b();
                        continue;
                    }
                    if (bF.c[i].ulMrkId < 0) continue;
                    br.a((int)(bF.c[i].ulMrkId % 100000), (float)this.a.o, (float)this.a.p);
                }
                if (bF.g) {
                    bF.d.stop();
                    while (bF.g) {
                        try {
                            Thread.sleep(1L);
                        }
                        catch (Exception exception) {}
                    }
                }
            } else if (n == 64) {
                bF.g = true;
            } else if (n == 128) {
                bF.d.start();
                bF.g = false;
            } else if (n == 2) {
                if (bF.e != null) {
                    bF.d.drain();
                }
                bF.d.stop();
                bF.d.flush();
                bF.e = null;
                bF.f = new Date().getTime();
            }
        }
        catch (Exception exception) {}
        return 0;
    }
}

