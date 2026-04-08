function adminOrders() {
    return {
        filterStatus: '',
        dateFrom: '',
        dateTo: '',

        clearFilters() {
            this.filterStatus = '';
            this.dateFrom = '';
            this.dateTo = '';
            this.applyFilters();
        },

        applyFilters() {
            const params = new URLSearchParams();
            if (this.filterStatus) params.append('status', this.filterStatus);
            if (this.dateFrom) params.append('date_from', this.dateFrom);
            if (this.dateTo) params.append('date_to', this.dateTo);
            window.location.search = params.toString();
        }
    };
}
