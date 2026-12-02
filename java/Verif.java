package jm;

import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.lang.reflect.Field;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Objects;

/**
 * Petit moteur de tests de java-mobile : les mêmes assertions que JUnit 5
 * (assertEquals, assertTrue, assertThrows...), des messages en français, et
 * un résultat par test, lu par la page web.
 */
public class Verif {

    /** Un test raté : le message est déjà rédigé pour l'élève. */
    public static final class Echec extends AssertionError {
        public Echec(String message) { super(message); }
    }

    /** Un bout de code de test, qui a le droit de lever n'importe quoi. */
    public interface Bloc { void run() throws Throwable; }

    private static int reussis;
    private static int rates;
    private static boolean boucleVue;
    /** La vraie sortie : les résultats y sont écrits même si le code de l'élève affiche sans fin. */
    private static PrintStream vraie = System.out;

    // ------------------------------------------------------------------ déroulement

    public static void debut(String[] args) {
        reussis = 0;
        rates = 0;
        boucleVue = false;
        vraie = System.out;
        if (args != null && args.length > 0) nettoyer(args[0]);
        try {
            System.setOut(new PrintStream(new _G.Limite(vraie, 30_000), true, "UTF-8"));
        } catch (java.io.UnsupportedEncodingException e) {
            // UTF-8 existe toujours
        }
        System.out.flush();
    }

    /** Efface les compilations précédentes (dossiers jm-run-*), sauf celle en cours. */
    public static void nettoyer(String dossierCourant) {
        try {
            Path courant = Paths.get(dossierCourant).normalize();
            Path parent = courant.getParent();
            if (parent == null) return;
            try (java.util.stream.Stream<Path> l = Files.list(parent)) {
                l.filter(p -> p.getFileName().toString().startsWith("jm-run-") && !p.equals(courant))
                 .forEach(Verif::supprimer);
            }
        } catch (Throwable t) {
            // le ménage n'est pas indispensable
        }
    }

    private static void supprimer(Path p) {
        try (java.util.stream.Stream<Path> w = Files.walk(p)) {
            w.sorted(java.util.Comparator.reverseOrder()).forEach(x -> {
                try { Files.deleteIfExists(x); } catch (Exception e) { }
            });
        } catch (Exception e) { }
    }

    public static void test(String nom, Bloc bloc) {
        if (boucleVue) {
            rates++;
            ligne("KO", nom, "Pas lancé : une boucle sans fin a été détectée dans un test précédent. Corrige-la d'abord.");
            return;
        }
        _G.reset();
        String message = null;
        try {
            bloc.run();
        } catch (Echec e) {
            message = e.getMessage();
        } catch (Throwable t) {
            Throwable c = (t instanceof InvocationTargetException && t.getCause() != null) ? t.getCause() : t;
            if (c instanceof _G.TropLong || c instanceof _G.TropDeSortie) boucleVue = true;
            message = decrire(t);
        }
        try { System.out.flush(); } catch (Throwable t) { /* sortie pleine */ }
        if (message == null) {
            reussis++;
            ligne("OK", nom, "");
        } else {
            rates++;
            ligne("KO", nom, message);
        }
    }

    public static void fin() {
        ligne("FIN", reussis + "/" + (reussis + rates), "");
    }

    static void ligne(String statut, String nom, String message) {
        vraie.print("\n@@R\t" + statut + "\t" + propre(nom) + "\t" + propre(message) + "\n");
        vraie.flush();
    }

    private static String propre(String s) {
        if (s == null) return "";
        return s.replace("\\", "\\\\").replace("\r", "").replace("\n", "\\n").replace("\t", " ");
    }

    // ------------------------------------------------------------------ exceptions lisibles

    public static String decrire(Throwable t) {
        if (t instanceof InvocationTargetException && t.getCause() != null) t = t.getCause();
        if (t instanceof _G.TropLong) {
            return "Ton code tourne trop longtemps : probablement une boucle qui ne s'arrête jamais (vérifie sa condition, ce qui la fait évoluer, et qu'il n'y a pas de « ; » juste après « while (...) »).";
        }
        if (t instanceof _G.TropDeSortie) {
            return "Ton code affiche beaucoup trop de texte : probablement une boucle qui ne s'arrête jamais autour d'un println.";
        }
        if (t instanceof StackOverflowError || t.getStackTrace().length > 400) {
            return "Ta méthode s'appelle elle-même sans fin (" + premiereLigneEleve(t) + ") : il manque une condition d'arrêt.";
        }
        String nom = t.getClass().getSimpleName();
        String msg = t.getMessage();
        String ou = premiereLigneEleve(t);
        String explication;
        if (t instanceof NullPointerException) {
            explication = "un objet vaut null : une variable ou un attribut jamais rempli (oubli de new, ou attribut pas affecté dans le constructeur ?)";
        } else if (t instanceof ArithmeticException) {
            explication = "calcul impossible (division entière par zéro ?)";
        } else if (t instanceof ArrayIndexOutOfBoundsException) {
            explication = "case de tableau inexistante (les indices vont de 0 à length - 1)";
        } else if (t instanceof StringIndexOutOfBoundsException) {
            explication = "position hors de la chaîne (substring ou charAt trop loin ?)";
        } else if (t instanceof IllegalArgumentException) {
            explication = "valeur refusée";
        } else if (t instanceof ClassCastException) {
            explication = "conversion d'objet impossible";
        } else if (t instanceof NumberFormatException) {
            explication = "texte qui n'est pas un nombre";
        } else {
            explication = "exception levée";
        }
        StringBuilder sb = new StringBuilder();
        sb.append("Exception ").append(nom).append(" : ").append(explication);
        if (msg != null && !msg.isEmpty()) sb.append(" — message : « ").append(msg).append(" »");
        if (!ou.isEmpty()) sb.append(" — dans ").append(ou);
        return sb.toString();
    }

    private static String premiereLigneEleve(Throwable t) {
        for (StackTraceElement e : t.getStackTrace()) {
            String c = e.getClassName();
            String simple = c.substring(c.lastIndexOf('.') + 1);
            if (c.startsWith("java.") || c.startsWith("javax.") || c.startsWith("jdk.") || c.startsWith("sun.")
                    || c.startsWith("jm.") || c.startsWith("org.junit.") || simple.startsWith("Tests")
                    || simple.startsWith("Outils") || simple.matches("Etape\\d+Test.*")) {
                continue;
            }
            String m = e.getMethodName();
            String classe = simple.replace('$', '.');
            String ligne = e.getLineNumber() > 0 ? " (ligne " + e.getLineNumber() + ")" : "";
            if (m.equals("<init>")) return "le constructeur de " + classe + ligne;
            if (m.equals("<clinit>")) return "l'initialisation de " + classe + ligne;
            if (m.startsWith("lambda$")) return classe + ligne;
            return classe + "." + m + "()" + ligne;
        }
        return "";
    }

    // ------------------------------------------------------------------ assertions (comme JUnit 5)

    static String montrer(Object o) {
        if (o == null) return "null";
        if (o instanceof String) return "\"" + o + "\"";
        if (o instanceof Character) return "'" + o + "'";
        if (o instanceof Long) return o + "L";
        if (o instanceof Float) return o + "f";
        return String.valueOf(o);
    }

    private static void echouer(String message, String detail) {
        throw new Echec(message == null || message.isEmpty() ? detail : message + " — " + detail);
    }

    static void egal(Object attendu, Object obtenu, String message) {
        if (!Objects.equals(attendu, obtenu)) {
            echouer(message, "attendu : " + montrer(attendu) + ", obtenu : " + montrer(obtenu));
        }
    }

    static void proche(double attendu, double obtenu, double delta, String message) {
        if (Double.isNaN(obtenu) || Math.abs(attendu - obtenu) > delta) {
            echouer(message, "attendu : " + attendu + ", obtenu : " + obtenu);
        }
    }

    public static void assertEquals(Object attendu, Object obtenu) { egal(attendu, obtenu, null); }
    public static void assertEquals(Object attendu, Object obtenu, String message) { egal(attendu, obtenu, message); }
    public static void assertEquals(byte attendu, byte obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(byte attendu, byte obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(byte attendu, Byte obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(byte attendu, Byte obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Byte attendu, byte obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Byte attendu, byte obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Byte attendu, Byte obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Byte attendu, Byte obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(short attendu, short obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(short attendu, short obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(short attendu, Short obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(short attendu, Short obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Short attendu, short obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Short attendu, short obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Short attendu, Short obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Short attendu, Short obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(int attendu, int obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(int attendu, int obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(int attendu, Integer obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(int attendu, Integer obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Integer attendu, int obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Integer attendu, int obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Integer attendu, Integer obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Integer attendu, Integer obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(long attendu, long obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(long attendu, long obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(long attendu, Long obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(long attendu, Long obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Long attendu, long obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Long attendu, long obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Long attendu, Long obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Long attendu, Long obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(float attendu, float obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(float attendu, float obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(float attendu, Float obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(float attendu, Float obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Float attendu, float obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Float attendu, float obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Float attendu, Float obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Float attendu, Float obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(double attendu, double obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(double attendu, double obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(double attendu, Double obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(double attendu, Double obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Double attendu, double obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Double attendu, double obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Double attendu, Double obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Double attendu, Double obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(char attendu, char obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(char attendu, char obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(char attendu, Character obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(char attendu, Character obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Character attendu, char obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Character attendu, char obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(Character attendu, Character obtenu) { egal((Object) attendu, (Object) obtenu, null); }
    public static void assertEquals(Character attendu, Character obtenu, String message) { egal((Object) attendu, (Object) obtenu, message); }
    public static void assertEquals(double attendu, double obtenu, double delta) { proche(attendu, obtenu, delta, null); }
    public static void assertEquals(double attendu, double obtenu, double delta, String message) { proche(attendu, obtenu, delta, message); }
    public static void assertEquals(float attendu, float obtenu, float delta) { proche(attendu, obtenu, delta, null); }
    public static void assertEquals(float attendu, float obtenu, float delta, String message) { proche(attendu, obtenu, delta, message); }

    public static void assertNotEquals(Object pasAttendu, Object obtenu) { assertNotEquals(pasAttendu, obtenu, null); }
    public static void assertNotEquals(Object pasAttendu, Object obtenu, String message) {
        if (Objects.equals(pasAttendu, obtenu)) echouer(message, "valeur à ne pas obtenir : " + montrer(obtenu));
    }

    public static void assertTrue(boolean condition) { assertTrue(condition, null); }
    public static void assertTrue(boolean condition, String message) {
        if (!condition) echouer(message, "la condition vérifiée est fausse");
    }

    public static void assertFalse(boolean condition) { assertFalse(condition, null); }
    public static void assertFalse(boolean condition, String message) {
        if (condition) echouer(message, "la condition vérifiée devrait être fausse");
    }

    public static void assertNull(Object o) { assertNull(o, null); }
    public static void assertNull(Object o, String message) {
        if (o != null) echouer(message, "attendu : null, obtenu : " + montrer(o));
    }

    public static void assertNotNull(Object o) { assertNotNull(o, null); }
    public static void assertNotNull(Object o, String message) {
        if (o == null) echouer(message, "obtenu : null (aucun objet)");
    }

    public static void assertSame(Object attendu, Object obtenu) { assertSame(attendu, obtenu, null); }
    public static void assertSame(Object attendu, Object obtenu, String message) {
        if (attendu != obtenu) echouer(message, "ce n'est pas le même objet");
    }

    public static void assertNotSame(Object a, Object b) { assertNotSame(a, b, null); }
    public static void assertNotSame(Object a, Object b, String message) {
        if (a == b) echouer(message, "c'est le même objet, il en faut deux différents");
    }

    public static <V> V fail() { throw new Echec("échec"); }
    public static <V> V fail(String message) { throw new Echec(message); }

    public static <T extends Throwable> T assertThrows(Class<T> attendue, Bloc bloc) { return assertThrows(attendue, bloc, null); }
    public static <T extends Throwable> T assertThrows(Class<T> attendue, Bloc bloc, String message) {
        try {
            bloc.run();
        } catch (Throwable t) {
            if (t instanceof _G.TropLong) throw (_G.TropLong) t;
            if (attendue.isInstance(t)) return attendue.cast(t);
            echouer(message, "exception attendue : " + attendue.getSimpleName() + ", obtenue : " + decrire(t));
        }
        echouer(message, "exception attendue : " + attendue.getSimpleName() + ", mais aucune exception n'a été levée");
        return null;
    }


    // ------------------------------------------------------------------ tableaux (comme JUnit 5)

    public static void assertArrayEquals(int[] attendu, int[] obtenu) { tableaux(attendu, obtenu, null); }
    public static void assertArrayEquals(int[] attendu, int[] obtenu, String message) { tableaux(attendu, obtenu, message); }
    public static void assertArrayEquals(long[] attendu, long[] obtenu) { tableaux(attendu, obtenu, null); }
    public static void assertArrayEquals(long[] attendu, long[] obtenu, String message) { tableaux(attendu, obtenu, message); }
    public static void assertArrayEquals(double[] attendu, double[] obtenu) { tableaux(attendu, obtenu, null); }
    public static void assertArrayEquals(double[] attendu, double[] obtenu, String message) { tableaux(attendu, obtenu, message); }
    public static void assertArrayEquals(float[] attendu, float[] obtenu) { tableaux(attendu, obtenu, null); }
    public static void assertArrayEquals(float[] attendu, float[] obtenu, String message) { tableaux(attendu, obtenu, message); }
    public static void assertArrayEquals(char[] attendu, char[] obtenu) { tableaux(attendu, obtenu, null); }
    public static void assertArrayEquals(char[] attendu, char[] obtenu, String message) { tableaux(attendu, obtenu, message); }
    public static void assertArrayEquals(boolean[] attendu, boolean[] obtenu) { tableaux(attendu, obtenu, null); }
    public static void assertArrayEquals(boolean[] attendu, boolean[] obtenu, String message) { tableaux(attendu, obtenu, message); }
    public static void assertArrayEquals(byte[] attendu, byte[] obtenu) { tableaux(attendu, obtenu, null); }
    public static void assertArrayEquals(byte[] attendu, byte[] obtenu, String message) { tableaux(attendu, obtenu, message); }
    public static void assertArrayEquals(short[] attendu, short[] obtenu) { tableaux(attendu, obtenu, null); }
    public static void assertArrayEquals(short[] attendu, short[] obtenu, String message) { tableaux(attendu, obtenu, message); }
    public static void assertArrayEquals(Object[] attendu, Object[] obtenu) { tableaux(attendu, obtenu, null); }
    public static void assertArrayEquals(Object[] attendu, Object[] obtenu, String message) { tableaux(attendu, obtenu, message); }

    static void tableaux(Object attendu, Object obtenu, String message) {
        if (attendu == null && obtenu == null) return;
        if (attendu == null || obtenu == null) {
            echouer(message, "attendu : " + texteTableau(attendu) + ", obtenu : " + texteTableau(obtenu));
        }
        int na = java.lang.reflect.Array.getLength(attendu);
        int no = java.lang.reflect.Array.getLength(obtenu);
        if (na != no) {
            echouer(message, "le tableau devait avoir " + na + " case(s), il en a " + no + " — attendu : " + texteTableau(attendu) + ", obtenu : " + texteTableau(obtenu));
        }
        for (int i = 0; i < na; i++) {
            Object a = java.lang.reflect.Array.get(attendu, i);
            Object o = java.lang.reflect.Array.get(obtenu, i);
            boolean pareil = (a != null && a.getClass().isArray() && o != null && o.getClass().isArray())
                    ? java.util.Objects.deepEquals(a, o) : Objects.equals(a, o);
            if (!pareil) {
                echouer(message, "case " + i + " : attendu " + montrer(a) + ", obtenu " + montrer(o) + " — attendu : " + texteTableau(attendu) + ", obtenu : " + texteTableau(obtenu));
            }
        }
    }

    static String texteTableau(Object t) {
        if (t == null) return "null";
        StringBuilder sb = new StringBuilder("{");
        int n = java.lang.reflect.Array.getLength(t);
        for (int i = 0; i < n; i++) {
            if (i > 0) sb.append(", ");
            Object x = java.lang.reflect.Array.get(t, i);
            sb.append(x != null && x.getClass().isArray() ? texteTableau(x) : montrer(x));
        }
        return sb.append("}").toString();
    }

    // ------------------------------------------------------------------ aides des tests

    /** Un attribut de la classe, même private (lecture par réflexion). */
    public static Field champ(Class<?> classe, String nom) {
        try {
            Field f = classe.getDeclaredField(nom);
            f.setAccessible(true);
            return f;
        } catch (NoSuchFieldException e) {
            throw new Echec("l'attribut « " + nom + " » n'existe pas dans la classe " + classe.getSimpleName() + " (nom exact, majuscules comprises)");
        }
    }

    /** Lance main d'une classe et renvoie ce qu'elle affiche. */
    public static String sortieMain(Class<?> classe) throws Throwable {
        Method main;
        try {
            main = classe.getDeclaredMethod("main", String[].class);
        } catch (NoSuchMethodException e) {
            throw new Echec("la classe " + classe.getSimpleName() + " n'a pas de méthode main(String[] args)");
        }
        if (!Modifier.isStatic(main.getModifiers()) || !Modifier.isPublic(main.getModifiers())) {
            throw new Echec("main doit être public static void main(String[] args)");
        }
        main.setAccessible(true);
        return capturer(() -> main.invoke(null, (Object) new String[0]));
    }

    /** Ce qu'affiche un bout de code. */
    public static String sortie(Bloc bloc) throws Throwable { return capturer(bloc); }

    private static String capturer(Bloc bloc) throws Throwable {
        PrintStream avant = System.out;
        ByteArrayOutputStream tampon = new ByteArrayOutputStream();
        PrintStream ps = new PrintStream(tampon, true, "UTF-8");
        System.setOut(ps);
        try {
            bloc.run();
        } catch (InvocationTargetException e) {
            throw e.getCause();
        } finally {
            ps.flush();
            System.setOut(avant);
        }
        return new String(tampon.toByteArray(), StandardCharsets.UTF_8).replace("\r\n", "\n");
    }

    /** Le texte d'un fichier source, tel que tu l'as écrit (« Livre.java », ou « atelier/Outil.java »). */
    public static String fichier(String nom) throws Exception {
        String dossier = System.getProperty("verif.src", "/str/src_");
        Path p = Paths.get(dossier + nom.replace('/', '_'));
        if (!Files.exists(p) && nom.contains("/")) p = Paths.get(dossier + nom.substring(nom.lastIndexOf('/') + 1));
        return new String(Files.readAllBytes(p), StandardCharsets.UTF_8);
    }

    /** Le code d'une méthode (entre ses accolades), sans les commentaires. */
    public static String extraire(String code, String methode) {
        String sans = sansCommentaires(code);
        java.util.regex.Matcher m = java.util.regex.Pattern.compile("\\b" + java.util.regex.Pattern.quote(methode) + "\\s*\\([^)]*\\)[^{;]*\\{").matcher(sans);
        if (!m.find()) throw new Echec("la méthode " + methode + " est introuvable dans le fichier (ne change pas sa première ligne)");
        int debut = m.end();
        int profondeur = 1;
        int i = debut;
        while (i < sans.length() && profondeur > 0) {
            char ch = sans.charAt(i);
            if (ch == '"' || ch == '\'') {
                i++;
                while (i < sans.length() && sans.charAt(i) != ch) { if (sans.charAt(i) == '\\') i++; i++; }
            } else if (ch == '{') profondeur++;
            else if (ch == '}') profondeur--;
            i++;
        }
        return sans.substring(debut, Math.max(debut, i - 1));
    }

    /** Le code sans ses commentaires (les textes entre guillemets sont gardés). */
    public static String sansCommentaires(String code) {
        StringBuilder sb = new StringBuilder();
        int i = 0;
        int n = code.length();
        while (i < n) {
            char ch = code.charAt(i);
            if (ch == '"' || ch == '\'') {
                int j = i + 1;
                while (j < n && code.charAt(j) != ch && code.charAt(j) != '\n') { if (code.charAt(j) == '\\') j++; j++; }
                sb.append(code, i, Math.min(n, j + 1));
                i = j + 1;
            } else if (ch == '/' && i + 1 < n && code.charAt(i + 1) == '/') {
                while (i < n && code.charAt(i) != '\n') i++;
            } else if (ch == '/' && i + 1 < n && code.charAt(i + 1) == '*') {
                int f = code.indexOf("*/", i + 2);
                i = f < 0 ? n : f + 2;
                sb.append(' ');
            } else {
                sb.append(ch);
                i++;
            }
        }
        return sb.toString();
    }
}
