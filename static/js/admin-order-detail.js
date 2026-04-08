// Los datos del pedido se leen desde data-* attributes en el elemento Alpine:
//   data-status="{{ order.status }}"
//   data-order-number="{{ order.order_number }}"

function adminOrderDetail() {
    const el = document.querySelector('[x-data="adminOrderDetail()"]');
    const orderNumber = el ? el.dataset.orderNumber : '';
    const initialStatus = el ? el.dataset.status : '';

    return {
        newStatus: initialStatus,
        msg: '',
        msgError: false,

        async updateStatus() {
            try {
                const res = await fetch(`/api/admin/orders/${orderNumber}/status/`, {
                    method: 'PATCH',
                    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
                    body: JSON.stringify({ status: this.newStatus })
                });
                this.msg = res.ok ? 'Estado actualizado' : 'Error al actualizar';
                this.msgError = !res.ok;
            } catch (e) {
                this.msg = 'Error de conexión';
                this.msgError = true;
            }
        },

        async verifyReceipt(approved) {
            try {
                const res = await fetch(`/api/admin/orders/${orderNumber}/receipt/`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json', 'X-CSRFToken': getCsrfToken() },
                    body: JSON.stringify({ approved })
                });
                this.msg = res.ok
                    ? (approved ? 'Comprobante aprobado' : 'Comprobante rechazado')
                    : 'Error al verificar';
                this.msgError = !res.ok;
            } catch (e) {
                this.msg = 'Error de conexión';
                this.msgError = true;
            }
        }
    };
}
