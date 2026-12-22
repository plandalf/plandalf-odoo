import re
from html.parser import HTMLParser
from urllib.parse import urlsplit

from markupsafe import Markup
from odoo import api, fields, models
from odoo.exceptions import ValidationError
from odoo.http import request

HOST = re.compile(
    r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+plandalf\.dev",
    re.IGNORECASE | re.ASCII,
)
HELP = (
    "Add your site's address in Plandalf under Settings > Advanced > Test domains "
    "and connect a Stripe test account. Without both the checkout is live even when you choose Test."
)


def valid_host(value):
    return bool(value and len(value) <= 253 and HOST.fullmatch(value))


def slug(value):
    value = (value or "").strip()
    if value.lower().startswith(("https://", "http://")):
        try:
            url = urlsplit(value)
            value = url.path.rstrip("/").split("/")[-1] if url.hostname else ""
        except ValueError:
            return ""
    return value if re.fullmatch("[a-zA-Z0-9_-]+", value) else ""


def block(attrs, mode):
    def choice(key, *values):
        value = attrs.get("data-" + key)
        return value if value in values else values[0]

    key = slug(attrs.get("data-pd-slug"))
    if not key:
        return ""
    classes = (attrs.get("class") or "").split()
    if "s_pd_timer" in classes:
        return Markup(
            '<div data-plandalf-promo="%s" data-plandalf-frame="%s"></div>'
        ) % (key, choice("pd-show", "inline", "bar", "banner"))
    if "s_pd_checkout" in classes:
        return Markup(
            '<div style="isolation: isolate" data-plandalf-mount="%s" data-plandalf-mode="%s"></div>'
        ) % (key, mode)
    if "s_pd_buy" not in classes:
        return ""
    timer = slug(attrs.get("data-pd-timer"))
    return Markup(
        '<div class="text-%s mb-3"><button type="button" class="btn btn-primary" '
        'data-plandalf-present="%s" data-plandalf-mode="%s" data-plandalf-frame="%s" '
        'data-plandalf-size="%s"%s>%s</button></div>'
    ) % (
        choice("pd-align", "start", "center", "end"),
        key,
        mode,
        choice("pd-open", "modal", "slideout", "bottom", "fullscreen"),
        choice("pd-size", "standard", "compact", "wide", "fullscreen"),
        Markup(' data-plandalf-apply-promo="%s"') % timer if timer else "",
        (attrs.get("data-pd-label") or "").strip() or "Buy now",
    )


class Page(HTMLParser):
    """Insert validated children without reserializing Odoo's surrounding HTML."""

    def __init__(self, body, mode):
        super().__init__()
        self.mode = mode
        self.parts = []
        self.body = body
        self.cursor = 0
        self.lines = [0] + [m.end() for m in re.finditer("\n", body)]
        self.feed(body)
        self.close()

    def handle_starttag(self, tag, attrs):
        if tag != "div":
            return
        content = block(dict(attrs), self.mode)
        if content:
            line, col = self.getpos()
            end = self.lines[line - 1] + col + len(self.get_starttag_text())
            self.parts.extend([self.body[self.cursor : end], str(content)])
            self.cursor = end


class Website(models.Model):
    _inherit = "website"

    plandalf_host = fields.Char(default="admin.plandalf.dev", required=True)
    plandalf_mode = fields.Selection(
        [("live", "Live"), ("test", "Test")], default="live", required=True, help=HELP
    )
    plandalf_everywhere = fields.Boolean()

    @api.constrains("plandalf_host")
    def _check_plandalf_host(self):
        for site in self:
            if not valid_host(site.plandalf_host):
                raise ValidationError(
                    self.env._(
                        "Enter a host such as admin.plandalf.dev without a protocol, port or path."
                    )
                )

    def _plandalf_placeholders(self):
        """Keep live output out of the frame where Odoo can start its editor.

        Odoo edits the document it has already loaded, so anything rendered
        there could be saved into the page. Editors who open the page directly
        get what visitors get.
        """
        return not request or request.httprequest.headers.get("Sec-Fetch-Dest") != "document"

    def _plandalf_page(self, body):
        host = self.plandalf_host
        if not valid_host(host):
            return body, False
        used = False
        if "data-pd-slug" in body:
            page = Page(str(body), "test" if self.plandalf_mode == "test" else "live")
            if page.parts:
                used = True
                body = Markup("".join(page.parts) + page.body[page.cursor :])
        return body, (
            "https://" + host + "/js/plandalf-sdk.js"
        ) if used or self.plandalf_everywhere else False


class Settings(models.TransientModel):
    _inherit = "res.config.settings"

    plandalf_host = fields.Char(related="website_id.plandalf_host", readonly=False)
    plandalf_mode = fields.Selection(related="website_id.plandalf_mode", readonly=False)
    plandalf_everywhere = fields.Boolean(
        related="website_id.plandalf_everywhere", readonly=False
    )
