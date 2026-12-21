/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.jacob.activeX.ActiveXComponent
 *  com.jacob.com.ComThread
 *  com.jacob.com.Dispatch
 *  com.jacob.com.Variant
 */
package game;

import com.jacob.activeX.ActiveXComponent;
import com.jacob.com.ComThread;
import com.jacob.com.Dispatch;
import com.jacob.com.Variant;
import game.al;
import game.br;
import java.util.HashMap;

/*
 * Renamed from game.aI
 */
public final class ai_0
implements Runnable {
    private ActiveXComponent c;
    Dispatch a;
    private HashMap d = new HashMap();
    private volatile float e = 0.0f;
    private volatile float f = 0.0f;
    volatile boolean b = false;
    private int g = 0;
    private volatile boolean h = false;

    public ai_0() {
        ComThread.InitSTA();
        this.c = new ActiveXComponent("Sapi.SpVoice");
        this.a = this.c.getObject();
        new Thread(this).start();
    }

    @Override
    public final void run() {
        int n2 = -1;
        while (!this.b) {
            if (this.h) {
                int n3;
                ai_0 ai_02 = this;
                ai_02 = Dispatch.get((Dispatch)ai_02.a, (String)"Status").toDispatch();
                Object object = Dispatch.get((Dispatch)ai_02, (String)"LastBookmark");
                object = object.toString();
                ai_02.safeRelease();
                ComThread.Release();
                ai_02 = object;
                if (ai_02 != null && !((String)((Object)ai_02)).equals("") && (n3 = Integer.parseInt((String)((Object)ai_02))) != n2) {
                    n2 = n3;
                    br.a(n3 % 100000, this.e, this.f);
                }
            }
            try {
                Thread.sleep(10L);
            }
            catch (Exception exception) {}
        }
    }

    public final void a() {
        Dispatch.call((Dispatch)this.a, (String)"Speak", (Object[])new Object[]{null, new Variant(3)});
    }

    public final String[] b() {
        Dispatch dispatch = Dispatch.call((Dispatch)this.a, (String)"GetVoices").toDispatch();
        int n2 = Integer.valueOf(Dispatch.call((Dispatch)dispatch, (String)"Count").toString());
        String[] stringArray = new String[n2];
        for (int i2 = 0; i2 < n2; ++i2) {
            Dispatch dispatch2 = Dispatch.call((Dispatch)dispatch, (String)"Item", (Object[])new Object[]{new Variant(i2)}).toDispatch();
            stringArray[i2] = Dispatch.call((Dispatch)dispatch2, (String)"GetDescription").toString();
            this.d.put(stringArray[i2], dispatch2);
        }
        return stringArray;
    }

    public final String[] c() {
        Dispatch dispatch = Dispatch.call((Dispatch)this.a, (String)"GetAudioOutputs").toDispatch();
        int n2 = Integer.valueOf(Dispatch.call((Dispatch)dispatch, (String)"Count").toString());
        String[] stringArray = new String[n2];
        for (int i2 = 0; i2 < n2; ++i2) {
            Dispatch dispatch2 = Dispatch.call((Dispatch)dispatch, (String)"Item", (Object[])new Object[]{new Variant(i2)}).toDispatch();
            stringArray[i2] = Dispatch.call((Dispatch)dispatch2, (String)"GetDescription").toString();
        }
        return stringArray;
    }

    public final void a(int n2) {
        System.out.println("audio=" + n2);
        Dispatch dispatch = Dispatch.call((Dispatch)this.a, (String)"GetAudioOutputs").toDispatch();
        Dispatch dispatch2 = Dispatch.call((Dispatch)dispatch, (String)"Item", (Object[])new Object[]{new Variant(n2)}).toDispatch();
        Dispatch.putRef((Dispatch)this.a, (String)"AudioOutput", (Object)dispatch2);
    }

    public final void a(String object, int n2, int n3, int n4, String string, float f2, float f3) {
        try {
            String string2 = object;
            object = this;
            if (!((ai_0)object).d.containsKey(string2)) {
                throw new Exception("set sp voice err, name: " + string2);
            }
            Dispatch.putRef((Dispatch)((ai_0)object).a, (String)"Voice", (Object)new Variant(((ai_0)object).d.get(string2)));
        }
        catch (Exception exception) {}
        this.h = true;
        int n5 = n2;
        object = this;
        Dispatch.put((Dispatch)((ai_0)object).a, (String)"Volume", (Object)new Variant(n5));
        n5 = (n3 - 50) / 5;
        object = this;
        Dispatch.put((Dispatch)((ai_0)object).a, (String)"Rate", (Object)new Variant(n5));
        n4 = (n4 - 50) / 5;
        string = string.replace("<", "&lt;");
        if (al.e(string)) {
            string = string.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "<Bookmark Mark=\"" + (this.g++ % 2 + 1) * 10000 + "$1\" />");
        }
        this.e = f2;
        this.f = f3;
        if (n4 != 0) {
            string = "<pitch absmiddle=\"" + n4 + "\">" + string + "</pitch>";
        }
        Dispatch.call((Dispatch)this.a, (String)"Speak", (Object[])new Object[]{new Variant((Object)string), new Variant(9)});
        while (!this.b) {
            int n6;
            Object object2 = this;
            Dispatch dispatch = Dispatch.get((Dispatch)((ai_0)object2).a, (String)"Status").toDispatch();
            object2 = Dispatch.get((Dispatch)dispatch, (String)"RunningState");
            if ((object2 = object2.toString()) != null && !((String)object2).equals("") && (n6 = Integer.parseInt((String)object2)) == 1) break;
            try {
                Thread.sleep(1L);
            }
            catch (Exception exception) {}
        }
        this.h = false;
        ComThread.Release();
    }
}

