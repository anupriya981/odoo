import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { PaymentScreenPaymentLines } from "@point_of_sale/app/screens/payment_screen/payment_lines/payment_lines";

patch(PaymentScreenPaymentLines.prototype, {
    getPaymentActionState(line) {
        const state = super.getPaymentActionState(...arguments);
        if (line.payment_provider !== "myfatoorah") {
            return state;
        }
        if (line.isDone()) {
            // "Force done" must not look like a confirmed payment
            if (line.myfatoorah_status !== "PAID") {
                state.title = _t("Marked paid, not confirmed");
            }
            else {
                state.title = _t("Status: PAID");
            }
            return state;
        }
        if (line.myfatoorah_status) {
            state.title = _t("Status: %s", line.myfatoorah_status);
        }
        const showLink = {
            id: "show_link",
            label: _t("Show Link"),
            severity: "secondary",
            action: () => {
                if (line.qr_code) {
                    this.pos.displayQrCode(line);
                } else {
                    this.pos.notification.add(_t("No link yet. Press Send first."), {
                        type: "warning",
                    });
                }
            },
        };
        // Right after the first button (Send / Retry / Force done)
        state.actions.splice(1, 0, showLink);
        return state;
    },
});
