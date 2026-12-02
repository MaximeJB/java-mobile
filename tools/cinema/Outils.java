package fr.gouv.finances.enfip.cinema.outils;

import static org.junit.jupiter.api.Assertions.fail;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.lang.reflect.Field;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;

/**
 * Outil des tests. NE PAS MODIFIER.
 */
public final class Outils {

    private Outils() {
    }

    /** Vérifie qu'un attribut existe, avec ce type, et qu'il est private. */
    public static void attribut(Class<?> c, String nom, Class<?> type, String ou) {
        Field f;
        try {
            f = c.getDeclaredField(nom);
        } catch (NoSuchFieldException e) {
            fail(ou + " : il manque l'attribut " + nom + " (" + type.getSimpleName() + ", private).");
            return;
        }
        if (!type.isAssignableFrom(f.getType())) {
            fail(ou + " : l'attribut " + nom + " doit être de type " + type.getSimpleName() + ", pas "
                    + f.getType().getSimpleName() + ".");
        }
        if (Modifier.isStatic(f.getModifiers())) {
            fail(ou + " : l'attribut " + nom + " ne doit pas être static (il serait partagé par tous les objets).");
        }
        if (!Modifier.isPrivate(f.getModifiers())) {
            fail(ou + " : l'attribut " + nom + " doit être private.");
        }
    }

    /** La valeur d'un attribut, même private. */
    public static Object valeur(Object objet, String nom, String ou) {
        try {
            Field f = objet.getClass().getDeclaredField(nom);
            f.setAccessible(true);
            return f.get(objet);
        } catch (NoSuchFieldException e) {
            fail(ou + " : il manque l'attribut " + nom + ".");
        } catch (IllegalAccessException e) {
            fail("Impossible de lire l'attribut " + nom + ".");
        }
        return null;
    }

    /** Appelle une méthode sans paramètre par son nom (pour une méthode que tu écris toi-même). */
    public static Object appeler(Object objet, String nom, Class<?> retour, String ou) {
        Method m;
        try {
            m = objet.getClass().getDeclaredMethod(nom);
        } catch (NoSuchMethodException e) {
            fail(ou + " : il manque la méthode public " + retour.getSimpleName() + " " + nom + "().");
            return null;
        }
        if (!Modifier.isPublic(m.getModifiers())) {
            fail(ou + " : la méthode " + nom + " doit être public.");
        }
        if (Modifier.isStatic(m.getModifiers())) {
            fail(ou + " : la méthode " + nom + " ne doit pas être static.");
        }
        if (!m.getReturnType().equals(retour)) {
            fail(ou + " : la méthode " + nom + " doit renvoyer un " + retour.getSimpleName() + ", pas un "
                    + m.getReturnType().getSimpleName() + ".");
        }
        try {
            return m.invoke(objet);
        } catch (InvocationTargetException e) {
            fail(ou + " : " + nom + "() s'est arrêtée sur une erreur : " + e.getCause());
        } catch (IllegalAccessException e) {
            fail("Impossible d'appeler " + nom + ".");
        }
        return null;
    }

    /** Lance App et renvoie ses lignes. */
    public static List<String> lignesApp(String ou) {
        PrintStream avant = System.out;
        ByteArrayOutputStream tampon = new ByteArrayOutputStream();
        System.setOut(new PrintStream(tampon, true, StandardCharsets.UTF_8));
        try {
            Class.forName("fr.gouv.finances.enfip.cinema.App").getMethod("main", String[].class)
                    .invoke(null, (Object) new String[0]);
        } catch (InvocationTargetException e) {
            System.setOut(avant);
            fail(ou + " : App s'est arrêté sur une erreur : " + e.getCause()
                    + "\nCe qu'il avait affiché avant :\n" + tampon.toString(StandardCharsets.UTF_8));
        } catch (ReflectiveOperationException e) {
            System.setOut(avant);
            fail(ou + " : impossible de lancer App : " + e);
        } finally {
            System.setOut(avant);
        }
        return lignes(tampon.toString(StandardCharsets.UTF_8));
    }

    /** Vérifie que App affiche ces lignes, les unes à la suite des autres. */
    public static void appAffiche(String ou, String... attendues) {
        List<String> l = lignesApp(ou);
        List<String> a = Arrays.asList(attendues);
        for (int i = 0; i + a.size() <= l.size(); i++) {
            if (l.subList(i, i + a.size()).equals(a)) {
                return;
            }
        }
        fail(ou + "\nApp devrait afficher :\n  " + String.join("\n  ", a)
                + "\nApp affiche :\n  " + String.join("\n  ", l));
    }

    /** Ce qu'une action affiche avec System.out. */
    public static String capturer(Runnable action) {
        PrintStream avant = System.out;
        ByteArrayOutputStream tampon = new ByteArrayOutputStream();
        System.setOut(new PrintStream(tampon, true, StandardCharsets.UTF_8));
        try {
            action.run();
        } finally {
            System.setOut(avant);
        }
        return tampon.toString(StandardCharsets.UTF_8);
    }

    /** Découpe un texte en lignes (sans \r, sans lignes vides à la fin). */
    public static List<String> lignes(String texte) {
        List<String> l = new ArrayList<>(Arrays.asList(texte.replace("\r\n", "\n").split("\n", -1)));
        for (int i = 0; i < l.size(); i++) {
            l.set(i, l.get(i).replaceAll("\\s+$", ""));
        }
        while (!l.isEmpty() && l.get(l.size() - 1).isEmpty()) {
            l.remove(l.size() - 1);
        }
        return l;
    }
}
