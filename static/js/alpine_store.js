function globalApp() {
    return {
        isDark: document.documentElement.classList.contains('dark'),

        init() {
            // Sync isDark with current DOM state (set by pre-Alpine script in <head>)
            this.isDark = document.documentElement.classList.contains('dark');
        },

        toggleTheme() {
            this.isDark = !this.isDark;
            document.documentElement.classList.toggle('dark', this.isDark);
            localStorage.setItem('theme', this.isDark ? 'dark' : 'light');
        }
    };
}

function cartData() {
    return {
        items: [],
        total: 0,
        item_count: 0,
        is_open: false,
        loading: false,

        init() {
            window.addEventListener('cart:refresh', () => this.fetch());
        },

        async fetch() {
            this.loading = true;
            try {
                const res = await fetch('/api/cart/', { credentials: 'include' });
                if (res.ok) {
                    const data = await res.json();
                    this.items = data.items || [];
                    this.total = parseFloat(data.total) || 0;
                    this.item_count = data.item_count || 0;
                }
            } catch (e) {
                console.error('Error fetching cart:', e);
            } finally {
                this.loading = false;
            }
        },

        open() {
            this.is_open = true;
            this.fetch();
        },

        close() {
            this.is_open = false;
        },

        async addItem(productId, variantId = null, quantity = 1) {
            try {
                const res = await fetch('/api/cart/items/', {
                    method: 'POST',
                    credentials: 'include',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ 
                        product_id: productId, 
                        variant_id: variantId || null, 
                        quantity: quantity 
                    })
                });
                if (res.ok) {
                    await this.fetch();
                    this.is_open = true;
                } else {
                    const data = await res.json();
                    alert(data.error || 'Error al agregar al carrito');
                }
            } catch (e) {
                console.error('Error adding to cart:', e);
                alert('Error de conexión');
            }
        },

        async updateItem(itemId, quantity) {
            if (quantity < 0) return;
            try {
                const res = await fetch(`/api/cart/items/${itemId}/`, {
                    method: 'PATCH',
                    credentials: 'include',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ quantity })
                });
                if (res.ok) {
                    await this.fetch();
                }
            } catch (e) {
                console.error('Error updating cart:', e);
            }
        },

        async removeItem(itemId) {
            try {
                const res = await fetch(`/api/cart/items/${itemId}/delete/`, {
                    method: 'DELETE',
                    credentials: 'include'
                });
                if (res.ok) {
                    await this.fetch();
                }
            } catch (e) {
                console.error('Error removing from cart:', e);
            }
        },

        async clear() {
            try {
                const res = await fetch('/api/cart/clear/', {
                    method: 'POST',
                    credentials: 'include'
                });
                if (res.ok) {
                    await this.fetch();
                }
            } catch (e) {
                console.error('Error clearing cart:', e);
            }
        }
    };
}

window.logout = async function() {
    try {
        const csrfToken = document.cookie.split('; ').find(row => row.startsWith('csrftoken='))?.split('=')[1];
        await fetch('/api/auth/logout/', {
            method: 'POST',
            credentials: 'include',
            headers: { 'X-CSRFToken': csrfToken || '' }
        });
    } catch (e) {
        console.error('Logout error:', e);
    } finally {
        window.location.href = '/';
    }
};

// Helper global para obtener el token CSRF (disponible para todos los JS de página)
window.getCsrfToken = function () {
    const input = document.querySelector('[name=csrfmiddlewaretoken]');
    if (input) return input.value;
    return document.cookie.split('; ').find(r => r.startsWith('csrftoken='))?.split('=')[1] || '';
};