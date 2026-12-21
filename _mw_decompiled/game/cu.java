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
import game.cr;
import game.cv;
import game.cw;
import game.cz;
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

final class cu
implements SelectionListener {
    final /* synthetic */ Button a;
    final /* synthetic */ Text b;
    private /* synthetic */ Shell d;
    private /* synthetic */ Text e;
    private /* synthetic */ Button f;
    final /* synthetic */ cr c;

    cu(cr cr2, Button button, Text text, Shell shell, Text text2, Button button2) {
        this.c = cr2;
        this.a = button;
        this.b = text;
        this.d = shell;
        this.e = text2;
        this.f = button2;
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
            object = this.b.getText().trim();
            Object object2 = null;
            if (((String)object).equals("")) {
                object2 = Trans.b("\u8bf7\u586b\u5199\u624b\u673a\u53f7\u6216\u90ae\u7bb1\u5730\u5740\uff01");
            } else if (!al.c((String)object) || ((String)object).length() > 100) {
                object2 = Trans.b("\u624b\u673a\u53f7\u6216\u90ae\u7bb1\u5730\u5740\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            }
            if (object2 != null) {
                this.c.c.k.a((String)object2, 9);
                az cfr_ignored_0 = this.c.c.l;
                az.a(al_0.b("LOGIN_ERR"));
                Shell shell = new Shell(this.d, 34912);
                shell.setText((String)object2);
                shell.addShellListener((ShellListener)this.c.c.i);
                object = new Label((Composite)shell, 0x1000000);
                object.setText((String)object2);
                object.setBounds(shell.getClientArea());
                object2 = new Button((Composite)shell, 8);
                object2.setText(Trans.b("\u786e\u5b9a(&o)"));
                object2.setBounds(10, 10, 100, 40);
                cv cv2 = new cv(this, shell);
                object2.addSelectionListener((SelectionListener)cv2);
                shell.open();
                return;
            }
            Object object3 = this.d;
            object2 = this.c.b;
            this.c.b.i = object3;
            object2 = object;
            object = this.c.b;
            try {
                object3 = new ByteArrayOutputStream();
                DataOutputStream dataOutputStream = new DataOutputStream((OutputStream)object3);
                dataOutputStream.write(14);
                dataOutputStream.write(3);
                dataOutputStream.write(((String)object2).getBytes());
                dataOutputStream.close();
                byte[] byArray = ((ByteArrayOutputStream)object3).toByteArray();
                ((ByteArrayOutputStream)object3).close();
                ((r_0)object).c.writeAndFlush((Object)byArray);
            }
            catch (Exception exception) {}
            this.c.c.z = 3;
            this.a.setText(Trans.e("60\u79d2\u540e\u53ef\u91cd\u65b0\u53d1\u9001"));
            this.e.forceFocus();
            new cw(this).start();
            return;
        }
        if (object.getSource() == this.f) {
            object = this.b.getText().trim();
            Object object4 = this.e.getText();
            String string = null;
            if (((String)object).equals("")) {
                string = Trans.b("\u8bf7\u586b\u5199\u5e10\u53f7\uff01");
            } else if (!al.c((String)object) || ((String)object).length() > 100) {
                string = Trans.b("\u5e10\u53f7\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            } else if (this.c.c.z <= 2) {
                string = Trans.b("\u8bf7\u5148\u53d1\u9001\u9a8c\u8bc1\u7801\uff01");
            } else if (((String)object4).equals("")) {
                string = Trans.b("\u8bf7\u586b\u5199\u9a8c\u8bc1\u7801\uff01");
            } else if (((String)object4).getBytes().length != 6 || !al.a((String)object4)) {
                string = Trans.b("\u9a8c\u8bc1\u7801\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            }
            if (string != null) {
                this.c.c.k.a(string, 9);
                az cfr_ignored_1 = this.c.c.l;
                az.a(al_0.b("LOGIN_ERR"));
                object = new Shell(this.d, 34912);
                object.setText(string);
                object.addShellListener((ShellListener)this.c.c.i);
                object4 = new Label((Composite)object, 0x1000000);
                object4.setText(string);
                object4.setBounds(object.getClientArea());
                Button button = new Button((Composite)object, 8);
                button.setText(Trans.b("\u786e\u5b9a(&o)"));
                button.setBounds(10, 10, 100, 40);
                object4 = new cz(this, (Shell)object);
                button.addSelectionListener((SelectionListener)object4);
                object.open();
                return;
            }
            string = object4;
            object4 = object;
            object = this.c.b;
            try {
                ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
                DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
                dataOutputStream.write(14);
                dataOutputStream.write(4);
                dataOutputStream.write(((String)object4).getBytes());
                dataOutputStream.write(string.getBytes());
                dataOutputStream.close();
                object4 = byteArrayOutputStream.toByteArray();
                byteArrayOutputStream.close();
                ((r_0)object).c.writeAndFlush(object4);
            }
            catch (Exception exception) {}
            this.c.c.z = 4;
            return;
        }
        this.c.a.close();
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

