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
import game.cl_0;
import game.co_0;
import game.cp_0;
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
 * Renamed from game.cN
 */
final class cn_0
implements KeyListener {
    private /* synthetic */ Text b;
    final /* synthetic */ Shell a;
    private /* synthetic */ cl_0 c;

    cn_0(cl_0 cl_02, Text text, Shell shell) {
        this.c = cl_02;
        this.b = text;
        this.a = shell;
    }

    public final void keyReleased(KeyEvent keyEvent) {
    }

    /*
     * Enabled aggressive block sorting
     */
    public final void keyPressed(KeyEvent object) {
        if (((KeyEvent)object).keyCode != 13) return;
        if (this.c.a.O != 0) {
            this.c.a.j.d(this.c.a.O, this.c.a.P, 0);
            this.a.close();
            return;
        }
        object = this.b.getText().trim();
        String string = null;
        if (((String)object).trim().equals("")) {
            string = Trans.b("\u8bf7\u8f93\u5165\u6570\u91cf\uff01");
        } else if (!al.a(((String)object).trim())) {
            string = Trans.b("\u8bf7\u6b63\u786e\u8f93\u5165\u6570\u91cf\uff01");
        }
        if (string == null) {
            this.c.a.j.d(0, this.c.a.P, Integer.parseInt(((String)object).trim()));
            this.a.close();
            return;
        }
        az cfr_ignored_0 = this.c.a.l;
        az.a(al_0.b("LOGIN_ERR"));
        if (this.c.a.I != null) {
            this.c.a.I.setText(string);
            this.c.a.K.setText(string);
            this.c.a.I.setVisible(true);
            this.c.a.I.forceActive();
            this.c.a.N.forceFocus();
            return;
        }
        this.c.a.I = new Shell(this.a, 34912);
        object = this.c.a.I;
        object.setText(string);
        object.addShellListener((ShellListener)this.c.a.i);
        object.addShellListener((ShellListener)new co_0(this, (Shell)object));
        this.c.a.K = new Label((Composite)object, 0x1000000);
        this.c.a.K.setText(string);
        this.c.a.K.setBounds(object.getClientArea());
        this.c.a.N = new Button((Composite)object, 8);
        string = this.c.a.N;
        string.setText(Trans.b("\u786e\u5b9a(&o)"));
        string.setBounds(10, 10, 100, 40);
        cp_0 cp_02 = new cp_0(this, (Shell)object);
        string.addSelectionListener((SelectionListener)cp_02);
        object.open();
    }
}

