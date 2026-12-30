import { Component, useState, useRef, onMounted, onWillUnmount, xml } from "@odoo/owl";

export class UserCard extends Component {
static template = xml`
        <div class="user-card">
            <h2 t-esc="props.username"/>
            <p>Messages: <t t-esc="state.messageCount"/></p>
            <button t-on-click="loadMessages">Refresh</button>
        </div>
    `;

    static props = {
        username: { type: String },
        userId: { type: Number },
    };

    static components = {}; /* child components */

    setup() {
        this.state = useState({ messageCount: 0, loading: false });
        this.containerRef = useRef("container");

        onMounted(() => {
            console.log("UserCard mounted!");
            this.loadMessages();
        });

        onWillUnmount(() => {
            console.log("UserCard is being destroyed.");
        });
    }


    /* Methods or Functions */
    async loadMessages() {
        this.state.loading = true;
        this.state.messageCount = await

        fetchMessageCount(this.props.userId);
          this.state.loading = false;
        }
}
