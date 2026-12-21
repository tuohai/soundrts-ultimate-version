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
 *  org.eclipse.swt.widgets.List
 *  org.eclipse.swt.widgets.Shell
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.Trans;
import game.al_0;
import game.az;
import game.ct_0;
import game.da;
import game.db;
import game.r_0;
import game.s;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.List;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.cZ
 */
final class cz_0
implements SelectionListener {
    private /* synthetic */ List b;
    private /* synthetic */ List c;
    private /* synthetic */ Text d;
    private /* synthetic */ Button e;
    private /* synthetic */ Button f;
    private /* synthetic */ Text g;
    final /* synthetic */ Shell a;
    private /* synthetic */ ct_0 h;

    cz_0(ct_0 ct_02, List list, List list2, Text text, Button button, Button button2, Text text2, Shell shell) {
        this.h = ct_02;
        this.b = list;
        this.c = list2;
        this.d = text;
        this.e = button;
        this.f = button2;
        this.g = text2;
        this.a = shell;
    }

    /*
     * Enabled aggressive block sorting
     */
    public final void widgetSelected(SelectionEvent object) {
        if (object.getSource() == this.b) {
            String string = this.b.getItem(this.b.getFocusIndex());
            object = this.h.a.Z;
            this.h.a.Z.g = (Integer)s.a.get(string);
            this.h.a.Z.a(this.b, this.c, this.d);
            return;
        }
        if (object.getSource() == this.c) {
            this.h.a.Z.a(this.b, this.c, this.d);
            return;
        }
        if (object.getSource() == this.e) {
            this.h.a.Z.a(this.e.getSelection());
            return;
        }
        if (object.getSource() != this.f) {
            this.a.close();
            return;
        }
        object = this.g.getText().trim();
        if (((String)object).equals("")) {
            return;
        }
        String string = null;
        if (((String)object).getBytes().length > 300) {
            string = Trans.b("\u6d88\u606f\u8fc7\u957f\uff01");
        }
        if (string != null) {
            az cfr_ignored_0 = this.h.a.l;
            az.a(al_0.b("LOGIN_ERR"));
            if (this.h.a.R != null) {
                this.h.a.R.setText("");
                this.h.a.Y.setText(string);
                this.h.a.X.forceFocus();
                this.h.a.R.setVisible(true);
                this.h.a.R.forceActive();
                this.h.a.R.setText(string);
                return;
            }
            this.h.a.R = new Shell(this.a, 34912);
            object = this.h.a.R;
            object.setText(string);
            object.addShellListener((ShellListener)this.h.a.i);
            object.addShellListener((ShellListener)new da(this, (Shell)object));
            this.h.a.Y = new Label((Composite)object, 0x1000000);
            this.h.a.Y.setText(string);
            this.h.a.Y.setBounds(object.getClientArea());
            this.h.a.X = new Button((Composite)object, 8);
            string = this.h.a.X;
            string.setText(Trans.b("\u786e\u5b9a(&o)"));
            string.setBounds(10, 10, 100, 40);
            db db2 = new db(this, (Shell)object);
            string.addSelectionListener((SelectionListener)db2);
            object.open();
            object.forceActive();
            return;
        }
        if (this.e.getSelection()) {
            this.a.close();
        } else {
            this.g.setText("");
            this.g.forceFocus();
        }
        r_0.a(this.h.a.Z.g, (String)object);
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

