/*
 * Decompiled with CFR 0.152.
 */
package game;

import game.al;
import game.ao_0;
import java.io.File;
import java.io.FileInputStream;
import java.util.HashMap;
import java.util.Map;

public class Trans {
    public static HashMap a = new HashMap<String, String>();
    public static HashMap b;
    private static ao_0 c;

    public static void a() {
        File file;
        Object object;
        Object object2;
        Object object3;
        ao_0 ao_02;
        String[] stringArray;
        Object object4;
        Object object5 = new File("language/lang.txt");
        if (!((File)object5).exists()) {
            c = new ao_0();
            return;
        }
        ao_0 ao_03 = new ao_0();
        int n2 = (int)((File)object5).length();
        Object[] objectArray = new byte[n2];
        object5 = new FileInputStream((File)object5);
        ((FileInputStream)object5).read((byte[])objectArray);
        ((FileInputStream)object5).close();
        String string = new String((byte[])objectArray);
        object5 = new File("language/" + string + "/style.txt");
        if (((File)object5).exists()) {
            n2 = (int)((File)object5).length();
            objectArray = new byte[n2];
            object5 = new FileInputStream((File)object5);
            ((FileInputStream)object5).read((byte[])objectArray);
            ((FileInputStream)object5).close();
            object4 = objectArray[0] == -17 && objectArray[1] == -69 && objectArray[2] == -65 ? new String((byte[])objectArray, 3, n2 - 3, "UTF-8") : new String((byte[])objectArray, "UTF-8");
            stringArray = ((String)object4).split("\r\n");
            for (int i2 = 0; i2 < stringArray.length; ++i2) {
                if (stringArray[i2].length() < 10 || stringArray[i2].indexOf("=") == -1) continue;
                n2 = stringArray[i2].indexOf("=");
                ao_02 = ao_03;
                ao_02.a.put(stringArray[i2].substring(0, n2).trim(), stringArray[i2].substring(n2 + 1, stringArray[i2].length()).trim());
            }
        }
        if (((File)(object3 = new File("language/" + string + "/basic.txt"))).exists() && (n2 = (int)((File)object3).length()) > 3) {
            objectArray = new byte[n2];
            object3 = new FileInputStream((File)object3);
            ((FileInputStream)object3).read((byte[])objectArray);
            ((FileInputStream)object3).close();
            object4 = objectArray[0] == -17 && objectArray[1] == -69 && objectArray[2] == -65 ? new String((byte[])objectArray, 3, objectArray.length - 3, "UTF-8") : new String((byte[])objectArray, "UTF-8");
            object4 = ((String)object4).replaceAll("(\r\n){3,100}", "\r\n\r\n");
            stringArray = ((String)object4).split("\r\n\r\n");
            for (int i3 = 0; i3 < stringArray.length; ++i3) {
                String[] stringArray2 = stringArray[i3].split("\r\n");
                if (stringArray2.length < 2) continue;
                ao_02 = ao_03;
                ao_02.b.put(stringArray2[0], stringArray2[1]);
            }
        }
        if (((File)(object2 = new File("language/" + string + "/mapname.txt"))).exists() && (n2 = (int)((File)object2).length()) > 3) {
            objectArray = new byte[n2];
            object2 = new FileInputStream((File)object2);
            ((FileInputStream)object2).read((byte[])objectArray);
            ((FileInputStream)object2).close();
            object4 = objectArray[0] == -17 && objectArray[1] == -69 && objectArray[2] == -65 ? new String((byte[])objectArray, 3, objectArray.length - 3, "UTF-8") : new String((byte[])objectArray, "UTF-8");
            object4 = ((String)object4).replaceAll("(\r\n){3,100}", "\r\n\r\n");
            stringArray = ((String)object4).split("\r\n\r\n");
            for (int i4 = 0; i4 < stringArray.length; ++i4) {
                String[] stringArray3 = stringArray[i4].split("\r\n");
                if (stringArray3.length < 2) continue;
                ao_02 = ao_03;
                ao_02.c.put(stringArray3[0], stringArray3[1]);
            }
        }
        if (((File)(object = new File("language/" + string + "/terrain.txt"))).exists() && (n2 = (int)((File)object).length()) > 3) {
            objectArray = new byte[n2];
            object = new FileInputStream((File)object);
            ((FileInputStream)object).read((byte[])objectArray);
            ((FileInputStream)object).close();
            object4 = objectArray[0] == -17 && objectArray[1] == -69 && objectArray[2] == -65 ? new String((byte[])objectArray, 3, objectArray.length - 3, "UTF-8") : new String((byte[])objectArray, "UTF-8");
            object4 = ((String)object4).replaceAll("(\r\n){3,100}", "\r\n\r\n");
            stringArray = ((String)object4).split("\r\n\r\n");
            for (int i5 = 0; i5 < stringArray.length; ++i5) {
                String[] stringArray4 = stringArray[i5].split("\r\n");
                if (stringArray4.length < 2) continue;
                ao_02 = ao_03;
                ao_02.d.put(stringArray4[0], stringArray4[1]);
            }
        }
        if ((file = new File("language/" + string + "/more/")).exists()) {
            object4 = file.listFiles();
            for (int i6 = 0; i6 < ((File[])object4).length; ++i6) {
                if (object4[i6].isDirectory() || (n2 = (int)object4[i6].length()) <= 3) continue;
                objectArray = new byte[n2];
                Object object6 = new FileInputStream((File)object4[i6]);
                ((FileInputStream)object6).read((byte[])objectArray);
                ((FileInputStream)object6).close();
                object6 = objectArray[0] == -17 && objectArray[1] == -69 && objectArray[2] == -65 ? new String((byte[])objectArray, 3, objectArray.length - 3, "UTF-8") : new String((byte[])objectArray, "UTF-8");
                object6 = ((String)object6).replaceAll("(\r\n){3,100}", "\r\n\r\n");
                String[] stringArray5 = ((String)object6).split("\r\n\r\n");
                for (int i7 = 0; i7 < stringArray5.length; ++i7) {
                    String[] stringArray6 = stringArray5[i7].split("\r\n");
                    objectArray = stringArray6;
                    if (stringArray6.length < 2) continue;
                    if (objectArray[0].indexOf("{i}") != -1 || objectArray[0].indexOf("{d}") != -1 || objectArray[0].indexOf("{s}") != -1) {
                        string = objectArray[0].replace("{d}", "(-?\\d+\\.?\\d*)").replace("{s}", "([a-zA-Z\\s\u4e00-\u9fa5]+)");
                        ao_02 = ao_03;
                        ao_02.f.put(string, objectArray[1]);
                        continue;
                    }
                    ao_02 = ao_03;
                    ao_02.e.put(objectArray[0], objectArray[1]);
                }
            }
        }
        c = ao_03;
    }

    public static String a(String string) {
        ao_0 ao_02 = c;
        return (String)ao_02.a.get(string);
    }

    public static String b(String string) {
        ao_0 ao_02 = c;
        if (ao_02.b.containsKey(string)) {
            ao_02 = c;
            return (String)ao_02.b.get(string);
        }
        return string;
    }

    public static String c(String string) {
        ao_0 ao_02 = c;
        if (ao_02.c.containsKey(string)) {
            ao_02 = c;
            return (String)ao_02.c.get(string);
        }
        return string;
    }

    public static String d(String string) {
        ao_0 ao_02 = c;
        if (ao_02.d.containsKey(string)) {
            ao_02 = c;
            return (String)ao_02.d.get(string);
        }
        return string;
    }

    public static String e(String string) {
        Object object = c;
        if (((ao_0)object).e.containsKey(string)) {
            object = c;
            return (String)((ao_0)object).e.get(string);
        }
        object = c;
        object = ((ao_0)object).f.entrySet().iterator();
        while (object.hasNext()) {
            Map.Entry entry = (Map.Entry)object.next();
            String string2 = (String)entry.getKey();
            if (!al.a(string2, string)) continue;
            object = (String)entry.getValue();
            return string.replaceAll(string2, (String)object);
        }
        return string;
    }

    public static void main(String[] object) {
        Trans.a();
        object = "\u6211\u4eec3749\u4ed6\u4eec";
        object = Trans.e("\u6211\u4eec3749\u4ed6\u4eec");
        System.out.println((String)object);
    }

    static {
        a.put("esp", "Castilian Spanish");
        a.put("castilian spanish", "Castilian Spanish");
        a.put("es_es", "Castilian Spanish");
        a.put("es", "Castilian Spanish");
        a.put("esm", "Latin American Spanish");
        a.put("latin american spanish", "Latin American Spanish");
        a.put("es_me", "Latin American Spanish");
        a.put("ptb", "Brazilian Portuguese");
        a.put("brazilian portuguese", "Brazilian Portuguese");
        a.put("pt_br", "Brazilian Portuguese");
        a.put("pt", "Brazilian Portuguese");
        a.put("fra", "French");
        a.put("french", "French");
        a.put("fr_fr", "French");
        a.put("fr", "French");
        a.put("frc", "French Canadian");
        a.put("french canadian", "French Canadian");
        a.put("fr_ca", "French Canadian");
        a.put("fin", "Finnish");
        a.put("finnish", "Finnish");
        a.put("fi_fi", "Finnish");
        a.put("fi", "Finnish");
        a.put("chs", "Chinese");
        a.put("chinese", "Chinese");
        a.put("zh_cn", "Chinese");
        a.put("zh", "Chinese");
        a.put("jpn", "Japanese");
        a.put("japanese", "Japanese");
        a.put("ja_ja", "Japanese");
        a.put("jp", "Japanese");
        a.put("kor", "Korean");
        a.put("korean", "Korean");
        a.put("ko_ko", "Korean");
        a.put("ko", "Korean");
        a.put("deu", "German");
        a.put("german", "German");
        a.put("de_de", "German");
        a.put("de", "German");
        a.put("ita", "Italian");
        a.put("italian", "Italian");
        a.put("it_it", "Italian");
        a.put("it", "Italian");
        a.put("enu", "American English");
        a.put("american english", "American English");
        a.put("en_us", "American English");
        a.put("en", "American English");
        a.put("english", "American English");
        a.put("eng", "British English");
        a.put("british english", "British English");
        a.put("en_uk", "British English");
        b = new HashMap<String, Integer>();
        b.put("Castilian Spanish", 131072);
        b.put("Latin American Spanish", 131073);
        b.put("Brazilian Portuguese", 458752);
        b.put("French", 196608);
        b.put("French Canadian", 196609);
        b.put("Finnish", 589824);
        b.put("Chinese", 393216);
        b.put("Japanese", 524288);
        b.put("Korean", 655360);
        b.put("German", 262144);
        b.put("Italian", 327680);
        b.put("American English", 65536);
        b.put("British English", 65537);
        b.put("English", 65536);
    }
}

