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
import game.ee;
import game.eh;
import game.r_0;
import io.netty.channel.Channel;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class eg
implements SelectionListener {
    private /* synthetic */ Button a;
    private /* synthetic */ Text b;
    private /* synthetic */ Text c;
    private /* synthetic */ Shell d;
    private /* synthetic */ ee e;

    eg(ee ee2, Button button, Text text, Text text2, Shell shell) {
        this.e = ee2;
        this.a = button;
        this.b = text;
        this.c = text2;
        this.d = shell;
    }

    /*
     * Enabled aggressive block sorting
     * Enabled unnecessary exception pruning
     * Enabled aggressive exception aggregation
     */
    public final void widgetSelected(SelectionEvent object) {
        if (object.getSource() != this.a) {
            this.d.close();
            return;
        }
        object = this.b.getText().trim();
        Object object2 = this.c.getText();
        Object object3 = null;
        if (((String)object).equals("")) {
            object3 = Trans.b("\u8bf7\u586b\u5199\u5e10\u53f7\uff01");
        } else if (!al.c((String)object) || ((String)object).length() > 100) {
            object3 = Trans.b("\u5e10\u53f7\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
        } else if (((String)object2).equals("")) {
            object3 = Trans.b("\u8bf7\u586b\u5199\u5bc6\u7801\uff01");
        } else if (((String)object2).getBytes().length < 6 || ((String)object2).getBytes().length > 16) {
            object3 = Trans.b("\u5bc6\u7801\u957f\u5ea6\u6709\u8bef\uff01");
        } else if (!al.d((String)object2)) {
            object3 = Trans.b("\u5bc6\u7801\u683c\u5f0f\u4e0d\u6b63\u786e\uff01");
        }
        if (object3 != null) {
            this.e.a.k.a((String)object3, 9);
            az cfr_ignored_0 = this.e.a.l;
            az.a(al_0.b("LOGIN_ERR"));
            Shell shell = new Shell(this.d, 34912);
            shell.setText((String)object3);
            shell.addShellListener((ShellListener)this.e.a.i);
            object = new Label((Composite)shell, 0x1000000);
            object.setText((String)object3);
            object.setBounds(shell.getClientArea());
            object = new Button((Composite)shell, 8);
            object.setText(Trans.b("\u786e\u5b9a(&o)"));
            object.setBounds(10, 10, 100, 40);
            object2 = new eh(this, shell);
            object.addSelectionListener((SelectionListener)object2);
            shell.open();
            return;
        }
        r_0 r_02 = r_0.a();
        if (r_02 != null) {
            Shell shell = this.d;
            object3 = r_02;
            r_02.i = shell;
            Object object4 = object;
            object3 = r_02;
            r_02.f = object4;
            r_02.g = ((String)object2).getBytes();
            r_02.j = 1;
            r_02.m();
            return;
        }
        try {
            while (this.e.a.m.a < 5 && this.e.a.m.a != 1) {
                Thread.sleep(1L);
            }
            r_02 = new r_0(this.e.a.i, this.d, (String)object, ((String)object2).getBytes());
            object = new a_0();
            r_0.a(r_02);
            object3 = object;
            Channel channel = ((a_0)object3).a;
            object3 = r_02;
            r_02.c = channel;
            return;
        }
        catch (Exception exception) {
            return;
        }
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

