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
import game.bf_0;
import game.br;
import game.f_0;
import java.util.Date;

/*
 * Renamed from game.bG
 */
public final class bg_0
implements f_0 {
    private /* synthetic */ bf_0 a;

    public bg_0(bf_0 bf_02) {
        this.a = bf_02;
    }

    @Override
    public final int v(az_0 az_02, Pointer object, aw_0 object2, Pointer pointer) {
        try {
            int n2 = object2.eMessage;
            if (bf_0.e == null && n2 != 2) {
                return -2147481593;
            }
            object = object2.pParam;
            if (n2 == 8) {
                object.pOutPcmBuf = bf_0.a;
                object.ulPcmBufLen = 8192;
                object.pMrkList = bf_0.b.getPointer();
                object.ulMrkListLen = 4000;
                return 0;
            }
            if (n2 == 16) {
                if (object.ulPcmBufLen > 0) {
                    short[] sArray = object.pOutPcmBuf.getShortArray(0L, object.ulPcmBufLen / 2);
                    object2 = new byte[sArray.length << 2];
                    for (int i2 = 0; i2 < sArray.length; ++i2) {
                        short s2 = (short)((float)sArray[i2] * this.a.m);
                        short s3 = (short)((float)sArray[i2] * this.a.n);
                        object2[i2 << 2] = (aw_0)((byte)s2);
                        object2[(i2 << 2) + 1] = (aw_0)((byte)(s2 >= 0 ? s2 / 256 : (s2 - 255) / 256));
                        object2[(i2 << 2) + 2] = (aw_0)((byte)s3);
                        object2[(i2 << 2) + 3] = (aw_0)((byte)(s3 >= 0 ? s3 / 256 : (s3 - 255) / 256));
                    }
                    bf_0.d.write((byte[])object2, 0, ((aw_0)object2).length);
                }
                for (int i3 = 0; i3 < object.ulMrkListLen; ++i3) {
                    bf_0.c[i3].read();
                    if (bf_0.c[i3].eMrkType != 8) continue;
                    if (bf_0.c[i3].ulMrkId == -3 && this.a.l == 8) {
                        this.a.b();
                        continue;
                    }
                    if (bf_0.c[i3].ulMrkId < 0) continue;
                    br.a(bf_0.c[i3].ulMrkId % 100000, this.a.o, this.a.p);
                }
                if (bf_0.g) {
                    bf_0.d.stop();
                    while (bf_0.g) {
                        try {
                            Thread.sleep(1L);
                        }
                        catch (Exception exception) {}
                    }
                }
            } else if (n2 == 64) {
                bf_0.g = true;
            } else if (n2 == 128) {
                bf_0.d.start();
                bf_0.g = false;
            } else if (n2 == 2) {
                if (bf_0.e != null) {
                    bf_0.d.drain();
                }
                bf_0.d.stop();
                bf_0.d.flush();
                bf_0.e = null;
                bf_0.f = new Date().getTime();
            }
        }
        catch (Exception exception) {}
        return 0;
    }
}

