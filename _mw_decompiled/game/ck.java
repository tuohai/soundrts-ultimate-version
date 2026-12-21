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
import game.cl;
import game.cm;
import game.r_0;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class ck
implements Runnable {
    final /* synthetic */ r_0 a;
    final /* synthetic */ Win b;

    ck(Win win, r_0 r_02) {
        this.b = win;
        this.a = r_02;
    }

    @Override
    public final void run() {
        this.b.y = true;
        r_0 r_02 = this.a;
        boolean bl2 = !al.b(r_02.f);
        Shell shell = new Shell((Shell)this.b.i, 34912);
        shell.setText(Trans.b("\u4fee\u6539\u7ed1\u5b9a\u90ae\u7bb1/\u624b\u673a"));
        shell.addShellListener((ShellListener)this.b.i);
        shell.addShellListener((ShellListener)new cl(this, shell));
        Button button = new Button((Composite)shell, 8);
        button.setText(Trans.b("\u53d1\u9001\u9a8c\u8bc1\u7801(&S)"));
        button.setBounds(10, 10, 100, 40);
        Label label = new Label((Composite)shell, 0x1000000);
        if (!bl2) {
            label.setText(Trans.b("\u586b\u5199\u539f\u90ae\u7bb1\u6536\u5230\u7684\u9a8c\u8bc1\u7801"));
        } else {
            label.setText(Trans.b("\u586b\u5199\u539f\u624b\u673a\u6536\u5230\u7684\u9a8c\u8bc1\u7801"));
        }
        label.setBounds(shell.getClientArea());
        Object object = new Text((Composite)shell, 0);
        object.setText("");
        object.setBounds(10, 10, 100, 40);
        label = new Button((Composite)shell, 8);
        label.setText(Trans.b("\u4e0b\u4e00\u6b65(&N)"));
        label.setBounds(10, 10, 100, 40);
        Button button2 = new Button((Composite)shell, 8);
        button2.setText(Trans.b("\u8fd4\u56de(&b)"));
        button2.setBounds(10, 10, 100, 40);
        object = new cm(this, button, shell, (Text)object, (Button)label);
        button.addSelectionListener((SelectionListener)object);
        label.addSelectionListener((SelectionListener)object);
        button2.addSelectionListener((SelectionListener)object);
        shell.open();
        shell.forceActive();
    }
}

