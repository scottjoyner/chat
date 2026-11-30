"""Hermetic stdlib tests for the pure dedupe signature helper.

No pytest, no I/O, no network: import tts_agent.queue.dedupe.make_signature
and assert its normalization / separation invariants.
"""
import unittest

from tts_agent.queue.dedupe import make_signature


class MakeSignatureTest(unittest.TestCase):
    def test_deterministic(self):
        self.assertEqual(make_signature("t1", "hello"), make_signature("t1", "hello"))

    def test_text_normalization(self):
        # strip + lowercase + whitespace collapse must yield the same key
        self.assertEqual(
            make_signature("t1", "  Hello   WORLD\n"),
            make_signature("t1", "hello world"),
        )

    def test_turn_id_participates(self):
        self.assertNotEqual(make_signature("t1", "hello"), make_signature("t2", "hello"))

    def test_distinct_text(self):
        self.assertNotEqual(make_signature("t1", "hello"), make_signature("t1", "world"))

    def test_is_sha256_hex(self):
        sig = make_signature("t1", "hello")
        self.assertEqual(len(sig), 64)
        self.assertTrue(all(c in "0123456789abcdef" for c in sig))


if __name__ == "__main__":
    unittest.main()
