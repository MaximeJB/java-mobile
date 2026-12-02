import java.io.ByteArrayInputStream;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.lang.reflect.Modifier;
import java.nio.file.Files;
import java.nio.file.Paths;

/** Lance le main d'un programme du mode « Code libre », avec l'entrée fournie. */
public class Lanceur {
    public static void main(String[] args) throws Exception {
        String classe = args[0];
        String entree = args.length > 1 ? args[1] : "";
        if (args.length > 2) Verif.nettoyer(args[2]);
        if (!entree.isEmpty()) {
            try {
                System.setIn(new ByteArrayInputStream(Files.readAllBytes(Paths.get(entree))));
            } catch (Exception e) {
                System.setIn(new ByteArrayInputStream(new byte[0]));
            }
        } else {
            System.setIn(new ByteArrayInputStream(new byte[0]));
        }
        _G.limiteNs = 5_000_000_000L;
        _G.reset();
        Method main;
        try {
            main = Class.forName(classe).getDeclaredMethod("main", String[].class);
        } catch (ClassNotFoundException | NoSuchMethodException e) {
            System.out.print("\n@@E\tPas de méthode public static void main(String[] args) dans la classe " + classe + ".\n");
            return;
        }
        if (!Modifier.isStatic(main.getModifiers())) {
            System.out.print("\n@@E\tmain doit être static : public static void main(String[] args).\n");
            return;
        }
        main.setAccessible(true);
        long t0 = System.nanoTime();
        try {
            main.invoke(null, (Object) new String[0]);
            System.out.flush();
            System.out.print("\n@@FIN\t" + ((System.nanoTime() - t0) / 1_000_000) + "\n");
        } catch (Throwable lance) {
            Throwable t = lance;
            if (t instanceof InvocationTargetException && t.getCause() != null) t = t.getCause();
            System.out.flush();
            if (t instanceof java.util.NoSuchElementException) {
                System.out.print("\n@@E\tLe programme attend une saisie (Scanner) : écris-la dans la zone « Entrée » avant d'exécuter.\n");
            } else {
                System.out.print("\n@@E\t" + Verif.decrire(t).replace("\n", " ") + "\n");
            }
        }
    }
}
