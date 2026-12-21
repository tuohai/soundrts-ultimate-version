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
import game.de_0;
import game.df_0;
import game.dg_0;
import game.dh_0;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Listener;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.dD
 */
final class dd_0
implements Runnable {
    final /* synthetic */ Win a;

    dd_0(Win win) {
        this.a = win;
    }

    @Override
    public final void run() {
        this.a.t = true;
        Shell shell = new Shell((Shell)this.a.i, 34912);
        shell.setText(Trans.b("\u6ce8\u518c"));
        shell.addShellListener((ShellListener)this.a.i);
        shell.addShellListener((ShellListener)new de_0(this, shell));
        Object object = new Label((Composite)shell, 0x1000000);
        object.setText(Trans.b("\u624b\u673a\u53f7\u6216\u90ae\u7bb1\u5730\u5740"));
        object.setBounds(shell.getClientArea());
        object = new Text((Composite)shell, 0);
        object.setText("");
        object.setBounds(10, 10, 100, 40);
        object.addListener(15, (Listener)new df_0(this, (Text)object));
        Button button = new Button((Composite)shell, 8);
        button.setText(Trans.b("\u53d1\u9001\u9a8c\u8bc1\u7801(&S)"));
        button.setBounds(10, 10, 100, 40);
        Label label = new Label((Composite)shell, 0x1000000);
        label.setText(Trans.b("\u8bf7\u586b\u5199\u6536\u5230\u7684\u9a8c\u8bc1\u7801"));
        label.setBounds(shell.getClientArea());
        label = new Text((Composite)shell, 0);
        label.setText("");
        label.setBounds(10, 10, 100, 40);
        label.addListener(15, (Listener)new dg_0(this, (Text)label));
        Button button2 = new Button((Composite)shell, 8);
        button2.setText(Trans.b("\u4e0b\u4e00\u6b65(&N)"));
        button2.setBounds(10, 10, 100, 40);
        Button button3 = new Button((Composite)shell, 8);
        button3.setText(Trans.b("\u8fd4\u56de(&b)"));
        button3.setBounds(10, 10, 100, 40);
        object = new dh_0(this, button, (Text)object, shell, (Text)label, button2);
        button.addSelectionListener((SelectionListener)object);
        button2.addSelectionListener((SelectionListener)object);
        button3.addSelectionListener((SelectionListener)object);
        shell.open();
        shell.forceActive();
    }
}

