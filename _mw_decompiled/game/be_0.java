/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Pointer
 */
package game;

import com.sun.jna.Pointer;
import game.aw_0;
import game.az_0;
import game.bd_0;
import game.br;
import game.f_0;
import java.util.Date;

/*
 * Renamed from game.bE
 */
public final class be_0
implements f_0 {
    private /* synthetic */ bd_0 a;

    public be_0(bd_0 bd_02) {
        this.a = bd_02;
    }

    @Override
    public final int v(az_0 az_02, Pointer object, aw_0 object2, Pointer pointer) {
        try {
            int n2 = object2.eMessage;
            if (bd_0.e == null && n2 != 2) {
                return -2147481593;
            }
            object = object2.pParam;
            if (n2 == 8) {
                object.pOutPcmBuf = bd_0.a;
                object.ulPcmBufLen = 8192;
                object.pMrkList = bd_0.b.getPointer();
                object.ulMrkListLen = 4000;
                return 0;
            }
            if (n2 == 16) {
                if (object.ulPcmBufLen > 0) {
                    short[] sArray = object.pOutPcmBuf.getShortArray(0L, object.ulPcmBufLen / 2);
                    object2 = new byte[sArray.length << 2];
                    for (int i2 = 0; i2 < sArray.length; ++i2) {
                        short s2 = (short)((float)sArray[i2] * this.a.n);
                        short s3 = (short)((float)sArray[i2] * this.a.o);
                        object2[i2 << 2] = (aw_0)((byte)s2);
                        object2[(i2 << 2) + 1] = (aw_0)((byte)(s2 >= 0 ? s2 / 256 : (s2 - 255) / 256));
                        object2[(i2 << 2) + 2] = (aw_0)((byte)s3);
                        object2[(i2 << 2) + 3] = (aw_0)((byte)(s3 >= 0 ? s3 / 256 : (s3 - 255) / 256));
                    }
                    bd_0.d.write((byte[])object2, 0, ((aw_0)object2).length);
                }
                for (int i3 = 0; i3 < object.ulMrkListLen; ++i3) {
                    bd_0.c[i3].read();
                    if (bd_0.c[i3].eMrkType != 8) continue;
                    if (bd_0.c[i3].ulMrkId == -3 && this.a.m == 8) {
                        this.a.b();
                        continue;
                    }
                    if (bd_0.c[i3].ulMrkId < 0) continue;
                    br.a(bd_0.c[i3].ulMrkId % 100000, this.a.p, this.a.q);
                }
                if (bd_0.g) {
                    bd_0.d.stop();
                    while (bd_0.g) {
                        try {
                            Thread.sleep(1L);
                        }
                        catch (Exception exception) {}
                    }
                }
            } else if (n2 == 64) {
                bd_0.g = true;
            } else if (n2 == 128) {
                bd_0.d.start();
                bd_0.g = false;
            } else if (n2 == 2) {
                if (bd_0.e != null) {
                    bd_0.d.drain();
                }
                bd_0.d.stop();
                bd_0.d.flush();
                bd_0.e = null;
                bd_0.f = new Date().getTime();
            }
        }
        catch (Exception exception) {}
        return 0;
    }
}

