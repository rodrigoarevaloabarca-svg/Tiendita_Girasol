// Datos del usuario pre-rellenados se leen desde #checkout-data
// inyectado por el template Django como <script type="application/json">.

function checkoutForm() {
    const raw = document.getElementById('checkout-data');
    const d = raw ? JSON.parse(raw.textContent) : {};

    return {
        steps: ['Contacto', 'Resumen', 'Pago', 'Confirmacion'],
        currentStep: 1,
        contact: {
            name: (d.first_name || '') + (d.last_name ? ' ' + d.last_name : ''),
            email: d.email || '',
            phone: d.phone || '',
            address: d.address || '',
            city: d.city || '',
            company: d.company || '',
            rut: d.rut || '',
            region: d.region || '',
            notes: ''
        },
        savedAddresses: [],
        selectedAddress: null,
        hasSavedAddress: false,
        paymentMethod: 'cash',
        receiptFile: null,
        designFiles: [],
        cartItems: [],
        submitting: false,
        formError: '',
        orderNumber: '',

        get subtotal() {
            return this.cartItems.reduce((sum, item) => sum + (item.subtotal || 0), 0);
        },
        get shipping() { return 0; },
        get total() { return this.subtotal + this.shipping; },

        validateStep1() {
            if (!this.contact.name.trim()) { this.formError = 'El nombre es requerido'; return false; }
            if (!this.contact.email.trim()) { this.formError = 'El email es requerido'; return false; }
            if (!this.contact.phone.trim()) { this.formError = 'El teléfono es requerido'; return false; }
            const needsAddress = !this.hasSavedAddress || this.selectedAddress === 'new';
            if (needsAddress && !this.contact.address.trim()) { this.formError = 'La dirección es requerida'; return false; }
            if (needsAddress && !this.contact.city.trim()) { this.formError = 'La ciudad es requerida'; return false; }
            if (this.contact.rut && !this.validateRut()) { this.formError = 'El RUT ingresado no es válido'; return false; }
            this.formError = '';
            return true;
        },

        async init() {
            this.hasSavedAddress = !!(this.contact.address && this.contact.city);
            if (this.hasSavedAddress) {
                this.savedAddresses = [{
                    id: 1,
                    label: `${this.contact.address}, ${this.contact.city}` + (this.contact.company ? ` (${this.contact.company})` : ''),
                    address: this.contact.address,
                    city: this.contact.city,
                    company: this.contact.company || ''
                }];
            }
            try {
                const res = await fetch('/api/cart/', { credentials: 'include' });
                if (res.ok) {
                    const data = await res.json();
                    this.cartItems = data.items || [];
                }
            } catch (e) {
                console.error('Error loading cart:', e);
            }
        },

        useSelectedAddress() {
            if (this.selectedAddress === 'new') {
                this.contact.address = '';
                this.contact.city = '';
                this.contact.company = '';
            } else if (this.selectedAddress) {
                const addr = this.savedAddresses.find(a => a.id == this.selectedAddress);
                if (addr) {
                    this.contact.address = addr.address;
                    this.contact.city = addr.city;
                    this.contact.company = addr.company || '';
                }
            }
        },

        handleDesignUpload(e) {
            for (const file of Array.from(e.target.files)) {
                if (this.designFiles.length < 5) this.designFiles.push(file);
            }
        },

        handleReceiptUpload(e) {
            this.receiptFile = e.target.files[0];
        },

        formatRut() {
            if (!this.contact.rut) return;
            let rut = this.contact.rut.replace(/[^0-9Kk]/g, '');
            if (rut.length > 1) {
                let body = rut.slice(0, -1);
                let dv = rut.slice(-1).toUpperCase();
                body = body.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
                this.contact.rut = body + '-' + dv;
            }
        },

        validateRut() {
            const rutRegex = /^\d{1,2}\.\d{3}\.\d{3}-[0-9Kk]$/;
            if (!rutRegex.test(this.contact.rut)) return false;
            let parts = this.contact.rut.split('-');
            let body = parts[0].replace(/\./g, '');
            let dv = parts[1].toUpperCase();
            let sum = 0, multiplier = 2;
            for (let i = body.length - 1; i >= 0; i--) {
                sum += parseInt(body[i]) * multiplier;
                multiplier = multiplier === 7 ? 2 : multiplier + 1;
            }
            let result = 11 - (sum % 11);
            let calculatedDv = result === 11 ? '0' : result === 10 ? 'K' : result.toString();
            return dv === calculatedDv;
        },

        async submitOrder() {
            if (this.contact.rut && !this.validateRut()) {
                this.formError = 'El RUT ingresado no es válido';
                return;
            }
            this.submitting = true;
            this.formError = '';
            try {
                const formData = new FormData();
                formData.append('shipping_name', this.contact.name);
                formData.append('shipping_email', this.contact.email);
                formData.append('shipping_phone', this.contact.phone);
                formData.append('shipping_rut', this.contact.rut || '');
                formData.append('shipping_address', this.contact.address);
                formData.append('shipping_city', this.contact.city);
                formData.append('shipping_region', this.contact.region || '');
                formData.append('shipping_notes', this.contact.company + (this.contact.notes ? ' - ' + this.contact.notes : ''));
                formData.append('payment_method', this.paymentMethod === 'transfer' ? 'TRANSFER' : 'CASH');
                if (this.receiptFile) formData.append('receipt', this.receiptFile);

                const res = await fetch('/api/orders/create/', {
                    method: 'POST',
                    credentials: 'include',
                    headers: { 'X-CSRFToken': getCsrfToken() },
                    body: formData
                });
                const data = await res.json();
                if (res.ok) {
                    this.orderNumber = data.order_number;
                    this.currentStep = 4;
                } else {
                    this.formError = data.error || data.detail || 'Error al crear el pedido';
                }
            } catch (e) {
                this.formError = 'Error de conexión';
            } finally {
                this.submitting = false;
            }
        }
    };
}
