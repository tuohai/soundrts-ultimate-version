/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.KeyListener
 *  org.eclipse.swt.events.SelectionListener
 *  org.eclipse.swt.events.ShellListener
 *  org.eclipse.swt.events.TraverseListener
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
import game.dd;
import game.de;
import game.df;
import game.dg;
import game.dh;
import game.di;
import game.dl;
import game.s;
import java.util.ArrayList;
import org.eclipse.swt.events.KeyListener;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.events.TraverseListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.List;
import org.eclipse.swt.widgets.Listener;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class dc
implements Runnable {
    final /* synthetic */ s a;
    private /* synthetic */ int c;
    final /* synthetic */ Win b;

    dc(Win win, s s2, int n2) {
        this.b = win;
        this.a = s2;
        this.c = n2;
    }

    @Override
    public final void run() {
        if (this.b.aa != null) {
            this.b.ac.setText("");
            this.b.ad.setText("");
            this.b.ae.setText("");
            this.b.ad.forceFocus();
            this.b.ah.setSelection(this.a.o);
            this.b.af.removeAll();
            this.b.ag.removeAll();
            ArrayList arrayList = this.a.d();
            if (arrayList != null) {
                for (int i2 = 0; i2 < arrayList.size(); ++i2) {
                    this.b.ag.add((String)arrayList.get(i2));
                }
            }
            this.a.a(this.b.af, this.b.ac, this.b.ae, -1, this.b.aa, this.c);
            this.b.aa.setVisible(true);
            this.b.aa.forceActive();
            return;
        }
        Shell shell = this.b.aa = new Shell((Shell)this.b.i, 34912);
        shell.setText(Trans.b("\u597d\u53cb\u804a\u5929"));
        shell.addShellListener((ShellListener)this.b.i);
        shell.addShellListener((ShellListener)new dd(this, shell));
        Object object = new Label((Composite)shell, 0x1000000);
        object.setText(Trans.b("\u6d88\u606f"));
        object.setBounds(shell.getClientArea());
        this.b.ac = new Text((Composite)shell, 522);
        object = this.b.ac;
        object.setText("");
        object.setBounds(10, 10, 100, 100);
        object.addListener(15, (Listener)new de(this, (Text)object));
        Label label = new Label((Composite)shell, 0x1000000);
        label.setText(Trans.b("\u8f93\u5165"));
        label.setBounds(shell.getClientArea());
        this.b.ad = new Text((Composite)shell, 0);
        label = this.b.ad;
        label.setText("");
        label.setBounds(10, 10, 100, 40);
        Label label2 = new Label((Composite)shell, 0x1000000);
        label2.setText(Trans.b("\u5bf9\u8c61(&O)"));
        label2.setBounds(shell.getClientArea());
        this.b.ae = new Text((Composite)shell, 0);
        label2 = this.b.ae;
        label2.setText("");
        label2.setBounds(10, 10, 100, 40);
        label2.addListener(15, (Listener)new df(this, (Text)label2));
        label2.addListener(16, (Listener)new dg(this, (Text)label2));
        Button button = new Button((Composite)shell, 8);
        button.setText(Trans.b("\u53d1\u9001(&S)"));
        button.setBounds(10, 10, 100, 40);
        Button button2 = new Button((Composite)shell, 8);
        button2.setText(Trans.b("\u67e5\u770b\u4fe1\u606f(&I)"));
        button2.setBounds(10, 10, 100, 40);
        Button button3 = this.b.ah = new Button((Composite)shell, 32);
        button3.setText(Trans.b("\u53d1\u9001\u6d88\u606f\u540e\u5173\u95ed\u804a\u5929\u7a97\u53e3(&X)"));
        button3.setSelection(this.a.o);
        button3.setBounds(10, 10, 100, 40);
        Label label3 = new Label((Composite)shell, 0x1000000);
        label3.setText(Trans.b("\u4f1a\u8bdd\u8bb0\u5f55(&L)"));
        label3.setBounds(shell.getClientArea());
        this.b.af = new List((Composite)shell, 4);
        label3 = this.b.af;
        label3.setBounds(10, 10, 100, 40);
        Button button4 = new Button((Composite)shell, 8);
        button4.setText(Trans.b("\u9009\u62e9(&C)"));
        button4.setBounds(10, 10, 100, 40);
        Button button5 = new Button((Composite)shell, 8);
        button5.setText(Trans.b("\u5220\u9664(&D)"));
        button5.setBounds(10, 10, 100, 40);
        Button button6 = new Button((Composite)shell, 8);
        button6.setText(Trans.b("\u52a0\u5165\u9ed1\u540d\u5355(&J)"));
        button6.setBounds(10, 10, 100, 40);
        Label label4 = new Label((Composite)shell, 0x1000000);
        label4.setText(Trans.b("\u9ed1\u540d\u5355"));
        label4.setBounds(shell.getClientArea());
        this.b.ag = new List((Composite)shell, 4);
        label4 = this.b.ag;
        Object object2 = this.a.d();
        if (object2 != null) {
            for (int i3 = 0; i3 < ((ArrayList)object2).size(); ++i3) {
                label4.add((String)((ArrayList)object2).get(i3));
            }
        }
        label4.setBounds(10, 10, 100, 40);
        Button button7 = new Button((Composite)shell, 8);
        button7.setText(Trans.b("\u79fb\u51fa\u9ed1\u540d\u5355(&R)"));
        button7.setBounds(10, 10, 100, 40);
        this.a.a((List)label3, (Text)object, (Text)label2, -1, this.b.aa, this.c);
        object2 = new dh(this);
        object.addTraverseListener((TraverseListener)object2);
        label.addTraverseListener((TraverseListener)object2);
        label2.addTraverseListener((TraverseListener)object2);
        object2 = new di(this, (List)label3, (Text)object, (Text)label2, (Text)label, shell, button3);
        label3.addKeyListener((KeyListener)object2);
        object.addKeyListener((KeyListener)object2);
        label.addKeyListener((KeyListener)object2);
        label2.addKeyListener((KeyListener)object2);
        object = new dl(this, (List)label3, (Text)object, (Text)label2, button3, button, (Text)label, shell, button4, button5, button2, button6, (List)label4, button7);
        label3.addSelectionListener((SelectionListener)object);
        button.addSelectionListener((SelectionListener)object);
        button4.addSelectionListener((SelectionListener)object);
        button5.addSelectionListener((SelectionListener)object);
        button2.addSelectionListener((SelectionListener)object);
        button6.addSelectionListener((SelectionListener)object);
        button7.addSelectionListener((SelectionListener)object);
        button3.addSelectionListener((SelectionListener)object);
        shell.open();
        shell.forceActive();
        label.forceFocus();
    }
}

