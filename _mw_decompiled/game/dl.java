/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.events.SelectionEvent
 *  org.eclipse.swt.events.SelectionListener
 *  org.eclipse.swt.events.ShellListener
 *  org.eclipse.swt.widgets.Button
 *  org.eclipse.swt.widgets.Composite
 *  org.eclipse.swt.widgets.Label
 *  org.eclipse.swt.widgets.List
 *  org.eclipse.swt.widgets.Shell
 *  org.eclipse.swt.widgets.Text
 */
package game;

import game.Trans;
import game.al;
import game.al_0;
import game.az;
import game.dc;
import game.dm;
import game.dn;
import game.r_0;
import org.eclipse.swt.events.SelectionEvent;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.List;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class dl
implements SelectionListener {
    private /* synthetic */ List b;
    private /* synthetic */ Text c;
    private /* synthetic */ Text d;
    private /* synthetic */ Button e;
    private /* synthetic */ Button f;
    private /* synthetic */ Text g;
    final /* synthetic */ Shell a;
    private /* synthetic */ Button h;
    private /* synthetic */ Button i;
    private /* synthetic */ Button j;
    private /* synthetic */ Button k;
    private /* synthetic */ List l;
    private /* synthetic */ Button m;
    private /* synthetic */ dc n;

    dl(dc dc2, List list, Text text, Text text2, Button button, Button button2, Text text3, Shell shell, Button button3, Button button4, Button button5, Button button6, List list2, Button button7) {
        this.n = dc2;
        this.b = list;
        this.c = text;
        this.d = text2;
        this.e = button;
        this.f = button2;
        this.g = text3;
        this.a = shell;
        this.h = button3;
        this.i = button4;
        this.j = button5;
        this.k = button6;
        this.l = list2;
        this.m = button7;
    }

    /*
     * Unable to fully structure code
     */
    public final void widgetSelected(SelectionEvent var1_1) {
        block34: {
            block35: {
                if (var1_1.getSource() == this.b) {
                    this.n.a.a(this.b, this.c, this.d, this.b.getFocusIndex(), this.n.b.aa);
                    return;
                }
                if (var1_1.getSource() == this.e) {
                    this.n.a.a(this.e.getSelection());
                    return;
                }
                if (var1_1.getSource() != this.f) ** GOTO lbl68
                var1_1 = this.g.getText().trim();
                var2_6 = this.d.getText().trim();
                if (var1_1.equals("")) {
                    return;
                }
                var3_10 = null;
                if (var1_1.getBytes().length > 300) {
                    var3_10 = Trans.b("\u6d88\u606f\u8fc7\u957f\uff01");
                }
                var4_15 = 0;
                if (var3_10 != null) break block34;
                if (!var2_6.equals("")) break block35;
                var3_10 = Trans.b("\u8bf7\u586b\u5199\u73a9\u5bb6ID\u6216\u5728\u4f1a\u8bdd\u8bb0\u5f55\u9009\u62e9\u53d1\u9001\u5bf9\u8c61");
                break block34;
            }
            if (al.a((String)var2_6)) ** GOTO lbl-1000
            var5_18 = var2_6.indexOf("(");
            if (var5_18 == -1) {
                var3_10 = Trans.b("\u8bf7\u586b\u5199\u73a9\u5bb6ID\u6216\u5728\u4f1a\u8bdd\u8bb0\u5f55\u9009\u62e9\u53d1\u9001\u5bf9\u8c61");
            } else if (!al.a((String)(var2_6 = var2_6.substring(var5_18 + 1, var2_6.length()).replace(")", "")))) {
                var3_10 = Trans.b("\u8bf7\u586b\u5199\u73a9\u5bb6ID\u6216\u5728\u4f1a\u8bdd\u8bb0\u5f55\u9009\u62e9\u53d1\u9001\u5bf9\u8c61");
            } else lbl-1000:
            // 2 sources

            {
                var4_15 = Integer.parseInt((String)var2_6);
            }
        }
        if (var3_10 != null) {
            this.n.b.l;
            az.a(al_0.b("LOGIN_ERR"));
            if (this.n.b.ab != null) {
                this.n.b.ab.setText("");
                this.n.b.aj.setText(var3_10);
                this.n.b.ai.forceFocus();
                this.n.b.ab.setVisible(true);
                this.n.b.ab.forceActive();
                this.n.b.ab.setText(var3_10);
            } else {
                var5_19 = this.n.b.ab = new Shell(this.a, 34912);
                var5_19.setText(var3_10);
                var5_19.addShellListener((ShellListener)this.n.b.i);
                var5_19.addShellListener((ShellListener)new dm(this, var5_19));
                this.n.b.aj = new Label((Composite)var5_19, 0x1000000);
                this.n.b.aj.setText(var3_10);
                this.n.b.aj.setBounds(var5_19.getClientArea());
                this.n.b.ai = new Button((Composite)var5_19, 8);
                var1_1 = this.n.b.ai;
                var1_1.setText(Trans.b("\u786e\u5b9a(&o)"));
                var1_1.setBounds(10, 10, 100, 40);
                var2_6 = new dn(this, var5_19);
                var1_1.addSelectionListener((SelectionListener)var2_6);
                var5_19.open();
            }
        } else {
            this.n.a.d(var4_15);
            if (this.e.getSelection()) {
                this.a.close();
            } else {
                this.g.setText("");
                this.g.forceFocus();
            }
            r_0.b(var4_15, (String)var1_1);
            return;
lbl68:
            // 1 sources

            if (var1_1.getSource() == this.h) {
                if (this.b.getSelectionIndex() >= 0) {
                    var1_2 = this.b.getSelectionIndex();
                    this.n.a.a(this.b, this.c, this.d, var1_2, this.n.b.aa);
                    this.g.forceFocus();
                    return;
                }
            } else if (var1_1.getSource() == this.i) {
                if (this.b.getSelectionIndex() >= 0) {
                    var1_3 = this.b.getSelectionIndex();
                    this.c.setText("");
                    this.d.setText("");
                    this.n.a.c(var1_3);
                    return;
                }
            } else {
                if (var1_1.getSource() == this.j) {
                    var1_1 = this.d.getText().trim();
                    if (!var1_1.equals("")) {
                        var2_7 = 0;
                        if (al.a((String)var1_1)) {
                            var2_7 = Integer.parseInt((String)var1_1);
                        } else {
                            var3_11 = var1_1.indexOf("(");
                            if (var3_11 != -1 && al.a((String)(var1_1 = var1_1.substring(var3_11 + 1, var1_1.length()).replace(")", "")))) {
                                var2_7 = Integer.parseInt((String)var1_1);
                            }
                        }
                        if (var2_7 > 0) {
                            this.a.close();
                            r_0.a(0, 19, new int[]{13, 1, var2_7}, null);
                        }
                    }
                    return;
                }
                if (var1_1.getSource() == this.k) {
                    if (this.b.getSelectionIndex() >= 0) {
                        var1_4 = this.b.getSelectionIndex();
                        this.c.setText("");
                        this.d.setText("");
                        var3_12 = var1_4;
                        var2_8 = this.n.a;
                        var4_16 = (Integer)var2_8.j.get(var3_12);
                        if (var4_16 <= 0 || var2_8.l.containsKey(var4_16) || !var2_8.k.containsKey(var4_16)) {
                            v0 = null;
                        } else {
                            var3_13 = (String)var2_8.k.get(var4_16);
                            var2_8.l.put(var4_16, var3_13);
                            var2_8.a();
                            var2_8.b.a(0, Trans.b("\u5df2\u52a0\u5165"), 9);
                            v0 = var3_13 + "(" + var4_16 + ")";
                        }
                        var2_8 = v0;
                        this.n.a.c(var1_4);
                        if (var2_8 != null) {
                            this.l.add((String)var2_8);
                        }
                        return;
                    }
                } else if (var1_1.getSource() == this.m && this.l.getSelectionIndex() >= 0) {
                    var3_14 = this.l.getSelection()[0];
                    var2_9 = this.n.a;
                    var4_17 = var3_14.indexOf("(");
                    if (var4_17 != -1 && al.a((String)(var1_1 = var3_14.substring(var4_17 + 1, var3_14.length()).replace(")", "")))) {
                        var1_5 = Integer.parseInt((String)var1_1);
                        var2_9.l.remove(var1_5);
                        var2_9.a();
                        var2_9.b.a(0, Trans.b("\u5df2\u79fb\u51fa"), 9);
                    }
                    this.l.remove(this.l.getSelectionIndex());
                }
            }
        }
    }

    public final void widgetDefaultSelected(SelectionEvent selectionEvent) {
    }
}

