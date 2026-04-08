function registerForm() {
    return {
        first_name: '', last_name: '', email: '', phone: '',
        tipo_cliente: 'PARTICULAR', empresa: '', rut: '',
        ciudad: '', direccion: '', region: '',
        password: '', password2: '',
        errors: {}, formError: '', successMsg: '', submitting: false,

        get passwordStrength() {
            let s = 0;
            if (this.password.length >= 6) s++;
            if (this.password.length >= 10) s++;
            if (/[A-Z]/.test(this.password) && /[a-z]/.test(this.password)) s++;
            if (/[0-9]/.test(this.password) || /[^A-Za-z0-9]/.test(this.password)) s++;
            return s;
        },

        get isValid() {
            return Object.keys(this.errors).length === 0 &&
                this.first_name && this.last_name && this.email && this.phone &&
                this.rut && this.ciudad && this.direccion && this.region && this.password && this.password2;
        },

        toggleEmpresa() {
            if (this.tipo_cliente === 'PARTICULAR') this.empresa = '';
        },

        formatRut() {
            if (!this.rut) return;
            let rut = this.rut.replace(/[^0-9Kk]/g, '');
            if (rut.length > 1) {
                let body = rut.slice(0, -1);
                let dv = rut.slice(-1).toUpperCase();
                body = body.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
                this.rut = body + '-' + dv;
            }
        },

        validateRut() {
            if (!this.rut) { this.errors.rut = 'RUT requerido'; return false; }
            const rutRegex = /^\d{1,2}\.\d{3}\.\d{3}-[0-9Kk]$/;
            if (!rutRegex.test(this.rut)) { this.errors.rut = 'Formato RUT inválido'; return false; }
            let parts = this.rut.split('-');
            let body = parts[0].replace(/\./g, '');
            let dv = parts[1].toUpperCase();
            let sum = 0, multiplier = 2;
            for (let i = body.length - 1; i >= 0; i--) {
                sum += parseInt(body[i]) * multiplier;
                multiplier = multiplier === 7 ? 2 : multiplier + 1;
            }
            let result = 11 - (sum % 11);
            let calculatedDv = result === 11 ? '0' : result === 10 ? 'K' : result.toString();
            if (dv !== calculatedDv) { this.errors.rut = 'RUT inválido'; return false; }
            delete this.errors.rut;
            return true;
        },

        validateFirstName() {
            if (this.first_name.length < 2) this.errors.first_name = 'Mínimo 2 caracteres';
            else delete this.errors.first_name;
        },
        validateLastName() {
            if (this.last_name.length < 2) this.errors.last_name = 'Mínimo 2 caracteres';
            else delete this.errors.last_name;
        },
        validateEmail() {
            const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
            if (!re.test(this.email)) this.errors.email = 'Email inválido';
            else delete this.errors.email;
        },
        validatePhone() {
            if (this.phone.replace(/\D/g, '').length < 8) this.errors.phone = 'Mínimo 8 dígitos';
            else delete this.errors.phone;
        },
        validateCiudad() {
            if (!this.ciudad) this.errors.ciudad = 'Ciudad requerida';
            else delete this.errors.ciudad;
        },
        validateDireccion() {
            if (!this.direccion) this.errors.direccion = 'Dirección requerida';
            else delete this.errors.direccion;
        },
        validateRegion() {
            if (!this.region) this.errors.region = 'Región requerida';
            else delete this.errors.region;
        },
        validatePassword() {
            if (this.password.length < 6) this.errors.password = 'Mínimo 6 caracteres';
            else delete this.errors.password;
            if (this.password2 && this.password !== this.password2) this.errors.password2 = 'Las contraseñas no coinciden';
            else if (this.password2) delete this.errors.password2;
        },
        validatePassword2() {
            if (this.password !== this.password2) this.errors.password2 = 'Las contraseñas no coinciden';
            else delete this.errors.password2;
        },

        async submitForm() {
            if (this.rut && !this.validateRut()) { this.formError = 'El RUT ingresado no es válido'; return; }
            this.validateCiudad(); this.validateDireccion(); this.validateRegion();
            if (Object.keys(this.errors).length > 0) {
                this.formError = 'Por favor completa todos los campos requeridos';
                return;
            }
            this.submitting = true;
            this.formError = '';
            try {
                const res = await fetch('/api/auth/register/', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
                    body: JSON.stringify({
                        first_name: this.first_name, last_name: this.last_name,
                        email: this.email, phone: this.phone,
                        tipo_cliente: this.tipo_cliente, empresa: this.empresa,
                        rut: this.rut, ciudad: this.ciudad,
                        direccion: this.direccion, region: this.region,
                        password: this.password, password2: this.password2
                    })
                });
                const data = await res.json();
                if (res.ok) {
                    this.successMsg = 'Cuenta creada exitosamente. Redirigiendo...';
                    setTimeout(() => { window.location.href = '/'; }, 3000);
                } else {
                    const msgs = [];
                    for (const [, errors] of Object.entries(data)) {
                        if (Array.isArray(errors)) msgs.push(errors.join(', '));
                        else if (typeof errors === 'string') msgs.push(errors);
                    }
                    this.formError = msgs.length > 0 ? msgs.join('. ') : 'Error al registrar';
                }
            } catch (e) {
                this.formError = 'Error de conexión';
            } finally {
                this.submitting = false;
            }
        }
    };
}
