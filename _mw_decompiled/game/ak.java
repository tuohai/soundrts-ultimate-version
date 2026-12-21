/*
 * Decompiled with CFR 0.152.
 */
package game;

import java.math.BigInteger;
import java.security.KeyFactory;
import java.security.interfaces.RSAPrivateKey;
import java.security.interfaces.RSAPublicKey;
import java.security.spec.KeySpec;
import java.security.spec.RSAPrivateKeySpec;
import java.security.spec.RSAPublicKeySpec;
import javax.crypto.Cipher;

public final class ak {
    static final RSAPrivateKey a;

    private static RSAPublicKey a(String object, String object2) {
        try {
            object = new BigInteger((String)object);
            object2 = new BigInteger((String)object2);
            KeyFactory keyFactory = KeyFactory.getInstance("RSA");
            object = new RSAPublicKeySpec((BigInteger)object, (BigInteger)object2);
            return (RSAPublicKey)keyFactory.generatePublic((KeySpec)object);
        }
        catch (Exception exception) {
            object = exception;
            exception.printStackTrace();
            return null;
        }
    }

    private static RSAPrivateKey b(String object, String object2) {
        try {
            object = new BigInteger((String)object);
            object2 = new BigInteger((String)object2);
            KeyFactory keyFactory = KeyFactory.getInstance("RSA");
            object = new RSAPrivateKeySpec((BigInteger)object, (BigInteger)object2);
            return (RSAPrivateKey)keyFactory.generatePrivate((KeySpec)object);
        }
        catch (Exception exception) {
            object = exception;
            exception.printStackTrace();
            return null;
        }
    }

    public static byte[] a(byte[] byArray, RSAPrivateKey rSAPrivateKey) {
        Cipher cipher = Cipher.getInstance("RSA");
        cipher.init(2, rSAPrivateKey);
        return cipher.doFinal(byArray);
    }

    static {
        ak.a("2536390877856991809364935906928198678924093474659359277061605408649683520940966982836776970628314247132453935687650297819698921885002587537531650245796815651578388676113966938341719", "65537");
        a = ak.b("2536390877856991809364935906928198678924093474659359277061605408649683520940966982836776970628314247132453935687650297819698921885002587537531650245796815651578388676113966938341719", "2392381990411642365193751285879328158694657403139340419470531149443655286791992538734427956972231381018780883038873762325527026819683631504059774416719403096901939434884961099280065");
    }
}

