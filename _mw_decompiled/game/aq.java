/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  io.netty.buffer.ByteBuf
 *  io.netty.buffer.Unpooled
 *  io.netty.channel.Channel
 *  io.netty.channel.socket.DatagramPacket
 */
package game;

import game.a;
import game.al_0;
import game.aq_0;
import game.b_0;
import game.i;
import game.r_0;
import io.netty.buffer.ByteBuf;
import io.netty.buffer.Unpooled;
import io.netty.channel.Channel;
import io.netty.channel.socket.DatagramPacket;
import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.net.InetSocketAddress;
import java.util.Date;
import java.util.TimerTask;

public final class aq
extends TimerTask {
    private Channel a = b_0.a();
    private ByteArrayOutputStream b;
    private DataOutputStream c;
    private i d;
    private int e = 0;

    public aq(i i2) {
        this.d = i2;
        this.b = new ByteArrayOutputStream();
        this.c = new DataOutputStream(this.b);
    }

    @Override
    public final void run() {
        int n2 = this.d.z;
        Object object = r_0.a();
        byte[] byArray = ((r_0)object).d;
        if (n2 > 0 && byArray != null) {
            object = r_0.a();
            if (((r_0)object).e + 500L <= new Date().getTime() && (object = ((r_0)object).c) != null) {
                object.writeAndFlush((Object)new byte[0]);
            }
            if (this.e++ % 10 == 0) {
                byte[] byArray2 = new byte[4];
                object = byArray2;
                byArray2[0] = (byte)(n2 >>> 24);
                object[1] = (byte)(n2 >> 16);
                object[2] = (byte)(n2 >> 8);
                object[3] = (byte)n2;
                object = game.a.a((byte[])object, byArray);
                try {
                    this.b.reset();
                    this.c.writeInt(0);
                    this.c.writeInt(n2);
                    this.c.write((byte[])object);
                    object = this.b.toByteArray();
                    ByteBuf byteBuf = Unpooled.copiedBuffer((byte[])object);
                    aq_0 aq_02 = al_0.c;
                    object = aq_02;
                    object = al_0.c;
                    this.a.writeAndFlush((Object)new DatagramPacket(byteBuf, new InetSocketAddress(aq_02.a, ((aq_0)object).c)));
                    return;
                }
                catch (Exception exception) {}
            }
        }
    }
}

