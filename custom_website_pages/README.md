# Custom Website Pages and Mega Menu (Odoo 20)

Demo module for testing the blog workflow:
- Creates a published QWeb page at `/our-services`.
- Adds a standard `Services` menu linked to the page.
- Adds a multi-column `Solutions` mega menu.

## Install
1. Copy `custom_website_pages` into a directory included in `addons_path`.
2. Restart Odoo and update the Apps list.
3. Install **Custom Website Pages and Mega Menu**.
4. Open the website and test `/our-services` and the header menus.

## Test checklist
- `/our-services` loads and displays three service cards.
- `Services` opens `/our-services`.
- `Solutions` displays its menu columns and links.
- Test on a development database first. Rendering can vary by theme and Odoo 20 configuration.
