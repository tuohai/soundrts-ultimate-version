/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.KeyListener
 *  org.eclipse.swt.events.SelectionListener
 *  org.eclipse.swt.events.ShellListener
 *  org.eclipse.swt.widgets.Button
 *  org.eclipse.swt.widgets.Composite
 *  org.eclipse.swt.widgets.Label
 *  org.eclipse.swt.widgets.Listener
 *  org.eclipse.swt.widgets.Shell
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.Trans;
import game.Win;
import game.a_0;
import game.al;
import game.al_0;
import game.az;
import game.b_0;
import game.db_0;
import game.dc_0;
import game.ds;
import game.dt;
import game.du;
import game.dv;
import game.dy;
import game.r_0;
import java.util.ArrayList;
import java.util.HashMap;
import org.eclipse.swt.events.KeyListener;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Listener;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class dr
implements Runnable {
    private /* synthetic */ String d;
    private /* synthetic */ String e;
    final /* synthetic */ HashMap a;
    final /* synthetic */ ArrayList b;
    private /* synthetic */ boolean f;
    final /* synthetic */ Win c;

    dr(Win win, String string, String string2, HashMap hashMap, ArrayList arrayList, boolean bl2) {
        this.c = win;
        this.d = string;
        this.e = string2;
        this.a = hashMap;
        this.b = arrayList;
        this.f = bl2;
    }

    @Override
    public final void run() {
        if (this.c.p != null) {
            this.c.p.setVisible(true);
            this.c.p.forceActive();
            return;
        }
        Object object = this.c.p = new Shell((Shell)this.c.i, 34912);
        object.setText(Trans.b("\u767b\u5f55"));
        object.addShellListener((ShellListener)this.c.i);
        Object object2 = new Label((Composite)object, 0x1000000);
        object2.setText(Trans.b("\u624b\u673a\u53f7\u6216\u90ae\u7bb1\u5730\u5740"));
        object2.setBounds(object.getClientArea());
        object2 = new Text((Composite)object, 0);
        object2.setText(this.d != null ? this.d : (this.e == null ? "" : this.e));
        object2.setBounds(10, 10, 100, 40);
        object2.addListener(15, (Listener)new ds(this, (Text)object2));
        object.addShellListener((ShellListener)new dt(this, (Shell)object, (Text)object2));
        Object object3 = new Label((Composite)object, 0x1000000);
        object3.setText(Trans.b("\u5bc6\u7801"));
        object3.setBounds(object.getClientArea());
        object3 = new Text((Composite)object, 0x400000);
        object3.setText(this.d != null || this.e == null || !this.a.containsKey(this.e) ? "" : "*********");
        object3.setBounds(10, 10, 100, 40);
        object3.addListener(15, (Listener)new du(this, (Text)object3));
        Button button = new Button((Composite)object, 32);
        button.setText(Trans.b("\u8bb0\u4f4f\u5bc6\u7801(&R)"));
        button.setSelection(this.d != null || this.a.size() == 0 || this.a.containsKey(this.e));
        button.setBounds(10, 10, 100, 40);
        Button button2 = new Button((Composite)object, 32);
        button2.setText(Trans.b("\u81ea\u52a8\u767b\u5f55(&A)"));
        button2.setSelection(this.d == null && this.a.containsKey(this.e) && ((byte[])this.a.get(this.e)).length == 21);
        button2.setBounds(10, 10, 100, 40);
        Object object4 = new Button((Composite)object, 8);
        object4.setText(Trans.b("\u786e\u5b9a(&o)"));
        object4.setBounds(10, 10, 100, 40);
        Button button3 = new Button((Composite)object, 8);
        button3.setText(Trans.b("\u53d6\u6d88(&c)"));
        button3.setBounds(10, 10, 100, 40);
        dv dv2 = new dv(this, (Text)object2, (Text)object3, button, button2, (Shell)object);
        dy dy2 = new dy(this, button, button2, (Button)object4, (Text)object2, (Text)object3, (Shell)object);
        object2.addKeyListener((KeyListener)dv2);
        object3.addKeyListener((KeyListener)dv2);
        button.addSelectionListener((SelectionListener)dy2);
        button2.addSelectionListener((SelectionListener)dy2);
        object4.addSelectionListener((SelectionListener)dy2);
        button3.addSelectionListener((SelectionListener)dy2);
        object.open();
        object.forceActive();
        if (this.e != null && this.f && button2.getSelection()) {
            object2 = object2.getText().trim();
            object3 = object3.getText();
            object4 = null;
            if (((String)object2).equals("")) {
                object4 = Trans.b("\u8bf7\u8f93\u5165\u5e10\u53f7\uff01");
            } else if (!al.c((String)object2) || ((String)object2).length() > 100) {
                object4 = Trans.b("\u5e10\u53f7\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            } else if (((String)object3).equals("")) {
                object4 = Trans.b("\u8bf7\u8f93\u5165\u5bc6\u7801\uff01");
            } else if (((String)object3).getBytes().length < 6 || ((String)object3).getBytes().length > 16) {
                object4 = Trans.b("\u5bc6\u7801\u957f\u5ea6\u6709\u8bef\uff01");
            } else if (!(al.d((String)object3) || ((String)object3).equals("*********") && this.a.containsKey(object2))) {
                object4 = Trans.b("\u5bc6\u7801\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            }
            if (object4 != null) {
                this.c.k.a((String)object4, 9);
                az cfr_ignored_0 = this.c.l;
                az.a(al_0.b("LOGIN_ERR"));
                if (this.c.q != null) {
                    this.c.q.setText((String)object4);
                    this.c.r.setText((String)object4);
                    this.c.q.setVisible(true);
                    this.c.q.forceActive();
                    this.c.s.forceFocus();
                    return;
                }
                this.c.q = new Shell(object, 34912);
                object2 = this.c.q;
                object2.setText((String)object4);
                object2.addShellListener((ShellListener)this.c.i);
                object2.addShellListener((ShellListener)new db_0(this, (Shell)object2, (Shell)object));
                this.c.r = new Label((Composite)object2, 0x1000000);
                this.c.r.setText((String)object4);
                this.c.r.setBounds(object2.getClientArea());
                this.c.s = new Button((Composite)object2, 8);
                object = this.c.s;
                object.setText(Trans.b("\u786e\u5b9a(&o)"));
                object.setBounds(10, 10, 100, 40);
                object3 = new dc_0(this, (Shell)object2);
                object.addSelectionListener((SelectionListener)object3);
                object2.open();
                object2.forceActive();
                return;
            }
            object.close();
            try {
                while (this.c.m.a < 5 && this.c.m.a != 1) {
                    Thread.sleep(1L);
                }
                object2 = ((String)object3).equals("*********") ? new r_0(this.c.i, this.c.j, 1, (String)object2, (byte[])this.a.get(object2), button.getSelection(), button2.getSelection()) : new r_0(this.c.i, this.c.j, 0, (String)object2, ((String)object3).getBytes(), button.getSelection(), button2.getSelection());
                r_0.a((r_0)object2);
                object = new a_0();
                object3 = object.a;
                object = object2;
                ((r_0)object2).c = object3;
                b_0.a(new b_0());
                object3 = b_0.a();
                object = object2;
                Win.g[1] = 999;
                return;
            }
            catch (Exception exception) {
                this.c.a(Trans.b("\u8fde\u63a5\u51fa\u9519;\u9000\u51fa\u6e38\u620f"));
            }
        }
    }
}

