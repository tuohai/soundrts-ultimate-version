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

/*
 * Renamed from game.ba
 */
public class ba_0
extends Structure {
    public short fmtVersion;
    public String pBinBrokerInfo;
    public Pointer pIHeap;
    public Pointer hHeap;
    public Pointer pICritSec;
    public Pointer hCSClass;
    public Pointer pIDataStream;
    public Pointer pIDataMapping;
    public Pointer hDataClass;
    public Pointer pILog;
    public Pointer hLog;
}

