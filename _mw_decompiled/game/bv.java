/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.widgets.Display
 *  org.eclipse.swt.widgets.Label
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.Trans;
import game.Win;
import game.a;
import game.al_0;
import game.aq_0;
import game.ar_0;
import game.az;
import game.bA;
import game.bB;
import game.bC;
import game.bw;
import game.by;
import game.bz;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.Socket;
import java.util.ArrayList;
import java.util.Collections;
import java.util.TreeMap;
import org.eclipse.swt.widgets.Display;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;

public final class bv
implements Runnable {
    int a;
    Win b;
    Shell c = null;
    Label d = null;
    int e = 0;

    public bv(Win win) {
        if (al_0.a[0] == 0 && al_0.a[1] == 0 && al_0.a[2] == 0) {
            this.a = 5;
            return;
        }
        this.b = win;
        new Thread(this).start();
    }

    @Override
    public final void run() {
        int[] nArray = null;
        try {
            int n2;
            aq_0 aq_02;
            int n3;
            int n4;
            Object object4;
            Object object2 = al_0.b;
            Object object3 = ((ar_0)object2).a;
            Socket socket = null;
            block4: for (Object object4 : ((TreeMap)object3).values()) {
                if (((ArrayList)object4).size() > 1) {
                    Collections.shuffle(object4);
                }
                for (int i2 = 0; i2 < ((ArrayList)object4).size(); ++i2) {
                    try {
                        aq_0 aq_03 = (aq_0)((ArrayList)object4).get(i2);
                        object2 = aq_03;
                        object2 = (aq_0)((ArrayList)object4).get(i2);
                        socket = new Socket(aq_03.a, ((aq_0)object2).b);
                        break block4;
                    }
                    catch (Exception exception) {
                        continue;
                    }
                }
            }
            if (socket == null) {
                this.a = 1;
                return;
            }
            object4 = socket.getInputStream();
            OutputStream outputStream = socket.getOutputStream();
            outputStream.write(new byte[]{0, 0, 0, 16});
            outputStream.write("version/info.ini".getBytes());
            object3 = new byte[4];
            int n5 = 0;
            do {
                if ((n4 = ((InputStream)object4).read((byte[])object3, n5, 4 - n5)) != -1) continue;
                ((InputStream)object4).close();
                outputStream.close();
                socket.close();
                this.a = 1;
                return;
            } while ((n5 += n4) != 4);
            n5 = 0xFF & object3[3] | object3[2] << 8 & 0xFF00 | object3[1] << 16 & 0xFF0000 | object3[0] << 24 & 0xFF000000;
            object3 = new byte[n5];
            int n6 = 0;
            while ((n4 = ((InputStream)object4).read((byte[])object3, n6, ((Object)object3).length - n6 < 4096 ? ((Object)object3).length - n6 : 4096)) != -1 && (n6 += n4) < n5) {
            }
            if (n6 != n5) {
                ((InputStream)object4).close();
                outputStream.close();
                socket.close();
                this.a = 1;
                return;
            }
            String[] stringArray = new String(al_0.b((byte[])object3), "GBK");
            String[] stringArray2 = stringArray.split("\r\n\r\n");
            stringArray = stringArray2[0].split("\\.");
            nArray = new int[stringArray.length];
            for (n5 = 0; n5 < nArray.length; ++n5) {
                nArray[n5] = Integer.parseInt(stringArray[n5]);
            }
            if (nArray[0] > al_0.a[0]) {
                ((InputStream)object4).close();
                outputStream.close();
                socket.close();
                this.a = 2;
                this.b.a(Trans.b("\u6e38\u620f\u7248\u672c\u8fc7\u671f\uff0c\u8bf7\u91cd\u65b0\u4e0b\u8f7d"));
                return;
            }
            stringArray = stringArray2[1].split("\r\n");
            object2 = al_0.b;
            ((ar_0)object2).a.clear();
            for (n5 = 0; n5 < stringArray.length; ++n5) {
                String[] stringArray3 = stringArray[n5].split(",");
                n3 = Integer.parseInt(stringArray3[0]);
                aq_02 = new aq_0();
                String string = stringArray3[1];
                object2 = aq_02;
                aq_02.a = string;
                n2 = Integer.parseInt(stringArray3[2]);
                object2 = aq_02;
                aq_02.b = n2;
                object2 = al_0.b;
                if (!((ar_0)object2).a.containsKey(n3)) {
                    object2 = al_0.b;
                    ((ar_0)object2).a.put(n3, new ArrayList());
                }
                object2 = al_0.b;
                ((ArrayList)((ar_0)object2).a.get(n3)).add(aq_02);
            }
            stringArray = stringArray2[2].split("\r\n");
            object2 = al_0.b;
            ((ar_0)object2).b.clear();
            for (n5 = 0; n5 < stringArray.length; ++n5) {
                String[] stringArray4 = stringArray[n5].split(",");
                n3 = Integer.parseInt(stringArray4[0]);
                aq_02 = new aq_0();
                String string = stringArray4[1];
                object2 = aq_02;
                aq_02.a = string;
                n2 = Integer.parseInt(stringArray4[2]);
                object2 = aq_02;
                aq_02.b = n2;
                n2 = Integer.parseInt(stringArray4[3]);
                object2 = aq_02;
                aq_02.c = n2;
                object2 = al_0.b;
                if (!((ar_0)object2).b.containsKey(n3)) {
                    object2 = al_0.b;
                    ((ar_0)object2).b.put(n3, new ArrayList());
                }
                object2 = al_0.b;
                ((ArrayList)((ar_0)object2).b.get(n3)).add(aq_02);
            }
            n5 = 1;
            for (n6 = 0; n6 < nArray.length; ++n6) {
                if (nArray[n6] <= al_0.a[n6]) continue;
                n5 = 0;
                break;
            }
            if (n5 != 0) {
                ((InputStream)object4).close();
                outputStream.close();
                socket.close();
                FileOutputStream fileOutputStream = new FileOutputStream("version/info.ini");
                fileOutputStream.write((byte[])object3);
                fileOutputStream.close();
                this.a = 5;
                return;
            }
            az cfr_ignored_0 = this.b.l;
            az.a(al_0.b("GAME_UPDATE"));
            this.b.k.a("\u7248\u672c\u5347\u7ea7", 9);
            StringBuilder stringBuilder = new StringBuilder(256);
            stringBuilder.append(al_0.a[0]).append(".").append(al_0.a[1]).append(".").append(al_0.a[2]).append(".").append(al_0.a[3]).append(".").append(al_0.a[4]);
            stringBuilder.append("\r\n\r\n").append(stringArray2[1]).append("\r\n\r\n").append(stringArray2[2]);
            FileOutputStream fileOutputStream = new FileOutputStream("version/info.ini");
            fileOutputStream.write(al_0.a(stringBuilder.toString().getBytes("GBK")));
            fileOutputStream.close();
            this.a = 3;
            int n7 = 0;
            int n8 = 0;
            if (nArray[1] > al_0.a[1]) {
                n7 = 60;
            }
            if (nArray[2] > al_0.a[2]) {
                n7 += 36;
            }
            if (nArray[3] > al_0.a[3]) {
                n7 += 3;
            }
            if (nArray[4] > al_0.a[4]) {
                ++n7;
            }
            Display.getDefault().syncExec((Runnable)new bw(this));
            n2 = 0;
            if (nArray[1] > al_0.a[1]) {
                int n9;
                outputStream.write(new byte[]{0, 0, 0, 14});
                outputStream.write("version/mw.exe".getBytes());
                object3 = new byte[4];
                n5 = 0;
                do {
                    if ((n9 = ((InputStream)object4).read((byte[])object3, n5, 4 - n5)) != -1) continue;
                    ((InputStream)object4).close();
                    outputStream.close();
                    socket.close();
                    this.a = 1;
                    this.b.a(Trans.b("\u7248\u672c\u66f4\u65b0\u5931\u8d25\uff0c\u9000\u51fa\u6e38\u620f"));
                    return;
                } while ((n5 += n9) != 4);
                n5 = 0xFF & object3[3] | object3[2] << 8 & 0xFF00 | object3[1] << 16 & 0xFF0000 | object3[0] << 24 & 0xFF000000;
                object3 = new byte[n5];
                int n10 = 0;
                while ((n9 = ((InputStream)object4).read((byte[])object3, n10, ((Object)object3).length - n10 < 4096 ? ((Object)object3).length - n10 : 4096)) != -1) {
                    n10 += n9;
                    n9 = (int)(1L * (long)n10 * 6000L / (long)n7 / (long)n5);
                    Display.getDefault().syncExec((Runnable)new by(this, n9));
                    if (n10 < n5) continue;
                }
                if (n10 != n5) {
                    ((InputStream)object4).close();
                    outputStream.close();
                    socket.close();
                    this.a = 1;
                    this.b.a(Trans.b("\u7248\u672c\u66f4\u65b0\u5931\u8d25\uff0c\u9000\u51fa\u6e38\u620f"));
                    return;
                }
                fileOutputStream = new FileOutputStream("version/mw.exe");
                fileOutputStream.write((byte[])object3);
                fileOutputStream.close();
                n8 = 60;
                n2 = 1;
            }
            if (nArray[2] > al_0.a[2]) {
                int n11;
                outputStream.write(new byte[]{0, 0, 0, 14});
                outputStream.write("version/map.gz".getBytes());
                object3 = new byte[4];
                n5 = 0;
                do {
                    if ((n11 = ((InputStream)object4).read((byte[])object3, n5, 4 - n5)) != -1) continue;
                    ((InputStream)object4).close();
                    outputStream.close();
                    socket.close();
                    this.a = 1;
                    this.b.a(Trans.b("\u7248\u672c\u66f4\u65b0\u5931\u8d25\uff0c\u9000\u51fa\u6e38\u620f"));
                    return;
                } while ((n5 += n11) != 4);
                n5 = 0xFF & object3[3] | object3[2] << 8 & 0xFF00 | object3[1] << 16 & 0xFF0000 | object3[0] << 24 & 0xFF000000;
                object3 = new byte[n5];
                int n12 = 0;
                while ((n11 = ((InputStream)object4).read((byte[])object3, n12, ((Object)object3).length - n12 < 4096 ? ((Object)object3).length - n12 : 4096)) != -1) {
                    n12 += n11;
                    n11 = n8 + (int)(1L * (long)n12 * 3600L / (long)n7 / (long)n5);
                    Display.getDefault().syncExec((Runnable)new bz(this, n11));
                    if (n12 < n5) continue;
                }
                if (n12 != n5) {
                    ((InputStream)object4).close();
                    outputStream.close();
                    socket.close();
                    this.a = 1;
                    this.b.a(Trans.b("\u7248\u672c\u66f4\u65b0\u5931\u8d25\uff0c\u9000\u51fa\u6e38\u620f"));
                    return;
                }
                al_0.a[2] = nArray[2];
                fileOutputStream = new FileOutputStream("version/map.gz");
                fileOutputStream.write((byte[])object3);
                fileOutputStream.close();
                StringBuilder stringBuilder2 = new StringBuilder(256);
                stringBuilder2.append(al_0.a[0]).append(".").append(al_0.a[1]).append(".").append(al_0.a[2]).append(".").append(al_0.a[3]).append(".").append(al_0.a[4]);
                stringBuilder2.append("\r\n\r\n").append(stringArray2[1]).append("\r\n\r\n").append(stringArray2[2]);
                fileOutputStream = new FileOutputStream("version/info.ini");
                fileOutputStream.write(al_0.a(stringBuilder2.toString().getBytes("GBK")));
                fileOutputStream.close();
                n8 += 36;
                if (n2 == 0) {
                    this.b.j.a((byte[])object3);
                }
            }
            if (nArray[3] > al_0.a[3]) {
                int n13;
                outputStream.write(new byte[]{0, 0, 0, 16});
                outputStream.write("version/sound.gz".getBytes());
                object3 = new byte[4];
                n5 = 0;
                while ((n13 = ((InputStream)object4).read((byte[])object3, n5, 4 - n5)) != -1) {
                    if ((n5 += n13) != 4) continue;
                    n5 = 0xFF & object3[3] | object3[2] << 8 & 0xFF00 | object3[1] << 16 & 0xFF0000 | object3[0] << 24 & 0xFF000000;
                    break;
                }
                if (n13 != -1) {
                    object3 = new byte[n5];
                    int n14 = 0;
                    while ((n13 = ((InputStream)object4).read((byte[])object3, n14, ((Object)object3).length - n14 < 4096 ? ((Object)object3).length - n14 : 4096)) != -1) {
                        n14 += n13;
                        n13 = n8 + (int)(1L * (long)n14 * 300L / (long)n7 / (long)n5);
                        Display.getDefault().syncExec((Runnable)new bA(this, n13));
                        if (n14 < n5) continue;
                    }
                    if (n14 == n5) {
                        fileOutputStream = new FileOutputStream("version/sound.gz");
                        fileOutputStream.write((byte[])object3);
                        fileOutputStream.close();
                        al_0.a[3] = nArray[3];
                        StringBuilder stringBuilder3 = new StringBuilder(256);
                        stringBuilder3.append(al_0.a[0]).append(".").append(al_0.a[1]).append(".").append(al_0.a[2]).append(".").append(al_0.a[3]).append(".").append(al_0.a[4]);
                        stringBuilder3.append("\r\n\r\n").append(stringArray2[1]).append("\r\n\r\n").append(stringArray2[2]);
                        fileOutputStream = new FileOutputStream("version/info.ini");
                        fileOutputStream.write(al_0.a(stringBuilder3.toString().getBytes("GBK")));
                        fileOutputStream.close();
                        n8 += 3;
                        if (n2 == 0) {
                            this.b.l.d.a((byte[])object3);
                        }
                    }
                }
            }
            if (nArray[4] > al_0.a[4]) {
                int n15;
                outputStream.write(new byte[]{0, 0, 0, 16});
                outputStream.write("version/music.gz".getBytes());
                object3 = new byte[4];
                n5 = 0;
                while ((n15 = ((InputStream)object4).read((byte[])object3, n5, 4 - n5)) != -1) {
                    if ((n5 += n15) != 4) continue;
                    n5 = 0xFF & object3[3] | object3[2] << 8 & 0xFF00 | object3[1] << 16 & 0xFF0000 | object3[0] << 24 & 0xFF000000;
                    break;
                }
                if (n15 != -1) {
                    object3 = new byte[n5];
                    int n16 = 0;
                    while ((n15 = ((InputStream)object4).read((byte[])object3, n16, ((Object)object3).length - n16 < 4096 ? ((Object)object3).length - n16 : 4096)) != -1) {
                        n16 += n15;
                        n15 = n8 + (int)(1L * (long)n16 * 100L / (long)n7 / (long)n5);
                        Display.getDefault().syncExec((Runnable)new bB(this, n15));
                        if (n16 < n5) continue;
                    }
                    if (n16 == n5) {
                        fileOutputStream = new FileOutputStream("version/music.gz");
                        fileOutputStream.write((byte[])object3);
                        fileOutputStream.close();
                        al_0.a[4] = nArray[4];
                        StringBuilder stringBuilder4 = new StringBuilder(256);
                        stringBuilder4.append(al_0.a[0]).append(".").append(al_0.a[1]).append(".").append(al_0.a[2]).append(".").append(al_0.a[3]).append(".").append(al_0.a[4]);
                        stringBuilder4.append("\r\n\r\n").append(stringArray2[1]).append("\r\n\r\n").append(stringArray2[2]);
                        fileOutputStream = new FileOutputStream("version/info.ini");
                        fileOutputStream.write(al_0.a(stringBuilder4.toString().getBytes("GBK")));
                        fileOutputStream.close();
                        if (n2 == 0) {
                            this.b.l.e.a((byte[])object3);
                        }
                    }
                }
            }
            if (n2 != 0) {
                al_0.a[1] = nArray[1];
                StringBuilder stringBuilder5 = new StringBuilder(256);
                stringBuilder5.append(al_0.a[0]).append(".").append(al_0.a[1]).append(".").append(al_0.a[2]).append(".").append(al_0.a[3]).append(".").append(al_0.a[4]);
                stringBuilder5.append("\r\n\r\n").append(stringArray2[1]).append("\r\n\r\n").append(stringArray2[2]);
                fileOutputStream = new FileOutputStream("version/info.ini");
                fileOutputStream.write(al_0.a(stringBuilder5.toString().getBytes("GBK")));
                fileOutputStream.close();
                this.a = 4;
                ((InputStream)object4).close();
                outputStream.close();
                socket.close();
                Runtime.getRuntime().exec("update.exe");
                game.a.c();
                this.b.k.g();
                System.exit(0);
                return;
            }
            Display.getDefault().syncExec((Runnable)new bC(this));
            this.a = 5;
            ((InputStream)object4).close();
            outputStream.close();
            socket.close();
            return;
        }
        catch (Exception exception) {
            if (nArray == null || nArray[0] == al_0.a[0] && nArray[1] == al_0.a[1] && nArray[2] == al_0.a[2]) {
                this.a = 1;
                return;
            }
            this.b.a(Trans.b("\u7248\u672c\u66f4\u65b0\u5931\u8d25,\u9000\u51fa\u6e38\u620f"));
            return;
        }
    }
}

