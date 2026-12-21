/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.SelectionEvent
 *  org.eclipse.swt.events.SelectionListener
 *  org.eclipse.swt.events.ShellListener
 *  org.eclipse.swt.widgets.Button
 *  org.eclipse.swt.widgets.Composite
 *  org.eclipse.swt.widgets.Label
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
import game.da_0;
import game.dr;
import game.dz;
import game.r_0;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class dy
implements SelectionListener {
    private /* synthetic */ Button b;
    private /* synthetic */ Button c;
    private /* synthetic */ Button d;
    private /* synthetic */ Text e;
    private /* synthetic */ Text f;
    final /* synthetic */ Shell a;
    private /* synthetic */ dr g;

    dy(dr dr2, Button button, Button button2, Button button3, Text text, Text text2, Shell shell) {
        this.g = dr2;
        this.b = button;
        this.c = button2;
        this.d = button3;
        this.e = text;
        this.f = text2;
        this.a = shell;
    }

    public final void widgetSelected(SelectionEvent object) {
        if (object.getSource() == this.b) {
            if (!this.b.getSelection()) {
                this.c.setSelection(false);
                return;
            }
        } else if (object.getSource() == this.c) {
            if (this.c.getSelection()) {
                this.b.setSelection(true);
                return;
            }
        } else if (object.getSource() == this.d) {
            object = this.e.getText().trim();
            Object object2 = this.f.getText();
            Object object3 = null;
            if (((String)object).equals("")) {
                object3 = Trans.b("\u8bf7\u8f93\u5165\u5e10\u53f7\uff01");
            } else if (!al.c((String)object) || ((String)object).length() > 100) {
                object3 = Trans.b("\u5e10\u53f7\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            } else if (((String)object2).equals("")) {
                object3 = Trans.b("\u8bf7\u8f93\u5165\u5bc6\u7801\uff01");
            } else if (((String)object2).getBytes().length < 6 || ((String)object2).getBytes().length > 16) {
                object3 = Trans.b("\u5bc6\u7801\u957f\u5ea6\u6709\u8bef\uff01");
            } else if (!(al.d((String)object2) || ((String)object2).equals("*********") && this.g.a.containsKey(object))) {
                object3 = Trans.b("\u5bc6\u7801\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            }
            if (object3 != null) {
                this.g.c.k.a((String)object3, 9);
                az cfr_ignored_0 = this.g.c.l;
                az.a(al_0.b("LOGIN_ERR"));
                if (this.g.c.q != null) {
                    this.g.c.q.setText((String)object3);
                    this.g.c.r.setText((String)object3);
                    this.g.c.q.setVisible(true);
                    this.g.c.q.forceActive();
                    this.g.c.s.forceFocus();
                } else {
                    this.g.c.q = new Shell(this.a, 34912);
                    object = this.g.c.q;
                    object.setText((String)object3);
                    object.addShellListener((ShellListener)this.g.c.i);
                    object.addShellListener((ShellListener)new dz(this, (Shell)object));
                    this.g.c.r = new Label((Composite)object, 0x1000000);
                    this.g.c.r.setText((String)object3);
                    this.g.c.r.setBounds(object.getClientArea());
                    this.g.c.s = new Button((Composite)object, 8);
                    object2 = this.g.c.s;
                    object2.setText(Trans.b("\u786e\u5b9a(&o)"));
                    object2.setBounds(10, 10, 100, 40);
                    object3 = new da_0(this, (Shell)object);
                    object2.addSelectionListener((SelectionListener)object3);
                    object.open();
                    object.forceActive();
                }
            } else {
                this.a.close();
                try {
                    while (this.g.c.m.a < 5 && this.g.c.m.a != 1) {
                        Thread.sleep(1L);
                    }
                    object = ((String)object2).equals("*********") ? new r_0(this.g.c.i, this.g.c.j, 1, (String)object, (byte[])this.g.a.get(object), this.b.getSelection(), this.c.getSelection()) : new r_0(this.g.c.i, this.g.c.j, 0, (String)object, ((String)object2).getBytes(), this.b.getSelection(), this.c.getSelection());
                    r_0.a((r_0)object);
                    object2 = new a_0();
                    object3 = ((a_0)object2).a;
                    object2 = object;
                    ((r_0)object).c = object3;
                    b_0.a(new b_0());
                    object3 = b_0.a();
                    object2 = object;
                    Win.g[1] = 999;
                }
                catch (Exception exception) {
                    this.g.c.a(Trans.b("\u8fde\u63a5\u51fa\u9519;\u9000\u51fa\u6e38\u620f"));
                    return;
                }
            }
        } else {
            this.a.close();
        }
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

