import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { ConfirmationDialog } from "@web/core/confirmation_dialog/confirmation_dialog";
import { PaymentInterface } from "@point_of_sale/app/utils/payment/payment_interface";

const POLL_DELAY = 3000;

export class PaymentMyFatoorah extends PaymentInterface {
    setup() {
        super.setup(...arguments);
        this.supports_refunds = false;
        this.timers = new Map();
    }

    async sendPaymentRequest(line) {
        const { invoice_id, invoice_url } = await this.callPaymentMethod("myfatoorah_create_invoice", [
            line.payment_method_id.id,
            {
                uuid: line.uuid,
                amount: line.amount_currency || line.amount,
                currency: line.currency.name,
                partner_id: line.pos_order_id.partner_id?.id || false,
            },
        ]);
        line.myfatoorah_invoice_id = invoice_id;
        line.myfatoorah_status = "PENDING";
        // The core qr_code field stores the link, so it survives a reload
        line.qr_code = invoice_url;
        this.notification.add(_t("Payment link sent to the customer by SMS."), { type: "success" });
        this.startPolling(line.uuid);
        return true;
    }

    startPolling(uuid) {
        this.stopPolling(uuid);
        this.timers.set(
            uuid,
            setTimeout(() => this.poll(uuid), POLL_DELAY)
        );
    }

    stopPolling(uuid) {
        clearTimeout(this.timers.get(uuid));
        this.timers.delete(uuid);
    }

    findLine(uuid) {
        return this.pos.models["pos.payment"].find((line) => line.uuid === uuid);
    }

    getStatus(line) {
        return this.callPaymentMethod("myfatoorah_get_status", [
            line.payment_method_id.id,
            line.myfatoorah_invoice_id,
            line.uuid,
        ]);
    }

    async poll(uuid) {
        let line = this.findLine(uuid);
        if (!line?.myfatoorah_invoice_id || !line.isProcessing()) {
            return this.stopPolling(uuid);
        }
        let result;
        try {
            result = await this.getStatus(line);
        } catch (error) {
            console.warn("MyFatoorah status check failed, retrying", error);
        }
        // The line may have changed while waiting for the answer
        line = this.findLine(uuid);
        if (!line?.myfatoorah_invoice_id || !line.isProcessing()) {
            return this.stopPolling(uuid);
        }
        line.myfatoorah_status = this.describeStatus(result);
        if (result?.status === "Paid") {
            return this.onPaid(line, result.transaction_id);
        }
        if (["Canceled", "Failed", "Expired"].includes(result?.status)) {
            this.stopPolling(uuid);
            this.closePopup(line);
            line.forceCancel();
            this.notification.add(_t("MyFatoorah payment failed or expired."), { type: "warning" });
            return;
        }
        this.startPolling(uuid);
    }

    describeStatus(result) {
        if (!result) {
            return _t("Cannot check the status, retrying").toString();
        }
        // Invoice status: any attempt short of success leaves it PENDING
        return (result.status || "PENDING").toUpperCase();
    }

    closePopup(line) {
        if (this.pos.qrCode?.paymentline.uuid === line.uuid) {
            this.pos.closeQrCode();
        }
    }

    async onPaid(line, transactionId) {
        this.stopPolling(line.uuid);
        this.closePopup(line);
        line.transaction_id = transactionId;
        line.qr_code = false;
        line.setPaymentStatus("done");
        this.notification.add(_t("Status: PAID"), { type: "success" });
        const order = line.pos_order_id;
        if (order === this.pos.getOrder()) {
            await this.pos.autoValidateOrder({ order });
        }
    }

    async sendPaymentCancel(line) {
        try {
            const result = await this.getStatus(line);
            if (result.status === "Paid") {
                // Keep the line: the next poll marks it as paid
                this.startPolling(line.uuid);
                return false;
            }
        } catch {
            const force = await new Promise((resolve) => {
                this.dialog.add(ConfirmationDialog, {
                    title: _t("Cannot check the payment"),
                    body: _t("The customer may already have paid. Cancel anyway?"),
                    confirmLabel: _t("Cancel payment"),
                    confirm: () => resolve(true),
                    cancel: () => resolve(false),
                    dismiss: () => resolve(false),
                });
            });
            if (!force) {
                return false;
            }
        }
        this.stopPolling(line.uuid);
        this.closePopup(line);
        line.myfatoorah_status = _t("Canceled by cashier").toString();
        line.forceCancel();
        return true;
    }
}

registry.category("pos_payment_providers").add("myfatoorah", PaymentMyFatoorah);
