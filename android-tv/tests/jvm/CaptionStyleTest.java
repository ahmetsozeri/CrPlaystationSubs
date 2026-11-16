package com.crplaystationsubs.tv;

public final class CaptionStyleTest {
    private static int checks=0;
    private static void confirm(boolean condition) {
        if (!condition) throw new AssertionError("TV caption style contract failed at " + checks);
        checks++;
    }

    public static void main(String[] args) {
        CaptionStyle defaults = new CaptionStyle(25, 88, true);
        confirm(defaults.textSp == 25);
        confirm(defaults.bottomDp == 88);
        confirm(defaults.shaded);
        confirm(defaults.changeText(4).textSp == 29);
        confirm(defaults.changeText(-100).textSp == 16);
        confirm(defaults.changeText(100).textSp == 42);
        confirm(defaults.changeBottom(-100).bottomDp == 16);
        confirm(defaults.changeBottom(500).bottomDp == 260);
        confirm(defaults.toggleBackground().shaded == false);
        confirm(defaults.toggleBackground().toggleBackground().shaded);
        confirm(defaults.label().contains("25 sp"));
        System.out.println("TV subtitle style: " + checks + "/" + checks + " host JVM checks passed");
    }
}
