/** Garde-fou de java-mobile : arrête une boucle qui ne finit pas. */
public final class _G {
    /** Levée quand le code tourne trop longtemps. */
    public static final class TropLong extends Error {
        public TropLong() { super("trop long"); }
    }
    private static long debut = System.nanoTime();
    private static int tours = 0;
    public static long limiteNs = 3_000_000_000L;
    public static void reset() { debut = System.nanoTime(); tours = 0; }
    public static void t() {
        if ((++tours & 1023) == 0 && System.nanoTime() - debut > limiteNs) {
            throw new TropLong();
        }
    }
}
