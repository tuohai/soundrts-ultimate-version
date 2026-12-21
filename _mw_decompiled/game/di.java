/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.eclipse.swt.SWT
 *  org.eclipse.swt.events.KeyEvent
 *  org.eclipse.swt.events.KeyListener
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
import game.dj;
import game.dk;
import game.r_0;
import org.eclipse.swt.SWT;
import org.eclipse.swt.events.KeyEvent;
import org.eclipse.swt.events.KeyListener;
import org.eclipse.swt.events.SelectionListener;
import org.eclipse.swt.events.ShellListener;
import org.eclipse.swt.widgets.Button;
import org.eclipse.swt.widgets.Composite;
import org.eclipse.swt.widgets.Label;
import org.eclipse.swt.widgets.List;
import org.eclipse.swt.widgets.Shell;
import org.eclipse.swt.widgets.Text;

final class di
implements KeyListener {
    private /* synthetic */ List b;
    private /* synthetic */ Text c;
    private /* synthetic */ Text d;
    private /* synthetic */ Text e;
    final /* synthetic */ Shell a;
    private /* synthetic */ Button f;
    private /* synthetic */ dc g;

    di(dc dc2, List list, Text text, Text text2, Text text3, Shell shell, Button button) {
        this.g = dc2;
        this.b = list;
        this.c = text;
        this.d = text2;
        this.e = text3;
        this.a = shell;
        this.f = button;
    }

    public final void keyReleased(KeyEvent keyEvent) {
    }

    /*
     * Unable to fully structure code
     */
    public final void keyPressed(KeyEvent var1_1) {
        block22: {
            block24: {
                block25: {
                    block23: {
                        block21: {
                            if (var1_1.getSource() != this.b) break block21;
                            if (var1_1.keyCode == 13 && this.b.getSelectionIndex() >= 0) {
                                var1_2 = this.b.getSelectionIndex();
                                this.g.a.a(this.b, this.c, this.d, var1_2, this.g.b.aa);
                                this.e.forceFocus();
                                return;
                            }
                            break block22;
                        }
                        if (var1_1.getSource() != this.c) break block23;
                        if (var1_1.keyCode == 0x1000001 || var1_1.keyCode == 0x1000003) {
                            this.c.setSelection(this.c.getSelection().x, this.c.getSelection().x);
                            return;
                        }
                        if ((var1_1.stateMask & SWT.MODIFIER_MASK) == 262144 && var1_1.keyCode == 97) {
                            this.c.selectAll();
                            return;
                        }
                        break block22;
                    }
                    if (var1_1.getSource() != this.e && var1_1.getSource() != this.d) break block22;
                    if (var1_1.getSource() == this.d) {
                        if (var1_1.keyCode == 0x1000001) {
                            if ((var1_1.stateMask & SWT.MODIFIER_MASK) == 262144) {
                                this.g.a.e(this.g.b.af, this.g.b.ac, this.g.b.ae, this.g.b.aa);
                            } else {
                                this.g.a.b(this.g.b.af, this.g.b.ac, this.g.b.ae, this.g.b.aa);
                            }
                        } else if (var1_1.keyCode == 0x1000002) {
                            if ((var1_1.stateMask & SWT.MODIFIER_MASK) == 262144) {
                                this.g.a.d(this.g.b.af, this.g.b.ac, this.g.b.ae, this.g.b.aa);
                            } else {
                                this.g.a.c(this.g.b.af, this.g.b.ac, this.g.b.ae, this.g.b.aa);
                            }
                        }
                    }
                    if (var1_1.keyCode != 13) break block22;
                    var1_1 = this.e.getText().trim();
                    var2_3 = this.d.getText().trim();
                    if (var1_1.equals("")) {
                        return;
                    }
                    var3_4 = null;
                    if (var1_1.getBytes().length > 300) {
                        var3_4 = Trans.b("\u6d88\u606f\u8fc7\u957f\uff01");
                    }
                    var4_5 = 0;
                    if (var3_4 != null) break block24;
                    if (!var2_3.equals("")) break block25;
                    var3_4 = Trans.b("\u8bf7\u586b\u5199\u73a9\u5bb6ID\u6216\u5728\u4f1a\u8bdd\u8bb0\u5f55\u9009\u62e9\u53d1\u9001\u5bf9\u8c61");
                    break block24;
                }
                if (al.a((String)var2_3)) ** GOTO lbl-1000
                var5_6 = var2_3.indexOf("(");
                if (var5_6 == -1) {
                    var3_4 = Trans.b("\u8bf7\u586b\u5199\u73a9\u5bb6ID\u6216\u5728\u4f1a\u8bdd\u8bb0\u5f55\u9009\u62e9\u53d1\u9001\u5bf9\u8c61");
                } else if (!al.a((String)(var2_3 = var2_3.substring(var5_6 + 1, var2_3.length()).replace(")", "")))) {
                    var3_4 = Trans.b("\u8bf7\u586b\u5199\u73a9\u5bb6ID\u6216\u5728\u4f1a\u8bdd\u8bb0\u5f55\u9009\u62e9\u53d1\u9001\u5bf9\u8c61");
                } else lbl-1000:
                // 2 sources

                {
                    var4_5 = Integer.parseInt((String)var2_3);
                }
            }
            if (var3_4 != null) {
                this.g.b.l;
                az.a(al_0.b("LOGIN_ERR"));
                if (this.g.b.ab != null) {
                    this.g.b.ab.setText("");
                    this.g.b.aj.setText(var3_4);
                    this.g.b.ai.forceFocus();
                    this.g.b.ab.setVisible(true);
                    this.g.b.ab.forceActive();
                    this.g.b.ab.setText(var3_4);
                    return;
                }
                var5_7 = this.g.b.ab = new Shell(this.a, 34912);
                var5_7.setText(var3_4);
                var5_7.addShellListener((ShellListener)this.g.b.i);
                var5_7.addShellListener((ShellListener)new dj(this, var5_7));
                this.g.b.aj = new Label((Composite)var5_7, 0x1000000);
                this.g.b.aj.setText(var3_4);
                this.g.b.aj.setBounds(var5_7.getClientArea());
                this.g.b.ai = new Button((Composite)var5_7, 8);
                var1_1 = this.g.b.ai;
                var1_1.setText(Trans.b("\u786e\u5b9a(&o)"));
                var1_1.setBounds(10, 10, 100, 40);
                var2_3 = new dk(this, var5_7);
                var1_1.addSelectionListener((SelectionListener)var2_3);
                var5_7.open();
                return;
            }
            if (this.f.getSelection()) {
                this.a.close();
            } else {
                this.g.a.d(var4_5);
                this.e.setText("");
                this.e.forceFocus();
            }
            r_0.b(var4_5, (String)var1_1);
        }
    }
}

