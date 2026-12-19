"""NT3 CTA, domain-only privacy, honest responses; executable with unittest too."""
import unittest

from shared.requests import valid_subject


class NT3Functional(unittest.TestCase):
    def test_public_registered_domain_is_allowed(self):
        for domain in ("example.com", "example.co.uk", "example.com.vn", "www.ck", "a.b.ck"):
            self.assertTrue(valid_subject("mistaken_block", "domain", domain, ()), domain)

    def test_urls_subdomains_suffixes_and_ip_are_rejected(self):
        for value in ("https://example.com/private", "a.example.com", "example.com?q=private", "co.uk",
                      "com.vn", "blogspot.com", "127.0.0.1", "secret.invalid", "example.com:443", "x.game.test"):
            self.assertFalse(valid_subject("mistaken_block", "domain", value, ("game.test",)), value)
        self.assertTrue(valid_subject("mistaken_block", "domain", "game.test", ("game.test",)))
        self.assertFalse(valid_subject("mistaken_block", "domain", "unapproved.test", ("game.test",)))

    def test_two_ctas_and_local_validation(self):
        from agent.tray.requests import new_request
        from server.request_pages import child_form
        for kind, label in (("extra_time", "Xin thêm giờ"), ("mistaken_block", "Con nghĩ trang này bị chặn nhầm")):
            self.assertIn(f'<button type="submit">{label}</button>', child_form(["fixture"], "csrf", kind))
        self.assertIn("15 phút",child_form(["fixture"],"csrf","extra_time"))
        data=new_request("domain", "Example.COM.VN.")
        self.assertEqual(data["subject"], "example.com.vn")
        self.assertIsNone(new_request("domain", "https://example.com/private"))
        self.assertIsNone(new_request("domain", "child.example.com"))
        self.assertIsNone(new_request("extra_time")["subject"])

    def test_pending_and_denied_feedback_remains_distinct(self):
        from agent.tray.requests import request_text
        view={"status":"online","last_success":2,"requests":[
            {"kind":"extra_time","status":"pending","effect":None,"requested_at":1,"decided_at":None},
            {"kind":"mistaken_block","subject":"example.com.vn","status":"denied","effect":None,
             "requested_at":1,"decided_at":2}]}
        text=request_text(view)
        self.assertIn("Đang chờ phụ huynh",text)
        self.assertIn("Đã từ chối",text)
        self.assertIn("Phản hồi:",text)
        self.assertNotIn("example.com.vn",request_text({**view,"status":"unavailable"}))
