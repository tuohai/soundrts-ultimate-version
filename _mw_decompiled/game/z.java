/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  io.netty.channel.Channel
 *  io.netty.channel.ChannelHandler
 *  io.netty.channel.ChannelInitializer
 *  io.netty.channel.socket.SocketChannel
 */
package game;

import game.o;
import game.p;
import game.q;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandler;
import io.netty.channel.ChannelInitializer;
import io.netty.channel.socket.SocketChannel;

public final class z
extends ChannelInitializer {
    protected final /* synthetic */ void initChannel(Channel channel) {
        channel = (SocketChannel)channel;
        channel = channel.pipeline();
        channel.addLast("ch1", (ChannelHandler)new o());
        channel.addLast("ch2", (ChannelHandler)new p());
        channel.addLast("ch3", (ChannelHandler)new q());
    }
}

