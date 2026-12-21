/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.KeyEvent
 *  org.eclipse.swt.events.KeyListener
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
import game.dr;
import game.dw;
import game.dx;
import game.r_0;
import org.eclipse.swt.events.KeyEvent;
import org.eclipse.swt.events.KeyListener;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class dv
implements KeyListener {
    private /* synthetic */ Text b;
    private /* synthetic */ Text c;
    private /* synthetic */ Button d;
    private /* synthetic */ Button e;
    final /* synthetic */ Shell a;
    private /* synthetic */ dr f;

    dv(dr dr2, Text text, Text text2, Button button, Button button2, Shell shell) {
        this.f = dr2;
        this.b = text;
        this.c = text2;
        this.d = button;
        this.e = button2;
        this.a = shell;
    }

    public final void keyReleased(KeyEvent keyEvent) {
    }

    public final void keyPressed(KeyEvent object) {
        int n2 = -1;
        for (int i2 = 0; i2 < this.f.b.size(); ++i2) {
            if (!this.b.getText().equals(this.f.b.get(i2))) continue;
            n2 = i2;
            break;
        }
        if (object.getSource() == this.b && ((KeyEvent)object).keyCode == 0x1000001) {
            if (this.f.b.size() > 0) {
                n2 = n2 > 0 ? --n2 : 0;
                this.b.setText((String)this.f.b.get(n2));
                this.b.selectAll();
                if (this.f.a.containsKey(this.f.b.get(n2))) {
                    this.c.setText("*********");
                    this.d.setSelection(true);
                    this.e.setSelection(((byte[])this.f.a.get(this.f.b.get(n2))).length == 21);
                    return;
                }
                this.c.setText("");
                this.d.setSelection(false);
                this.e.setSelection(false);
                return;
            }
        } else if (object.getSource() == this.b && ((KeyEvent)object).keyCode == 0x1000002) {
            if (this.f.b.size() > 0) {
                if (n2 < this.f.b.size() - 1) {
                    ++n2;
                }
                this.b.setText((String)this.f.b.get(n2));
                this.b.selectAll();
                if (this.f.a.containsKey(this.f.b.get(n2))) {
                    this.c.setText("*********");
                    this.d.setSelection(true);
                    this.e.setSelection(((byte[])this.f.a.get(this.f.b.get(n2))).length == 21);
                    return;
                }
                this.c.setText("");
                this.d.setSelection(false);
                this.e.setSelection(false);
                return;
            }
        } else if (((KeyEvent)object).keyCode == 13) {
            Object object2 = this.b.getText().trim();
            object = this.c.getText();
            Object object3 = null;
            if (((String)object2).equals("")) {
                object3 = Trans.b("\u8bf7\u8f93\u5165\u5e10\u53f7\uff01");
            } else if (!al.c((String)object2) || ((String)object2).length() > 100) {
                object3 = Trans.b("\u5e10\u53f7\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            } else if (((String)object).equals("")) {
                object3 = Trans.b("\u8bf7\u8f93\u5165\u5bc6\u7801\uff01");
            } else if (((String)object).getBytes().length < 6 || ((String)object).getBytes().length > 16) {
                object3 = Trans.b("\u5bc6\u7801\u957f\u5ea6\u6709\u8bef\uff01");
            } else if (!(al.d((String)object) || ((String)object).equals("*********") && this.f.a.containsKey(object2))) {
                object3 = Trans.b("\u5bc6\u7801\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            }
            if (object3 != null) {
                this.f.c.k.a((String)object3, 9);
                az cfr_ignored_0 = this.f.c.l;
                az.a(al_0.b("LOGIN_ERR"));
                if (this.f.c.q != null) {
                    this.f.c.q.setText((String)object3);
                    this.f.c.r.setText((String)object3);
                    this.f.c.q.setVisible(true);
                    this.f.c.q.forceActive();
                    this.f.c.s.forceFocus();
                    return;
                }
                this.f.c.q = new Shell(this.a, 34912);
                object = this.f.c.q;
                object.setText((String)object3);
                object.addShellListener((ShellListener)this.f.c.i);
                object.addShellListener((ShellListener)new dw(this, (Shell)object));
                this.f.c.r = new Label((Composite)object, 0x1000000);
                this.f.c.r.setText((String)object3);
                this.f.c.r.setBounds(object.getClientArea());
                this.f.c.s = new Button((Composite)object, 8);
                object3 = this.f.c.s;
                object3.setText(Trans.b("\u786e\u5b9a(&o)"));
                object3.setBounds(10, 10, 100, 40);
                object2 = new dx(this, (Shell)object);
                object3.addSelectionListener((SelectionListener)object2);
                object.open();
                object.forceActive();
                return;
            }
            this.a.close();
            try {
                while (this.f.c.m.a < 5 && this.f.c.m.a != 1) {
                    Thread.sleep(1L);
                }
                object = ((String)object).equals("*********") ? new r_0(this.f.c.i, this.f.c.j, 1, (String)object2, (byte[])this.f.a.get(object2), this.d.getSelection(), this.e.getSelection()) : new r_0(this.f.c.i, this.f.c.j, 0, (String)object2, ((String)object).getBytes(), this.d.getSelection(), this.e.getSelection());
                r_0.a((r_0)object);
                object3 = new a_0();
                object2 = ((a_0)object3).a;
                object3 = object;
                ((r_0)object).c = object2;
                b_0.a(new b_0());
                object2 = b_0.a();
                object3 = object;
                Win.g[1] = 999;
                return;
            }
            catch (Exception exception) {
                this.f.c.a(Trans.b("\u8fde\u63a5\u51fa\u9519;\u9000\u51fa\u6e38\u620f"));
            }
        }
    }
}

