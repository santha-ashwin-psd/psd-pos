<template>
  <div class="content" style="display: flex; flex-direction: column; gap: 14px">
    <div style="display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap">
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">Orders & Invoices</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">Manage POS invoices, drafts, returns & receipts</div>
      </div>
      <button class="btn btn-secondary btn-sm" @click="exportCsv">
        <i class="ti ti-download"></i> Export CSV
      </button>
    </div>

    <!-- Orders & Invoices Table (Full Width) -->
    <div style="display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 10px">
      <div class="status-tabs">
        <button
          v-for="tab in ['All', 'Paid', 'Draft', 'Return', 'Cancelled']"
          :key="tab"
          class="stab"
          :class="{ active: statusTab === tab }"
          @click="statusTab = tab; selectedId = null"
        >
          {{ tab }}
          <span class="badge" style="background: var(--bg-surface)">{{ countByStatus(tab) }}</span>
        </button>
      </div>

      <select v-model="payFilter" class="form-control" style="width: 140px">
        <option value="">All Payments</option>
        <option value="Cash">Cash</option>
        <option value="Card">Card</option>
        <option value="UPI">UPI</option>
      </select>
    </div>

    <div class="card" style="flex: 1; overflow: auto">
      <table class="data-table">
        <thead>
          <tr>
            <th>Invoice #</th>
            <th>Customer</th>
            <th>Time</th>
            <th>Items</th>
            <th>Payment</th>
            <th>Total</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="o in pagedOrders"
            :key="o.id"
            :class="{ selected: selectedId === o.id }"
            style="cursor: pointer"
            @click="selectedId = o.id"
          >
            <td style="font-family: var(--font-mono); font-weight: 600; color: var(--accent)">{{ o.id }}</td>
            <td>
              <div style="font-weight: 500">{{ o.cust }}</div>
              <div v-if="o.phone" style="font-size: 11px; color: var(--text-muted)">{{ o.phone }}</div>
            </td>
            <td style="color: var(--text-muted)">{{ o.time }}</td>
            <td style="color: var(--text-muted)">{{ o.items.length }}</td>
            <td>
              <span class="badge" style="background: var(--bg-elevated)">
                <i :class="payIcon(o.pay)"></i> {{ o.pay }}
              </span>
            </td>
            <td style="font-family: var(--font-mono); font-weight: 600">
              {{ c }}{{ orderTotal(o).toFixed(2) }}
            </td>
            <td>
              <span class="badge" :class="statusClass(o.status)">{{ o.status }}</span>
            </td>
          </tr>
          <tr v-if="!filteredOrders.length">
            <td colspan="7" style="text-align: center; padding: 32px; color: var(--text-muted)">
              No invoices match your filter
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <PagerBar v-model="ordersPage" :total="filteredOrders.length" :page-size="12" />

    <!-- Slide-Over Detail Drawer -->
    <div v-if="selectedOrder" class="drawer-backdrop" @click.self="selectedId = null">
      <aside class="drawer-panel">
        <div class="dp-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div>
              <div style="display: flex; align-items: center; gap: 8px">
                <span style="font-weight: 700; font-family: var(--font-mono); font-size: 15px">{{ selectedOrder.id }}</span>
                <span class="badge" :class="statusClass(selectedOrder.status)">{{ selectedOrder.status }}</span>
              </div>
              <div style="font-size: 11.5px; color: var(--text-muted); margin-top: 2px">
                {{ selectedOrder.date || 'Today' }} · {{ selectedOrder.time }}
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="selectedId = null"><i class="ti ti-x"></i></button>
        </div>

        <div class="dp-scroll">
          <!-- Hero Total Banner -->
          <div class="dp-hero">
            <div>
              <div style="font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; color: var(--text-muted)">
                Grand Total
              </div>
              <div class="dp-hero-amt">{{ c }}{{ orderTotal(selectedOrder).toFixed(2) }}</div>
              <div style="font-size: 11.5px; color: var(--text-secondary); margin-top: 2px">
                {{ selectedOrder.items.length }} item(s) · {{ totalUnits(selectedOrder) }} units
              </div>
            </div>
            <span class="badge" style="background: var(--bg-surface); border: 1px solid var(--border); padding: 6px 11px; font-size: 12.5px">
              <i :class="payIcon(selectedOrder.pay)"></i> {{ selectedOrder.pay }}
            </span>
          </div>

          <!-- Customer Card -->
          <div class="dp-card">
            <div class="dp-sec-lbl">Customer</div>
            <div style="display: flex; align-items: center; gap: 10px">
              <div class="avatar">{{ custInitials(selectedOrder.cust) }}</div>
              <div style="flex: 1; min-width: 0">
                <div style="font-weight: 600; font-size: 13.5px">{{ selectedOrder.cust }}</div>
                <div style="font-size: 11.5px; color: var(--text-muted)">
                  {{ selectedOrder.phone || 'Walk-in · No phone' }}
                </div>
              </div>
            </div>
          </div>

          <!-- Invoice Info Card -->
          <div class="dp-card">
            <div class="dp-sec-lbl">Invoice Info</div>
            <div class="dp-row"><span>Cashier</span><span>{{ state.cashier.name }}</span></div>
            <div class="dp-row"><span>Payment Mode</span><span>{{ selectedOrder.pay }}</span></div>
            <div class="dp-row"><span>Posting Time</span><span>{{ selectedOrder.time }}</span></div>
          </div>

          <!-- Line Items Card -->
          <div class="dp-card">
            <div class="dp-sec-lbl">Line Items</div>
            <div v-for="(it, idx) in selectedOrder.items" :key="idx" class="dp-item-row">
              <div style="flex: 1; min-width: 0">
                <div style="font-weight: 600; font-size: 13px">{{ it.name }}</div>
                <div style="font-size: 11.5px; color: var(--text-muted); font-family: var(--font-mono)">
                  {{ c }}{{ itemUnit(it).toFixed(2) }} × {{ it.qty }}
                  <span v-if="it.discountPct" class="badge badge-ok" style="padding: 1px 5px; font-size: 10px">-{{ it.discountPct }}%</span>
                </div>
              </div>
              <div style="font-family: var(--font-mono); font-weight: 700; font-size: 13px">
                {{ c }}{{ (itemUnit(it) * it.qty).toFixed(2) }}
              </div>
            </div>
          </div>

          <!-- Totals Card -->
          <div class="dp-card" style="margin-bottom: 0">
            <div class="dp-row"><span>Subtotal</span><span style="font-family: var(--font-mono)">{{ c }}{{ orderSubtotal(selectedOrder).toFixed(2) }}</span></div>
            <div v-if="orderDiscount(selectedOrder) > 0" class="dp-row" style="color: var(--success)">
              <span>Discount ({{ selectedOrder.discountPct }}%)</span>
              <span style="font-family: var(--font-mono)">-{{ c }}{{ orderDiscount(selectedOrder).toFixed(2) }}</span>
            </div>
            <div class="dp-row"><span>GST ({{ state.settings.taxRate }}%)</span><span style="font-family: var(--font-mono)">{{ c }}{{ orderTax(selectedOrder).toFixed(2) }}</span></div>
            <div v-if="Number(selectedOrder.loyalty_amount || 0) > 0" class="dp-row" style="color: var(--accent)">
              <span>Loyalty ({{ selectedOrder.loyalty_points }} pts)</span>
              <span style="font-family: var(--font-mono)">-{{ c }}{{ Number(selectedOrder.loyalty_amount).toFixed(2) }}</span>
            </div>
            <div class="sum-total" style="font-size: 15px; margin-top: 8px; padding-top: 8px">
              <span>Total</span>
              <span>{{ c }}{{ orderTotal(selectedOrder).toFixed(2) }}</span>
            </div>
          </div>
        </div>

        <div class="dp-acts" style="background: var(--bg-surface)">
          <button class="btn btn-primary btn-sm" style="flex: 1" @click="printOrderReceipt(selectedOrder)">
            <i class="ti ti-printer"></i> Print Receipt
          </button>
          <button class="btn btn-success btn-sm" @click="sendWhatsAppReceipt(selectedOrder)">
            <i class="ti ti-brand-whatsapp"></i> WhatsApp
          </button>
          <button
            v-if="selectedOrder.status === 'Paid' && state.permissions.can_returns"
            class="btn btn-secondary btn-sm"
            @click="markReturn(selectedOrder)"
          >
            <i class="ti ti-arrow-back-up"></i> Return
          </button>
          <button
            v-if="selectedOrder.status === 'Draft'"
            class="btn btn-success btn-sm"
            @click="markPaid(selectedOrder)"
          >
            <i class="ti ti-check"></i> Mark Paid
          </button>
          <button
            v-if="selectedOrder.status !== 'Cancelled' && state.permissions.can_cancel"
            class="btn btn-danger btn-sm"
            @click="cancelOrder(selectedOrder)"
          >
            <i class="ti ti-ban"></i> Cancel
          </button>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { usePosStore, sendWhatsAppReceipt } from '../stores/posStore'
import { printReceipt } from '../utils/receiptPrinter'
import PagerBar from './PagerBar.vue'

const { state, toast, submitInvoiceInErp, cancelInvoiceInErp, returnInvoiceInErp } = usePosStore()
const c = computed(() => state.settings.currency)

function printOrderReceipt(order) {
  if (!printReceipt(order, state.settings, state.cashier.name)) {
    toast('Allow popups to print receipt', 'warn')
  }
}

const statusTab = ref('All')
const payFilter = ref('')
const selectedId = ref(null)

function countByStatus(tab) {
  if (tab === 'All') return state.orders.length
  return state.orders.filter((o) => o.status === tab).length
}

const ordersPage = ref(1)
const filteredOrders = computed(() => {
  const q = state.searchQuery.trim().toLowerCase()
  return state.orders.filter(
    (o) =>
      (statusTab.value === 'All' || o.status === statusTab.value) &&
      (!payFilter.value || o.pay === payFilter.value) &&
      (!q || o.id.toLowerCase().includes(q) || o.cust.toLowerCase().includes(q))
  )
})
const pagedOrders = computed(() => {
  const start = (ordersPage.value - 1) * 12
  return filteredOrders.value.slice(start, start + 12)
})
watch([statusTab, payFilter, () => state.searchQuery], () => {
  ordersPage.value = 1
})

const selectedOrder = computed(() => state.orders.find((o) => o.id === selectedId.value) || null)

function itemUnit(it) {
  return Number(it.price || 0) * (1 - Number(it.discountPct || 0) / 100)
}
function orderSubtotal(o) {
  return o.items.reduce((s, i) => s + itemUnit(i) * i.qty, 0)
}
function orderDiscount(o) {
  return (orderSubtotal(o) * Number(o.discountPct || 0)) / 100
}
function orderTax(o) {
  return ((orderSubtotal(o) - orderDiscount(o)) * state.settings.taxRate) / 100
}
function orderTotal(o) {
  if (o.total !== undefined && o.total !== null) return Number(o.total)
  const raw = orderSubtotal(o) - orderDiscount(o) + orderTax(o) - Number(o.loyalty_amount || 0)
  return Math.max(0, state.settings.rounding ? Math.round(raw) : raw)
}
function totalUnits(o) {
  return o.items.reduce((s, i) => s + i.qty, 0)
}
function custInitials(name) {
  return (name || 'WC').split(' ').map((w) => w[0]).join('').toUpperCase().slice(0, 2)
}
function statusClass(s) {
  return {
    Paid: 'badge-paid',
    Draft: 'badge-draft',
    Return: 'badge-return',
    Cancelled: 'badge-cancelled',
  }[s] || 'badge-draft'
}
function payIcon(p) {
  return { Cash: 'ti ti-cash', Card: 'ti ti-credit-card', UPI: 'ti ti-qrcode' }[p] || 'ti ti-wallet'
}

async function markReturn(order) {
  try {
    await returnInvoiceInErp(order.id, 'POS Return')
    order.status = 'Return'
    toast(`Credit Note created in ERPNext for ${order.id}`, 'warn')
  } catch (e) {
    toast(`Return failed: ${e.message}`, 'err')
  }
}

async function markPaid(order) {
  try {
    await submitInvoiceInErp(order.id)
    order.status = 'Paid'
    toast(`Invoice ${order.id} submitted in ERPNext`, 'ok')
  } catch (e) {
    toast(`Submit failed: ${e.message}`, 'err')
  }
}

async function cancelOrder(order) {
  try {
    await cancelInvoiceInErp(order.id)
    order.status = 'Cancelled'
    toast(`Invoice ${order.id} cancelled in ERPNext`, 'warn')
  } catch (e) {
    toast(`Cancel failed: ${e.message}`, 'err')
  }
}

function exportCsv() {
  const rows = [['Invoice', 'Customer', 'Time', 'Payment', 'Total', 'Status']]
  for (const o of filteredOrders.value) {
    rows.push([o.id, o.cust, o.time, o.pay, orderTotal(o).toFixed(2), o.status])
  }
  const csv = rows.map((r) => r.map((v) => `"${v}"`).join(',')).join('\n')
  const blob = new Blob([csv], { type: 'text/csv' })
  const a = document.createElement('a')
  a.href = URL.createObjectURL(blob)
  a.download = 'velopos-invoices.csv'
  a.click()
  toast('Exported CSV', 'ok')
}
</script>
