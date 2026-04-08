function loginForm() {
    return {
        form: { email: '', password: '' },
        error: '',
        loading: false,

        async submit() {
            this.error = '';
            this.loading = true;
            try {
                const res = await fetch('/api/auth/login/', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(this.form)
                });
                const data = await res.json();
                if (res.ok) {
                    window.location.href = (data.user && data.user.role === 'ADMIN') ? '/admin-panel/' : '/';
                } else {
                    this.error = data.error || data.detail || 'Credenciales inválidas';
                }
            } catch (e) {
                this.error = 'Error de conexión';
            } finally {
                this.loading = false;
            }
        }
    };
}
