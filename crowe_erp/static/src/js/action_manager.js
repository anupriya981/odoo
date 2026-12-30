/** @odoo-module */
import { registry } from "@web/core/registry";
import { download } from "@web/core/network/download";
import framework from 'web.framework';
import session from 'web.session';
registry.category("ir.actions.report handlers").add("xlsxc", async (action) => {
   if (action.report_type === 'xlsxc') {
       framework.blockUI();
       var def = $.Deferred();
       session.get_file({
           url: '/xlsx_reports_crowe',
           data: action.data,
           success: def.resolve.bind(def),
           error: (error) => this.call('crash_manager', 'rpc_error', error),
           complete: framework.unblockUI,
       });
       console.log(def)
       return def;
    }
});