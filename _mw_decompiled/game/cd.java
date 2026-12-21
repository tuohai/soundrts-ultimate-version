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
import game.ce;
import game.cf;
import game.cg;
import game.ch;
import game.cj;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class cd
implements Runnable {
    private /* synthetic */ int c;
    final /* synthetic */ Shell a;
    final /* synthetic */ Win b;

    cd(Win win, int n2, Shell shell) {
        this.b = win;
        this.c = n2;
        this.a = shell;
    }

    @Override
    public final void run() {
        if (this.c == 0) {
            this.b.k.a(Trans.b("\u5bc6\u7801\u4fee\u6539\u6210\u529f"), 9);
            az cfr_ignored_0 = this.b.l;
            az.a(al_0.b("REGISTER_SUCCESS"));
            Shell shell = new Shell(this.a, 34912);
            shell.setText(Trans.b("\u5bc6\u7801\u4fee\u6539\u6210\u529f"));
            shell.addShellListener((ShellListener)this.b.i);
            shell.addShellListener((ShellListener)new ce(this));
            Label label = new Label((Composite)shell, 0x1000000);
            label.setText(Trans.b("\u606d\u559c\uff0c\u65b0\u7684\u5bc6\u7801\u5df2\u751f\u6548\uff01"));
            label.setBounds(shell.getClientArea());
            Button button = new Button((Composite)shell, 8);
            button.setText(Trans.b("\u786e\u5b9a(&o)"));
            button.setBounds(10, 10, 100, 40);
            cf cf2 = new cf(this, shell);
            button.addSelectionListener((SelectionListener)cf2);
            shell.open();
            return;
        }
        if (this.c == 1) {
            Shell shell = new Shell(this.a, 34912);
            shell.setText(Trans.b("\u586b\u5199\u65b0\u5bc6\u7801"));
            shell.addShellListener((ShellListener)this.b.i);
            shell.addShellListener((ShellListener)new cg(this));
            Label label = new Label((Composite)shell, 0x1000000);
            label.setText(Trans.b("\u8bf7\u8f93\u5165\u65b0\u5bc6\u7801\uff086-16\u4e2a\u5b57\u7b26\uff09"));
            label.setBounds(shell.getClientArea());
            Object object = new Text((Composite)shell, 0x400000);
            object.setText("");
            object.setBounds(10, 10, 100, 40);
            Label label2 = new Label((Composite)shell, 0x1000000);
            label2.setText(Trans.b("\u786e\u8ba4\u65b0\u5bc6\u7801"));
            label2.setBounds(shell.getClientArea());
            Text text = new Text((Composite)shell, 0x400000);
            text.setText("");
            text.setBounds(10, 10, 100, 40);
            label = new Button((Composite)shell, 8);
            label.setText(Trans.b("\u786e\u5b9a(&R)"));
            label.setBounds(10, 10, 100, 40);
            label2 = new Button((Composite)shell, 8);
            label2.setText(Trans.b("\u53d6\u6d88(&c)"));
            label2.setBounds(10, 10, 100, 40);
            object = new ch(this, (Button)label, (Text)object, text, shell);
            label.addSelectionListener((SelectionListener)object);
            label2.addSelectionListener((SelectionListener)object);
            shell.open();
            shell.forceActive();
            return;
        }
        if (this.c >= 2) {
            String string = this.c == 2 ? Trans.b("\u5e10\u53f7\u4e0d\u5b58\u5728\uff01") : (this.c == 3 ? Trans.b("\u9a8c\u8bc1\u7801\u9519\u8bef\uff01") : (this.c == 4 ? Trans.b("\u5bc6\u7801\u9519\u8bef\uff01") : (this.c == 5 ? Trans.b("\u9a8c\u8bc1\u7801\u8d85\u65f6\uff01") : (this.c == 6 ? Trans.b("\u975e\u6cd5\u64cd\u4f5c\uff01") : (this.c == 8 ? Trans.b("\u60a8\u521a\u627e\u56de\u8fc7\u5bc6\u7801\uff0c\u8bf7\u4e0d\u8981\u5728\u77ed\u65f6\u95f4\u5185\u591a\u6b21\u627e\u56de\uff01") : Trans.b("\u670d\u52a1\u5668\u9519\u8bef\uff01"))))));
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
            cj cj2 = new cj(this, shell);
            button.addSelectionListener((SelectionListener)cj2);
            shell.open();
            shell.forceActive();
        }
    }
}

