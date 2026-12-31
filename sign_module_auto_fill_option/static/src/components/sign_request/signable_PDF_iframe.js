/** @odoo-module **/
import { _t } from "@web/core/l10n/translation";
import { renderToString } from "@web/core/utils/render";
import { SignablePDFIframe } from "@sign/components/sign_request/signable_PDF_iframe";
import { EditablePDFIframeMixin } from "@sign/backend_components/editable_pdf_iframe_mixin";
import { PDFIframe } from "@sign/components/sign_request/PDF_iframe";
import { patch } from "@web/core/utils/patch";


patch(PDFIframe.prototype, {
    updateSignItemFontSize({ el, data }) {
        const largerTypes = ["signature", "initial", "selection", "stamp"];
        let size;
        if (largerTypes.includes(data.type)) {
            size = this.normalSize;
        } else if (data.type === "textarea") {
            size = parseFloat(el.clientHeight) * 0.25;
        } else {
            size = parseFloat(el.clientHeight);
        }
        el.style.fontSize = `${size * 0.8}px`;
    }
});


patch(SignablePDFIframe.prototype, {
    async start() {
        for (const id in this.signItemTypesById) {
            const type = this.signItemTypesById[id];
            if (type.item_type === "signature" || type.item_type === "initial") {
                type.auto_value = false;
                type.frame_value = false;
            }
        }
        return super.start(...arguments);
    },

    enableCustom(signItem) {
        super.enableCustom(signItem);
        if (this.readonly || signItem.data.responsible !== this.currentRole) {
            return;
        }
        const signItemElement = signItem.el;
        const signItemData = signItem.data;
        const signItemType = this.signItemTypesById[signItemData.type_id];
        const {
            auto_field_is_float: isFloat,
            auto_field_is_days: isDays,
            item_type: type,
            auto_value: autoValue,
        } = signItemType;

        const formatValue = (val) => {
            if (!isFloat || !val) return val;
            try {
                const num = parseFloat(String(val).replace(/,/g, ''));
                if (!isNaN(num)) {
                    if (isDays) {
                        return num.toString();
                    }
                    return num.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
                }
            } catch (e) {}
            return val;
        };

        if (isFloat && ["text", "textarea"].includes(type)) {
            // Initial set with a small delay to ensure we win any race with native Odoo logic
            const initialValue = autoValue || (isDays ? "0" : "0.00");
            setTimeout(() => {
                if (!signItemElement.value || signItemElement.value === "0" || signItemElement.value === "0.0") {
                    signItemElement.value = formatValue(initialValue);
                } else {
                     signItemElement.value = formatValue(signItemElement.value);
                }
            }, 100);

            signItemElement.addEventListener("blur", (e) => {
                e.currentTarget.value = formatValue(e.currentTarget.value);
            });
        } else if (autoValue && ["text", "textarea"].includes(type)) {
            signItemElement.value = autoValue;
        }

        if (type === "checkbox" && autoValue === "on") {
            setTimeout(() => {
                signItemElement.checked = true;
                this.handleInput();
            }, 100);
        }

        if (type === "selection") {
            if (signItemElement.value) {
                this.handleInput();
            }
            const optionDiv = signItemElement.querySelector(".o_sign_select_options_display");
            optionDiv.addEventListener("click", (e) => {
                if (e.target.classList.contains("o_sign_item_option")) {
                    const option = e.target;
                    const selectedValue = option.dataset.id;
                    signItemElement.value = selectedValue;
                    option.classList.add("o_sign_selected_option");
                    option.classList.remove("o_sign_not_selected_option");
                    const notSelected = optionDiv.querySelectorAll(
                        `.o_sign_item_option:not([data-id='${selectedValue}'])`
                    );
                    [...notSelected].forEach((el) => {
                        el.classList.remove("o_sign_selected_option");
                        el.classList.add("o_sign_not_selected_option");
                    });
                    this.handleInput();
                }
            });
        }
    }
});