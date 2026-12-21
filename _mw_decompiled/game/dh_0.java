/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  io.netty.channel.Channel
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
import game.a_0;
import game.al;
import game.al_0;
import game.az;
import game.dd_0;
import game.di_0;
import game.dj_0;
import game.dm_0;
import game.r_0;
import io.netty.channel.Channel;
import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.dH
 */
final class dh_0
implements SelectionListener {
    final /* synthetic */ Button a;
    final /* synthetic */ Text b;
    private /* synthetic */ Shell d;
    private /* synthetic */ Text e;
    private /* synthetic */ Button f;
    final /* synthetic */ dd_0 c;

    dh_0(dd_0 dd_02, Button button, Text text, Shell shell, Text text2, Button button2) {
        this.c = dd_02;
        this.a = button;
        this.b = text;
        this.d = shell;
        this.e = text2;
        this.f = button2;
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public final void widgetSelected(SelectionEvent object) {
        if (object.getSource() == this.a) {
            if (this.a.getText().indexOf(Trans.b("\u79d2")) != -1) {
                return;
            }
            object = this.b.getText().trim();
            Object object2 = null;
            if (((String)object).equals("")) {
                object2 = Trans.b("\u8bf7\u586b\u5199\u624b\u673a\u53f7\u6216\u90ae\u7bb1\u5730\u5740\uff01");
            } else if (!al.c((String)object) || ((String)object).length() > 100) {
                object2 = Trans.b("\u624b\u673a\u53f7\u6216\u90ae\u7bb1\u5730\u5740\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            }
            if (object2 != null) {
                this.c.a.k.a((String)object2, 9);
                az cfr_ignored_0 = this.c.a.l;
                az.a(al_0.b("LOGIN_ERR"));
                Shell shell = new Shell(this.d, 34912);
                shell.setText((String)object2);
                shell.addShellListener((ShellListener)this.c.a.i);
                object = new Label((Composite)shell, 0x1000000);
                object.setText((String)object2);
                object.setBounds(shell.getClientArea());
                object2 = new Button((Composite)shell, 8);
                object2.setText(Trans.b("\u786e\u5b9a(&o)"));
                object2.setBounds(10, 10, 100, 40);
                di_0 di_02 = new di_0(this, shell);
                object2.addSelectionListener((SelectionListener)di_02);
                shell.open();
                return;
            }
            r_0 r_02 = r_0.a();
            if (r_02 == null) {
                try {
                    while (this.c.a.m.a < 5 && this.c.a.m.a != 1) {
                        Thread.sleep(1L);
                    }
                    r_02 = new r_0(this.c.a.i, this.d, (String)object);
                    object = new a_0();
                    r_0.a(r_02);
                    object2 = object;
                    Channel channel = ((a_0)object2).a;
                    object2 = r_02;
                    r_02.c = channel;
                }
                catch (Exception exception) {}
            } else {
                Shell shell = this.d;
                object2 = r_02;
                r_02.i = shell;
                Object object3 = object;
                object2 = r_02;
                r_02.f = object3;
                r_02.k();
            }
            this.a.setText(Trans.e("60\u79d2\u540e\u53ef\u91cd\u65b0\u53d1\u9001"));
            this.e.forceFocus();
            new dj_0(this).start();
            return;
        }
        if (object.getSource() != this.f) {
            this.d.close();
            return;
        }
        object = this.b.getText().trim();
        Object object4 = this.e.getText();
        String string = null;
        if (((String)object).equals("")) {
            string = Trans.b("\u8bf7\u586b\u5199\u5e10\u53f7\uff01");
        } else if (!al.c((String)object) || ((String)object).length() > 100) {
            string = Trans.b("\u5e10\u53f7\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
        } else if (r_0.a() == null) {
            string = Trans.b("\u8bf7\u5148\u53d1\u9001\u9a8c\u8bc1\u7801\uff01");
        } else if (((String)object4).equals("")) {
            string = Trans.b("\u8bf7\u586b\u5199\u9a8c\u8bc1\u7801\uff01");
        } else if (((String)object4).getBytes().length != 6 || !al.a((String)object4)) {
            string = Trans.b("\u9a8c\u8bc1\u7801\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
        }
        if (string != null) {
            this.c.a.k.a(string, 9);
            az cfr_ignored_1 = this.c.a.l;
            az.a(al_0.b("LOGIN_ERR"));
            object = new Shell(this.d, 34912);
            object.setText(string);
            object.addShellListener((ShellListener)this.c.a.i);
            object4 = new Label((Composite)object, 0x1000000);
            object4.setText(string);
            object4.setBounds(object.getClientArea());
            Button button = new Button((Composite)object, 8);
            button.setText(Trans.b("\u786e\u5b9a(&o)"));
            button.setBounds(10, 10, 100, 40);
            object4 = new dm_0(this, (Shell)object);
            button.addSelectionListener((SelectionListener)object4);
            object.open();
            return;
        }
        string = object4;
        object4 = object;
        object = r_0.a();
        try {
            ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
            DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
            dataOutputStream.write(0);
            dataOutputStream.write(1);
            dataOutputStream.write(((String)object4).getBytes());
            dataOutputStream.write(44);
            dataOutputStream.write(string.getBytes());
            dataOutputStream.close();
            object4 = byteArrayOutputStream.toByteArray();
            byteArrayOutputStream.close();
            ((r_0)object).c.writeAndFlush(object4);
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

