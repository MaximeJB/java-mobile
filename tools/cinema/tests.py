"""Les tests JUnit du cinéma, une classe par étape."""

TETE = """package fr.gouv.finances.enfip.cinema;

import static fr.gouv.finances.enfip.cinema.outils.Outils.*;
import static org.junit.jupiter.api.Assertions.*;

import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.MethodOrderer;
import org.junit.jupiter.api.Order;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.TestMethodOrder;

import fr.gouv.finances.enfip.cinema.metier.Cinema;
import fr.gouv.finances.enfip.cinema.metier.Film;
import fr.gouv.finances.enfip.cinema.metier.Seance;
import fr.gouv.finances.enfip.cinema.service.Caissier;
import fr.gouv.finances.enfip.cinema.service.Programme;

/** Tests de l'étape {n}. NE PAS MODIFIER. */
@DisplayName("Étape {n} · {titre}")
@TestMethodOrder(MethodOrderer.OrderAnnotation.class)
class Etape{n}Test {

    static final String OU = "{ou}";
{aides}
"""

AIDES_FILMS = """
    static Film roiLion() {
        return new Film("Le Roi lion", 88, "animation");
    }

    static Film intouchables() {
        return new Film("Intouchables", 112, "comédie");
    }

    static Film chihiro() {
        return new Film("Le Voyage de Chihiro", 125, "animation");
    }
"""

AIDES_PROGRAMME = AIDES_FILMS + """
    /** Un programme : Le Roi lion, Intouchables, Chihiro, puis Le Roi lion une deuxième fois (le même objet). */
    static Object[] programmeDeTest() {
        Film roiLion = roiLion();
        Film intouchables = intouchables();
        Film chihiro = chihiro();
        Programme p = new Programme();
        p.ajouterFilm(roiLion);
        p.ajouterFilm(intouchables);
        p.ajouterFilm(chihiro);
        p.ajouterFilm(roiLion);
        return new Object[] {p, roiLion, intouchables, chihiro};
    }
"""

AIDES_CINEMA = AIDES_FILMS + """
    /** Un cinéma : une séance du Roi lion (50 places), une d'Intouchables (4 places). */
    static Cinema cinemaDeTest() {
        Cinema c = new Cinema();
        c.ajouterSeance(new Seance(roiLion(), 50));
        c.ajouterSeance(new Seance(intouchables(), 4));
        return c;
    }
"""


def classe(n, titre, ou, aides, corps):
    morceaux = corps.split("    @Test\n")
    numerote = morceaux[0]
    for i, m in enumerate(morceaux[1:], start=1):
        numerote += "    @Test\n    @Order(" + str(i) + ")\n" + m
    return (TETE.replace("{n}", n).replace("{titre}", titre).replace("{ou}", ou).replace("{aides}", aides)
            + numerote + "}\n")


T = {}

T["01"] = ("Les attributs duree et genre", "Film.java, TODO étape 1", "", """
    @Test
    @DisplayName("Film a un attribut private int duree")
    void duree() {
        attribut(Film.class, "duree", int.class, OU);
    }

    @Test
    @DisplayName("Film a un attribut private String genre")
    void genre() {
        attribut(Film.class, "genre", String.class, OU);
    }
""")

T["02"] = ("Le constructeur", "Film.java, TODO étape 2", "", """
    @Test
    @DisplayName("Le constructeur range la durée dans l'attribut duree")
    void duree() {
        Film f = new Film("Le Roi lion", 88, "animation");
        assertEquals(88, valeur(f, "duree", OU),
                OU + " : écris this.duree = duree; (comme this.titre = titre; juste au-dessus)");
    }

    @Test
    @DisplayName("Le constructeur range le genre dans l'attribut genre")
    void genre() {
        Film f = new Film("Le Roi lion", 88, "animation");
        assertEquals("animation", valeur(f, "genre", OU), OU + " : range aussi le genre, de la même façon");
    }
""")

T["03"] = ("Les getters", "Film.java, TODO étape 3", "", """
    @Test
    @DisplayName("getDuree() renvoie la durée")
    void getDuree() {
        assertEquals(112, new Film("Intouchables", 112, "comédie").getDuree(),
                OU + " : getDuree doit renvoyer l'attribut duree, comme getTitre renvoie titre");
    }

    @Test
    @DisplayName("getGenre() renvoie le genre")
    void getGenre() {
        assertEquals("comédie", new Film("Intouchables", 112, "comédie").getGenre(),
                OU + " : getGenre doit renvoyer l'attribut genre");
    }
""")

T["04"] = ("toString", "Film.java, TODO étape 4", "", """
    @Test
    @DisplayName("toString renvoie \\"Le Roi lion - 88 min - animation\\"")
    void texte() {
        assertEquals("Le Roi lion - 88 min - animation", new Film("Le Roi lion", 88, "animation").toString(),
                OU + " : assemble titre, \\" - \\", duree, \\" min - \\" et genre avec des +");
    }

    @Test
    @DisplayName("toString renvoie le texte sans rien afficher")
    void nAffichePas() {
        String affiche = capturer(() -> new Film("Le Roi lion", 88, "animation").toString());
        assertTrue(affiche.isEmpty(), OU + " : toString doit RENVOYER le texte avec return, pas l'afficher avec println");
    }
""")

T["05"] = ("Le troisième film dans App", "App.java, TODO étape 5", "", """
    @Test
    @DisplayName("App affiche les trois films")
    void troisFilms() {
        appAffiche(OU + " : crée chihiro avec new Film(...), puis affiche-le avec System.out.println(chihiro);",
                "Le Roi lion - 88 min - animation", "Intouchables - 112 min - comédie",
                "Le Voyage de Chihiro - 125 min - animation");
    }
""")

T["06"] = ("La liste de films", "Programme.java, TODO étape 6", AIDES_FILMS, """
    @Test
    @DisplayName("Programme a un attribut private List films")
    void attributFilms() {
        attribut(Programme.class, "films", List.class, OU);
    }

    @Test
    @DisplayName("Juste après new Programme(), la liste existe et elle est vide")
    void listeCreee() {
        Object films = valeur(new Programme(), "films", OU);
        assertNotNull(films, OU + " : la liste vaut null. Dans le constructeur, écris films = new ArrayList<>();");
        assertEquals(0, ((List<?>) films).size(), OU + " : la liste d'un programme neuf doit être vide");
    }
""")

T["07"] = ("Ajouter et compter", "Programme.java, TODO étape 7", AIDES_FILMS, """
    @Test
    @DisplayName("Un programme neuf contient 0 film")
    void neuf() {
        assertEquals(0, new Programme().nombreDeFilms(), OU);
    }

    @Test
    @DisplayName("Après deux ajouts, nombreDeFilms() renvoie 2")
    void deuxAjouts() {
        Programme p = new Programme();
        p.ajouterFilm(roiLion());
        p.ajouterFilm(intouchables());
        assertEquals(2, p.nombreDeFilms(),
                OU + " : ajouterFilm doit faire films.add(film) et nombreDeFilms doit renvoyer films.size()");
    }

    @Test
    @DisplayName("Deux programmes ont chacun leur liste")
    void deuxProgrammes() {
        Programme a = new Programme();
        Programme b = new Programme();
        a.ajouterFilm(roiLion());
        assertEquals(0, b.nombreDeFilms(), OU + " : l'autre programme doit rester vide (films serait-il static ?)");
    }
""")

T["08"] = ("Ce film-là est-il au programme ?", "Programme.java, TODO étape 8", AIDES_PROGRAMME, """
    @Test
    @DisplayName("contientFilm renvoie true pour un film ajouté")
    void present() {
        Object[] t = programmeDeTest();
        assertTrue(((Programme) t[0]).contientFilm((Film) t[3]), OU + " : renvoie films.contains(film)");
    }

    @Test
    @DisplayName("contientFilm renvoie false pour un film jamais ajouté")
    void absent() {
        assertFalse(((Programme) programmeDeTest()[0]).contientFilm(new Film("Dune", 155, "science-fiction")), OU);
    }
""")

T["09"] = ("Chercher un film par son titre", "Programme.java, TODO étape 9", AIDES_PROGRAMME, """
    @Test
    @DisplayName("contientTitre renvoie true quand un film porte ce titre")
    void present() {
        assertTrue(((Programme) programmeDeTest()[0]).contientTitre(new String("Intouchables")),
                OU + " : 1er trou = films ; 2e trou = film.getTitre().equals(titre). Compare avec equals, pas ==");
    }

    @Test
    @DisplayName("contientTitre regarde tous les films, pas seulement le premier")
    void tous() {
        assertTrue(((Programme) programmeDeTest()[0]).contientTitre("Le Voyage de Chihiro"),
                OU + " : Chihiro est le 3e film ; le return false doit rester APRÈS la boucle");
    }

    @Test
    @DisplayName("contientTitre renvoie false quand aucun film ne porte ce titre")
    void absent() {
        assertFalse(((Programme) programmeDeTest()[0]).contientTitre("Dune"), OU);
    }
""")

T["10"] = ("Retirer un film par son titre", "Programme.java, TODO étape 10", AIDES_PROGRAMME, """
    @Test
    @DisplayName("retirerFilmParTitre renvoie le film retiré")
    void renvoie() {
        Object[] t = programmeDeTest();
        assertSame(t[2], ((Programme) t[0]).retirerFilmParTitre("Intouchables"),
                OU + " : les trous sont films.size(), films.get(i).getTitre().equals(titre), et films.remove(i)");
    }

    @Test
    @DisplayName("Un seul film est retiré, même s'il est deux fois au programme")
    void unSeul() {
        Object[] t = programmeDeTest();
        Programme p = (Programme) t[0];
        p.retirerFilmParTitre("Le Roi lion");
        assertEquals(3, p.nombreDeFilms(), OU + " : il y avait 4 films, il doit en rester 3");
        assertTrue(p.contientFilm((Film) t[1]), OU + " : il doit rester un exemplaire du Roi lion");
    }

    @Test
    @DisplayName("Titre absent : rien n'est retiré, et la méthode renvoie null")
    void absent() {
        Programme p = (Programme) programmeDeTest()[0];
        assertNull(p.retirerFilmParTitre("Dune"), OU);
        assertEquals(4, p.nombreDeFilms(), OU + " : aucun film ne doit être retiré");
    }
""")

T["11"] = ("Les films d'un genre", "Programme.java, TODO étape 11", AIDES_PROGRAMME, """
    @Test
    @DisplayName("filmsDeGenre(\\"animation\\") renvoie les bons films, dans l'ordre")
    void animation() {
        Object[] t = programmeDeTest();
        List<Film> r = ((Programme) t[0]).filmsDeGenre("animation");
        assertNotNull(r, OU + " : la méthode renvoie null");
        assertEquals(List.of(t[1], t[3], t[1]), r,
                OU + " : 1er trou = film.getGenre().equals(genre) ; 2e trou = resultat.add(film)");
    }

    @Test
    @DisplayName("Aucun film de ce genre : une liste vide, pas null")
    void vide() {
        List<Film> r = ((Programme) programmeDeTest()[0]).filmsDeGenre("western");
        assertNotNull(r, OU + " : renvoie une liste vide, pas null");
        assertEquals(0, r.size(), OU);
    }

    @Test
    @DisplayName("Le programme ne change pas")
    void inchange() {
        Programme p = (Programme) programmeDeTest()[0];
        p.filmsDeGenre("animation");
        assertEquals(4, p.nombreDeFilms(), OU + " : on ajoute dans resultat, on ne retire rien de films");
    }
""")

T["12"] = ("La durée totale", "Programme.java, TODO étape 12", AIDES_PROGRAMME, """
    @Test
    @DisplayName("dureeTotale() additionne les durées")
    void total() {
        assertEquals(88 + 112 + 125 + 88, ((Programme) programmeDeTest()[0]).dureeTotale(),
                OU + " : entre les deux lignes, une boucle sur films avec total = total + film.getDuree();");
    }

    @Test
    @DisplayName("Un programme vide dure 0 minute")
    void vide() {
        assertEquals(0, new Programme().dureeTotale(), OU);
    }
""")

T["13"] = ("Le texte du programme", "Programme.java, TODO étape 13", AIDES_PROGRAMME, """
    @Test
    @DisplayName("toString d'un programme de 2 films")
    void deuxFilms() {
        Programme p = new Programme();
        p.ajouterFilm(roiLion());
        p.ajouterFilm(intouchables());
        assertEquals(List.of("Programme : 2 films", "Le Roi lion - 88 min - animation", "Intouchables - 112 min - comédie"),
                lignes(p.toString()),
                OU + " : le trou = films.size() ; puis une boucle avec texte = texte + \\"\\\\n\\" + film;");
    }

    @Test
    @DisplayName("toString d'un programme vide")
    void vide() {
        assertEquals(List.of("Programme : 0 films"), lignes(new Programme().toString()), OU);
    }
""")

T["14"] = ("Le programme dans App", "App.java, TODO étape 14", "", """
    @Test
    @DisplayName("App affiche le programme de 3 films")
    void programme() {
        appAffiche(OU + " : programme.ajouterFilm(chihiro); puis System.out.println(programme);",
                "Programme : 3 films", "Le Roi lion - 88 min - animation", "Intouchables - 112 min - comédie",
                "Le Voyage de Chihiro - 125 min - animation", "Durée totale : 325 min");
    }
""")

T["15"] = ("Une séance a un film", "Seance.java, TODO étape 15", AIDES_FILMS, """
    @Test
    @DisplayName("Seance a un attribut private Film film")
    void attributFilm() {
        attribut(Seance.class, "film", Film.class, OU);
    }

    @Test
    @DisplayName("Le constructeur range le film dans l'attribut")
    void constructeur() {
        Film f = roiLion();
        assertSame(f, valeur(new Seance(f, 50), "film", OU), OU + " : écris this.film = film; comme this.places = places;");
    }
""")

T["16"] = ("getFilm", "Seance.java, TODO étape 16", AIDES_FILMS, """
    @Test
    @DisplayName("getFilm() renvoie le film de la séance")
    void getFilm() {
        Film f = roiLion();
        assertSame(f, new Seance(f, 50).getFilm(), OU + " : renvoie l'attribut film, comme getPlaces renvoie places");
    }

    @Test
    @DisplayName("On peut enchaîner : seance.getFilm().getTitre()")
    void chaine() {
        Film f = new Seance(roiLion(), 50).getFilm();
        assertNotNull(f, OU + " : getFilm renvoie null. Remplace return null; par return film;");
        assertEquals("Le Roi lion", f.getTitre(), OU);
    }
""")

T["17"] = ("Réserver des places", "Seance.java, TODO étape 17", AIDES_FILMS, """
    @Test
    @DisplayName("Assez de places : reserver renvoie true et enlève les places")
    void assez() {
        Seance s = new Seance(intouchables(), 4);
        assertTrue(s.reserver(3), OU + " : 1er trou = nombre ; 2e trou = places - nombre");
        assertEquals(1, s.getPlaces(), OU + " : il restait 4 places, on en a réservé 3");
    }

    @Test
    @DisplayName("Exactement le nombre de places restantes : la réservation passe")
    void juste() {
        Seance s = new Seance(intouchables(), 4);
        assertTrue(s.reserver(4), OU + " : la condition est places >= nombre (avec le =)");
        assertEquals(0, s.getPlaces(), OU);
    }

    @Test
    @DisplayName("Pas assez de places : reserver renvoie false et ne change rien")
    void pasAssez() {
        Seance s = new Seance(intouchables(), 4);
        assertFalse(s.reserver(5), OU);
        assertEquals(4, s.getPlaces(), OU + " : sans assez de places, rien ne doit changer");
    }
""")

T["18"] = ("La liste des séances", "Cinema.java, TODO étape 18", "", """
    @Test
    @DisplayName("Cinema a un attribut private List seances")
    void attributSeances() {
        attribut(Cinema.class, "seances", List.class, OU);
    }

    @Test
    @DisplayName("Juste après new Cinema(), la liste existe et elle est vide")
    void listeCreee() {
        Object seances = valeur(new Cinema(), "seances", OU);
        assertNotNull(seances, OU + " : la liste vaut null. Dans le constructeur, écris seances = new ArrayList<>();");
        assertEquals(0, ((List<?>) seances).size(), OU);
    }
""")

T["19"] = ("Ajouter et lire les séances", "Cinema.java, TODO étape 19", AIDES_FILMS, """
    @Test
    @DisplayName("ajouterSeance range les séances, et getSeances les renvoie dans l'ordre")
    void ajouter() {
        Cinema c = new Cinema();
        Seance s1 = new Seance(roiLion(), 50);
        Seance s2 = new Seance(intouchables(), 4);
        c.ajouterSeance(s1);
        c.ajouterSeance(s2);
        assertEquals(List.of(s1, s2), c.getSeances(),
                OU + " : ajouterSeance fait seances.add(seance) ; getSeances renvoie seances");
    }

    @Test
    @DisplayName("Deux cinémas ont chacun leurs séances")
    void deuxCinemas() {
        Cinema a = new Cinema();
        Cinema b = new Cinema();
        a.ajouterSeance(new Seance(roiLion(), 50));
        assertEquals(0, b.getSeances().size(), OU + " : l'autre cinéma doit rester vide");
    }
""")

T["20"] = ("Trouver la séance d'un film", "Caissier.java, TODO étape 20", AIDES_CINEMA, """
    @Test
    @DisplayName("seanceDuFilm renvoie la séance dont le film porte ce titre")
    void trouve() {
        Cinema c = cinemaDeTest();
        assertSame(c.getSeances().get(1), new Caissier().seanceDuFilm(new String("Intouchables"), c),
                OU + " : les trous sont getSeances(), getTitre() et seance");
    }

    @Test
    @DisplayName("seanceDuFilm renvoie null quand aucun film ne porte ce titre")
    void absent() {
        assertNull(new Caissier().seanceDuFilm("Dune", cinemaDeTest()), OU + " : le return null reste après la boucle");
    }
""")

T["21"] = ("Le film est-il disponible ?", "Caissier.java, TODO étape 21", AIDES_CINEMA, """
    @Test
    @DisplayName("filmDisponible renvoie true pour un film qui a une séance")
    void disponible() {
        assertTrue(new Caissier().filmDisponible("Le Roi lion", cinemaDeTest()),
                OU + " : return seanceDuFilm(titre, cinema) != null;");
    }

    @Test
    @DisplayName("filmDisponible renvoie false pour un film sans séance")
    void absent() {
        assertFalse(new Caissier().filmDisponible("Dune", cinemaDeTest()), OU);
    }
""")

T["22"] = ("Vendre des places", "Caissier.java, TODO étape 22", AIDES_CINEMA, """
    @Test
    @DisplayName("Assez de places : la vente a lieu et les places diminuent")
    void vente() {
        Cinema c = cinemaDeTest();
        assertTrue(new Caissier().vendre("Intouchables", 3, c),
                OU + " : les trous sont titre, cinema, puis seance.reserver(nombre)");
        assertEquals(1, c.getSeances().get(1).getPlaces(), OU + " : il restait 4 places, on en a vendu 3");
    }

    @Test
    @DisplayName("Pas assez de places : pas de vente")
    void pasAssez() {
        Cinema c = cinemaDeTest();
        assertFalse(new Caissier().vendre("Intouchables", 5, c), OU);
        assertEquals(4, c.getSeances().get(1).getPlaces(), OU);
    }

    @Test
    @DisplayName("Film sans séance : pas de vente, et pas d'erreur")
    void sansSeance() {
        assertFalse(new Caissier().vendre("Dune", 2, cinemaDeTest()), OU + " : si seance vaut null, on renvoie false");
    }

    @Test
    @DisplayName("App vend les places comme prévu")
    void app() {
        appAffiche(OU, "Intouchables disponible : true", "Vente de 3 places pour Intouchables : true",
                "Vente de 3 places pour Intouchables : false", "Vente de 2 places pour Dune : false");
    }
""")

T["23"] = ("La marche vers le TP", "Cinema.java, TODO étape 23", AIDES_CINEMA, """
    @Test
    @DisplayName("Cinema a une méthode public int placesRestantes() qui additionne les places")
    void placesRestantes() {
        assertEquals(54, appeler(cinemaDeTest(), "placesRestantes", int.class, OU),
                OU + " : 50 places pour Le Roi lion + 4 pour Intouchables");
    }

    @Test
    @DisplayName("Un cinéma sans séance n'a aucune place")
    void vide() {
        assertEquals(0, appeler(new Cinema(), "placesRestantes", int.class, OU), OU);
    }

    @Test
    @DisplayName("App affiche les places restantes")
    void app() {
        appAffiche("App.java, TODO étape 23 : décommente la dernière ligne de App", "Places restantes : 51");
    }
""")


def fichiers():
    return {"Etape" + n + "Test.java": classe(n, titre, ou, aides, corps) for n, (titre, ou, aides, corps) in T.items()}
