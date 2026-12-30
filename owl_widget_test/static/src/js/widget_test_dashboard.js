/** @odoo-module */

import { Component, useState } from "@odoo/owl";
import { registry } from "@web/core/registry";
import { MultiRecordSelector } from "@web/core/record_selectors/multi_record_selector";
import { RecordSelector } from "@web/core/record_selectors/record_selector";
import { RecordAutocomplete } from "@web/core/record_selectors/record_autocomplete";
import { TagsList } from "@web/core/tags_list/tags_list";
import { Notebook } from "@web/core/notebook/notebook";
import { Pager } from "@web/core/pager/pager";

// EXACT CODE FROM BLOG: 1. MultiRecordSelector
export class FilterPanel extends Component {
    static template = "my_custom_module.FilterPanel";
    static components = { MultiRecordSelector };
    setup() {
        this.state = useState({
            partnerIds: [],
        });
    }
    onPartnersUpdated(newIds) {
        this.state.partnerIds = newIds;
        // Perform filtering logic or trigger page reload based on selected IDs
        console.log("Selected Partners:", this.state.partnerIds);
    }
}

// Supporting Component 2: DashboardFilter
export class DashboardFilter extends Component {
    static template = "my_module.DashboardFilter";
    static components = { RecordSelector };
    setup() {
        this.state = useState({
            selectedUserId: false,
        });
    }
    onUserSelected(newId) {
        this.state.selectedUserId = newId;
        console.log("Selected User ID:", this.state.selectedUserId);
    }
}

// Supporting Component 3: QuickSearchInput
export class QuickSearchInput extends Component {
    static template = "my_module.QuickSearchInput";
    static components = { RecordAutocomplete };
    setup() {
        this.state = useState({
            selectedRecordName: "",
        });
    }
    getIds() {
        return [];
    }
    onRecordSelected(record) {
        if (record && record.length > 0) {
            this.state.selectedRecordName = record[0].display_name || record[0].name || "";
        }
    }
}

// Supporting Component 4: TagsDemo
export class TagsDemo extends Component {
    static template = "my_module.TagsDemo";
    static components = { TagsList };
    setup() {
        this.state = useState({
            tags: [
                { id: 1, text: "New", colorIndex: 1 },
                { id: 2, text: "In Progress", colorIndex: 2 },
                { id: 3, text: "Testing", colorIndex: 3 },
                { id: 4, text: "Done", colorIndex: 4 }
            ],
        });
    }
}

// Helper Wrapper Component to render them all in the client action
export class OwlWidgetTestDashboard extends Component {
    static template = "owl_widget_test.dashboard";
    static components = {
        FilterPanel,
        DashboardFilter,
        QuickSearchInput,
        TagsDemo,
        Notebook,
        Pager
    };
    setup() {
        this.state = useState({
            offset: 0,
            limit: 20,
            total: 320,
        });
    }
    onPagerUpdate(newState) {
        if (newState.offset !== undefined) {
            this.state.offset = newState.offset;
        }
        if (newState.limit !== undefined) {
            this.state.limit = newState.limit;
        }
        console.log("Pager update:", newState);
    }
}

registry.category("actions").add("owl_widget_test.dashboard", OwlWidgetTestDashboard);
