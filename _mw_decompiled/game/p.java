/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  io.netty.buffer.ByteBuf
 *  io.netty.channel.ChannelHandlerContext
 *  io.netty.channel.ChannelOutboundHandlerAdapter
 *  io.netty.channel.ChannelPromise
 */
package game;

import game.a;
import game.r_0;
import io.netty.buffer.ByteBuf;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.ChannelOutboundHandlerAdapter;
import io.netty.channel.ChannelPromise;
import java.util.Date;

public final class p
extends ChannelOutboundHandlerAdapter {
    public final void write(ChannelHandlerContext channelHandlerContext, Object object, ChannelPromise channelPromise) {
        r_0.a().e = new Date().getTime();
        byte[] byArray = (byte[])object;
        object = byArray;
        if (byArray.length == 0) {
            channelPromise = channelHandlerContext.alloc().buffer(4);
            channelPromise.writeInt(0);
            channelHandlerContext.writeAndFlush((Object)channelPromise);
            return;
        }
        Object object2 = object[0];
        byte[] byArray2 = a.a((byte[])object, 1, ((Object)object).length);
        object = r_0.a();
        object = a.a(byArray2, ((r_0)object).d);
        ByteBuf byteBuf = channelHandlerContext.alloc().buffer(((Object)object).length + 5);
        byteBuf.writeInt(((Object)object).length + 1);
        byteBuf.writeByte((int)object2);
        byteBuf.writeBytes((byte[])object);
        channelHandlerContext.writeAndFlush((Object)byteBuf);
    }
}

