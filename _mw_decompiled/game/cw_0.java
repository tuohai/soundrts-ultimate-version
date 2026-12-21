/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.SWT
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
import game.al_0;
import game.az;
import game.ct_0;
import game.cx_0;
import game.cy_0;
import game.r_0;
import org.eclipse.swt.SWT;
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
 * Renamed from game.cW
 */
final class cw_0
implements KeyListener {
    private /* synthetic */ Text b;
    private /* synthetic */ Text c;
    final /* synthetic */ Shell a;
    private /* synthetic */ Button d;
    private /* synthetic */ ct_0 e;

    cw_0(ct_0 ct_02, Text text, Text text2, Shell shell, Button button) {
        this.e = ct_02;
        this.b = text;
        this.c = text2;
        this.a = shell;
        this.d = button;
    }

    public final void keyReleased(KeyEvent keyEvent) {
    }

    public final void keyPressed(KeyEvent object) {
        if (object.getSource() == this.b) {
            if (((KeyEvent)object).keyCode == 0x1000001 || ((KeyEvent)object).keyCode == 0x1000003) {
                this.b.setSelection(this.b.getSelection().x, this.b.getSelection().x);
                return;
            }
            if ((((KeyEvent)object).stateMask & SWT.MODIFIER_MASK) == 262144 && ((KeyEvent)object).keyCode == 97) {
                this.b.selectAll();
                return;
            }
        } else if (object.getSource() == this.c && ((KeyEvent)object).keyCode == 13) {
            object = this.c.getText().trim();
            if (((String)object).equals("")) {
                return;
            }
            String string = null;
            if (((String)object).getBytes().length > 300) {
                string = Trans.b("\u6d88\u606f\u8fc7\u957f\uff01");
            }
            if (string != null) {
                az cfr_ignored_0 = this.e.a.l;
                az.a(al_0.b("LOGIN_ERR"));
                if (this.e.a.R != null) {
                    this.e.a.R.setText("");
                    this.e.a.Y.setText(string);
                    this.e.a.X.forceFocus();
                    this.e.a.R.setVisible(true);
                    this.e.a.R.forceActive();
                    this.e.a.R.setText(string);
                    return;
                }
                this.e.a.R = new Shell(this.a, 34912);
                object = this.e.a.R;
                object.setText(string);
                object.addShellListener((ShellListener)this.e.a.i);
                object.addShellListener((ShellListener)new cx_0(this, (Shell)object));
                this.e.a.Y = new Label((Composite)object, 0x1000000);
                this.e.a.Y.setText(string);
                this.e.a.Y.setBounds(object.getClientArea());
                this.e.a.X = new Button((Composite)object, 8);
                string = this.e.a.X;
                string.setText(Trans.b("\u786e\u5b9a(&o)"));
                string.setBounds(10, 10, 100, 40);
                cy_0 cy_02 = new cy_0(this, (Shell)object);
                string.addSelectionListener((SelectionListener)cy_02);
                object.open();
                return;
            }
            if (this.d.getSelection()) {
                this.a.close();
            } else {
                this.c.setText("");
            }
            r_0.a(this.e.a.Z.g, (String)object);
        }
    }
}

