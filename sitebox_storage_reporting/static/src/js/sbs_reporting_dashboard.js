/** @odoo-module **/

import { registry } from "@web/core/registry";
import { Component, useState, onMounted } from "@odoo/owl";
import { useService } from "@web/core/utils/hooks";
import { user } from "@web/core/user";
import { CustomerPenetration } from "./sbs_market_penetration";
import { ProductAvailability } from "./sbs_product_availability_dashboard";
import { CollectionDashboard } from "./sbs_collections_dashboard";

export class sbsReportingDashboard extends Component {
    static template = "sitebox_storage_reporting.sitebox_storage_reporting_dashboard";
    static props = {
        "*": true,  // Accept any props
    };
    static components = {
        CustomerPenetration,
        ProductAvailability,
        CollectionDashboard,
    };
    setup() {
        this.orm = useService("orm");
        this.state = useState({
            page: "customer_penetration",
            yards: [],
            yardSearch: "",
            selectedYards: new Set(),
            customers: [],
            customerSearch: "",
            selectedCustomers: new Set(),
            salespersons: [],
            salespersonSearch: "",
            selectedSalespersons: new Set(),
        });
        onMounted(async () => {
            await this.loadYards();
            await this.loadCustomers();
            await this.loadSalespersons();
        });
    }
    // ================= PAGE SWITCH =================
    dashboard_page(page) {
        this.state.page = page;
    }
    // ================= LOAD YARDS =================
    async loadYards() {
        try {
            const data = await this.orm.call(
                "stock.warehouse",
                "get_yards",
                [],
                {}
            );
            this.state.yards = Array.isArray(data) ? data : [];
        } catch (err) {
            console.error("Yard Load Error:", err);
            this.state.yards = [];
        }
    }
    // ================= LOAD CUSTOMERS =================
    async loadCustomers() {
    try {
        const data = await this.orm.call(
            "res.partner",
            "get_customers",
            [],
            { salesperson_ids: Array.from(this.state.selectedSalespersons) }
        );
        this.state.customers = data || [];
    } catch (err) {
        console.error("Sidebar Load Error:", err);
    }
}
    // ================= LOAD SALESPERSONS =================
    async loadSalespersons() {
        const is_admin = await user.hasGroup("base.group_system");
        let domain = [];
        if (!is_admin) {
            // If not admin, the sidebar list only contains the current user
            domain = [['id', '=', user.userId]];
        }
        const data = await this.orm.searchRead("res.users", domain, ["id", "name"]);
        this.state.salespersons = data;
        // Automatically select the user if they are restricted
        if (!is_admin && data.length > 0) {
            this.state.selectedSalespersons.add(data[0].id);
        }
    }
    // ================= FILTERED YARDS =================
    get filteredYards() {
        if (!Array.isArray(this.state.yards)) return [];
        const q = (this.state.yardSearch || "").toLowerCase();
        return this.state.yards.filter(y =>
            (y?.name || "").toLowerCase().includes(q)
        );
    }
    // ================= FILTERED CUSTOMERS =================
    get filteredCustomers() {
        if (!Array.isArray(this.state.customers)) return [];
        const q = (this.state.customerSearch || "").toLowerCase();
        return this.state.customers.filter(c =>
            (c?.name || "").toLowerCase().includes(q)
        );
    }
    // ================= FILTERED SALESPERSONS =================
    get filteredSalespersons() {
        if (!Array.isArray(this.state.salespersons)) return [];
        const q = (this.state.salespersonSearch || "").toLowerCase();
        return this.state.salespersons.filter(s =>
            (s?.name || "").toLowerCase().includes(q)
        );
    }
    // ================= TOGGLE YARD =================
    toggleYard(id) {
        if (this.state.selectedYards.has(id)) {
            this.state.selectedYards.delete(id);
        } else {
            this.state.selectedYards.add(id);
        }
    }
    // ================= TOGGLE CUSTOMER =================
    toggleCustomer(id) {
        if (this.state.selectedCustomers.has(id)) {
            this.state.selectedCustomers.delete(id);
        } else {
            this.state.selectedCustomers.add(id);
        }
    }
    // ================= TOGGLE SALESPERSON =================
    async toggleSalesperson(id) {
    if (this.state.selectedSalespersons.has(id)) {
        this.state.selectedSalespersons.delete(id);
    } else {
        this.state.selectedSalespersons.add(id);
    }
    // IMPORTANT: Clear customer selection so we don't filter by
    // customers that might not belong to the new salesperson.
    this.state.selectedCustomers.clear();
    // Refresh the sidebar list
    await this.loadCustomers();
}
}
registry.category("actions").add(
    "sitebox_storage_reporting.sbsReportingDashboard",
    sbsReportingDashboard
);