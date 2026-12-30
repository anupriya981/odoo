import { _t } from "@web/core/l10n/translation";
import { patch } from "@web/core/utils/patch";
import { PosPayment } from "@point_of_sale/app/models/pos_payment";
import { PosPaymentMethod } from "@point_of_sale/app/models/pos_payment_method";
import { PosStore } from "@point_of_sale/app/services/pos_store";
import { PaymentLinkPopup } from "./payment_link_popup";

patch(PosPayment.prototype, {
    handlePaymentResponse(isPaymentSuccessful) {
        if (this.payment_provider !== "myfatoorah") {
            return super.handlePaymentResponse(...arguments);
        }
        // A created invoice is not a payment yet: wait for the status check
        this.setPaymentStatus(isPaymentSuccessful ? "waitingScan" : "retry");
        return false;
    },

    forceCancel() {
        super.forceCancel(...arguments);
        if (this.payment_provider === "myfatoorah" && !this.isDone()) {
            this.myfatoorah_invoice_id = false;
            this.qr_code = false;
        }
    },
});

patch(PosPaymentMethod.prototype, {
    _checkOrder({ paymentline }) {
        if (this.payment_provider === "myfatoorah" && paymentline?.getAmount() <= 0) {
            return { status: false, message: _t("MyFatoorah only accepts positive amounts.") };
        }
        return super._checkOrder(...arguments);
    },
});

patch(PosStore.prototype, {
    displayQrCode(paymentline) {
        if (paymentline.payment_provider !== "myfatoorah") {
            return super.displayQrCode(...arguments);
        }
        if (!paymentline.qr_code) {
            return;
        }
        this.closeQrCode();
        const { qrCode, amount } = paymentline.getQrPopupProps();
        const closer = this.dialog.add(PaymentLinkPopup, { url: qrCode, amount });
        this.qrCode = { paymentline, closer };
    },

    get customerDisplayQrData() {
        // A link is not an image: keep it off the customer display
        if (this.getOrder()?.getSelectedPaymentline()?.payment_provider === "myfatoorah") {
            return null;
        }
        return super.customerDisplayQrData;
    },

    async setup() {
        await super.setup(...arguments);
        // Resume status checks for payments left open before a reload
        for (const line of this.models["pos.payment"].getAll()) {
            if (line.payment_provider === "myfatoorah" && line.isProcessing()) {
                line.payment_interface?.startPolling(line.uuid);
            }
        }
    },
});
