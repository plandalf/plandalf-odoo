from odoo.exceptions import ValidationError
from odoo.tests import HttpCase, TransactionCase, tagged

from ..models import valid_host


class TestWebsite(TransactionCase):
    def test_settings(self):
        site = self.env["website"].search([], limit=1)
        other = self.env["website"].create({"name": "Second"})
        for value in [
            "x.plandalf.dev.evil",
            "a.plandalf.dev\n",
            "-x.plandalf.dev",
            "plandalf.dev",
            "a.plandalf.dev:1",
        ]:
            self.assertFalse(valid_host(value))
            with self.assertRaises(ValidationError), self.env.cr.savepoint():
                other.plandalf_host = value
        settings = self.env["res.config.settings"].create({"website_id": other.id})
        settings.write(
            {"plandalf_host": "a.b.plandalf.dev", "plandalf_everywhere": True}
        )
        self.assertEqual(
            other._plandalf_page("plain")[1],
            "https://a.b.plandalf.dev/js/plandalf-sdk.js",
        )
        self.assertNotEqual(site.plandalf_host, other.plandalf_host)

    def test_output(self):
        site = self.env["website"].search([], limit=1)
        site.write({"plandalf_mode": "test", "plandalf_everywhere": False})
        body = '<div class="s_pd_buy" data-pd-slug="https://x.com/o/x-1/?a=b" data-pd-label="&lt;img&gt;" data-pd-size="bad"></div>'
        html, src = site._plandalf_page(body)
        self.assertTrue(src)
        self.assertIn('data-plandalf-present="x-1"', html)
        self.assertIn('data-plandalf-size="standard"', html)
        self.assertIn('data-plandalf-mode="test"', html)
        self.assertIn(">&lt;img&gt;</button>", html)
        self.assertFalse(site._plandalf_page(body.replace("x-1", "bad!"))[1])
        for kind, attr in [("timer", "promo"), ("checkout", "mount")]:
            self.assertIn(
                f'data-plandalf-{attr}="x-1"',
                site._plandalf_page(body.replace("s_pd_buy", "s_pd_" + kind))[0],
            )

    def test_neighbors(self):
        site = self.env["website"].search([], limit=1)
        block = '<div class="s_pd_buy" data-pd-slug="x"></div>'
        page = "before" + block + block + "\n" + block + "after"
        result = site._plandalf_page(page)[0]
        self.assertEqual(result.count("></button>"), 0)
        self.assertEqual(result.count("Buy now</button></div></div>"), 3)
        self.assertTrue(result.endswith("</div>after"))


@tagged("post_install", "-at_install")
class TestEditorView(HttpCase):
    def test_owner_sees_live_page_outside_the_editor(self):
        self.env["website.page"].create(
            {
                "name": "Plandalf test",
                "url": "/plandalf-test",
                "type": "qweb",
                "is_published": True,
                "arch": '<t t-name="website_plandalf.test_page"><t t-call="website.layout"><div id="wrap">'
                '<div class="s_pd_buy" data-pd-slug="x-1"></div></div></t></t>',
            }
        )
        live = 'data-plandalf-present="x-1"'
        page = self.url_open("/plandalf-test", headers={"Sec-Fetch-Dest": "iframe"})
        self.assertIn(live, page.text)
        self.authenticate("admin", "admin")
        page = self.url_open("/plandalf-test", headers={"Sec-Fetch-Dest": "document"})
        self.assertIn(live, page.text)
        self.assertIn("/js/plandalf-sdk.js", page.text)
        for headers in ({"Sec-Fetch-Dest": "iframe"}, {}):
            page = self.url_open("/plandalf-test", headers=headers)
            self.assertNotIn(live, page.text)
            self.assertNotIn("/js/plandalf-sdk.js", page.text)
