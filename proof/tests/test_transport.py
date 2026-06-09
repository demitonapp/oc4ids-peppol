import copy
import unittest

from _support import EXAMPLES, INVALID

from oc4ids_peppol.envelope import wrap
from oc4ids_peppol.project import load_package
from oc4ids_peppol.transport import DoctypeNotSupported, MockTransport


def _sbd(pkg, sender="00000000000", receiver="11111111111"):
    return wrap(pkg, sender_abn=sender, receiver_abn=receiver)


class TestMockTransport(unittest.TestCase):
    def setUp(self):
        self.valid = load_package(EXAMPLES / "oc4ids-project-package.example.json")

    def test_valid_package_accepted(self):
        receipt = MockTransport().send(_sbd(self.valid))
        self.assertTrue(receipt.transport_ack)
        self.assertTrue(receipt.mlr.accepted)
        self.assertEqual(receipt.mlr.status, "AP")

    def test_invalid_package_rejected_with_errors(self):
        bad = load_package(INVALID / "bad-nature.json")
        # bad-nature publisher uid matches default sender, so it wraps fine.
        receipt = MockTransport().send(_sbd(bad))
        self.assertTrue(receipt.transport_ack)
        self.assertFalse(receipt.mlr.accepted)
        self.assertEqual(receipt.mlr.status, "RE")
        self.assertTrue(receipt.mlr.errors)

    def test_unsupported_doctype_refused(self):
        transport = MockTransport(supported_doctypes=set())
        with self.assertRaises(DoctypeNotSupported):
            transport.send(_sbd(self.valid))

    def test_duplicate_uri_idempotent(self):
        transport = MockTransport()
        sbd = _sbd(self.valid)
        first = transport.send(sbd)
        second = transport.send(sbd)
        self.assertFalse(first.duplicate)
        self.assertTrue(second.duplicate)
        self.assertEqual(second.mlr.status, first.mlr.status)

    def test_same_uri_different_content_is_not_a_cached_accept(self):
        # Idempotency is content-aware: a changed payload reusing a uri must be
        # validated afresh, not returned as the earlier accept.
        transport = MockTransport()
        first = transport.send(_sbd(self.valid))
        self.assertEqual(first.mlr.status, "AP")
        tampered = copy.deepcopy(self.valid)
        tampered["projects"][0]["contractingProcesses"][0]["summary"]["nature"] = ["works"]
        receipt = transport.send(_sbd(tampered))
        self.assertFalse(receipt.duplicate)
        self.assertEqual(receipt.mlr.status, "RE")

    def test_supersession_rejects_non_increasing_publisheddate(self):
        transport = MockTransport()
        transport.send(_sbd(self.valid))  # publishedDate 2026-06-10
        older = copy.deepcopy(self.valid)
        older["uri"] = self.valid["uri"] + "/older"
        older["publishedDate"] = "2026-01-01T00:00:00Z"
        receipt = transport.send(_sbd(older))
        self.assertEqual(receipt.mlr.status, "RE")
        self.assertIn("not greater", receipt.mlr.reason)

    def test_newer_snapshot_supersedes(self):
        transport = MockTransport()
        transport.send(_sbd(self.valid))
        newer = copy.deepcopy(self.valid)
        newer["uri"] = self.valid["uri"] + "/newer"
        newer["publishedDate"] = "2026-09-01T00:00:00Z"
        receipt = transport.send(_sbd(newer))
        self.assertEqual(receipt.mlr.status, "AP")


if __name__ == "__main__":
    unittest.main()
