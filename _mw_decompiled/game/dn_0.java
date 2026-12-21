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
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.Trans;
import game.Win;
import game.al_0;
import game.az;
import game.do_0;
import game.dp_0;
import game.dq_0;
import game.ds_0;
import game.dt_0;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.dN
 */
final class dn_0
implements Runnable {
    private /* synthetic */ int c;
    final /* synthetic */ Shell a;
    final /* synthetic */ Win b;

    dn_0(Win win, int n2, Shell shell) {
        this.b = win;
        this.c = n2;
        this.a = shell;
    }

    @Override
    public final void run() {
        if (this.c == 0) {
            this.b.k.a(Trans.b("\u6ce8\u518c\u6210\u529f"), 9);
            az cfr_ignored_0 = this.b.l;
            az.a(al_0.b("REGISTER_SUCCESS"));
            Shell shell = new Shell(this.a, 34912);
            shell.setText(Trans.b("\u6ce8\u518c\u6210\u529f"));
            shell.addShellListener((ShellListener)this.b.i);
            shell.addShellListener((ShellListener)new do_0(this));
            Label label = new Label((Composite)shell, 0x1000000);
            label.setText(Trans.b("\u606d\u559c\u60a8\uff0c\u6ce8\u518c\u6210\u529f\uff01"));
            label.setBounds(shell.getClientArea());
            Button button = new Button((Composite)shell, 8);
            button.setText(Trans.b("\u786e\u5b9a(&o)"));
            button.setBounds(10, 10, 100, 40);
            dp_0 dp_02 = new dp_0(this, shell);
            button.addSelectionListener((SelectionListener)dp_02);
            shell.open();
            return;
        }
        if (this.c == 1) {
            Shell shell = new Shell(this.a, 34912);
            shell.setText(Trans.b("\u6ce8\u518c"));
            shell.addShellListener((ShellListener)this.b.i);
            Label label = new Label((Composite)shell, 0x1000000);
            label.setText(Trans.b("\u8bf7\u8f93\u5165\u5bc6\u7801\uff086-16\u4e2a\u5b57\u7b26\uff09"));
            label.setBounds(shell.getClientArea());
            Object object = new Text((Composite)shell, 0x400000);
            object.setText("");
            object.setBounds(10, 10, 100, 40);
            Label label2 = new Label((Composite)shell, 0x1000000);
            label2.setText(Trans.b("\u786e\u8ba4\u5bc6\u7801"));
            label2.setBounds(shell.getClientArea());
            Text text = new Text((Composite)shell, 0x400000);
            text.setText("");
            text.setBounds(10, 10, 100, 40);
            label = new Button((Composite)shell, 8);
            label.setText(Trans.b("\u6ce8\u518c(&R)"));
            label.setBounds(10, 10, 100, 40);
            label2 = new Button((Composite)shell, 8);
            label2.setText(Trans.b("\u53d6\u6d88(&c)"));
            label2.setBounds(10, 10, 100, 40);
            object = new dq_0(this, (Button)label, (Text)object, text, shell);
            label.addSelectionListener((SelectionListener)object);
            label2.addSelectionListener((SelectionListener)object);
            shell.addShellListener((ShellListener)new ds_0(this));
            shell.open();
            shell.forceActive();
            return;
        }
        if (this.c >= 2) {
            String string = this.c == 2 ? Trans.b("\u8be5\u5e10\u53f7\u5df2\u6ce8\u518c\u8fc7\u4e86\uff01") : (this.c == 3 ? Trans.b("\u9a8c\u8bc1\u7801\u9519\u8bef\uff01") : (this.c == 4 ? Trans.b("\u7981\u6b62\u6ce8\u518c\uff01") : (this.c == 5 ? Trans.b("\u9a8c\u8bc1\u7801\u8d85\u65f6\uff01") : (this.c == 6 ? Trans.b("\u975e\u6cd5\u64cd\u4f5c\uff01") : (this.c == 8 ? Trans.b("IP\u6ce8\u518c\u592a\u9891\u7e41\u4e86\uff01") : Trans.b("\u670d\u52a1\u5668\u9519\u8bef\uff01"))))));
            this.b.k.a(string, 9);
            az cfr_ignored_1 = this.b.l;
            az.a(al_0.b("LOGIN_ERR"));
            Shell shell = new Shell(this.a, 34912);
            shell.setText(string);
            shell.addShellListener((ShellListener)this.b.i);
            Label label = new Label((Composite)shell, 0x1000000);
            label.setText(string);
            label.setBounds(shell.getClientArea());
            Button button = new Button((Composite)shell, 8);
            button.setText(Trans.b("\u786e\u5b9a(&o)"));
            button.setBounds(10, 10, 100, 40);
            dt_0 dt_02 = new dt_0(this, shell);
            button.addSelectionListener((SelectionListener)dt_02);
            shell.open();
            shell.forceActive();
        }
    }
}

