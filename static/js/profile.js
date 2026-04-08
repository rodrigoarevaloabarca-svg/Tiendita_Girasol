// Los datos del usuario se leen desde el elemento #profile-data
// inyectado por el template Django como <script type="application/json">.

function profileForm() {
    const raw = document.getElementById('profile-data');
    const d = raw ? JSON.parse(raw.textContent) : {};

    return {
        first_name: d.first_name || '',
        last_name: d.last_name || '',
        phone: d.phone || '',
        tipo_cliente: d.tipo_cliente || 'PARTICULAR',
        empresa: d.empresa || '',
        rut: d.rut || '',
        saving: false,
        profileMsg: '',
        profileError: false,

        toggleEmpresa() {
            if (this.tipo_cliente === 'PARTICULAR') this.empresa = '';
        },

        formatRut() {
            let rut = this.rut.replace(/[^0-9Kk]/g, '');
            if (rut.length > 1) {
                let body = rut.slice(0, -1);
                let dv = rut.slice(-1).toUpperCase();
                body = body.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
                this.rut = body + '-' + dv;
            }
        },

        validateRut() {
            const rutRegex = /^\d{1,2}\.\d{3}\.\d{3}-[0-9Kk]$/;
            if (!rutRegex.test(this.rut)) return false;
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
            return dv === calculatedDv;
        },

        async saveProfile() {
            if (this.rut && !this.validateRut()) {
                this.profileMsg = 'El RUT ingresado no es válido';
                this.profileError = true;
                return;
            }
            this.saving = true;
            this.profileMsg = '';
            try {
                const res = await fetch('/api/auth/me/', {
                    method: 'PATCH',
                    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
                    body: JSON.stringify({
                        first_name: this.first_name, last_name: this.last_name,
                        phone: this.phone, tipo_cliente: this.tipo_cliente,
                        empresa: this.empresa, rut: this.rut
                    })
                });
                this.profileMsg = res.ok ? 'Perfil actualizado correctamente' : 'Error al actualizar';
                this.profileError = !res.ok;
            } catch (e) {
                this.profileMsg = 'Error de conexión';
                this.profileError = true;
            } finally {
                this.saving = false;
            }
        },

        async uploadAvatar(e) {
            const file = e.target.files[0];
            if (!file) return;
            const formData = new FormData();
            formData.append('avatar', file);
            try {
                const res = await fetch('/api/auth/avatar/', {
                    method: 'POST',
                    headers: { 'X-CSRFToken': getCsrfToken() },
                    body: formData
                });
                if (res.ok) {
                    const data = await res.json();
                    document.getElementById('avatar-preview').src = data.avatar_url;
                    this.profileMsg = 'Avatar actualizado';
                    this.profileError = false;
                }
            } catch (e) {
                this.profileMsg = 'Error al subir avatar';
                this.profileError = true;
            }
        }
    };
}

function addressForm() {
    const raw = document.getElementById('address-data');
    const d = raw ? JSON.parse(raw.textContent) : {};

    return {
        ciudad: d.ciudad || '',
        direccion: d.direccion || '',
        region: d.region || '',
        addrSaving: false,
        addrMsg: '',
        addrError: false,

        async saveAddress() {
            this.addrSaving = true;
            this.addrMsg = '';
            try {
                const res = await fetch('/api/auth/me/', {
                    method: 'PATCH',
                    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
                    body: JSON.stringify({ ciudad: this.ciudad, direccion: this.direccion, region: this.region })
                });
                this.addrMsg = res.ok ? 'Dirección actualizada correctamente' : 'Error al actualizar';
                this.addrError = !res.ok;
            } catch (e) {
                this.addrMsg = 'Error de conexión';
                this.addrError = true;
            } finally {
                this.addrSaving = false;
            }
        }
    };
}

function passwordForm() {
    return {
        current_password: '', new_password: '', new_password2: '',
        pwSaving: false, pwMsg: '', pwError: false,

        async changePassword() {
            if (this.new_password !== this.new_password2) {
                this.pwMsg = 'Las contraseñas no coinciden';
                this.pwError = true;
                return;
            }
            this.pwSaving = true;
            this.pwMsg = '';
            try {
                const res = await fetch('/api/auth/change-password/', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
                    body: JSON.stringify({ current_password: this.current_password, new_password: this.new_password })
                });
                if (res.ok) {
                    this.pwMsg = 'Contraseña cambiada correctamente';
                    this.pwError = false;
                    this.current_password = '';
                    this.new_password = '';
                    this.new_password2 = '';
                } else {
                    const data = await res.json();
                    this.pwMsg = data.error || 'Error al cambiar contraseña';
                    this.pwError = true;
                }
            } catch (e) {
                this.pwMsg = 'Error de conexión';
                this.pwError = true;
            } finally {
                this.pwSaving = false;
            }
        }
    };
}
