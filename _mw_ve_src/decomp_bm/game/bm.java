/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Structure
 */
package game;

import com.sun.jna.Structure;

public final class bm
extends Structure {
    public byte[] szVersion = new byte[128];
    public byte[] szLanguage = new byte[128];
    public byte[] szVoiceName = new byte[128];
    public byte[] szVoiceAge = new byte[128];
    public byte[] szVoiceType = new byte[128];
    public short u16LangId;
}

