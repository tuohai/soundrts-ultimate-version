/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Pointer
 *  com.sun.jna.Structure
 */
package game;

import com.sun.jna.Pointer;
import com.sun.jna.Structure;

public class bg
extends Structure {
    public int eAudioFormat;
    public int ulPcmBufLen;
    public Pointer pOutPcmBuf;
    public int ulMrkListLen;
    public Pointer pMrkList;
}

