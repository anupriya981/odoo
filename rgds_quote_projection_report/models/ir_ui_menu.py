# -*- coding: utf-8 -*-
from odoo import models, api
from odoo.http import request
import copy


class IrUiMenu(models.Model):
    _inherit = 'ir.ui.menu'

    def _load_menus_blacklist(self):
        """
        Override load_menus to dynamically hide the Lead Report menu
        if the active company is not one of the RGDS branches (63-68).
        """
        # Fetch the globally cached menu tree for current user/lang
        res = list(super()._load_menus_blacklist())
        # Odoo uses cids in cookies/context. load_menus might not have the correct self.env.company
        cids = self.env.context.get('allowed_company_ids')
        if not cids:
            try:
                if request and hasattr(request, 'httprequest') and request.httprequest.cookies.get('cids'):
                    cookie_str = request.httprequest.cookies.get('cids')
                    # Cookies usually separate arrays with '-' or ','
                    cids = [int(c) for c in cookie_str.replace('%2D', '-').replace(',', '-').split('-') if c.isdigit()]
            except Exception:
                pass

        active_company_id = cids[0] if cids else self.env.company.id
        if active_company_id not in [23,24,25,26,71,72]:
            menu_record = self.env.ref('rgds_quote_projection_report.menu_rgds_quote_projection_dashboard',
                                       raise_if_not_found=False)
            if menu_record and menu_record.id in res:
                res.append(menu_record.id)

                # # 1. Remove the menu ID from its parent's 'children' list
                # parent_id = res[menu_record.id].get('parent_id')
                # if parent_id and isinstance(parent_id, (list, tuple)):
                #     parent_id = parent_id[0]
                #     if parent_id in res and menu_record.id in res[parent_id].get('children', []):
                #         res[parent_id]['children'].remove(menu_record.id)

                # 2. Delete the actual menu node
                # del res[menu_record.id]
        return res
