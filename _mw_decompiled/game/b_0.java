/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  io.netty.bootstrap.Bootstrap
 *  io.netty.channel.Channel
 *  io.netty.channel.ChannelHandler
 *  io.netty.channel.EventLoopGroup
 *  io.netty.channel.nio.NioEventLoopGroup
 *  io.netty.channel.socket.nio.NioDatagramChannel
 */
package game;

import game.y;
import io.netty.bootstrap.Bootstrap;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandler;
import io.netty.channel.EventLoopGroup;
import io.netty.channel.nio.NioEventLoopGroup;
import io.netty.channel.socket.nio.NioDatagramChannel;

/*
 * Renamed from game.B
 */
public final class b_0 {
    public static b_0 a = null;
    private EventLoopGroup b = new NioEventLoopGroup();
    private Channel c;

    public static void a(b_0 b_02) {
        a = b_02;
    }

    public static Channel a() {
        return b_0.a.c;
    }

    public b_0() {
        Bootstrap bootstrap = new Bootstrap();
        ((Bootstrap)((Bootstrap)bootstrap.group(this.b)).channel(NioDatagramChannel.class)).handler((ChannelHandler)new y());
        this.c = bootstrap.bind(0).sync().channel();
    }
}

