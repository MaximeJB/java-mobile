package jm;

import java.lang.reflect.Constructor;
import java.lang.reflect.InvocationTargetException;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

import org.junit.jupiter.api.DisplayName;
import org.junit.jupiter.api.Order;
import org.junit.jupiter.api.Test;

/** Lance des classes de test écrites pour JUnit 5 (@Test, @Order, @DisplayName), avec les messages de Verif. */
public final class JUnit {
    public static void lancer(String[] args, Class<?>... classes) {
        Verif.debut(args);
        for (Class<?> c : classes) {
            List<Method> tests = new ArrayList<>();
            for (Method m : c.getDeclaredMethods()) {
                if (m.isAnnotationPresent(Test.class)) tests.add(m);
            }
            tests.sort(Comparator.comparingInt((Method m) -> m.isAnnotationPresent(Order.class)
                    ? m.getAnnotation(Order.class).value() : Integer.MAX_VALUE / 2).thenComparing(Method::getName));
            for (Method m : tests) {
                DisplayName dn = m.getAnnotation(DisplayName.class);
                String nom = dn != null ? dn.value() : m.getName() + "()";
                Verif.test(nom, () -> {
                    Constructor<?> k = c.getDeclaredConstructor();
                    k.setAccessible(true);
                    Object instance = k.newInstance();
                    m.setAccessible(true);
                    try {
                        m.invoke(instance);
                    } catch (InvocationTargetException e) {
                        throw e.getCause();
                    }
                });
            }
        }
        Verif.fin();
    }
}
