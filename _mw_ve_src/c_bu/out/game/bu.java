/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  com.sun.jna.Library
 *  com.sun.jna.Pointer
 *  com.sun.jna.ptr.ShortByReference
 *  game.aY
 *  game.aZ
 *  game.bb
 *  game.bd
 *  game.be
 *  game.bj
 *  game.bk
 *  game.bl
 *  game.bm
 */
package game;

import com.sun.jna.Library;
import com.sun.jna.Pointer;
import com.sun.jna.ptr.ShortByReference;
import game.aY;
import game.aZ;
import game.bb;
import game.bd;
import game.be;
import game.bj;
import game.bk;
import game.bl;
import game.bm;

interface bu
extends Library {
    public int ve_ttsInitialize(bb var1, aY var2);

    public int ve_ttsOpen(aZ var1, Pointer var2, Pointer var3, aY var4, Pointer var5);

    public int ve_ttsProcessText2Speech(aZ var1, bd var2);

    public int ve_ttsStop(aZ var1);

    public int ve_ttsPause(aZ var1);

    public int ve_ttsResume(aZ var1);

    public int ve_ttsSetParamList(aZ var1, bk[] var2, short var3);

    public int ve_ttsGetParamList(aZ var1, bk[] var2, short var3);

    public int ve_ttsGetLanguageList(aZ var1, be[] var2, ShortByReference var3);

    public int ve_ttsGetVoiceList(aZ var1, String var2, int var3, bm[] var4, ShortByReference var5);

    public int ve_ttsGetSpeechDBList(aZ var1, String var2, int var3, String var4, bl[] var5, ShortByReference var6);

    public int ve_ttsClose(aZ var1);

    public int ve_ttsUnInitialize(aZ var1);

    public int ve_ttsSetOutDevice(aZ var1, bj var2);
}

