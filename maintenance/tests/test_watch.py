import unittest
from maintenance.watch import detect
from maintenance.policy_check import sensitive, license_path
class TestWatch(unittest.TestCase):
    def test_unchanged(self):
        self.assertEqual(detect({"a/b":{"main":"a","latest":"v1"}},lambda p: {"object":{"sha":"a"}} if p.endswith("main") else [{"tag_name":"v1"}]),[])
    def test_detects_both(self):
        changes=detect({"a/b":{"main":"a","latest":"v1"}},lambda p: {"object":{"sha":"b"}} if p.endswith("main") else [{"tag_name":"v2"}])
        self.assertEqual([c["field"] for c in changes],["main","latest"])
    def test_api_error_not_silenced(self):
        def fail(p): raise RuntimeError("API unavailable")
        with self.assertRaises(RuntimeError): detect({"a/b":{"main":"a","latest":"v1"}},fail)
    def test_sensitive(self):
        for p in ["MFI/identity.pk8","aa/certs/AAHU.KEY","MFI/certificate.p7b","CICVER/fs0.img"]: self.assertTrue(sensitive(p))
        self.assertFalse(sensitive("cpl/src/mfi/mfi_local.c"))
        self.assertTrue(license_path("aa/LICENSE.md"))
if __name__=="__main__": unittest.main()
