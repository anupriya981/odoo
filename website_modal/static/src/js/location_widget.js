/** @odoo-module **/
import publicWidget from "@web/legacy/js/public/public_widget";

publicWidget.registry.LocationWidget = publicWidget.Widget.extend({
    selector: '#whole_sub',

    events: {
        'click #location_id': '_onOpenModal',           // Open modal when clicking location field
        'click #submit_location': '_onSubmitLocation',  // ← This makes the Submit button work
        'click .btn-close': '_onCloseModal',            // Bootstrap close button
    },

    start() {
        this._super(...arguments);
        console.log('LocationWidget started successfully');

        // Bootstrap might move the modal to the body, breaking event delegation
        // So we bind the events directly to the elements
        const submitBtn = document.getElementById('submit_location');
        if (submitBtn) {
            submitBtn.addEventListener('click', this._onSubmitLocation.bind(this));
        }

        const closeBtns = document.querySelectorAll('.btn-close, .btn-secondary[data-bs-dismiss="modal"]');
        closeBtns.forEach(btn => {
            btn.addEventListener('click', this._onCloseModal.bind(this));
        });
    },

    _onOpenModal(ev) {
        ev.preventDefault();
        const modalEl = document.getElementById('locationModal');
        if (modalEl) {
            let modal = window.Modal.getInstance(modalEl);
            if (!modal) {
                modal = new window.Modal(modalEl);
            }
            modal.show();
        } else {
            console.error('Modal element #locationModal not found');
        }
    },

    _onSubmitLocation(ev) {
        ev.preventDefault();   // Very important

        const stateSelect = document.getElementById('state_id');
        const cityInput = document.getElementById('city_id');

        const stateId = stateSelect ? stateSelect.value : '';
        const city = cityInput ? cityInput.value.trim() : '';

        if (!stateId || !city) {
            alert("Please select a State and enter a City.");
            return;
        }

        // Fill the main location field
        const locationField = document.getElementById('location_id');
        if (locationField) {
            const stateName = stateSelect.options[stateSelect.selectedIndex].text;
            locationField.value = `${city}, ${stateName}`;
        }

        // Close modal
        const modalEl = document.getElementById('locationModal');
        if (modalEl) {
            const modal = window.Modal.getInstance(modalEl);
            if (modal) modal.hide();
        }

        console.log('Location submitted successfully:', { state_id: stateId, city: city });
    },

    _onCloseModal() {
        const modalEl = document.getElementById('locationModal');
        if (modalEl) {
            const modal = window.Modal.getInstance(modalEl);
            if (modal) modal.hide();
        }
    },
});