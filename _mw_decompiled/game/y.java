/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  io.netty.buffer.ByteBuf
 *  io.netty.channel.ChannelHandlerContext
 *  io.netty.channel.SimpleChannelInboundHandler
 *  io.netty.channel.socket.DatagramPacket
 */
package game;

import game.a;
import game.al_0;
import game.aq_0;
import game.r_0;
import io.netty.buffer.ByteBuf;
import io.netty.channel.ChannelHandlerContext;
import io.netty.channel.SimpleChannelInboundHandler;
import io.netty.channel.socket.DatagramPacket;

public final class y
extends SimpleChannelInboundHandler {
    protected final /* synthetic */ void channelRead0(ChannelHandlerContext object, Object object2) {
        aq_0 aq_02;
        object = (DatagramPacket)object2;
        object2 = (ByteBuf)object.copy().content();
        byte[] byArray = new byte[object2.readableBytes()];
        object2.readBytes(byArray);
        object2.release();
        String string = "" + object.sender();
        object = al_0.c;
        object = al_0.c;
        if (string.equals("/" + aq_02.a + ":" + object.c)) {
            if (byArray[0] == 36) {
                r_0.C(a.a(byArray, 1, byArray.length));
                return;
            }
            if (byArray[0] == 37) {
                r_0.D(a.a(byArray, 1, byArray.length));
            }
        }
    }
}

