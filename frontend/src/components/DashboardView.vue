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
      <div style="display: flex; flex-direction: column; gap: 16px">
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

        <div v-if="state.permissions.can_reports" class="card">
          <div class="card-head">
            <span style="font-weight: 700"><i class="ti ti-chart-bar"></i> Hourly Sales ({{ dateLabel }})</span>
            <div style="position: relative; display: inline-flex">
              <button type="button" class="icon-btn" style="width: 26px; height: 26px; font-size: 13px" :title="`Filter by date (${dateLabel})`" @click="$refs.hourDateInput.showPicker?.() || $refs.hourDateInput.click()">
                <i class="ti ti-filter"></i>
              </button>
              <input ref="hourDateInput" v-model="selectedDate" type="date" style="position: absolute; left: -240px; top: 100%; opacity: 0; width: 1px; height: 1px; pointer-events: none" />
            </div>
          </div>
          <div class="card-body" style="min-height: 215px; display: flex; flex-direction: column; justify-content: center">
            <div v-if="!hourlyData.length" style="text-align: center; padding: 28px; color: var(--text-muted)">
              No paid invoices yet today.
            </div>
            <div v-else class="hour-chart">
              <div
                v-for="bar in hourlyData"
                :key="bar.label"
                class="hour-bar-wrap"
                :title="`${bar.label}: ${c}${bar.val.toFixed(2)}`"
              >
                <div class="hour-bar" :style="{ height: Math.max(6, (bar.val / maxHour) * 125) + 'px' }"></div>
                <div class="hour-lbl">{{ bar.label }}</div>
              </div>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700"><i class="ti ti-cash-register"></i> Shift & Cash Drawer</span>
            <span class="badge" :class="state.sessionOpen ? 'badge-ok' : 'badge-danger'">
              {{ state.sessionOpen ? 'Shift Open' : 'Shift Closed' }}
            </span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 8px">
            <div class="dp-row"><span>Active Counter</span><b>{{ activeCounter }}</b></div>
            <div class="dp-row"><span>Opening Float</span><b style="font-family: var(--font-mono)">{{ c }}{{ openingFloat.toFixed(2) }}</b></div>
            <div class="dp-row"><span>Cash Sales Today</span><b style="font-family: var(--font-mono)">{{ c }}{{ (payBreakdown.Cash || 0).toFixed(2) }}</b></div>
            <div class="dp-row">
              <span>Expected Cash in Drawer</span>
              <b style="font-family: var(--font-mono); color: var(--success)">{{ c }}{{ (openingFloat + (payBreakdown.Cash || 0)).toFixed(2) }}</b>
            </div>
          </div>
        </div>

        <div class="card" style="flex: 1">
          <div class="card-head">
            <span style="font-weight: 700"><i class="ti ti-bolt"></i> Quick Actions</span>
          </div>
          <div class="card-body" style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <button class="btn btn-primary" @click="state.activePage = 'pos'">
              <i class="ti ti-shopping-cart"></i> New Sale
            </button>
            <button class="btn btn-secondary" @click="state.activePage = 'orders'">
              <i class="ti ti-receipt"></i> Invoices
            </button>
            <button class="btn btn-secondary" @click="state.activePage = 'inventory'">
              <i class="ti ti-packages"></i> Inventory
            </button>
            <button class="btn btn-secondary" @click="state.activePage = 'closing'">
              <i class="ti ti-lock-check"></i> Daily Closing
            </button>
          </div>
        </div>
      </div>

      <div style="display: flex; flex-direction: column; gap: 16px">
        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Payment Summary</span>
            <div style="position: relative; display: inline-flex">
              <button type="button" class="icon-btn" style="width: 26px; height: 26px; font-size: 13px" :title="`Filter by date (${dateLabel})`" @click="$refs.payDateInput.showPicker?.() || $refs.payDateInput.click()">
                <i class="ti ti-filter"></i>
              </button>
              <input ref="payDateInput" v-model="selectedDate" type="date" style="position: absolute; left: -240px; top: 100%; opacity: 0; width: 1px; height: 1px; pointer-events: none" />
            </div>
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

        <div v-if="state.permissions.can_reports" class="card">
          <div class="card-head">
            <span style="font-weight: 700"><i class="ti ti-flame"></i> Top Selling Items</span>
            <div style="position: relative; display: inline-flex">
              <button type="button" class="icon-btn" style="width: 26px; height: 26px; font-size: 13px" :title="`Filter by date (${dateLabel})`" @click="$refs.topDateInput.showPicker?.() || $refs.topDateInput.click()">
                <i class="ti ti-filter"></i>
              </button>
              <input ref="topDateInput" v-model="selectedDate" type="date" style="position: absolute; left: -240px; top: 100%; opacity: 0; width: 1px; height: 1px; pointer-events: none" />
            </div>
          </div>
          <table class="data-table">
            <thead>
              <tr>
                <th>Item</th>
                <th>Qty</th>
                <th style="text-align: right">Revenue</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="it in topItems" :key="it.name">
                <td style="font-weight: 600">{{ it.name }}</td>
                <td>{{ it.qty }}</td>
                <td style="text-align: right; font-family: var(--font-mono); font-weight: 600">{{ c }}{{ it.rev.toFixed(2) }}</td>
              </tr>
              <tr v-if="!topItems.length">
                <td colspan="3" style="text-align: center; color: var(--text-muted); padding: 20px">No sales data yet</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="card" style="flex: 1">
          <div class="card-head">
            <span style="font-weight: 700"><i class="ti ti-cloud-check"></i> Sync & Terminal Health</span>
            <span class="badge" :class="state.backendConnected ? 'badge-ok' : 'badge-warn'">
              {{ state.backendConnected ? 'Online' : 'Offline' }}
            </span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 8px">
            <div class="dp-row">
              <span>ERPNext Connection</span>
              <span class="badge" :class="state.backendConnected ? 'badge-ok' : 'badge-warn'">
                {{ state.backendConnected ? 'Connected' : 'Disconnected' }}
              </span>
            </div>
            <div class="dp-row"><span>Active Role</span><span class="badge badge-info">{{ state.posRole }}</span></div>
            <div class="dp-row">
              <span>Barcode Scanner</span>
              <span class="badge" :class="state.settings.barcodeScanner ? 'badge-ok' : 'badge-warn'">
                {{ state.settings.barcodeScanner ? 'Ready' : 'Disabled' }}
              </span>
            </div>
            <div class="dp-row"><span>Held Orders</span><b>{{ state.heldOrders.length }}</b></div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref } from 'vue'
import { usePosStore } from '../stores/posStore'

const { state, todaySales, paidTxCount, lowStockCount } = usePosStore()

const c = computed(() => state.settings.currency)
const avgTicket = computed(() => (paidTxCount.value ? todaySales.value / paidTxCount.value : 0))
const recentOrders = computed(() => state.orders.slice(0, 5))
const lowStockItems = computed(() => state.products.filter((p) => p.stock <= p.reorder).slice(0, 5))

const todayStr = () => new Date().toISOString().slice(0, 10)
const selectedDate = ref(todayStr())
const dateLabel = computed(() => (selectedDate.value === todayStr() ? 'Today' : selectedDate.value))
const openEntry = computed(() => state.openingEntries.find((e) => e.status === 'Open'))
const activeCounter = computed(() => openEntry.value?.profile || state.profiles[0]?.name || 'Default Counter')
const openingFloat = computed(() => Number(openEntry.value?.amount ?? state.openingCash ?? 0))

const todayPaidOrders = computed(() => {
  return state.orders.filter((o) => o.status === 'Paid' && (!o.date || o.date === selectedDate.value))
})

function orderTotal(o) {
  if (o.total != null) return Number(o.total)
  return o.items.reduce((s, i) => s + i.price * (1 - (i.discountPct || 0) / 100) * i.qty, 0) * (1 + state.settings.taxRate / 100)
}

function statusClass(status) {
  if (status === 'Paid') return 'badge-ok'
  if (status === 'Draft') return 'badge-warn'
  if (status === 'Return' || status === 'Cancelled') return 'badge-danger'
  return ''
}

const payBreakdown = computed(() => {
  const totals = { Cash: 0, Card: 0, UPI: 0 }
  if (state.settings.creditPayment) totals.Credit = 0
  for (const o of todayPaidOrders.value) {
    if (Array.isArray(o.payments) && o.payments.length) {
      for (const p of o.payments) {
        const m = p.mode_of_payment || 'Cash'
        totals[m] = (totals[m] || 0) + Number(p.amount || 0)
      }
    } else {
      const m = o.pay || 'Cash'
      totals[m] = (totals[m] || 0) + orderTotal(o)
    }
  }
  return totals
})

const hourlyData = computed(() => {
  const buckets = {}
  for (const o of todayPaidOrders.value) {
    if (!o.time) continue
    const h = parseInt(o.time.split(':')[0], 10)
    if (Number.isNaN(h)) continue
    buckets[h] = (buckets[h] || 0) + orderTotal(o)
  }
  return Object.entries(buckets)
    .map(([h, val]) => ({ hour: Number(h), label: `${String(h).padStart(2, '0')}h`, val }))
    .sort((a, b) => a.hour - b.hour)
})

const maxHour = computed(() => Math.max(1, ...hourlyData.value.map((b) => b.val)))

const topItems = computed(() => {
  const map = {}
  for (const o of todayPaidOrders.value) {
    for (const it of o.items) {
      if (!map[it.name]) map[it.name] = { name: it.name, qty: 0, rev: 0 }
      map[it.name].qty += it.qty
      map[it.name].rev += it.price * (1 - (it.discountPct || 0) / 100) * it.qty
    }
  }
  return Object.values(map).sort((a, b) => b.rev - a.rev).slice(0, 5)
})
</script>
