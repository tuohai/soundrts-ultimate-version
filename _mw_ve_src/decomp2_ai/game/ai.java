/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Library
 *  game.bb
 *  game.bq
 */
package game;

import com.sun.jna.Library;
import game.bb;
import game.bq;

interface ai
extends Library {
    public int vplatform_GetInterfaces(bb var1, bq var2);

    public int vplatform_ReleaseInterfaces(bb var1);
}

