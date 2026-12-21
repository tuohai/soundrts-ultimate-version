/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.KeyListener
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
import game.ce_0;
import game.cf_0;
import game.ci_0;
import org.eclipse.swt.events.KeyListener;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.cD
 */
final class cd_0
implements Runnable {
    private /* synthetic */ String b;
    final /* synthetic */ Win a;

    cd_0(Win win, String string) {
        this.a = win;
        this.b = string;
    }

    @Override
    public final void run() {
        Object object = this.b.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "");
        this.a.k.a((String)object, 9);
        if (this.a.A != null) {
            this.a.A.setText("");
            this.a.C.setText((String)object);
            this.a.A.setVisible(true);
            this.a.A.forceActive();
            this.a.A.setText((String)object);
            return;
        }
        Shell shell = this.a.A = new Shell((Shell)this.a.i, 34912);
        shell.setText((String)object);
        shell.addShellListener((ShellListener)this.a.i);
        this.a.C = new Label((Composite)shell, 0x1000000);
        this.a.C.setText((String)object);
        this.a.C.setBounds(shell.getClientArea());
        object = new Text((Composite)shell, 0);
        object.setText("");
        object.setBounds(10, 10, 100, 40);
        shell.addShellListener((ShellListener)new ce_0(this, shell, (Text)object));
        Button button = new Button((Composite)shell, 8);
        button.setText(Trans.b("\u786e\u5b9a(&o)"));
        button.setBounds(10, 10, 100, 40);
        Button button2 = new Button((Composite)shell, 8);
        button2.setText(Trans.b("\u53d6\u6d88(&c)"));
        button2.setBounds(10, 10, 100, 40);
        cf_0 cf_02 = new cf_0(this, (Text)object, shell);
        object.addKeyListener((KeyListener)cf_02);
        object = new ci_0(this, button, (Text)object, shell);
        button.addSelectionListener((SelectionListener)object);
        button2.addSelectionListener((SelectionListener)object);
        shell.open();
        shell.forceActive();
    }
}

