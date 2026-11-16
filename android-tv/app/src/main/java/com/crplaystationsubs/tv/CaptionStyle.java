package com.crplaystationsubs.tv;

/** Remote-control-friendly subtitle appearance bounds, independent of Android. */
public final class CaptionStyle {
    public final int textSp;
    public final int bottomDp;
    public final boolean shaded;

    private static int bound(int value, int min, int max) {
        return Math.max(min, Math.min(max, value));
    }

    public CaptionStyle(int textSp, int bottomDp, boolean shaded) {
        this.textSp = bound(textSp, 16, 42);
        this.bottomDp = bound(bottomDp, 16, 260);
        this.shaded = shaded;
    }

    public CaptionStyle changeText(int delta) {
        return new CaptionStyle(textSp + delta, bottomDp, shaded);
    }

    public CaptionStyle changeBottom(int delta) {
        return new CaptionStyle(textSp, bottomDp + delta, shaded);
    }

    public CaptionStyle toggleBackground() {
        return new CaptionStyle(textSp, bottomDp, !shaded);
    }

    public String label() {
        return "Yazı " + textSp + " sp  |  Yükseklik " + bottomDp + " dp  |  " +
                (shaded ? "Arka plan açık" : "Arka plan kapalı");
    }
}
