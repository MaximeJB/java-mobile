package org.junit.jupiter.api;

/** Ordre des tests (ici, seul @Order compte). */
public interface MethodOrderer {
    class OrderAnnotation implements MethodOrderer {
    }

    class MethodName implements MethodOrderer {
    }
}
