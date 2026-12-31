# -*- coding: utf-8 -*-
from odoo import models, api
from odoo.http import request
import copy


class IrUiMenu(models.Model):
    _inherit = 'ir.ui.menu'

    def _load_menus_blacklist(self):
        """
        Hide Sitebox Storage Reporting menus
        when the active company is not allowed.
        """
        res = super()._load_menus_blacklist()
        # Get active company from context/cookie
        cids = self.env.context.get('allowed_company_ids')
        if not cids:
            try:
                if (
                    request
                    and hasattr(request, 'httprequest')
                    and request.httprequest.cookies.get('cids')
                ):
                    cookie_str = request.httprequest.cookies.get('cids')
                    cids = [
                        int(c)
                        for c in cookie_str.replace('%2D', '-').replace(',', '-').split('-')
                        if c.isdigit()
                    ]
            except Exception:
                pass
        active_company_id = cids[0] if cids else self.env.company.id
        # Allowed companies
        allowed_company_ids = [8]
        # Hide menus if company is not allowed
        if active_company_id not in allowed_company_ids:
            menu_xmlids = [
                'sitebox_storage_reporting.sale_sitebox_storage_reporting_market_penetration_dashboard',
                'sitebox_storage_reporting.rental_sitebox_storage_reporting_market_penetration_dashboard',
            ]
            for xmlid in menu_xmlids:
                menu_record = self.env.ref(xmlid, raise_if_not_found=False)
                if menu_record and menu_record.id not in res:
                    res.append(menu_record.id)
        return res