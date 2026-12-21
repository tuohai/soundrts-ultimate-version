/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Library
 */
package game;

import com.sun.jna.Library;
import game.bb_0;
import game.bq;

interface ai
extends Library {
    public int vplatform_GetInterfaces(bb_0 var1, bq var2);

    public int vplatform_ReleaseInterfaces(bb_0 var1);
}

