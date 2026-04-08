// Los datos del producto y las imágenes se leen desde elementos
// <script type="application/json"> inyectados por el template Django.

function imageGallery() {
    const raw = document.getElementById('product-images');
    const images = raw ? JSON.parse(raw.textContent) : [];
    return {
        activeImage: 0,
        images: images.map(url => ({ url }))
    };
}

function productDetail() {
    const raw = document.getElementById('product-data');
    const data = raw ? JSON.parse(raw.textContent) : { id: 0, stock: 0 };

    return {
        quantity: 1,
        selectedVariant: null,
        adding: false,
        errorMsg: '',
        successMsg: '',
        product: {
            id: data.id,
            stock: data.stock
        },

        async addToCart() {
            this.adding = true;
            this.errorMsg = '';
            try {
                const res = await fetch('/api/cart/items/', {
                    method: 'POST',
                    credentials: 'include',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCsrfToken()
                    },
                    body: JSON.stringify({
                        product_id: this.product.id,
                        variant_id: this.selectedVariant || null,
                        quantity: this.quantity
                    })
                });
                const responseData = await res.json();
                if (res.ok) {
                    window.dispatchEvent(new CustomEvent('cart:refresh'));
                    this.successMsg = 'Producto agregado al carrito';
                    setTimeout(() => this.successMsg = '', 3000);
                } else {
                    this.errorMsg = responseData.error || responseData.detail || 'Error al agregar al carrito';
                }
            } catch (e) {
                console.error('Error adding to cart:', e);
                this.errorMsg = 'Error de conexión';
            } finally {
                this.adding = false;
            }
        }
    };
}
