/** @odoo-module **/

import { Interaction } from "@web/public/interaction";
import { registry } from "@web/core/registry";

export class MissingPage extends Interaction {
    static selector = "#subscription_missing_page";

    dynamicContent = {
        ".redirect_back_with_data": { "t-on-click": this._onClickBack },
    };

    _onClickBack(ev) { //Previous page
        window.history.back();
    }
}
export class FormPage extends Interaction {
    static selector = "#subscription_form_page";

    dynamicContent = {
        ".redirect_back_with_data": { "t-on-click": this._onClickBack },
    };

    _onClickBack(ev) { //Previous page
        window.history.back();
    }
}

export class CancellationPage extends Interaction {
    static selector = "#subscription_cancellation_page";

    dynamicContent = {
        ".redirect_back_with_data": { "t-on-click": this._onClickBack },
    };

    _onClickBack(ev) { //Previous page
        window.history.back();
    }
}

export class BooleanFalse extends Interaction {
    static selector = "#boolean_false";

    dynamicContent = {
        ".redirect_back_with_data": { "t-on-click": this._onClickBack },
    };

    _onClickBack(ev) { //Previous page
        window.history.back();
    }
}

export class BooleanTrue extends Interaction {
    static selector = "#boolean_true";

    dynamicContent = {
        ".redirect_back_with_data": { "t-on-click": this._onClickBack },
    };

    _onClickBack(ev) { //Previous page
        window.history.back();
    }
}

export class ChangeSubscriptionOn extends Interaction {
    static selector = "#change_subscription_on";

    dynamicContent = {
        ".redirect_back_with_data": { "t-on-click": this._onClickBack },
    };

    _onClickBack(ev) { //Previous page
        window.history.back();
    }
}

registry
    .category("public.interactions")
    .add("vehicle_subscription.missing_page", MissingPage)
    .add("vehicle_subscription.form_page", FormPage)
    .add("vehicle_subscription.cancellation_page", CancellationPage)
    .add("vehicle_subscription.boolean_false", BooleanFalse)
    .add("vehicle_subscription.boolean_true", BooleanTrue)
    .add("vehicle_subscription.change_subscription_on", ChangeSubscriptionOn);
