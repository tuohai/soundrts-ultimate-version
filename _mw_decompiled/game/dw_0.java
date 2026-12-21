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
import game.du_0;
import game.dx_0;
import game.ea;
import game.eb;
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

/*
 * Renamed from game.dW
 */
final class dw_0
implements SelectionListener {
    final /* synthetic */ Button a;
    private /* synthetic */ Text c;
    private /* synthetic */ Button d;
    private /* synthetic */ int e;
    private /* synthetic */ Shell f;
    final /* synthetic */ du_0 b;

    dw_0(du_0 du_02, Button button, Text text, Button button2, int n2, Shell shell) {
        this.b = du_02;
        this.a = button;
        this.c = text;
        this.d = button2;
        this.e = n2;
        this.f = shell;
    }

    public final void widgetSelected(SelectionEvent object) {
        if (object.getSource() == this.a) {
            if (this.a.getText().indexOf(Trans.b("\u79d2")) != -1) {
                return;
            }
            int n2 = this.b.b.w;
            object = this.b.a;
            try {
                ByteArrayOutputStream byteArrayOutputStream = new ByteArrayOutputStream();
                DataOutputStream dataOutputStream = new DataOutputStream(byteArrayOutputStream);
                dataOutputStream.write(5);
                dataOutputStream.writeInt(n2);
                dataOutputStream.close();
                byte[] byArray = byteArrayOutputStream.toByteArray();
                byteArrayOutputStream.close();
                ((r_0)object).c.writeAndFlush((Object)byArray);
            }
            catch (Exception exception) {}
            this.a.setText(Trans.e("60\u79d2\u540e\u53ef\u91cd\u65b0\u53d1\u9001"));
            this.c.forceFocus();
            this.b.b.v = true;
            new dx_0(this).start();
            return;
        }
        if (object.getSource() == this.d) {
            object = this.c.getText();
            Object object2 = null;
            if (!this.b.b.v) {
                object2 = this.e == 0 ? Trans.b("\u8bf7\u5148\u53d1\u9001\u90ae\u7bb1\u9a8c\u8bc1\u7801\uff01") : Trans.b("\u8bf7\u5148\u53d1\u9001\u624b\u673a\u9a8c\u8bc1\u7801\uff01");
            } else if (((String)object).equals("")) {
                object2 = this.e == 0 ? Trans.b("\u8bf7\u586b\u5199\u90ae\u7bb1\u9a8c\u8bc1\u7801\uff01") : Trans.b("\u8bf7\u586b\u5199\u624b\u673a\u9a8c\u8bc1\u7801\uff01");
            } else if (((String)object).getBytes().length != 6 || !al.a((String)object)) {
                object2 = Trans.b("\u9a8c\u8bc1\u7801\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            }
            if (object2 != null) {
                this.b.b.k.a((String)object2, 9);
                az cfr_ignored_0 = this.b.b.l;
                az.a(al_0.b("LOGIN_ERR"));
                object = new Shell(this.f, 34912);
                object.setText((String)object2);
                object.addShellListener((ShellListener)this.b.b.i);
                object.addShellListener((ShellListener)new ea(this, (Shell)object));
                Object object3 = new Label((Composite)object, 0x1000000);
                object3.setText((String)object2);
                object3.setBounds(object.getClientArea());
                object2 = new Button((Composite)object, 8);
                object2.setText(Trans.b("\u786e\u5b9a(&o)"));
                object2.setBounds(10, 10, 100, 40);
                object3 = new eb(this, (Shell)object);
                object2.addSelectionListener((SelectionListener)object3);
                object.open();
            } else {
                Object object4 = object;
                int n3 = this.b.b.w;
                object2 = this.f;
                object = this.b.a;
                this.b.a.i = object2;
                try {
                    object2 = new ByteArrayOutputStream();
                    DataOutputStream dataOutputStream = new DataOutputStream((OutputStream)object2);
                    dataOutputStream.write(5);
                    dataOutputStream.writeInt(n3);
                    dataOutputStream.write(((String)object4).getBytes());
                    dataOutputStream.close();
                    byte[] byArray = ((ByteArrayOutputStream)object2).toByteArray();
                    ((ByteArrayOutputStream)object2).close();
                    ((r_0)object).c.writeAndFlush((Object)byArray);
                }
                catch (Exception exception) {
                    return;
                }
            }
        } else {
            this.f.close();
        }
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

