/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.SelectionListener
 *  org.eclipse.swt.events.ShellListener
 *  org.eclipse.swt.widgets.Button
 *  org.eclipse.swt.widgets.Composite
 *  org.eclipse.swt.widgets.Label
 *  org.eclipse.swt.widgets.Listener
 *  org.eclipse.swt.widgets.Shell
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.Trans;
import game.Win;
import game.al_0;
import game.az;
import game.ca_0;
import game.cs;
import game.ct;
import game.cu;
import game.r_0;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Listener;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class cr
implements Runnable {
    private /* synthetic */ int d;
    final /* synthetic */ Shell a;
    final /* synthetic */ r_0 b;
    final /* synthetic */ Win c;

    cr(Win win, int n2, Shell shell, r_0 r_02) {
        this.c = win;
        this.d = n2;
        this.a = shell;
        this.b = r_02;
    }

    @Override
    public final void run() {
        if (this.d == 2) {
            Shell shell = new Shell(this.a, 34912);
            shell.setText(Trans.b("\u9a8c\u8bc1\u7ed1\u5b9a\u65b0\u5e10\u53f7"));
            shell.addShellListener((ShellListener)this.c.i);
            shell.addShellListener((ShellListener)new cs(this));
            Object object = new Label((Composite)shell, 0x1000000);
            object.setText(Trans.b("\u65b0\u624b\u673a\u53f7\u6216\u90ae\u7bb1\u5730\u5740"));
            object.setBounds(shell.getClientArea());
            Text text = new Text((Composite)shell, 0);
            text.setText("");
            text.setBounds(10, 10, 100, 40);
            text.addListener(15, (Listener)new ct(this, text));
            Button button = new Button((Composite)shell, 8);
            button.setText(Trans.b("\u53d1\u9001\u9a8c\u8bc1\u7801(&S)"));
            button.setBounds(10, 10, 100, 40);
            Label label = new Label((Composite)shell, 0x1000000);
            label.setText(Trans.b("\u586b\u5199\u9a8c\u8bc1\u7801"));
            label.setBounds(shell.getClientArea());
            object = new Text((Composite)shell, 0);
            object.setText("");
            object.setBounds(10, 10, 100, 40);
            label = new Button((Composite)shell, 8);
            label.setText(Trans.b("\u786e\u5b9a(&R)"));
            label.setBounds(10, 10, 100, 40);
            Button button2 = new Button((Composite)shell, 8);
            button2.setText(Trans.b("\u53d6\u6d88(&c)"));
            button2.setBounds(10, 10, 100, 40);
            object = new cu(this, button, text, shell, (Text)object, (Button)label);
            button.addSelectionListener((SelectionListener)object);
            label.addSelectionListener((SelectionListener)object);
            button2.addSelectionListener((SelectionListener)object);
            shell.open();
            shell.forceActive();
            return;
        }
        String string = null;
        if (this.d == 0) {
            string = Trans.b("\u9a8c\u8bc1\u7801\u8d85\u65f6\uff01");
        } else if (this.d == 1) {
            string = Trans.b("\u9a8c\u8bc1\u7801\u9519\u8bef\uff01");
        }
        if (string != null) {
            this.c.k.a(string, 9);
            az cfr_ignored_0 = this.c.l;
            az.a(al_0.b("LOGIN_ERR"));
            Shell shell = new Shell(this.a, 34912);
            shell.setText(string);
            shell.addShellListener((ShellListener)this.c.i);
            Label label = new Label((Composite)shell, 0x1000000);
            label.setText(string);
            label.setBounds(shell.getClientArea());
            Button button = new Button((Composite)shell, 8);
            button.setText(Trans.b("\u786e\u5b9a(&o)"));
            button.setBounds(10, 10, 100, 40);
            ca_0 ca_02 = new ca_0(this, shell);
            button.addSelectionListener((SelectionListener)ca_02);
            shell.open();
            shell.forceActive();
        }
    }
}

