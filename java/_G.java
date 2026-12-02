package jm;

import java.io.IOException;
import java.io.OutputStream;

/** Garde-fou de java-mobile : arrête une boucle qui ne finit pas et une sortie sans fin. */
public final class _G {
    /** Levée quand le code tourne trop longtemps. */
    public static final class TropLong extends Error {
        public TropLong() { super("trop long"); }
    }

    /** Levée quand le programme affiche beaucoup trop de texte. */
    public static final class TropDeSortie extends Error {
        public TropDeSortie() { super("trop de sortie"); }
    }

    private static long debut = System.nanoTime();
    private static int tours = 0;
    public static long limiteNs = 2_500_000_000L;

    public static void reset() { debut = System.nanoTime(); tours = 0; }

    /** Appelé au début du corps des boucles « while (true) » et « for (;;) ». */
    public static void t() {
        if ((++tours & 1023) == 0 && System.nanoTime() - debut > limiteNs) {
            throw new TropLong();
        }
    }

    /** Appelé dans la condition des autres boucles : « _G.c() && (condition) ». */
    public static boolean c() {
        t();
        return true;
    }

    /** Un flux de sortie qui s'arrête au-delà de max octets. */
    public static final class Limite extends OutputStream {
        private final OutputStream cible;
        private final long max;
        private long n;
        public Limite(OutputStream cible, long max) { this.cible = cible; this.max = max; }
        @Override public void write(int b) throws IOException {
            if (++n > max) throw new TropDeSortie();
            cible.write(b);
        }
        @Override public void write(byte[] b, int off, int len) throws IOException {
            if (n + len > max) {
                int reste = (int) Math.max(0, max - n);
                cible.write(b, off, reste);
                n = max + 1;
                throw new TropDeSortie();
            }
            n += len;
            cible.write(b, off, len);
        }
        @Override public void flush() throws IOException { cible.flush(); }
    }
}
