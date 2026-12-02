package jm;

import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;

/**
 * Compile les fichiers de l'élève avec javac.
 * La page écrit chaque fichier dans /str/ sous un nom unique ; ce programme les range dans
 * un vrai dossier (src/atelier/Outil.java...), car javac veut qu'une classe publique soit
 * dans un fichier à son nom, et deux packages peuvent avoir une classe du même nom.
 * Arguments : liste (lignes « nom-dans-/str/ TAB chemin »), dossier de sortie, bibliothèque.
 */
public final class Javac {
    public static void main(String[] args) throws Exception {
        Path liste = Paths.get(args[0]);
        Path sortie = Paths.get(args[1]);
        String bibliotheque = args[2];
        Path src = sortie.resolve("src");
        List<String> javacArgs = new ArrayList<>();
        javacArgs.add("-encoding");
        javacArgs.add("UTF-8");
        javacArgs.add("-nowarn");
        javacArgs.add("-cp");
        javacArgs.add(bibliotheque);
        javacArgs.add("-d");
        javacArgs.add(sortie.toString());
        for (String ligne : new String(Files.readAllBytes(liste), StandardCharsets.UTF_8).split("\n")) {
            if (ligne.trim().isEmpty()) continue;
            String[] p = ligne.split("\t");
            Path cible = src.resolve(p[1]);
            Files.createDirectories(cible.getParent());
            Files.write(cible, Files.readAllBytes(Paths.get(p[0])));
            javacArgs.add(cible.toString());
        }
        PrintWriter out = new PrintWriter(System.out, true);
        int code = com.sun.tools.javac.Main.compile(javacArgs.toArray(new String[0]), out);
        out.flush();
        System.out.flush();
        System.exit(code);
    }
}
