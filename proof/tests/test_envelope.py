import unittest

from _support import EXAMPLES

from oc4ids_peppol import doctype
from oc4ids_peppol.envelope import PublisherSenderMismatch, unwrap, wrap
from oc4ids_peppol.project import load_package, normalise


class TestEnvelope(unittest.TestCase):
    def setUp(self):
        self.pkg = load_package(EXAMPLES / "oc4ids-project-package.example.json")

    def test_round_trip_preserves_package(self):
        sbd = wrap(self.pkg, sender_abn="00000000000", receiver_abn="11111111111")
        header, back = unwrap(sbd)
        self.assertEqual(back, normalise(self.pkg))
        self.assertEqual(header.sender, doctype.participant_id("00000000000"))
        self.assertEqual(header.receiver, doctype.participant_id("11111111111"))
        self.assertEqual(header.document_id, doctype.DOCUMENT_ID)
        self.assertEqual(header.process_id, doctype.PROCESS_ID)

    def test_publisher_sender_mismatch_refused(self):
        with self.assertRaises(PublisherSenderMismatch):
            wrap(self.pkg, sender_abn="99999999999", receiver_abn="11111111111")

    def test_no_publisher_uid_allows_wrap(self):
        pkg = load_package(EXAMPLES / "oc4ids-project-package.example.json")
        pkg["publisher"].pop("uid", None)
        sbd = wrap(pkg, sender_abn="22222222222", receiver_abn="11111111111")
        header, _ = unwrap(sbd)
        self.assertEqual(header.sender, doctype.participant_id("22222222222"))


if __name__ == "__main__":
    unittest.main()
