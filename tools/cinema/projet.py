"""Le TP « Le cinéma » : les fichiers, avec pour chaque étape la version « à faire » et la version « faite »."""

BASE = "src/fr/gouv/finances/enfip/cinema/"
M = BASE + "metier/"
S = BASE + "service/"


def todo(n, *lignes, indent=8):
    """Un commentaire TODO de l'étape n."""
    pre = " " * indent
    texte = pre + "// TODO étape " + str(n) + " : " + lignes[0] + "\n"
    for l in lignes[1:]:
        texte += pre + "//   " + l + "\n"
    return texte


# Un fichier = une liste de morceaux : texte fixe, ou (étape, avant, après).
FICHIERS = {}

FICHIERS[M + "Film.java"] = [
    """package fr.gouv.finances.enfip.cinema.metier;

/**
 * Un film a un titre, une durée (en minutes) et un genre.
 *
 * MODÈLE : tout ce qui concerne le titre est déjà écrit.
 * Fais pareil pour la durée et le genre, aux endroits marqués TODO.
 */
public class Film {

    // ===== Attributs =====
    private String titre;
""",
    (1, todo(1, "déclare ici l'attribut duree (un int) et l'attribut genre (un String),",
             "tous les deux private, comme titre juste au-dessus", indent=4),
     "    private int duree;\n    private String genre;\n"),
    """
    // ===== Constructeur =====
    public Film(String titre, int duree, String genre) {
        this.titre = titre;
""",
    (2, todo(2, "range duree et genre dans les attributs, comme la ligne au-dessus"),
     "        this.duree = duree;\n        this.genre = genre;\n"),
    """    }

    // ===== Getters =====
    public String getTitre() {
        return titre;
    }

    public int getDuree() {
""",
    (3, todo(3, "renvoie la durée, comme getTitre renvoie le titre (remplace le 0)") + "        return 0;\n",
     "        return duree;\n"),
    """    }

    public String getGenre() {
""",
    (3, todo(3, "renvoie le genre (remplace le null)") + "        return null;\n",
     "        return genre;\n"),
    """    }

    // ===== Affichage =====
    @Override
    public String toString() {
""",
    (4, todo(4, "renvoie le texte du film, par exemple \"Le Roi lion - 88 min - animation\"",
             "(remplace le return titre)") + "        return titre;\n",
     "        return titre + \" - \" + duree + \" min - \" + genre;\n"),
    """    }
}
""",
]

FICHIERS[S + "ListeDAttente.java"] = [
    """package fr.gouv.finances.enfip.cinema.service;

import java.util.ArrayList;
import java.util.List;

/**
 * MODÈLE, DÉJÀ ÉCRIT : la liste d'attente devant le cinéma. À lire, ne pas modifier.
 *
 * Elle range des prénoms (des String) dans une liste. Programme.java a exactement la
 * même forme, avec des Film à la place des String : chaque méthode d'ici a sa jumelle là-bas.
 */
public class ListeDAttente {

    // Une liste de prénoms, private.
    private List<String> prenoms;

    // Le constructeur crée la liste vide : chaque liste d'attente reçoit la sienne.
    public ListeDAttente() {
        prenoms = new ArrayList<>();
    }

    // Ajouter un élément à la fin de la liste.
    public void ajouterPrenom(String prenom) {
        prenoms.add(prenom);
    }

    // Compter les éléments.
    public int nombreDePrenoms() {
        return prenoms.size();
    }

    // Réutiliser une méthode de la même classe : on l'appelle par son nom, sans rien devant.
    public boolean estVide() {
        return nombreDePrenoms() == 0;
    }

    // Cet élément-là est-il dans la liste ?
    public boolean contientPrenom(String prenom) {
        return prenoms.contains(prenom);
    }

    // Y a-t-il un élément qui vérifie une condition ?
    // On répond true dès qu'on trouve, et false seulement APRÈS la boucle.
    public boolean contientPrenomCommencantPar(String debut) {
        for (String prenom : prenoms) {
            if (prenom.startsWith(debut)) {
                return true;
            }
        }
        return false;
    }

    // Retirer UN élément qui vérifie une condition, et le renvoyer (null si aucun).
    // Boucle avec indice : remove(i) retire la case i ET renvoie ce qu'elle contenait.
    public String retirerPrenomCommencantPar(String debut) {
        for (int i = 0; i < prenoms.size(); i++) {
            if (prenoms.get(i).startsWith(debut)) {
                return prenoms.remove(i);
            }
        }
        return null;
    }

    // Filtrer : une NOUVELLE liste avec les éléments qui vérifient une condition.
    public List<String> prenomsCommencantPar(String debut) {
        List<String> resultat = new ArrayList<>();
        for (String prenom : prenoms) {
            if (prenom.startsWith(debut)) {
                resultat.add(prenom);
            }
        }
        return resultat;
    }

    // Additionner : un total qui grossit à chaque tour de boucle.
    public int nombreTotalDeLettres() {
        int total = 0;
        for (String prenom : prenoms) {
            total = total + prenom.length();
        }
        return total;
    }

    // Le texte : une première ligne, puis une ligne par élément.
    @Override
    public String toString() {
        String texte = "Liste d'attente : " + prenoms.size() + " personnes";
        for (String prenom : prenoms) {
            texte = texte + "\\n" + prenom;
        }
        return texte;
    }
}
""",
]

FICHIERS[S + "Programme.java"] = [
    """package fr.gouv.finances.enfip.cinema.service;

import java.util.ArrayList;
import java.util.List;

import fr.gouv.finances.enfip.cinema.metier.Film;

/**
 * Le programme du cinéma : la liste des films à l'affiche.
 *
 * Même forme que ListeDAttente.java (le modèle), avec des Film à la place des String.
 */
public class Programme {

""",
    (6, todo(6, "déclare ici l'attribut films : une liste de Film, private",
             "(modèle : l'attribut prenoms de ListeDAttente)", indent=4),
     "    private List<Film> films;\n"),
    """
    public Programme() {
""",
    (6, todo(6, "crée la liste vide (modèle : le constructeur de ListeDAttente)"),
     "        films = new ArrayList<>();\n"),
    """    }

    public void ajouterFilm(Film film) {
""",
    (7, todo(7, "range le film dans la liste (modèle : ajouterPrenom)"),
     "        films.add(film);\n"),
    """    }

    public int nombreDeFilms() {
""",
    (7, todo(7, "renvoie le nombre de films (modèle : nombreDePrenoms), à la place du 0") + "        return 0;\n",
     "        return films.size();\n"),
    """    }

    public boolean contientFilm(Film film) {
""",
    (8, todo(8, "renvoie vrai si ce film-là est dans la liste (modèle : contientPrenom)") + "        return false;\n",
     "        return films.contains(film);\n"),
    """    }

    public boolean contientTitre(String titre) {
""",
    (9, todo(9, "décommente les 5 lignes ci-dessous et remplace les ____",
             "(modèle : contientPrenomCommencantPar)")
     + "        // for (Film film : ____) {\n"
       "        //     if (____) {\n"
       "        //         return true;\n"
       "        //     }\n"
       "        // }\n"
       "        return false;\n",
     "        for (Film film : films) {\n"
     "            if (film.getTitre().equals(titre)) {\n"
     "                return true;\n"
     "            }\n"
     "        }\n"
     "        return false;\n"),
    """    }

    public Film retirerFilmParTitre(String titre) {
""",
    (10, todo(10, "décommente les 5 lignes ci-dessous et remplace les ____",
              "(modèle : retirerPrenomCommencantPar)")
     + "        // for (int i = 0; i < ____; i++) {\n"
       "        //     if (____) {\n"
       "        //         return ____;\n"
       "        //     }\n"
       "        // }\n"
       "        return null;\n",
     "        for (int i = 0; i < films.size(); i++) {\n"
     "            if (films.get(i).getTitre().equals(titre)) {\n"
     "                return films.remove(i);\n"
     "            }\n"
     "        }\n"
     "        return null;\n"),
    """    }

    public List<Film> filmsDeGenre(String genre) {
""",
    (11, todo(11, "décommente les 7 lignes ci-dessous, remplace les ____, et supprime le dernier return",
              "(modèle : prenomsCommencantPar)")
     + "        // List<Film> resultat = new ArrayList<>();\n"
       "        // for (Film film : films) {\n"
       "        //     if (____) {\n"
       "        //         ____;\n"
       "        //     }\n"
       "        // }\n"
       "        // return resultat;\n"
       "        return new ArrayList<>();\n",
     "        List<Film> resultat = new ArrayList<>();\n"
     "        for (Film film : films) {\n"
     "            if (film.getGenre().equals(genre)) {\n"
     "                resultat.add(film);\n"
     "            }\n"
     "        }\n"
     "        return resultat;\n"),
    """    }

    public int dureeTotale() {
""",
    (12, todo(12, "décommente les 2 lignes ci-dessous, et écris entre elles la boucle qui additionne",
              "la durée de chaque film (modèle : nombreTotalDeLettres). Supprime le return 0.")
     + "        // int total = 0;\n"
       "        // return total;\n"
       "        return 0;\n",
     "        int total = 0;\n"
     "        for (Film film : films) {\n"
     "            total = total + film.getDuree();\n"
     "        }\n"
     "        return total;\n"),
    """    }

    @Override
    public String toString() {
""",
    (13, todo(13, "décommente les 2 lignes ci-dessous, remplace le ____, et écris entre elles la boucle",
              "qui ajoute une ligne par film (modèle : le toString de ListeDAttente). Supprime le return \"\".")
     + "        // String texte = \"Programme : \" + ____ + \" films\";\n"
       "        // return texte;\n"
       "        return \"\";\n",
     "        String texte = \"Programme : \" + films.size() + \" films\";\n"
     "        for (Film film : films) {\n"
     "            texte = texte + \"\\n\" + film;\n"
     "        }\n"
     "        return texte;\n"),
    """    }
}
""",
]

FICHIERS[M + "Seance.java"] = [
    """package fr.gouv.finances.enfip.cinema.metier;

/**
 * Une séance : un film, et le nombre de places encore libres.
 */
public class Seance {

    private int places;
""",
    (15, todo(15, "déclare l'attribut film, de type Film (une de tes classes !), private", indent=4),
     "    private Film film;\n"),
    """
    public Seance(Film film, int places) {
        this.places = places;
""",
    (15, todo(15, "range le film dans l'attribut, comme la ligne au-dessus"),
     "        this.film = film;\n"),
    """    }

    public int getPlaces() {
        return places;
    }

    public Film getFilm() {
""",
    (16, todo(16, "renvoie le film, comme getPlaces renvoie les places (remplace le null)") + "        return null;\n",
     "        return film;\n"),
    """    }

    /**
     * Réserve des places s'il en reste assez : enlève nombre aux places libres, puis renvoie true.
     * S'il n'en reste pas assez, ne change rien et renvoie false.
     */
    public boolean reserver(int nombre) {
""",
    (17, todo(17, "décommente les 4 lignes ci-dessous et remplace les ____")
     + "        // if (places >= ____) {\n"
       "        //     places = ____;\n"
       "        //     return true;\n"
       "        // }\n"
       "        return false;\n",
     "        if (places >= nombre) {\n"
     "            places = places - nombre;\n"
     "            return true;\n"
     "        }\n"
     "        return false;\n"),
    """    }
}
""",
]

FICHIERS[M + "Cinema.java"] = [
    """package fr.gouv.finances.enfip.cinema.metier;

import java.util.ArrayList;
import java.util.List;

/**
 * Le cinéma : la liste de ses séances.
 *
 * Même forme que ton Programme, avec des Seance à la place des Film.
 */
public class Cinema {

""",
    (18, todo(18, "déclare l'attribut seances : une liste de Seance, private (modèle : films dans Programme)",
              indent=4),
     "    private List<Seance> seances;\n"),
    """
    public Cinema() {
""",
    (18, todo(18, "crée la liste vide (modèle : le constructeur de Programme)"),
     "        seances = new ArrayList<>();\n"),
    """    }

    public void ajouterSeance(Seance seance) {
""",
    (19, todo(19, "range la séance dans la liste (modèle : ajouterFilm)"),
     "        seances.add(seance);\n"),
    """    }

    public List<Seance> getSeances() {
""",
    (19, todo(19, "renvoie la liste des séances : un getter (remplace le return)") + "        return new ArrayList<>();\n",
     "        return seances;\n"),
    """    }
""",
    (23, "\n" + todo(23, "écris ici, toi-même, la méthode placesRestantes (voir le README)", indent=4),
     "\n    public int placesRestantes() {\n"
     "        int total = 0;\n"
     "        for (Seance seance : seances) {\n"
     "            total = total + seance.getPlaces();\n"
     "        }\n"
     "        return total;\n"
     "    }\n"),
    """}
""",
]

FICHIERS[S + "Caissier.java"] = [
    """package fr.gouv.finances.enfip.cinema.service;

import fr.gouv.finances.enfip.cinema.metier.Cinema;
import fr.gouv.finances.enfip.cinema.metier.Seance;

/**
 * Le caissier : il renseigne les spectateurs et vend les places.
 *
 * Il n'a pas d'attribut : on lui donne le cinéma en paramètre, et il travaille dessus.
 */
public class Caissier {

    /**
     * Renvoie la séance dont le film porte ce titre, ou null s'il n'y en a pas.
     */
    public Seance seanceDuFilm(String titre, Cinema cinema) {
""",
    (20, todo(20, "décommente les 5 lignes ci-dessous et remplace les ____",
              "(modèle : contientTitre de ton Programme ; ici on renvoie la séance trouvée)")
     + "        // for (Seance seance : cinema.____) {\n"
       "        //     if (seance.getFilm().____.equals(titre)) {\n"
       "        //         return ____;\n"
       "        //     }\n"
       "        // }\n"
       "        return null;\n",
     "        for (Seance seance : cinema.getSeances()) {\n"
     "            if (seance.getFilm().getTitre().equals(titre)) {\n"
     "                return seance;\n"
     "            }\n"
     "        }\n"
     "        return null;\n"),
    """    }

    /**
     * Indique si un film de ce titre a une séance.
     */
    public boolean filmDisponible(String titre, Cinema cinema) {
""",
    (21, todo(21, "une seule ligne, qui réutilise seanceDuFilm : le film est disponible",
              "si seanceDuFilm ne renvoie pas null (remplace le return false)") + "        return false;\n",
     "        return seanceDuFilm(titre, cinema) != null;\n"),
    """    }

    /**
     * Vend des places pour le film de ce titre. Renvoie true si la vente a eu lieu :
     * le film a une séance ET cette séance a assez de places.
     */
    public boolean vendre(String titre, int nombre, Cinema cinema) {
""",
    (22, todo(22, "décommente les 5 lignes ci-dessous, remplace les ____, et supprime le dernier return")
     + "        // Seance seance = seanceDuFilm(____, ____);\n"
       "        // if (seance == null) {\n"
       "        //     return false;\n"
       "        // }\n"
       "        // return ____;\n"
       "        return false;\n",
     "        Seance seance = seanceDuFilm(titre, cinema);\n"
     "        if (seance == null) {\n"
     "            return false;\n"
     "        }\n"
     "        return seance.reserver(nombre);\n"),
    """    }
}
""",
]

FICHIERS[BASE + "App.java"] = [
    """package fr.gouv.finances.enfip.cinema;

import fr.gouv.finances.enfip.cinema.metier.Cinema;
import fr.gouv.finances.enfip.cinema.metier.Film;
import fr.gouv.finances.enfip.cinema.metier.Seance;
import fr.gouv.finances.enfip.cinema.service.Caissier;
import fr.gouv.finances.enfip.cinema.service.Programme;

public class App {

    public static void main(String[] args) {
        // ----- Les films -----
        Film roiLion = new Film("Le Roi lion", 88, "animation");
        Film intouchables = new Film("Intouchables", 112, "comédie");
""",
    (5, todo(5, "crée la variable chihiro : le film \"Le Voyage de Chihiro\", 125 minutes, genre \"animation\"",
             "(modèle : les deux lignes au-dessus)"),
     "        Film chihiro = new Film(\"Le Voyage de Chihiro\", 125, \"animation\");\n"),
    """        System.out.println(roiLion);
        System.out.println(intouchables);
""",
    (5, todo(5, "affiche chihiro (modèle : les deux lignes au-dessus)"),
     "        System.out.println(chihiro);\n"),
    """
        // ----- Le programme -----
        Programme programme = new Programme();
        programme.ajouterFilm(roiLion);
        programme.ajouterFilm(intouchables);
""",
    (14, todo(14, "ajoute chihiro au programme (modèle : les deux lignes au-dessus),",
              "puis affiche le programme (comme on affiche un film)"),
     "        programme.ajouterFilm(chihiro);\n        System.out.println(programme);\n"),
    """        System.out.println("Durée totale : " + programme.dureeTotale() + " min");

        // ----- Les séances -----
        Cinema cinema = new Cinema();
        cinema.ajouterSeance(new Seance(roiLion, 50));
        cinema.ajouterSeance(new Seance(intouchables, 4));
        Caissier caissier = new Caissier();
        System.out.println("Intouchables disponible : " + caissier.filmDisponible("Intouchables", cinema));
        System.out.println("Vente de 3 places pour Intouchables : " + caissier.vendre("Intouchables", 3, cinema));
        System.out.println("Vente de 3 places pour Intouchables : " + caissier.vendre("Intouchables", 3, cinema));
        System.out.println("Vente de 2 places pour Dune : " + caissier.vendre("Dune", 2, cinema));
""",
    (23, todo(23, "quand placesRestantes existe, décommente la ligne suivante")
     + "        // System.out.println(\"Places restantes : \" + cinema.placesRestantes());\n",
     "        System.out.println(\"Places restantes : \" + cinema.placesRestantes());\n"),
    """    }
}
""",
]

APP_FINALE = [
    "Le Roi lion - 88 min - animation", "Intouchables - 112 min - comédie",
    "Le Voyage de Chihiro - 125 min - animation", "Programme : 3 films", "Le Roi lion - 88 min - animation",
    "Intouchables - 112 min - comédie", "Le Voyage de Chihiro - 125 min - animation", "Durée totale : 325 min",
    "Intouchables disponible : true", "Vente de 3 places pour Intouchables : true",
    "Vente de 3 places pour Intouchables : false", "Vente de 2 places pour Dune : false", "Places restantes : 51",
]

DERNIERE = 23


def etat(n):
    """Tous les fichiers après l'étape n."""
    sortie = {}
    for chemin, morceaux in FICHIERS.items():
        texte = ""
        for m in morceaux:
            if isinstance(m, str):
                texte += m
            else:
                etape, avant, apres = m
                texte += apres if etape <= n else avant
        sortie[chemin] = texte
    return sortie


def morceaux_de(n):
    """[(chemin, avant, après)] pour l'étape n."""
    l = []
    for chemin, morceaux in FICHIERS.items():
        for m in morceaux:
            if not isinstance(m, str) and m[0] == n:
                l.append((chemin, m[1], m[2]))
    return l
