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
import game.ed;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;

final class ec
implements Runnable {
    private /* synthetic */ int a;
    private /* synthetic */ Shell b;
    private /* synthetic */ Win c;

    ec(Win win, int n2, Shell shell) {
        this.c = win;
        this.a = n2;
        this.b = shell;
    }

    @Override
    public final void run() {
        if (this.a == 0 || this.a == 1) {
            String string = this.a == 0 ? Trans.b("\u9a8c\u8bc1\u7801\u5df2\u5931\u6548\uff01") : Trans.b("\u9a8c\u8bc1\u7801\u9519\u8bef\uff01");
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
            object = new ed(this, shell);
            string.addSelectionListener((SelectionListener)object);
            shell.open();
            shell.forceActive();
            return;
        }
        if (this.a == 2) {
            this.c.i.a(Trans.b("\u89d2\u8272\u5220\u9664\u6210\u529f"));
        }
    }
}

