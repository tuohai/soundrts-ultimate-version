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
import game.al;
import game.dv_0;
import game.dw_0;
import game.r_0;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.dU
 */
final class du_0
implements Runnable {
    final /* synthetic */ r_0 a;
    final /* synthetic */ Win b;

    du_0(Win win, r_0 r_02) {
        this.b = win;
        this.a = r_02;
    }

    @Override
    public final void run() {
        this.b.u = true;
        r_0 r_02 = this.a;
        int n2 = al.b(r_02.f) ? 0 : 1;
        Shell shell = new Shell((Shell)this.b.i, 34912);
        shell.setText(Trans.b("\u5220\u9664\u89d2\u8272"));
        shell.addShellListener((ShellListener)this.b.i);
        shell.addShellListener((ShellListener)new dv_0(this, shell));
        Button button = new Button((Composite)shell, 8);
        if (n2 == 0) {
            button.setText(Trans.b("\u53d1\u9001\u90ae\u7bb1\u9a8c\u8bc1\u7801(&S)"));
        } else {
            button.setText(Trans.b("\u53d1\u9001\u624b\u673a\u9a8c\u8bc1\u7801(&S)"));
        }
        button.setBounds(10, 10, 100, 40);
        Label label = new Label((Composite)shell, 0x1000000);
        if (n2 == 0) {
            label.setText(Trans.b("\u90ae\u7bb1\u9a8c\u8bc1\u7801"));
        } else {
            label.setText(Trans.b("\u624b\u673a\u9a8c\u8bc1\u7801"));
        }
        label.setBounds(shell.getClientArea());
        label = new Text((Composite)shell, 0);
        label.setText("");
        label.setBounds(10, 10, 100, 40);
        Button button2 = new Button((Composite)shell, 8);
        button2.setText(Trans.b("\u5220\u9664(&N)"));
        button2.setBounds(10, 10, 100, 40);
        Button button3 = new Button((Composite)shell, 8);
        button3.setText(Trans.b("\u8fd4\u56de(&b)"));
        button3.setBounds(10, 10, 100, 40);
        dw_0 dw_02 = new dw_0(this, button, (Text)label, button2, n2, shell);
        button.addSelectionListener((SelectionListener)dw_02);
        button2.addSelectionListener((SelectionListener)dw_02);
        button3.addSelectionListener((SelectionListener)dw_02);
        shell.open();
        shell.forceActive();
    }
}

