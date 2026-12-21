/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Pointer
 *  com.sun.jna.Structure
 *  com.sun.jna.WString
 *  game.bo
 */
package game;

import com.sun.jna.Pointer;
import com.sun.jna.Structure;
import com.sun.jna.WString;
import game.bo;

public class bp
extends Structure {
    public short fmtVersion;
    public short u16NbrOfDataInstall;
    public Pointer apDataInstall;
    public bo stHeap;
    public Pointer pDatPtr_Table;
    public String licenseToken;
    public int licenseTokenLen;
    public int licensor;
    public String sessionKey;
    public int sessionKeyLen;
    public WString szBinaryBroker;
    public WString szFileListFile;
    public int rfu1;
    public int rfu2;
}

