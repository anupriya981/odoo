/** @odoo-module **/
import { registry } from "@web/core/registry";
import { Component, useState, useEffect, onWillStart, onWillUpdateProps, useRef, onMounted } from  "@odoo/owl";
import { useService } from "@web/core/utils/hooks";

export class CustomerPenetration extends Component {
    static props = ["*"];
    static defaultprops = {

    }
    setup(){
        this.orm = useService("orm");
        this.mapRef = useRef("mapContainer"); // Reference to map div
        this.state = useState({

        })
         onMounted(() => {
            this.loadGoogleMapsAPI()
                .then(() => this.renderPenetrationMap(this.props))
                .catch(error => console.error("Failed to load Google Maps API:", error));
        });
          onWillUpdateProps(async(props) => {
            await this.renderPenetrationMap(props)
        })

    };

        async loadGoogleMapsAPI() {
        return new Promise((resolve, reject) => {
            if (window.google && window.google.maps) {
                resolve(); // API already loaded
            } else {
                const script = document.createElement("script");
                script.src = `https://maps.googleapis.com/maps/api/js?key=AIzaSyDOX3JC_DL4alKis0q-Xtb5qSeKiNZAEUI`;
                script.async = true;
                script.defer = true;
                script.onload = resolve;
                script.onerror = reject;
                document.head.appendChild(script);
            }
        });
    }

            async renderPenetrationMap(props) {
        if (this.mapRef.el && window.google && window.google.maps) {
            // Initialize Map (Centered on Kansas)
            const map = new google.maps.Map(this.mapRef.el, {
                center: { lat: 39.0119, lng: -98.4842 },
                zoom: 5, // Adjust zoom level for better visibility
            });
            try {
                // Fetch data from Odoo ORM
                const data = await this.orm.call("res.partner", "get_delivery_address", [],);
                this.state.data = data;
                // Ensure market_penetration_data exists and is an array
                if (!this.state.data.market_penetration_data || !Array.isArray(this.state.data.market_penetration_data)) {
                    console.error("Invalid market_penetration_data format:", this.state.data.market_penetration_data);
                    return;
                }
                // Add markers to the map
                this.state.data.market_penetration_data.forEach((record) => {
                    // Ensure lat/lng are valid numbers
                    const lat = parseFloat(record?.geo_location?.lat);
                    const lng = parseFloat(record?.geo_location?.lng);
                    if (!isNaN(lat) && !isNaN(lng)) {
                        const marker = new google.maps.Marker({
                            position: { lat: lat, lng: lng },
                            map: map,
                            title: record?.name || "No Name",
                        });

                    } else {
                        console.error("Invalid lat/lng for record:", record);
                    }
                });
            } catch (error) {
                console.error("Error fetching market penetration data:", error);
            }
        } else {
            console.error("Google Maps API is not available.");
        }
    }
 }
CustomerPenetration.template = "sitebox_storage_reporting.customerPenetration";
