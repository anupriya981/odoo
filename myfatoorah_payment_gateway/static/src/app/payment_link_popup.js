import { Component, useProps, t } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { Dialog } from "@web/core/dialog/dialog";
import { useService } from "@web/core/utils/hooks";

export class PaymentLinkPopup extends Component {
    static template = "myfatoorah_payment_gateway.PaymentLinkPopup";
    static components = { Dialog };

    props = useProps({ url: t.string(), amount: t.string(), close: t.function() });

    setup() {
        this.notification = useService("notification");
    }

    async copyLink() {
        try {
            await navigator.clipboard.writeText(this.props.url);
            this.notification.add(_t("Payment link copied."), { type: "success" });
        } catch {
            this.notification.add(_t("Select the link and copy it manually."), { type: "warning" });
        }
    }
}
