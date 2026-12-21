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
import game.cm_0;
import game.cn_0;
import game.cq_0;
import org.eclipse.swt.events.KeyListener;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.cL
 */
final class cl_0
implements Runnable {
    private /* synthetic */ int b;
    private /* synthetic */ String c;
    final /* synthetic */ Win a;

    cl_0(Win win, int n2, String string) {
        this.a = win;
        this.b = n2;
        this.c = string;
    }

    @Override
    public final void run() {
        Object object = this.b == 0 ? Trans.e("\u8bf7\u8f93\u5165\u8981\u4e22\u5f03\u7684" + this.c.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "") + "\u6570\u91cf") : (this.b == 1 ? Trans.e("\u60a8\u786e\u5b9a\u8981\u4e22\u6389\u88c5\u5907(" + this.c.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "") + ")\u5417\uff1f") : (this.b == 2 ? Trans.e("\u60a8\u786e\u5b9a\u8981\u4e22\u6389\u878d\u5408\u517d(" + this.c.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "") + ")\u5417\uff1f") : Trans.e("\u60a8\u786e\u5b9a\u8981\u653e\u751f\u5ba0\u7269(" + this.c.replaceAll("lzs0lzs([01]{0,1}[0-9]{1,9})lzs1lzs", "") + ")\u5417\uff1f")));
        if (this.a.H != null) {
            this.a.H.setText("");
            this.a.J.setText((String)object);
            if (this.b == 0) {
                this.a.L.setText("");
                this.a.L.forceFocus();
                this.a.L.setVisible(true);
            } else {
                this.a.L.setVisible(false);
                this.a.M.forceFocus();
            }
            this.a.H.setVisible(true);
            this.a.H.forceActive();
            this.a.H.setText((String)object);
            return;
        }
        Shell shell = this.a.H = new Shell((Shell)this.a.i, 34912);
        shell.setText((String)object);
        shell.addShellListener((ShellListener)this.a.i);
        shell.addShellListener((ShellListener)new cm_0(this, shell));
        this.a.J = new Label((Composite)shell, 0x1000000);
        this.a.J.setText((String)object);
        this.a.J.setBounds(shell.getClientArea());
        this.a.L = new Text((Composite)shell, 0);
        object = this.a.L;
        object.setText("");
        object.setBounds(10, 10, 100, 40);
        if (this.b != 0) {
            object.setVisible(false);
        }
        Button button = this.a.M = new Button((Composite)shell, 8);
        button.setText(Trans.b("\u786e\u5b9a(&o)"));
        button.setBounds(10, 10, 100, 40);
        Button button2 = new Button((Composite)shell, 8);
        button2.setText(Trans.b("\u53d6\u6d88(&c)"));
        button2.setBounds(10, 10, 100, 40);
        cn_0 cn_02 = new cn_0(this, (Text)object, shell);
        object.addKeyListener((KeyListener)cn_02);
        object = new cq_0(this, button, (Text)object, shell);
        button.addSelectionListener((SelectionListener)object);
        button2.addSelectionListener((SelectionListener)object);
        shell.open();
        shell.forceActive();
    }
}

