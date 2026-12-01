<template>
  <div class="content" style="display: flex; flex-direction: column; gap: 16px">
    <!-- Header + Quick Actions -->
    <div style="display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap">
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">POS Dashboard</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">
          Welcome back, {{ state.cashier.name }} ·
          <span :style="{ color: state.sessionOpen ? 'var(--success)' : 'var(--danger)', fontWeight: 600 }">
            {{ state.sessionOpen ? 'Shift Open' : 'Shift Closed' }}
          </span>
        </div>
      </div>
      <div style="display: flex; gap: 8px; flex-wrap: wrap">
        <button class="btn btn-secondary btn-sm" @click="state.activePage = 'daily'">
          <i class="ti ti-chart-bar"></i> Sales Report
        </button>
        <button class="btn btn-primary btn-sm" @click="state.activePage = 'pos'">
          <i class="ti ti-shopping-cart"></i> Open POS Terminal
        </button>
      </div>
    </div>

    <!-- KPI Strip -->
    <div class="kpi-strip kpi-strip-4">
      <div class="kpi-card" style="cursor: pointer" @click="state.activePage = 'daily'">
        <div>
          <div class="kpi-lbl">Today's Sales</div>
          <div class="kpi-val">{{ c }}{{ todaySales.toFixed(0) }}</div>
        </div>
        <div class="kpi-icon"><i class="ti ti-currency-rupee"></i></div>
      </div>

      <div class="kpi-card" style="cursor: pointer" @click="state.activePage = 'orders'">
        <div>
          <div class="kpi-lbl">Paid Invoices</div>
          <div class="kpi-val">{{ paidTxCount }}</div>
        </div>
        <div class="kpi-icon" style="background: var(--success-soft); color: var(--success)">
          <i class="ti ti-receipt"></i>
        </div>
      </div>

      <div class="kpi-card" style="cursor: pointer" @click="state.activePage = 'orders'">
        <div>
          <div class="kpi-lbl">Avg Ticket</div>
          <div class="kpi-val">{{ c }}{{ avgTicket.toFixed(0) }}</div>
        </div>
        <div class="kpi-icon" style="background: var(--info-soft, var(--bg-elevated)); color: var(--accent)">
          <i class="ti ti-receipt-2"></i>
        </div>
      </div>

      <div class="kpi-card" style="cursor: pointer" @click="state.activePage = 'inventory'">
        <div>
          <div class="kpi-lbl">Low Stock Items</div>
          <div class="kpi-val">{{ lowStockCount }}</div>
        </div>
        <div class="kpi-icon" style="background: var(--warning-soft); color: var(--warning)">
          <i class="ti ti-alert-triangle"></i>
        </div>
      </div>
    </div>

    <!-- Recent Orders & Payment Breakdown -->
    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px">
      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700">Recent Invoices</span>
          <button class="btn btn-secondary btn-sm" @click="state.activePage = 'orders'">View All</button>
        </div>
        <table class="data-table">
          <thead>
            <tr>
              <th>Invoice #</th>
              <th>Customer</th>
              <th>Payment</th>
              <th style="text-align: right">Total</th>
              <th>Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="o in recentOrders" :key="o.id">
              <td style="font-family: var(--font-mono); font-weight: 600; color: var(--accent)">{{ o.id }}</td>
              <td>{{ o.cust }}</td>
              <td>{{ o.pay }}</td>
              <td style="text-align: right; font-family: var(--font-mono); font-weight: 600">
                {{ c }}{{ orderTotal(o).toFixed(2) }}
              </td>
              <td>
                <span class="badge" :class="statusClass(o.status)">{{ o.status }}</span>
              </td>
            </tr>
            <tr v-if="!recentOrders.length">
              <td colspan="5" style="text-align: center; padding: 24px; color: var(--text-muted)">
                No invoices recorded yet
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <div style="display: flex; flex-direction: column; gap: 16px">
        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Payment Summary</span>
            <span class="badge badge-info">Today</span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 10px">
            <div v-for="(amt, method) in payBreakdown" :key="method" class="dp-row">
              <span style="font-weight: 600">{{ method }}</span>
              <span style="font-family: var(--font-mono); font-weight: 600">{{ c }}{{ amt.toFixed(2) }}</span>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Low Stock Alerts</span>
            <button class="btn btn-secondary btn-sm" @click="state.activePage = 'inventory'">Inventory</button>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 8px">
            <div v-for="item in lowStockItems" :key="item.id" class="dp-row">
              <span style="font-weight: 500">{{ item.name }}</span>
              <span class="badge badge-warn">{{ item.stock }} left</span>
            </div>
            <div v-if="!lowStockItems.length" style="text-align: center; padding: 12px; color: var(--text-muted)">
              All items are sufficiently stocked
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { usePosStore } from '../stores/posStore'

const { state, todaySales, paidTxCount, lowStockCount } = usePosStore()

const c = computed(() => state.settings.currency)
const avgTicket = computed(() => (paidTxCount.value ? todaySales.value / paidTxCount.value : 0))
const recentOrders = computed(() => state.orders.slice(0, 5))
const lowStockItems = computed(() => state.products.filter((p) => p.stock <= p.reorder).slice(0, 5))

function orderTotal(o) {
  return o.items.reduce((s, i) => s + i.price * i.qty, 0) * (1 + state.settings.taxRate / 100)
}

function statusClass(status) {
  if (status === 'Paid') return 'badge-ok'
  if (status === 'Draft') return 'badge-warn'
  if (status === 'Return' || status === 'Cancelled') return 'badge-danger'
  return ''
}

const payBreakdown = computed(() => {
  const totals = { Cash: 0, Card: 0, UPI: 0 }
  for (const o of state.orders) {
    if (o.status !== 'Paid') continue
    const tot = orderTotal(o)
    if (totals[o.pay] !== undefined) totals[o.pay] += tot
  }
  return totals
})
</script>
