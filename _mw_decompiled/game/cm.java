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
import game.al;
import game.al_0;
import game.az;
import game.ck;
import game.cn;
import game.cq;
import game.r_0;
import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.io.OutputStream;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class cm
implements SelectionListener {
    final /* synthetic */ Button a;
    private /* synthetic */ Shell c;
    private /* synthetic */ Text d;
    private /* synthetic */ Button e;
    final /* synthetic */ ck b;

    cm(ck ck2, Button button, Shell shell, Text text, Button button2) {
        this.b = ck2;
        this.a = button;
        this.c = shell;
        this.d = text;
        this.e = button2;
    }

    /*
     * Enabled force condition propagation
     * Lifted jumps to return sites
     */
    public final void widgetSelected(SelectionEvent object) {
        if (object.getSource() == this.a) {
            if (this.a.getText().indexOf(Trans.b("\u79d2")) != -1) {
                return;
            }
            Shell shell = this.c;
            r_0 r_02 = this.b.a;
            this.b.a.i = shell;
            r_0 r_03 = this.b.a;
            r_03.c.writeAndFlush((Object)new byte[]{14, 1});
            this.b.b.z = 1;
            this.a.setText(Trans.e("60\u79d2\u540e\u53ef\u91cd\u65b0\u53d1\u9001"));
            this.d.forceFocus();
            new cn(this).start();
            return;
        }
        if (object.getSource() == this.e) {
            String string = this.d.getText().trim();
            Object object2 = null;
            Object object3 = this.b.a;
            if (((r_0)object3).i == null) {
                object2 = Trans.b("\u8bf7\u5148\u53d1\u9001\u9a8c\u8bc1\u7801\uff01");
            } else if (string.equals("")) {
                object2 = Trans.b("\u8bf7\u586b\u5199\u6536\u5230\u7684\u9a8c\u8bc1\u7801\uff01");
            } else if (string.getBytes().length != 6 || !al.a(string)) {
                object2 = Trans.b("\u9a8c\u8bc1\u7801\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            }
            if (object2 != null) {
                this.b.b.k.a((String)object2, 9);
                az cfr_ignored_0 = this.b.b.l;
                az.a(al_0.b("LOGIN_ERR"));
                Shell shell = new Shell(this.c, 34912);
                shell.setText((String)object2);
                shell.addShellListener((ShellListener)this.b.b.i);
                object3 = new Label((Composite)shell, 0x1000000);
                object3.setText((String)object2);
                object3.setBounds(shell.getClientArea());
                object2 = new Button((Composite)shell, 8);
                object2.setText(Trans.b("\u786e\u5b9a(&o)"));
                object2.setBounds(10, 10, 100, 40);
                object3 = new cq(this, shell);
                object2.addSelectionListener((SelectionListener)object3);
                shell.open();
                return;
            }
            String string2 = string;
            object3 = this.b.a;
            try {
                object2 = new ByteArrayOutputStream();
                DataOutputStream dataOutputStream = new DataOutputStream((OutputStream)object2);
                dataOutputStream.write(14);
                dataOutputStream.write(2);
                dataOutputStream.write(string2.getBytes());
                dataOutputStream.close();
                byte[] byArray = ((ByteArrayOutputStream)object2).toByteArray();
                ((ByteArrayOutputStream)object2).close();
                ((r_0)object3).c.writeAndFlush((Object)byArray);
            }
            catch (Exception exception) {}
            this.b.b.z = 2;
            return;
        }
        this.c.close();
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

