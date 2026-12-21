/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.al_0;
import game.aq_0;
import game.ar_0;
import java.io.ByteArrayInputStream;
import java.io.File;
import java.io.FileInputStream;
import java.io.FileOutputStream;
import java.io.InputStream;
import java.io.OutputStream;
import java.net.Socket;
import java.util.ArrayList;
import java.util.Collections;
import java.util.HashMap;
import java.util.TreeMap;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.zip.GZIPInputStream;

public final class au
implements Runnable {
    private static byte[] a = new byte[]{8, 5, 13, 5, 97, 4, 63, 27};
    private static byte[] b = new byte[]{8, 5, 13, 5, 97, 4, 63, 27};
    private HashMap c = new HashMap();
    private LinkedBlockingQueue d = new LinkedBlockingQueue();
    private boolean e = false;

    public au() {
        String[] stringArray = new File("version/sound.gz");
        if (stringArray.exists()) {
            int n2;
            stringArray = new FileInputStream((File)stringArray);
            GZIPInputStream gZIPInputStream = new GZIPInputStream((InputStream)stringArray);
            Object object = new byte[524288];
            byte[] byArray = new byte[1024];
            int n3 = 0;
            while ((n2 = gZIPInputStream.read(byArray, 0, 1024)) != -1) {
                System.arraycopy(byArray, 0, object, n3, n2);
                n3 += n2;
            }
            gZIPInputStream.close();
            stringArray.close();
            stringArray = new String((byte[])object, 0, n3).split("\r\n");
            for (int i2 = 0; i2 < stringArray.length; ++i2) {
                int n4 = stringArray[i2].indexOf(",");
                int n5 = Integer.parseInt(stringArray[i2].substring(0, n4));
                long l2 = Long.parseLong(stringArray[i2].substring(n4 + 1, stringArray[i2].length()));
                File file = new File("sound/" + n5 + ".ab");
                object = file;
                if (file.exists() && ((File)object).lastModified() >= l2 - 30000L) {
                    this.c.put(n5, new long[]{l2, l2});
                    continue;
                }
                this.c.put(n5, new long[]{l2, 0L});
                this.d.put(n5);
            }
        }
        new Thread(this).start();
    }

    @Override
    public final void run() {
        while (true) {
            try {
                block8: while (true) {
                    Object object;
                    int n2;
                    if ((n2 = ((Integer)this.d.take()).intValue()) == -1) {
                        return;
                    }
                    int n3 = n2;
                    Object object2 = this;
                    if (!((au)object2).c.containsKey(n3)) continue;
                    long[] lArray = (long[])((au)object2).c.get(n3);
                    object2 = lArray;
                    if (lArray[1] >= object2[0]) continue;
                    try {
                        int n4;
                        Object object32;
                        Object object4 = al_0.b;
                        object = ((ar_0)object4).a;
                        Socket socket = null;
                        block9: for (Object object32 : ((TreeMap)object).values()) {
                            if (((ArrayList)object32).size() > 1) {
                                Collections.shuffle(object32);
                            }
                            for (int i2 = 0; i2 < ((ArrayList)object32).size(); ++i2) {
                                try {
                                    aq_0 aq_02 = (aq_0)((ArrayList)object32).get(i2);
                                    object4 = aq_02;
                                    object4 = (aq_0)((ArrayList)object32).get(i2);
                                    socket = new Socket(aq_02.a, ((aq_0)object4).b);
                                    break block9;
                                }
                                catch (Exception exception) {
                                    continue;
                                }
                            }
                        }
                        if (socket == null) continue;
                        object32 = socket.getInputStream();
                        OutputStream outputStream = socket.getOutputStream();
                        object = ("sound/" + n3 + ".ab").getBytes();
                        outputStream.write(new byte[]{0, 0, 0, (byte)((Object)object).length});
                        outputStream.write((byte[])object);
                        object = new byte[4];
                        int n5 = 0;
                        do {
                            if ((n4 = ((InputStream)object32).read((byte[])object, n5, 4 - n5)) != -1) continue;
                            ((InputStream)object32).close();
                            outputStream.close();
                            socket.close();
                            continue block8;
                        } while ((n5 += n4) != 4);
                        n5 = 0xFF & object[3] | object[2] << 8 & 0xFF00 | object[1] << 16 & 0xFF0000 | object[0] << 24 & 0xFF000000;
                        object = new byte[n5];
                        int n6 = 0;
                        while ((n4 = ((InputStream)object32).read((byte[])object, n6, ((Object)object).length - n6 < 4096 ? ((Object)object).length - n6 : 4096)) != -1 && (n6 += n4) < n5) {
                        }
                        ((InputStream)object32).close();
                        outputStream.close();
                        socket.close();
                        if (n6 != n5) continue;
                        if (n6 != n5) continue;
                    }
                    catch (Exception exception) {}
                    FileOutputStream fileOutputStream = new FileOutputStream("sound/" + n3 + ".ab");
                    fileOutputStream.write((byte[])object);
                    fileOutputStream.close();
                    object2[1] = object2[0];
                }
            }
            catch (Exception exception) {
                continue;
            }
            break;
        }
    }

    public final void a(byte[] object) {
        int n2;
        this.d.clear();
        object = new ByteArrayInputStream((byte[])object);
        GZIPInputStream gZIPInputStream = new GZIPInputStream((InputStream)object);
        byte[] byArray = new byte[524288];
        byte[] byArray2 = new byte[1024];
        int n3 = 0;
        while ((n2 = gZIPInputStream.read(byArray2, 0, 1024)) != -1) {
            System.arraycopy(byArray2, 0, byArray, n3, n2);
            n3 += n2;
        }
        gZIPInputStream.close();
        ((ByteArrayInputStream)object).close();
        object = new String(byArray, 0, n3).split("\r\n");
        for (int i2 = 0; i2 < ((Object)object).length; ++i2) {
            int n4 = ((String)object[i2]).indexOf(",");
            int n5 = Integer.parseInt(((String)object[i2]).substring(0, n4));
            long l2 = Long.parseLong(((String)object[i2]).substring(n4 + 1, ((String)object[i2]).length()));
            if (this.c.containsKey(n5) && ((long[])this.c.get(n5))[1] >= l2) continue;
            this.c.put(n5, new long[]{l2, 0L});
            this.d.put(n5);
        }
    }

    public final byte[] a(int n2) {
        if (!this.c.containsKey(n2)) {
            return null;
        }
        Object object = (long[])this.c.get(n2);
        if (object[1] < object[0]) {
            return new byte[0];
        }
        File file = new File("sound/" + n2 + ".ab");
        object = file;
        if (!file.exists()) {
            return new byte[0];
        }
        int n3 = (int)object.length();
        byte[] byArray = new byte[n3];
        try {
            object = new FileInputStream((File)object);
            object.read(byArray);
            object.close();
            au.b[0] = (byte)(a[0] ^ (byte)n2);
            au.b[6] = (byte)(a[6] ^ (byte)(n2 >> 8));
            for (n2 = 0; n2 < n3; n2 += 32) {
                int n4 = n2;
                byArray[n4] = (byte)(byArray[n4] ^ b[n2 >> 5 & 7]);
            }
            return byArray;
        }
        catch (Exception exception) {
            return new byte[0];
        }
    }
}

