/** @odoo-module **/
/**
 * education_transport — dashboard KPI numbers count up when they appear or change.
 * Handles plain numbers, percentages and formatted money ("$ 5,000.00").
 */
import { Component, onMounted, onWillUnmount, onWillUpdateProps, useState, xml } from "@odoo/owl";

const prefersReducedMotion = () =>
    !!(window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches);

function parseAnimatable(value) {
    if (typeof value === "number") {
        const decimals = String(value).includes(".") ? String(value).split(".")[1].length : 0;
        return {
            num: value,
            format: (n) => n.toLocaleString(undefined, {
                minimumFractionDigits: decimals,
                maximumFractionDigits: decimals,
                useGrouping: false,
            }),
        };
    }
    const m = /^(\D*?)(-?[\d,]*\.?\d+)(\D*)$/.exec(String(value).trim());
    if (!m) {
        return null;
    }
    const [, prefix, digits, suffix] = m;
    const decimals = digits.includes(".") ? digits.split(".")[1].length : 0;
    const grouped = digits.includes(",");
    return {
        num: parseFloat(digits.replace(/,/g, "")),
        format: (n) =>
            prefix +
            n.toLocaleString(undefined, {
                minimumFractionDigits: decimals,
                maximumFractionDigits: decimals,
                useGrouping: grouped,
            }) +
            suffix,
    };
}

export class AnimatedValue extends Component {
    static template = xml`<t t-esc="state.text"/>`;
    static props = { value: [Number, String] };

    setup() {
        const parsed = parseAnimatable(this.props.value);
        this.state = useState({
            text: parsed && !prefersReducedMotion() ? parsed.format(0) : String(this.props.value),
        });
        this._from = 0;
        this._raf = null;
        onMounted(() => this.animateTo(this.props.value));
        onWillUpdateProps((next) => {
            if (next.value !== this.props.value) {
                this.animateTo(next.value);
            }
        });
        onWillUnmount(() => this._raf && cancelAnimationFrame(this._raf));
    }

    animateTo(value, duration = 750) {
        if (this._raf) {
            cancelAnimationFrame(this._raf);
        }
        const target = parseAnimatable(value);
        if (!target || prefersReducedMotion()) {
            this.state.text = String(value);
            return;
        }
        const from = this._from;
        const start = performance.now();
        const step = () => {
            const t = Math.min(1, (performance.now() - start) / duration);
            const eased = 1 - Math.pow(1 - t, 3); // ease-out cubic
            const current = from + (target.num - from) * eased;
            this._from = current;
            this.state.text = target.format(current);
            if (t < 1) {
                this._raf = requestAnimationFrame(step);
            } else {
                this._from = target.num;
                this.state.text = String(value);
                this._raf = null;
            }
        };
        this._raf = requestAnimationFrame(step);
    }
}
