# Plandalf Checkouts for Odoo Website

For self-hosted Community or Enterprise and [Odoo.sh](https://www.odoo.com/documentation/20.0/administration/odoo_sh/create_module.html). [Odoo Online cannot install custom modules](https://www.odoo.com/documentation/20.0/administration/odoo_online.html). Checked on Odoo Community 18.0, 19.0 and 20.0. Enterprise and Odoo.sh remain unverified.

The free LGPL-3 module adds three Website blocks. Sellers need a [Plandalf account](https://plandalf.com). Checkouts are [Free for your first $2k in sales](https://plandalf.com/pricing). Purchases run through Plandalf separately from Odoo’s cart, orders, payments, invoices and prices.

## Install v1.0.0

1. Download the ZIP matching your Odoo major from [v1.0.0](https://github.com/plandalf/plandalf-odoo/releases/tag/v1.0.0). Extract it into a custom addons directory. Check that the path ends in `website_plandalf/__manifest__.py`.
2. Alternatively clone the matching Git branch, for example `git clone --branch 20.0 --single-branch https://github.com/plandalf/plandalf-odoo.git`. Add the cloned repository directory to `addons_path` alongside your existing paths. On Odoo.sh include the module in your project branch.
3. Restart Odoo. Enable developer mode, open Apps, update the apps list, clear the Apps filter and search for `website_plandalf`. Activate Plandalf Checkouts. Website is required. eCommerce is optional.

## Configure and use

As administrator, open Website → Configuration → Settings. Select the website, find Plandalf and save its host and default mode. Use admin.plandalf.dev or a subdomain of plandalf.dev without a protocol, port or path. Deadline timers require your shop’s own host.

**Before choosing Test, add your site's address in Plandalf under Settings → Advanced → Test domains and connect a Stripe test account. Without both the checkout is live even when you choose Test.** Confirm the yellow strip before using a [test card](https://plandalf.com/docs/get-started/test-mode).

Edit a page and drag a Plandalf block from the end of the Inner Content list into an existing section. Select its placeholder to edit the side panel.

* **Buy button**: paste the Checkout’s link, or its slug, into Checkout link. Enter button text, choose how it opens, size and alignment. Timer slug applies a Deadline timer.
* **Checkout on the page** takes the same Checkout link and displays the form in the page.
* **Deadline timer** takes a timer slug. Choose the in-page display, floating bar or top strip.

Put the blocks in the body of a page. They show nothing in the site's header or footer.

On a product page in Odoo 20, drop a block on the bar straight under Add to cart. A bar marked Add elements to all products puts the block on every product. In Odoo 19 and 18, first drag a Text section into Drag building blocks here, then drop the block inside that section. It shows on that product only.

Save, reopen and verify the settings. Odoo's Website app shows a labelled placeholder for each block. To see the real button, Checkout or timer, open the page's address in its own browser tab. Check it signed out too. Before going live remove the production address from Test domains, choose Live, save and check the price and destination signed out.

## Loading and removal

The browser requests https://&lt;host&gt;/js/plandalf-sdk.js asynchronously once on a page with a valid block. Load on every page extends this to other visitor pages. The module makes no server requests to Plandalf and stores no account credentials. With Odoo’s cookie bar and third-party blocking enabled, a listed host may require consent before the script runs. When the shop host is blocked, Odoo can replace the script source with `about:blank` until the visitor accepts cookies. Check both consent states and your [content security policy](https://plandalf.com/docs/help/troubleshooting#csp).

Remove blocks in the editor first if you want to clear saved settings from the content. Uninstall through Apps before deleting the module directory and restarting. Saved blocks remain as inert markup with hidden labels. Reinstalling can reactivate them. Reconfigure each website’s host and mode before reopening to visitors.
