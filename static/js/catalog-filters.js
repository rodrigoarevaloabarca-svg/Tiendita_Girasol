function toggleCategory(id) {
    var el = document.getElementById(id);
    el.classList.toggle('hidden');
}

function catalogFilters() {
    return {
        inStock: false,

        clearAll() {
            document.querySelectorAll('input[name="category"]').forEach(cb => cb.checked = false);
            this.inStock = false;
            document.querySelector('select[name="ordering"]').value = '';
            document.querySelector('input[name="max_price"]').value = '100000';
            this.applyFilters();
        },

        applyFilters() {
            const params = new URLSearchParams();
            document.querySelectorAll('input[name="category"]:checked').forEach(cb => {
                params.append('category', cb.value);
            });
            const ordering = document.querySelector('select[name="ordering"]').value;
            if (ordering) params.append('ordering', ordering);
            const maxPrice = document.querySelector('input[name="max_price"]').value;
            if (maxPrice && maxPrice != '100000') params.append('max_price', maxPrice);
            if (this.inStock) params.append('in_stock', '1');
            window.location.search = params.toString();
        }
    };
}
