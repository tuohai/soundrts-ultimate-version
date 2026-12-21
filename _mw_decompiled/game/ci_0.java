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
import game.cd_0;
import game.cj_0;
import game.ck_0;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.cI
 */
final class ci_0
implements SelectionListener {
    private /* synthetic */ Button b;
    private /* synthetic */ Text c;
    final /* synthetic */ Shell a;
    private /* synthetic */ cd_0 d;

    ci_0(cd_0 cd_02, Button button, Text text, Shell shell) {
        this.d = cd_02;
        this.b = button;
        this.c = text;
        this.a = shell;
    }

    /*
     * Enabled aggressive block sorting
     */
    public final void widgetSelected(SelectionEvent object) {
        String string;
        block12: {
            block11: {
                if (object.getSource() != this.b) {
                    this.a.close();
                    return;
                }
                object = this.c.getText().trim();
                string = null;
                if (this.d.a.G != 0) break block11;
                if (((String)object).trim().equals("")) {
                    string = Trans.b("\u8bf7\u8f93\u5165\u6570\u91cf\uff01");
                    break block12;
                } else if (!al.a(((String)object).trim())) {
                    string = Trans.b("\u8bf7\u6b63\u786e\u8f93\u5165\u6570\u91cf\uff01");
                }
                break block12;
            }
            if (((String)object).trim().equals("")) {
                string = Trans.b("\u77ed\u8bed\u4e0d\u80fd\u4e3a\u7a7a\uff01");
            } else if (!al.f((String)object)) {
                string = Trans.b("\u4e0d\u80fd\u542b\u6709\u975e\u6cd5\u5b57\u7b26\uff01");
            }
        }
        if (string != null) {
            az cfr_ignored_0 = this.d.a.l;
            az.a(al_0.b("LOGIN_ERR"));
            if (this.d.a.B != null) {
                this.d.a.B.setText(string);
                this.d.a.D.setText(string);
                this.d.a.B.setVisible(true);
                this.d.a.B.forceActive();
                this.d.a.E.setFocus();
                return;
            }
            this.d.a.B = new Shell(this.a, 34912);
            object = this.d.a.B;
            object.setText(string);
            object.addShellListener((ShellListener)this.d.a.i);
            object.addShellListener((ShellListener)new cj_0(this, (Shell)object));
            this.d.a.D = new Label((Composite)object, 0x1000000);
            this.d.a.D.setText(string);
            this.d.a.D.setBounds(object.getClientArea());
            this.d.a.E = new Button((Composite)object, 8);
            string = this.d.a.E;
            string.setText(Trans.b("\u786e\u5b9a(&o)"));
            string.setBounds(10, 10, 100, 40);
            ck_0 ck_02 = new ck_0(this, (Shell)object);
            string.addSelectionListener((SelectionListener)ck_02);
            object.open();
            return;
        }
        if (this.d.a.G == 0) {
            this.d.a.j.a(this.d.a.F, this.d.a.i, Integer.parseInt(((String)object).trim()));
        } else {
            this.d.a.j.a(this.d.a.F, this.d.a.i, ((String)object).trim());
        }
        this.a.close();
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

