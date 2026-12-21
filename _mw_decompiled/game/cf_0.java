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
import game.al;
import game.al_0;
import game.az;
import game.cd_0;
import game.cg_0;
import game.ch_0;
import org.eclipse.swt.events.KeyEvent;
import org.eclipse.swt.events.KeyListener;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.cF
 */
final class cf_0
implements KeyListener {
    private /* synthetic */ Text b;
    final /* synthetic */ Shell a;
    private /* synthetic */ cd_0 c;

    cf_0(cd_0 cd_02, Text text, Shell shell) {
        this.c = cd_02;
        this.b = text;
        this.a = shell;
    }

    public final void keyReleased(KeyEvent keyEvent) {
    }

    public final void keyPressed(KeyEvent object) {
        if (((KeyEvent)object).keyCode == 13) {
            object = this.b.getText().trim();
            String string = null;
            if (this.c.a.G == 0) {
                if (((String)object).trim().equals("")) {
                    string = Trans.b("\u8bf7\u8f93\u5165\u6570\u91cf\uff01");
                } else if (!al.a(((String)object).trim())) {
                    string = Trans.b("\u8bf7\u6b63\u786e\u8f93\u5165\u6570\u91cf\uff01");
                }
            } else if (((String)object).trim().equals("")) {
                string = Trans.b("\u77ed\u8bed\u4e0d\u80fd\u4e3a\u7a7a\uff01");
            } else if (!al.f((String)object)) {
                string = Trans.b("\u4e0d\u80fd\u542b\u6709\u975e\u6cd5\u5b57\u7b26\uff01");
            }
            if (string != null) {
                az cfr_ignored_0 = this.c.a.l;
                az.a(al_0.b("LOGIN_ERR"));
                if (this.c.a.B != null) {
                    this.c.a.B.setText(string);
                    this.c.a.D.setText(string);
                    this.c.a.B.setVisible(true);
                    this.c.a.B.forceActive();
                    this.c.a.E.setFocus();
                    return;
                }
                this.c.a.B = new Shell(this.a, 34912);
                object = this.c.a.B;
                object.setText(string);
                object.addShellListener((ShellListener)this.c.a.i);
                object.addShellListener((ShellListener)new cg_0(this, (Shell)object));
                this.c.a.D = new Label((Composite)object, 0x1000000);
                this.c.a.D.setText(string);
                this.c.a.D.setBounds(object.getClientArea());
                this.c.a.E = new Button((Composite)object, 8);
                string = this.c.a.E;
                string.setText(Trans.b("\u786e\u5b9a(&o)"));
                string.setBounds(10, 10, 100, 40);
                ch_0 ch_02 = new ch_0(this, (Shell)object);
                string.addSelectionListener((SelectionListener)ch_02);
                object.open();
                return;
            }
            if (this.c.a.G == 0) {
                this.c.a.j.a(this.c.a.F, this.c.a.i, Integer.parseInt(((String)object).trim()));
            } else {
                this.c.a.j.a(this.c.a.F, this.c.a.i, ((String)object).trim());
            }
            this.a.close();
        }
    }
}

