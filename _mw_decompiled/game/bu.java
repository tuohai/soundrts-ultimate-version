/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Library
 *  com.sun.jna.Pointer
 *  com.sun.jna.ptr.ShortByReference
 */
package game;

import com.sun.jna.Library;
import com.sun.jna.Pointer;
import com.sun.jna.ptr.ShortByReference;
import game.ay_0;
import game.az_0;
import game.bb_0;
import game.bd;
import game.be;
import game.bj;
import game.bk;
import game.bl;
import game.bm;

interface bu
extends Library {
    public int ve_ttsInitialize(bb_0 var1, ay_0 var2);

    public int ve_ttsOpen(az_0 var1, Pointer var2, Pointer var3, ay_0 var4, Pointer var5);

    public int ve_ttsProcessText2Speech(az_0 var1, bd var2);

    public int ve_ttsStop(az_0 var1);

    public int ve_ttsPause(az_0 var1);

    public int ve_ttsResume(az_0 var1);

    public int ve_ttsSetParamList(az_0 var1, bk[] var2, short var3);

    public int ve_ttsGetParamList(az_0 var1, bk[] var2, short var3);

    public int ve_ttsGetLanguageList(az_0 var1, be[] var2, ShortByReference var3);

    public int ve_ttsGetVoiceList(az_0 var1, String var2, int var3, bm[] var4, ShortByReference var5);

    public int ve_ttsGetSpeechDBList(az_0 var1, String var2, int var3, String var4, bl[] var5, ShortByReference var6);

    public int ve_ttsClose(az_0 var1);

    public int ve_ttsUnInitialize(az_0 var1);

    public int ve_ttsSetOutDevice(az_0 var1, bj var2);
}

