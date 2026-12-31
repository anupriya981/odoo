# -*- coding: utf-8 -*-
from odoo import models
from odoo.http import request


class IrUiMenu(models.Model):
    _inherit = 'ir.ui.menu'

    def _load_menus_blacklist(self):
        """
        Override _load_menus_blacklist to dynamically hide the Agent Dashboard
        menu if the active company is not one of the LRE branches (1-5).

        In Odoo 19, this hook is the correct way to exclude menus from the
        menu tree. Odoo's load_menus() calls this method and then filters out
        the blacklisted IDs *before* building the children lists, so the JS
        getMenuAsTree() never encounters dangling references.
        """
        res = super()._load_menus_blacklist()

        # Determine the active company from context or cookie
        cids = self.env.context.get('allowed_company_ids')
        if not cids:
            try:
                if request and hasattr(request, 'httprequest') and request.httprequest.cookies.get('cids'):
                    cookie_str = request.httprequest.cookies.get('cids')
                    cids = [int(c) for c in cookie_str.replace('%2D', '-').replace(',', '-').split('-') if c.isdigit()]
            except Exception:
                pass

        active_company_id = cids[0] if cids else self.env.company.id

        # If the active company is NOT 1 to 5, blacklist the Agent Dashboard menu
        if active_company_id not in [1, 2, 3, 4, 5]:
            menu_record = self.env.ref('agent_dashboard.menu_crm_dashboard', raise_if_not_found=False)
            if menu_record:
                res.append(menu_record.id)

        return res
