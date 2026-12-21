/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  io.netty.bootstrap.Bootstrap
 *  io.netty.channel.Channel
 *  io.netty.channel.ChannelHandler
 *  io.netty.channel.EventLoopGroup
 *  io.netty.channel.nio.NioEventLoopGroup
 *  io.netty.channel.socket.nio.NioSocketChannel
 */
package game;

import game.al_0;
import game.aq_0;
import game.ar_0;
import game.z;
import io.netty.bootstrap.Bootstrap;
import io.netty.channel.Channel;
import io.netty.channel.ChannelHandler;
import io.netty.channel.EventLoopGroup;
import io.netty.channel.nio.NioEventLoopGroup;
import io.netty.channel.socket.nio.NioSocketChannel;
import java.util.ArrayList;
import java.util.Collections;
import java.util.TreeMap;

/*
 * Renamed from game.A
 */
public final class a_0 {
    private EventLoopGroup b = new NioEventLoopGroup();
    Channel a;

    public a_0() {
        Bootstrap bootstrap = new Bootstrap();
        ((Bootstrap)((Bootstrap)bootstrap.group(this.b)).channel(NioSocketChannel.class)).handler((ChannelHandler)new z());
        Object object = al_0.b;
        TreeMap treeMap = ((ar_0)object).b;
        block2: for (ArrayList arrayList : treeMap.values()) {
            if (arrayList.size() > 1) {
                Collections.shuffle(arrayList);
            }
            for (int i2 = 0; i2 < arrayList.size(); ++i2) {
                try {
                    aq_0 aq_02 = (aq_0)arrayList.get(i2);
                    object = aq_02;
                    object = (aq_0)arrayList.get(i2);
                    this.a = bootstrap.connect(aq_02.a, ((aq_0)object).b).sync().channel();
                    al_0.c = (aq_0)arrayList.get(i2);
                    break block2;
                }
                catch (Exception exception) {
                    continue;
                }
            }
        }
        if (this.a == null) {
            throw new Exception("get channel err");
        }
    }
}

