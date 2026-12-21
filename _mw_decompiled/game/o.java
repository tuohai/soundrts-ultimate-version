/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  io.netty.buffer.ByteBuf
 *  io.netty.channel.Channel
 *  io.netty.channel.ChannelHandlerContext
 *  io.netty.handler.codec.ByteToMessageDecoder
 */
package game;

import game.a_0;
import game.ak;
import game.r_0;
import io.netty.buffer.ByteBuf;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandlerContext;
import io.netty.handler.codec.ByteToMessageDecoder;
import java.security.Key;
import java.security.SecureRandom;
import java.security.spec.KeySpec;
import java.util.List;
import javax.crypto.Cipher;
import javax.crypto.SecretKeyFactory;
import javax.crypto.spec.DESKeySpec;

public final class o
extends ByteToMessageDecoder {
    private int a = 0;

    protected final void decode(ChannelHandlerContext object, ByteBuf object2, List object3) {
        if (this.a == 0) {
            if (object2.readableBytes() < 4) {
                return;
            }
            this.a = object2.readInt();
            if (this.a <= 0) {
                return;
            }
        }
        if (object2.readableBytes() < this.a) {
            return;
        }
        object = new byte[this.a];
        object2.readBytes((byte[])object);
        this.a = 0;
        object2 = r_0.a();
        if (object2.d == null) {
            block12: {
                try {
                    object2 = ak.a((byte[])object, ak.a);
                    object = r_0.a();
                    r_0.a().d = (byte[])object2;
                    if (((r_0)object).h != null) {
                        ((r_0)object).j();
                        break block12;
                    }
                    if (((r_0)object).j == 0) {
                        ((r_0)object).k();
                        break block12;
                    }
                    if (((r_0)object).j == 1) {
                        ((r_0)object).m();
                        break block12;
                    }
                    ((r_0)object).l();
                    return;
                }
                catch (Exception exception) {}
            }
            return;
        }
        try {
            List list = object3;
            object2 = r_0.a();
            object2 = object2.d;
            object3 = new SecureRandom();
            object2 = new DESKeySpec((byte[])object2);
            Object object4 = SecretKeyFactory.getInstance("DES");
            object2 = ((SecretKeyFactory)object4).generateSecret((KeySpec)object2);
            object4 = Cipher.getInstance("DES");
            ((Cipher)object4).init(2, (Key)object2, (SecureRandom)object3);
            list.add(((Cipher)object4).doFinal((byte[])object));
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public final void channelInactive(ChannelHandlerContext channelHandlerContext) {
        r_0 r_02;
        r_0 r_03 = r_02 = r_0.a();
        r_03 = r_02.c;
        if (r_03 != null && r_03 == channelHandlerContext.channel()) {
            System.out.println("\u6b63\u5e38\u65ad\u5f00");
            r_02.b.close();
        }
    }

    public final void exceptionCaught(ChannelHandlerContext object, Throwable object2) {
        System.out.println("\u610f\u5916\u65ad\u5f00");
        object2 = r_0.a();
        ((r_0)object2).h.y();
        ((r_0)object2).h.x();
        ((r_0)object2).c = null;
        ((r_0)object2).d = null;
        if (object.channel().isActive()) {
            object.close();
        }
        try {
            object = new a_0();
            Channel channel = object.a;
            object = object2;
            ((r_0)object2).c = channel;
            return;
        }
        catch (Exception exception) {
            ((r_0)object2).b.a("\u8fde\u63a5\u51fa\u9519;\u9000\u51fa\u6e38\u620f");
            return;
        }
    }
}

