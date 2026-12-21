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
import game.dn_0;
import game.dr_0;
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
 * Renamed from game.dQ
 */
final class dq_0
implements SelectionListener {
    private /* synthetic */ Button a;
    private /* synthetic */ Text b;
    private /* synthetic */ Text c;
    private /* synthetic */ Shell d;
    private /* synthetic */ dn_0 e;

    dq_0(dn_0 dn_02, Button button, Text text, Text text2, Shell shell) {
        this.e = dn_02;
        this.a = button;
        this.b = text;
        this.c = text2;
        this.d = shell;
    }

    public final void widgetSelected(SelectionEvent object) {
        if (object.getSource() == this.a) {
            object = this.b.getText();
            Object object2 = this.c.getText();
            Object object3 = null;
            if (((String)object).equals("")) {
                object3 = Trans.b("\u8bf7\u586b\u5199\u5bc6\u7801\uff01");
            } else if (((String)object).getBytes().length < 6 || ((String)object).getBytes().length > 16) {
                object3 = Trans.b("\u5bc6\u7801\u957f\u5ea6\u5fc5\u987b\u662f6\u523016\u4e2a\u5b57\u7b26\uff01");
            } else if (((String)object2).equals("")) {
                object3 = Trans.b("\u8bf7\u586b\u5199\u786e\u8ba4\u5bc6\u7801\uff01");
            } else if (!((String)object).equals(object2)) {
                object3 = Trans.b("\u5bc6\u7801\u548c\u786e\u8ba4\u5bc6\u7801\u5fc5\u987b\u76f8\u540c\uff01");
            } else if (!al.d((String)object)) {
                object3 = Trans.b("\u5bc6\u7801\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
            }
            if (object3 != null) {
                this.e.b.k.a((String)object3, 9);
                az cfr_ignored_0 = this.e.b.l;
                az.a(al_0.b("LOGIN_ERR"));
                object = new Shell(this.d, 34912);
                object.setText((String)object3);
                object.addShellListener((ShellListener)this.e.b.i);
                object2 = new Label((Composite)object, 0x1000000);
                object2.setText((String)object3);
                object2.setBounds(object.getClientArea());
                object2 = new Button((Composite)object, 8);
                object2.setText(Trans.b("\u786e\u5b9a(&o)"));
                object2.setBounds(10, 10, 100, 40);
                object3 = new dr_0(this, (Shell)object);
                object2.addSelectionListener((SelectionListener)object3);
                object.open();
            } else {
                object2 = object;
                object = r_0.a();
                try {
                    object3 = new ByteArrayOutputStream();
                    DataOutputStream dataOutputStream = new DataOutputStream((OutputStream)object3);
                    dataOutputStream.write(0);
                    dataOutputStream.write(2);
                    dataOutputStream.write(((String)object2).getBytes());
                    dataOutputStream.close();
                    object2 = ((ByteArrayOutputStream)object3).toByteArray();
                    ((ByteArrayOutputStream)object3).close();
                    ((r_0)object).c.writeAndFlush(object2);
                }
                catch (Exception exception) {
                    return;
                }
            }
        } else {
            this.e.a.close();
        }
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

