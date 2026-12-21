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
import game.ef;
import game.eg;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class ee
implements Runnable {
    final /* synthetic */ Win a;

    ee(Win win) {
        this.a = win;
    }

    @Override
    public final void run() {
        this.a.x = true;
        Shell shell = new Shell((Shell)this.a.i, 34912);
        shell.setText(Trans.b("\u4fee\u6539\u5bc6\u7801"));
        shell.addShellListener((ShellListener)this.a.i);
        shell.addShellListener((ShellListener)new ef(this, shell));
        Object object = new Label((Composite)shell, 0x1000000);
        object.setText(Trans.b("\u5e10\u53f7"));
        object.setBounds(shell.getClientArea());
        object = new Text((Composite)shell, 0);
        object.setText("");
        object.setBounds(10, 10, 100, 40);
        Label label = new Label((Composite)shell, 0x1000000);
        label.setText(Trans.b("\u65e7\u5bc6\u7801"));
        label.setBounds(shell.getClientArea());
        label = new Text((Composite)shell, 0);
        label.setText("");
        label.setBounds(10, 10, 100, 40);
        Button button = new Button((Composite)shell, 8);
        button.setText(Trans.b("\u4e0b\u4e00\u6b65(&N)"));
        button.setBounds(10, 10, 100, 40);
        Button button2 = new Button((Composite)shell, 8);
        button2.setText(Trans.b("\u8fd4\u56de(&b)"));
        button2.setBounds(10, 10, 100, 40);
        object = new eg(this, button, (Text)object, (Text)label, shell);
        button.addSelectionListener((SelectionListener)object);
        button2.addSelectionListener((SelectionListener)object);
        shell.open();
        shell.forceActive();
    }
}

