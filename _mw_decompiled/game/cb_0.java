/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.SelectionListener
 *  org.eclipse.swt.events.ShellListener
 *  org.eclipse.swt.widgets.Button
 *  org.eclipse.swt.widgets.Composite
 *  org.eclipse.swt.widgets.Label
 *  org.eclipse.swt.widgets.Shell
 */
package game;

import game.Trans;
import game.Win;
import game.al_0;
import game.az;
import game.cc_0;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;

/*
 * Renamed from game.cB
 */
final class cb_0
implements Runnable {
    private /* synthetic */ int a;
    private /* synthetic */ Shell b;
    private /* synthetic */ Win c;

    cb_0(Win win, int n2, Shell shell) {
        this.c = win;
        this.a = n2;
        this.b = shell;
    }

    @Override
    public final void run() {
        String string = null;
        if (this.a == 0) {
            string = Trans.b("\u9a8c\u8bc1\u7801\u8d85\u65f6\uff01");
        } else if (this.a == 1) {
            string = Trans.b("\u9a8c\u8bc1\u7801\u9519\u8bef\uff01");
        } else if (this.a == 4) {
            string = Trans.b("\u5e10\u53f7\u6709\u8bef\uff01");
        } else if (this.a == 5) {
            string = Trans.b("\u8be5\u5e10\u53f7\u5df2\u6ce8\u518c\u8fc7\u4e86\uff01");
        } else if (this.a == 6) {
            string = Trans.b("\u975e\u6cd5\u64cd\u4f5c\uff01");
        } else if (this.a == 7) {
            string = Trans.b("\u7cfb\u7edf\u9519\u8bef\uff01");
        }
        if (string != null) {
            this.c.k.a(string, 9);
            az cfr_ignored_0 = this.c.l;
            az.a(al_0.b("LOGIN_ERR"));
            Shell shell = new Shell(this.b, 34912);
            shell.setText(string);
            shell.addShellListener((ShellListener)this.c.i);
            Object object = new Label((Composite)shell, 0x1000000);
            object.setText(string);
            object.setBounds(shell.getClientArea());
            string = new Button((Composite)shell, 8);
            string.setText(Trans.b("\u786e\u5b9a(&o)"));
            string.setBounds(10, 10, 100, 40);
            object = new cc_0(this, shell);
            string.addSelectionListener((SelectionListener)object);
            shell.open();
            shell.forceActive();
        }
    }
}

