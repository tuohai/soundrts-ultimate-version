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
import game.bw_0;
import game.bx_0;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.bV
 */
final class bv_0
implements Runnable {
    final /* synthetic */ Win a;

    bv_0(Win win) {
        this.a = win;
    }

    @Override
    public final void run() {
        this.a.x = true;
        Shell shell = new Shell((Shell)this.a.i, 34912);
        shell.setText(Trans.b("\u627e\u56de\u5bc6\u7801"));
        shell.addShellListener((ShellListener)this.a.i);
        shell.addShellListener((ShellListener)new bw_0(this, shell));
        Object object = new Label((Composite)shell, 0x1000000);
        object.setText(Trans.b("\u5e10\u53f7"));
        object.setBounds(shell.getClientArea());
        object = new Text((Composite)shell, 0);
        object.setText("");
        object.setBounds(10, 10, 100, 40);
        Button button = new Button((Composite)shell, 8);
        button.setText(Trans.b("\u53d1\u9001\u9a8c\u8bc1\u7801(&S)"));
        button.setBounds(10, 10, 100, 40);
        Label label = new Label((Composite)shell, 0x1000000);
        label.setText(Trans.b("\u586b\u5199\u9a8c\u8bc1\u7801"));
        label.setBounds(shell.getClientArea());
        label = new Text((Composite)shell, 0);
        label.setText("");
        label.setBounds(10, 10, 100, 40);
        Button button2 = new Button((Composite)shell, 8);
        button2.setText(Trans.b("\u4e0b\u4e00\u6b65(&N)"));
        button2.setBounds(10, 10, 100, 40);
        Button button3 = new Button((Composite)shell, 8);
        button3.setText("\u8fd4\u56de(&b)");
        button3.setBounds(10, 10, 100, 40);
        object = new bx_0(this, button, (Text)object, shell, (Text)label, button2);
        button.addSelectionListener((SelectionListener)object);
        button2.addSelectionListener((SelectionListener)object);
        button3.addSelectionListener((SelectionListener)object);
        shell.open();
        shell.forceActive();
    }
}

