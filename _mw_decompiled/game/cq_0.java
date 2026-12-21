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
import game.cl_0;
import game.cr_0;
import game.cs_0;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.cQ
 */
final class cq_0
implements SelectionListener {
    private /* synthetic */ Button b;
    private /* synthetic */ Text c;
    final /* synthetic */ Shell a;
    private /* synthetic */ cl_0 d;

    cq_0(cl_0 cl_02, Button button, Text text, Shell shell) {
        this.d = cl_02;
        this.b = button;
        this.c = text;
        this.a = shell;
    }

    /*
     * Enabled aggressive block sorting
     */
    public final void widgetSelected(SelectionEvent object) {
        if (object.getSource() == this.b) {
            if (this.d.a.O == 0) {
                object = this.c.getText().trim();
                String string = null;
                if (((String)object).trim().equals("")) {
                    string = Trans.b("\u8bf7\u8f93\u5165\u6570\u91cf\uff01");
                } else if (!al.a(((String)object).trim())) {
                    string = Trans.b("\u8bf7\u6b63\u786e\u8f93\u5165\u6570\u91cf\uff01");
                }
                if (string == null) {
                    this.d.a.j.d(0, this.d.a.P, Integer.parseInt(((String)object).trim()));
                    this.a.close();
                    return;
                }
                az cfr_ignored_0 = this.d.a.l;
                az.a(al_0.b("LOGIN_ERR"));
                if (this.d.a.I != null) {
                    this.d.a.I.setText(string);
                    this.d.a.K.setText(string);
                    this.d.a.I.setVisible(true);
                    this.d.a.I.forceActive();
                    this.d.a.N.forceFocus();
                    return;
                }
                this.d.a.I = new Shell(this.a, 34912);
                object = this.d.a.I;
                object.setText(string);
                object.addShellListener((ShellListener)this.d.a.i);
                object.addShellListener((ShellListener)new cr_0(this, (Shell)object));
                this.d.a.K = new Label((Composite)object, 0x1000000);
                this.d.a.K.setText(string);
                this.d.a.K.setBounds(object.getClientArea());
                this.d.a.N = new Button((Composite)object, 8);
                string = this.d.a.N;
                string.setText(Trans.b("\u786e\u5b9a(&o)"));
                string.setBounds(10, 10, 100, 40);
                cs_0 cs_02 = new cs_0(this, (Shell)object);
                string.addSelectionListener((SelectionListener)cs_02);
                object.open();
                return;
            }
            this.d.a.j.d(this.d.a.O, this.d.a.P, 0);
        }
        this.a.close();
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

