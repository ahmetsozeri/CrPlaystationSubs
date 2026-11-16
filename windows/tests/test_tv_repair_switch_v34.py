"""Verify Android source hooks for physical PC re-pair, not a TV acceptance test.

Companion Java JVM ConnectionReplacementTest exercises real threads and
non-interruptible old polls, while this test checks the production Service
actually USES that supervisor instead of leaving the fix unused.
"""
from pathlib import Path
import unittest

ROOT=Path(__file__).resolve().parents[2]
MAIN=ROOT/'android-tv/app/src/main/java/com/crplaystationsubs/tv/OverlayService.java'
API=ROOT/'android-tv/app/src/main/java/com/crplaystationsubs/tv/ApiClient.java'

class ConnectionReplacementIntegrationTests(unittest.TestCase):
    def test_service_replaces_old_pc_even_if_thread_alive(self):
        source=MAIN.read_text()
        self.assertIn('listener.startForConnection(identity,',source)
        self.assertIn('listener.isCurrent(owner)',source)
        self.assertIn('if (!listener.isCurrent(owner)) return;',source)
        self.assertIn('queueLatestCaption(event, client, owner, thisConnectionQueue)',source)
        self.assertIn('uiEvents = newQueue;',source)
        self.assertIn('final LatestCaptionUiBuffer<QueuedCaption> newQueue = new LatestCaptionUiBuffer<>();',source)
        self.assertIn('thisConnectionQueue.take()',source)
        self.assertIn('ackPool.getQueue().clear();',source)

    def test_retired_unauthorized_response_cannot_revoke_new_token(self):
        source=MAIN.read_text()
        self.assertIn('if (!token.equals(prefs.getString("token", ""))) return;',source)
        self.assertIn('if (!listener.isCurrent(owner)) return;',source)
        self.assertIn('prefs.edit().remove("token")',source)

    def test_repair_does_not_create_duplicate_window_overlay(self):
        source=MAIN.read_text()
        self.assertIn('if (overlayAttached) return true;',source)
        self.assertIn('overlayAttached = true;',source)
        self.assertIn('overlayAttached = false;',source)

    def test_http_uses_bounded_response_read_and_short_pair_timeout(self):
        source=API.read_text()
        self.assertIn('path.startsWith("/api/v1/events?") ? 23000 : 5000',source)
        self.assertIn('char[] buffer = new char[4096]',source)
        self.assertIn('getContentLengthLong()',source)
        self.assertNotIn('reader.readLine()',source.split('try (BufferedReader reader')[1])

if __name__=='__main__':unittest.main()
