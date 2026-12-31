/** @odoo-module **/

import { SpreadsheetShareButton } from "@spreadsheet/components/share_button/share_button";
import { patch } from "@web/core/utils/patch";


patch(SpreadsheetShareButton.prototype, {
   setup() {
        super.setup(...arguments);
        this.busService = this.env.services.bus_service
        this.busService.addChannel('spreadsheet_report_channel')
        this.busService.addChannel("123");
        this.busService.subscribe(`abcd#`, this.get_spreadsheet_url())

   },
   async get_spreadsheet_url(){
    const model = this.props.model;
    await waitForDataLoaded(model);
    const data = await freezeOdooData(model);
    if (!this.isChanged(data)) {
        return;
    }
    const url = await this.props.onSpreadsheetShared(data, model.exportXLSX());
   }
});
