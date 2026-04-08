// receiptId se pasa como parámetro desde x-data="receiptAction({{ receipt.id }})"
// en el template. El CSRF se lee del DOM.

function receiptAction(receiptId) {
    return {
        loading: false,

        async approve() {
            this.loading = true;
            try {
                const res = await fetch(`/api/admin/receipts/${receiptId}/`, {
                    method: 'PATCH',
                    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
                    body: JSON.stringify({ action: 'approve' })
                });
                if (res.ok) window.location.reload();
            } catch (e) {
                console.error('Error:', e);
            } finally {
                this.loading = false;
            }
        },

        async reject() {
            this.loading = true;
            try {
                const res = await fetch(`/api/admin/receipts/${receiptId}/`, {
                    method: 'PATCH',
                    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
                    body: JSON.stringify({ action: 'reject' })
                });
                if (res.ok) window.location.reload();
            } catch (e) {
                console.error('Error:', e);
            } finally {
                this.loading = false;
            }
        }
    };
}
