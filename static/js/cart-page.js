// Datos iniciales del carrito vienen del data island inyectado por Django.
// Las mutaciones (update/remove) llaman a la API y re-sincronizan.

function cartPage() {
    const raw = document.getElementById('cart-data');
    const initial = raw ? JSON.parse(raw.textContent) : { items: [], total: 0 };

    return {
        items: initial.items || [],

        get subtotal() {
            return this.items.reduce((sum, item) => sum + (item.subtotal || 0), 0);
        },
        get total() {
            return Math.round(this.subtotal);
        },

        async refreshCart() {
            try {
                const res = await fetch('/api/cart/', { credentials: 'include' });
                if (res.ok) {
                    const data = await res.json();
                    this.items = data.items || [];
                    window.dispatchEvent(new CustomEvent('cart:refresh'));
                }
            } catch (e) {
                console.error('Error refreshing cart:', e);
            }
        },

        async updateItem(itemId, quantity) {
            if (quantity < 1) {
                await this.removeItem(itemId);
                return;
            }
            try {
                const res = await fetch(`/api/cart/items/${itemId}/`, {
                    method: 'PATCH',
                    credentials: 'include',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCsrfToken()
                    },
                    body: JSON.stringify({ quantity })
                });
                if (res.ok) await this.refreshCart();
            } catch (e) {
                console.error('Error updating cart:', e);
            }
        },

        async removeItem(itemId) {
            try {
                const res = await fetch(`/api/cart/items/${itemId}/delete/`, {
                    method: 'DELETE',
                    credentials: 'include',
                    headers: { 'X-CSRFToken': getCsrfToken() }
                });
                if (res.ok) await this.refreshCart();
            } catch (e) {
                console.error('Error removing from cart:', e);
            }
        }
    };
}
