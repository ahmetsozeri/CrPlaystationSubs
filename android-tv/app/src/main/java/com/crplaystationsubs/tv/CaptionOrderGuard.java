package com.crplaystationsubs.tv;

import java.util.ArrayDeque;

/**
 * Pure Java caption ordering guard. Independent from Android UI, testable on JVM.
 *
 * Avoids a delayed show overwriting a newer clear in the same source utterance,
 * and refuses events from old sessions after a reconnect or Windows restart.
 */
public final class CaptionOrderGuard {
    private static final int OLD_SESSION_LIMIT = 8;
    private final ArrayDeque<String> retiredSessions = new ArrayDeque<>();
    private String session = "";
    private long latestSource = -1;
    private long latestEvent = -1;

    /** Explicitly advance on a server reset before later UI events are applied.
     * A late queued event from the old session must never become current again.
     */
    public synchronized boolean resetTo(String incomingSession) {
        if (incomingSession == null || incomingSession.isEmpty() ||
                incomingSession.length() > 64 || retiredSessions.contains(incomingSession)) {
            return false;
        }
        if (incomingSession.equals(session)) return true;
        if (!session.isEmpty()) {
            retiredSessions.addLast(session);
            if (retiredSessions.size() > OLD_SESSION_LIMIT) retiredSessions.removeFirst();
        }
        session = incomingSession;
        latestSource = -1;
        latestEvent = -1;
        return true;
    }

    public synchronized boolean accept(String incomingSession, long sourceSeq, long eventSeq) {
        if (incomingSession == null || incomingSession.length() == 0 ||
                sourceSeq < 0 || eventSeq <= 0) return false;
        if (!incomingSession.equals(session) && !resetTo(incomingSession)) return false;
        if (sourceSeq < latestSource || eventSeq <= latestEvent) return false;
        latestSource = sourceSeq;
        latestEvent = eventSeq;
        return true;
    }

    public synchronized String currentSession() { return session; }
    public synchronized long latestSourceSeq() { return latestSource; }
}
