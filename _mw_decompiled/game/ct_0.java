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
 *  org.eclipse.swt.widgets.List
 *  org.eclipse.swt.widgets.Listener
 *  org.eclipse.swt.widgets.Shell
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.Trans;
import game.Win;
import game.cu_0;
import game.cv_0;
import game.cw_0;
import game.cz_0;
import game.s;
import org.eclipse.swt.events.KeyListener;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.List;
import org.eclipse.swt.widgets.Listener;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

/*
 * Renamed from game.cT
 */
final class ct_0
implements Runnable {
    final /* synthetic */ Win a;

    ct_0(Win win) {
        this.a = win;
    }

    @Override
    public final void run() {
        String string2;
        if (this.a.Q != null) {
            this.a.S.setText("");
            this.a.T.setText("");
            this.a.T.forceFocus();
            this.a.U.select(this.a.Z.x());
            this.a.W.setSelection(this.a.Z.o);
            this.a.V.select(0);
            this.a.Z.a(this.a.U, this.a.V, this.a.S);
            this.a.Q.setVisible(true);
            this.a.Q.forceActive();
            return;
        }
        Shell shell = this.a.Q = new Shell((Shell)this.a.i, 34912);
        shell.setText(Trans.b("\u9891\u9053\u804a\u5929"));
        shell.addShellListener((ShellListener)this.a.i);
        Object object = new Label((Composite)shell, 0x1000000);
        object.setText(Trans.b("\u6d88\u606f"));
        object.setBounds(shell.getClientArea());
        this.a.S = new Text((Composite)shell, 522);
        object = this.a.S;
        object.setText("");
        object.setBounds(10, 10, 100, 100);
        object.addListener(15, (Listener)new cu_0(this, (Text)object));
        Label label = new Label((Composite)shell, 0x1000000);
        label.setText(Trans.b("\u8f93\u5165"));
        label.setBounds(shell.getClientArea());
        this.a.T = new Text((Composite)shell, 0);
        label = this.a.T;
        label.setText("");
        label.setBounds(10, 10, 100, 40);
        Label label2 = new Label((Composite)shell, 0x1000000);
        label2.setText(Trans.b("\u9891\u9053"));
        label2.setBounds(shell.getClientArea());
        this.a.U = new List((Composite)shell, 4);
        label2 = this.a.U;
        s cfr_ignored_0 = this.a.Z;
        for (String string2 : s.a.keySet()) {
            label2.add(string2);
        }
        label2.setBounds(10, 10, 100, 40);
        label2.select(this.a.Z.x());
        string2 = new Button((Composite)shell, 8);
        string2.setText(Trans.b("\u53d1\u9001(&S)"));
        string2.setBounds(10, 10, 100, 40);
        Button button = this.a.W = new Button((Composite)shell, 32);
        button.setText(Trans.b("\u53d1\u9001\u6d88\u606f\u540e\u5173\u95ed\u804a\u5929\u7a97\u53e3(&X)"));
        button.setSelection(this.a.Z.o);
        button.setBounds(10, 10, 100, 40);
        Label label3 = new Label((Composite)shell, 0x1000000);
        label3.setText(Trans.b("\u663e\u793a"));
        label3.setBounds(shell.getClientArea());
        this.a.V = new List((Composite)shell, 4);
        label3 = this.a.V;
        label3.add(Trans.b("\u6240\u6709\u6d88\u606f"));
        label3.add(Trans.b("\u7cfb\u7edf\u6d88\u606f\u548c\u5e7f\u64ad"));
        label3.add(Trans.b("\u7cfb\u7edf\u5e7f\u64ad"));
        label3.setBounds(10, 10, 100, 40);
        label3.select(0);
        this.a.Z.a((List)label2, (List)label3, (Text)object);
        shell.addShellListener((ShellListener)new cv_0(this, shell));
        cw_0 cw_02 = new cw_0(this, (Text)object, (Text)label, shell, button);
        object.addKeyListener((KeyListener)cw_02);
        label.addKeyListener((KeyListener)cw_02);
        object = new cz_0(this, (List)label2, (List)label3, (Text)object, button, (Button)string2, (Text)label, shell);
        label2.addSelectionListener((SelectionListener)object);
        label3.addSelectionListener((SelectionListener)object);
        string2.addSelectionListener((SelectionListener)object);
        button.addSelectionListener((SelectionListener)object);
        shell.open();
        shell.forceActive();
        label.forceFocus();
    }
}

