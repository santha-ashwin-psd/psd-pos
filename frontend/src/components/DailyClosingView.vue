<template>
  <div class="content" style="display: flex; flex-direction: column; gap: 16px">
    <!-- DAILY SALES REPORT -->
    <template v-if="mode === 'daily'">
      <div style="display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap">
        <div>
          <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">Reports</div>
          <div style="font-size: 12.5px; color: var(--text-muted)">Sales analytics and business intelligence</div>
        </div>
        <button class="btn btn-secondary btn-sm" @click="exportReportCsv">
          <i class="ti ti-download"></i> Export Report CSV
        </button>
      </div>

      <div class="kpi-strip">
        <div class="kpi-card">
          <div>
            <div class="kpi-lbl">Gross Sales</div>
            <div class="kpi-val">{{ c }}{{ todaySales.toFixed(0) }}</div>
          </div>
          <div class="kpi-icon"><i class="ti ti-chart-bar"></i></div>
        </div>
        <div class="kpi-card">
          <div>
            <div class="kpi-lbl">Cash / Card / UPI</div>
            <div class="kpi-val" style="font-size: 14px">
              {{ c }}{{ (payBreakdown.Cash || 0).toFixed(0) }} · {{ c }}{{ (payBreakdown.Card || 0).toFixed(0) }} · {{ c }}{{ (payBreakdown.UPI || 0).toFixed(0) }}
            </div>
          </div>
          <div class="kpi-icon" style="background: var(--success-soft); color: var(--success)">
            <i class="ti ti-wallet"></i>
          </div>
        </div>
        <div class="kpi-card">
          <div>
            <div class="kpi-lbl">Avg Ticket</div>
            <div class="kpi-val">{{ c }}{{ paidTxCount ? (todaySales / paidTxCount).toFixed(0) : 0 }}</div>
          </div>
          <div class="kpi-icon" style="background: var(--warning-soft); color: var(--warning)">
            <i class="ti ti-receipt-2"></i>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700">Hourly Sales Breakdown</span>
          <span class="badge badge-info">Today</span>
        </div>
        <div class="card-body">
          <div v-if="!hourlyData.length" style="text-align: center; padding: 32px; color: var(--text-muted)">
            No paid invoices yet today.
          </div>
          <div v-else class="hour-chart">
            <div v-for="bar in hourlyData" :key="bar.label" class="hour-bar-wrap" :title="`${bar.label}: ${c}${bar.val.toFixed(2)}`">
              <div class="hour-bar" :style="{ height: Math.max(6, (bar.val / maxHour) * 125) + 'px' }"></div>
              <div class="hour-lbl">{{ bar.label }}</div>
            </div>
          </div>
        </div>
      </div>

      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px">
        <div class="card">
          <div class="card-head"><span style="font-weight: 700">Top Selling Items</span></div>
          <table class="data-table">
            <thead>
              <tr><th>Item</th><th>Qty Sold</th><th style="text-align: right">Revenue</th></tr>
            </thead>
            <tbody>
              <tr v-for="it in topItems" :key="it.name">
                <td style="font-weight: 600">{{ it.name }}</td>
                <td>{{ it.qty }}</td>
                <td style="text-align: right; font-weight: 600">{{ c }}{{ it.rev.toFixed(2) }}</td>
              </tr>
              <tr v-if="!topItems.length">
                <td colspan="3" style="text-align: center; color: var(--text-muted); padding: 20px">No sales data yet</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="card">
          <div class="card-head"><span style="font-weight: 700">Payment Method Split</span></div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 10px">
            <div v-for="(amt, method) in payBreakdown" :key="method" class="dp-row">
              <span style="font-weight: 600">{{ method }}</span>
              <span style="font-weight: 600">{{ c }}{{ amt.toFixed(2) }}</span>
            </div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700"><i class="ti ti-receipt-tax"></i> Tax & Net Sales Summary</span>
          <span class="badge badge-info">Today</span>
        </div>
        <div class="card-body" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px">
          <div class="dp-card" style="margin: 0">
            <div class="dp-row">
              <span>Net Sales (Excl. Tax)</span>
              <b style="font-family: var(--font-mono)">{{ c }}{{ netSalesExclTax.toFixed(2) }}</b>
            </div>
          </div>
          <div class="dp-card" style="margin: 0">
            <div class="dp-row">
              <span>Tax Collected ({{ state.settings.taxRate }}%)</span>
              <b style="font-family: var(--font-mono)">{{ c }}{{ taxCollected.toFixed(2) }}</b>
            </div>
          </div>
          <div class="dp-card" style="margin: 0">
            <div class="dp-row">
              <span>Returns / Refunds</span>
              <b style="font-family: var(--font-mono); color: var(--danger)">-{{ c }}{{ returnsTotal.toFixed(2) }}</b>
            </div>
          </div>
          <div class="dp-card" style="margin: 0">
            <div class="dp-row">
              <span>Net Cash + Digital</span>
              <b style="font-family: var(--font-mono); color: var(--success)">{{ c }}{{ (todaySales - returnsTotal).toFixed(2) }}</b>
            </div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700"><i class="ti ti-trending-up"></i> Advanced Analytics · Profit &amp; Margin Report</span>
          <span class="badge badge-ok">Margin {{ advancedStats.margin.toFixed(1) }}%</span>
        </div>
        <div class="card-body" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 10px">
          <div class="dp-card" style="margin: 0"><div class="dp-row"><span>Product Revenue</span><b style="font-family: var(--font-mono)">{{ c }}{{ advancedStats.revenue.toFixed(0) }}</b></div></div>
          <div class="dp-card" style="margin: 0"><div class="dp-row"><span>Est. COGS</span><b style="font-family: var(--font-mono)">{{ c }}{{ advancedStats.cogs.toFixed(0) }}</b></div></div>
          <div class="dp-card" style="margin: 0"><div class="dp-row"><span>Gross Profit</span><b style="font-family: var(--font-mono); color: var(--success)">{{ c }}{{ advancedStats.profit.toFixed(0) }}</b></div></div>
          <div class="dp-card" style="margin: 0"><div class="dp-row"><span>Repeat Buyers</span><b style="font-family: var(--font-mono); color: var(--accent)">{{ advancedStats.repeatRate }}%</b></div></div>
        </div>
        <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px; padding: 0 16px 16px">
          <div class="card">
            <div class="card-head"><span style="font-weight: 700"><i class="ti ti-user-check"></i> Cashier Performance</span></div>
            <table class="data-table"><thead><tr><th>Cashier</th><th>Bills</th><th style="text-align: right">Sales</th></tr></thead><tbody>
              <tr v-for="row in advancedStats.cashiers" :key="row.name"><td style="font-weight:600">{{ row.name }}</td><td>{{ row.count }}</td><td style="text-align:right;font-family:var(--font-mono);font-weight:600">{{ c }}{{ row.sales.toFixed(0) }}</td></tr>
            </tbody></table>
          </div>
          <div class="card">
            <div class="card-head"><span style="font-weight: 700"><i class="ti ti-chart-donut"></i> Buying Trends</span></div>
            <div class="card-body" style="display:flex;flex-direction:column;gap:8px">
              <div v-for="cat in advancedStats.categories" :key="cat.name" class="dp-row"><span style="font-weight:600">{{ cat.name }}</span><span style="font-family:var(--font-mono)">{{ c }}{{ cat.value.toFixed(0) }} ({{ cat.pct }}%)</span></div>
            </div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700"><i class="ti ti-file-spreadsheet"></i> GST Tax Summary (CGST / SGST Split)</span>
          <button class="btn btn-secondary btn-sm" @click="exportGstCsv">
            <i class="ti ti-download"></i> Export GST CSV
          </button>
        </div>
        <div class="card-body" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(160px, 1fr)); gap: 10px">
          <div class="dp-card" style="margin: 0">
            <div class="dp-row">
              <span>Taxable Value</span>
              <b style="font-family: var(--font-mono)">{{ c }}{{ netSalesExclTax.toFixed(2) }}</b>
            </div>
          </div>
          <div class="dp-card" style="margin: 0">
            <div class="dp-row">
              <span>CGST ({{ (Number(state.settings.taxRate || 0) / 2).toFixed(1) }}%)</span>
              <b style="font-family: var(--font-mono)">{{ c }}{{ (taxCollected / 2).toFixed(2) }}</b>
            </div>
          </div>
          <div class="dp-card" style="margin: 0">
            <div class="dp-row">
              <span>SGST ({{ (Number(state.settings.taxRate || 0) / 2).toFixed(1) }}%)</span>
              <b style="font-family: var(--font-mono)">{{ c }}{{ (taxCollected / 2).toFixed(2) }}</b>
            </div>
          </div>
          <div class="dp-card" style="margin: 0">
            <div class="dp-row">
              <span>Total GST</span>
              <b style="font-family: var(--font-mono); color: var(--accent)">{{ c }}{{ taxCollected.toFixed(2) }}</b>
            </div>
          </div>
        </div>
      </div>
    </template>

    <!-- POS OPENING ENTRY -->
    <template v-else-if="mode === 'opening'">
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">POS Opening Entry</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">Start a new POS shift and record opening cash float</div>
      </div>

      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; align-items: stretch">
        <div class="card" style="display: flex; flex-direction: column">
          <div class="card-head">
            <span style="font-weight: 700">New Opening Shift</span>
            <span class="badge" :class="state.sessionOpen ? 'badge-ok' : 'badge-danger'">
              {{ state.sessionOpen ? 'Session Open' : 'Session Closed' }}
            </span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 12px; flex: 1">
            <div>
              <label class="form-label">POS Profile</label>
              <select v-model="selectedProfile" class="form-control">
                <option v-for="pr in state.profiles" :key="pr.name" :value="pr.name">{{ pr.name }}</option>
              </select>
            </div>
            <div>
              <label class="form-label">Cashier</label>
              <input :value="state.cashier.name" class="form-control" disabled />
            </div>
            <div>
              <label class="form-label">Opening Cash Float ({{ c }})</label>
              <input v-model.number="state.openingCash" type="number" min="0" class="form-control" />
            </div>
            <div style="display: flex; gap: 8px; margin-top: auto">
              <button class="btn btn-primary" style="flex: 1" :disabled="state.sessionOpen" @click="submitOpening">
                <i class="ti ti-lock-open"></i> {{ state.sessionOpen ? 'Shift Already Open' : 'Open POS Shift' }}
              </button>
              <button v-if="state.sessionOpen" class="btn btn-secondary" @click="state.activePage = 'closing'">
                <i class="ti ti-lock"></i> Close Shift
              </button>
            </div>
          </div>
        </div>

        <div class="card" style="display: flex; flex-direction: column">
          <div class="card-head">
            <span style="font-weight: 700">Current Shift Overview</span>
            <span class="badge" :class="state.sessionOpen ? 'badge-ok' : 'badge-warn'">
              {{ state.sessionOpen ? 'Active' : 'Idle' }}
            </span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 10px; flex: 1">
            <div class="dp-row"><span>Active POS Profile</span><b>{{ activeOpenEntry?.profile || selectedProfile || '—' }}</b></div>
            <div class="dp-row"><span>Cashier</span><b>{{ activeOpenEntry?.user || state.cashier.name }}</b></div>
            <div class="dp-row"><span>Started At</span><span style="color: var(--text-muted)">{{ activeOpenEntry?.start || 'Not opened' }}</span></div>
            <div class="dp-row"><span>Opening Float</span><b style="font-family: var(--font-mono)">{{ c }}{{ (activeOpenEntry?.amount ?? state.openingCash ?? 0).toFixed(2) }}</b></div>
            <div class="dp-row"><span>Cash Sales Today</span><b style="font-family: var(--font-mono)">{{ c }}{{ (payBreakdown.Cash || 0).toFixed(2) }}</b></div>
            <button class="btn btn-secondary" style="margin-top: auto" @click="state.activePage = 'pos'">
              <i class="ti ti-shopping-cart"></i> Go to POS Terminal
            </button>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700"><i class="ti ti-history"></i> Recent Opening Entries</span>
          <span class="badge badge-info">{{ state.openingEntries.length }}</span>
        </div>
        <div style="overflow-x: auto">
          <table class="data-table">
            <thead>
              <tr>
                <th>Entry ID</th>
                <th>POS Profile</th>
                <th>Cashier</th>
                <th>Start Time</th>
                <th style="text-align: right">Opening Cash</th>
                <th style="text-align: right">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="op in visibleOpeningEntries" :key="op.id">
                <td style="font-family: var(--font-mono); font-size: 12.5px; font-weight: 600; color: var(--accent); white-space: nowrap">{{ op.id }}</td>
                <td style="font-weight: 500; white-space: nowrap">{{ op.profile }}</td>
                <td style="white-space: nowrap">{{ op.user || '—' }}</td>
                <td style="color: var(--text-muted); font-size: 12px; white-space: nowrap">{{ op.start || '—' }}</td>
                <td style="font-family: var(--font-mono); font-weight: 600; text-align: right; white-space: nowrap">{{ c }}{{ op.amount.toFixed(2) }}</td>
                <td style="text-align: right"><span class="badge" :class="op.status === 'Open' ? 'badge-ok' : 'badge-info'">{{ op.status }}</span></td>
              </tr>
              <tr v-if="!state.openingEntries.length">
                <td colspan="6" style="text-align: center; color: var(--text-muted); padding: 24px">No opening entries yet</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
      <PagerBar v-model="openingPage" :total="state.openingEntries.length" :page-size="5" />
    </template>

    <!-- POS CLOSING ENTRY -->
    <template v-else>
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">POS Closing Entry</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">Reconcile shift totals and count cash denominations</div>
      </div>
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 16px; align-items: stretch">
        <div class="card" style="display: flex; flex-direction: column">
          <div class="card-head">
            <span style="font-weight: 700">Shift Summary</span>
            <span class="badge" :class="state.sessionOpen ? 'badge-ok' : 'badge-danger'">
              {{ state.sessionOpen ? 'Open' : 'Closed' }}
            </span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 8px; flex: 1">
            <div class="dp-row"><span>Opening Cash</span><span style="font-family: var(--font-mono)">{{ c }}{{ state.openingCash.toFixed(2) }}</span></div>
            <div class="dp-row"><span>Cash Sales</span><span style="font-family: var(--font-mono)">{{ c }}{{ (payBreakdown.Cash || 0).toFixed(2) }}</span></div>
            <div class="dp-row"><span>Card Sales</span><span style="font-family: var(--font-mono)">{{ c }}{{ (payBreakdown.Card || 0).toFixed(2) }}</span></div>
            <div class="dp-row"><span>UPI Sales</span><span style="font-family: var(--font-mono)">{{ c }}{{ (payBreakdown.UPI || 0).toFixed(2) }}</span></div>
            <div v-if="payBreakdown.Credit !== undefined" class="dp-row"><span>Credit Sales</span><span style="font-family: var(--font-mono)">{{ c }}{{ (payBreakdown.Credit || 0).toFixed(2) }}</span></div>
            <div class="sum-total" style="font-size: 15px">
              <span>Expected Cash in Drawer</span>
              <span style="font-family: var(--font-mono)">{{ c }}{{ expectedCash.toFixed(2) }}</span>
            </div>
            <div class="dp-row" style="font-weight: 600">
              <span>Counted Cash</span>
              <span style="font-family: var(--font-mono); color: var(--accent)">{{ c }}{{ countedCash.toFixed(2) }}</span>
            </div>
            <div class="dp-row" style="font-weight: 700">
              <span>Variance</span>
              <span style="font-family: var(--font-mono)" :style="{ color: variance === 0 ? 'var(--success)' : 'var(--warning)' }">
                {{ variance >= 0 ? '+' : '' }}{{ c }}{{ variance.toFixed(2) }}
              </span>
            </div>
            <button class="btn btn-primary" style="margin-top: auto" :disabled="!state.sessionOpen" @click="submitClosing">
              <i class="ti ti-lock"></i> {{ state.sessionOpen ? 'Submit POS Closing Entry' : 'No Open Shift' }}
            </button>
          </div>
        </div>

        <div class="card" style="display: flex; flex-direction: column">
          <div class="card-head">
            <span style="font-weight: 700">Cash Denomination Counter</span>
            <button class="btn btn-secondary btn-sm" @click="resetDenoms">Reset</button>
          </div>
          <div class="card-body" style="flex: 1; display: flex; flex-direction: column; justify-content: space-between; gap: 12px">
            <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px">
              <div v-for="d in denoms" :key="d.value" class="denom-box" style="padding: 8px 12px">
                <span style="font-family: var(--font-mono); font-weight: 700">{{ c }}{{ d.value }}</span>
                <input
                  v-model.number="d.count"
                  type="number"
                  min="0"
                  class="form-control"
                  style="width: 84px; padding: 5px 8px; text-align: right; font-family: var(--font-mono)"
                />
              </div>
            </div>
            <div class="dp-card" style="margin: 0">
              <div class="dp-row" style="font-weight: 700">
                <span>Total Counted</span>
                <span style="font-family: var(--font-mono); color: var(--accent)">{{ c }}{{ countedCash.toFixed(2) }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700"><i class="ti ti-history"></i> Recent Closing Entries</span>
          <span class="badge badge-info">{{ state.closingEntries.length }}</span>
        </div>
        <div style="overflow-x: auto">
          <table class="data-table">
            <thead>
              <tr>
                <th>Closing ID</th>
                <th>POS Profile</th>
                <th>Cashier</th>
                <th>Closed At</th>
                <th style="text-align: right">Grand Total</th>
                <th style="text-align: right">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="ce in visibleClosingEntries" :key="ce.id">
                <td style="font-family: var(--font-mono); font-size: 12.5px; font-weight: 600; color: var(--accent); white-space: nowrap">
                  {{ ce.id }}
                </td>
                <td style="font-weight: 500; white-space: nowrap">{{ ce.profile }}</td>
                <td style="white-space: nowrap">{{ ce.user }}</td>
                <td style="color: var(--text-muted); font-size: 12px; white-space: nowrap">{{ ce.end }}</td>
                <td style="font-family: var(--font-mono); font-weight: 600; text-align: right; white-space: nowrap">
                  {{ c }}{{ ce.grand_total.toFixed(2) }}
                </td>
                <td style="text-align: right">
                  <span class="badge" :class="ce.status === 'Submitted' ? 'badge-ok' : 'badge-info'">{{ ce.status }}</span>
                </td>
              </tr>
              <tr v-if="!state.closingEntries.length">
                <td colspan="6" style="text-align: center; color: var(--text-muted); padding: 24px">
                  No closing entries recorded yet
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-if="canLoadMoreClosing" style="padding: 12px; text-align: center; border-top: 1px solid var(--border)">
          <button class="btn btn-secondary btn-sm" :disabled="loadingMoreClosing" @click="loadMoreClosing">
            <i class="ti ti-chevrons-down"></i> {{ loadingMoreClosing ? 'Loading...' : 'Load More Closing Entries' }}
          </button>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import PagerBar from './PagerBar.vue'
import { ref, reactive, computed } from 'vue'
import { usePosStore } from '../stores/posStore'

defineProps({ mode: { type: String, default: 'daily' } })

const { state, todaySales, paidTxCount, createOpeningEntryInErp, createClosingEntryInErp, loadMoreShiftEntries, toast } = usePosStore()
const c = computed(() => state.settings.currency)
const selectedProfile = ref(state.profiles[0]?.name || '')
const activeOpenEntry = computed(() => state.openingEntries.find((e) => e.status === 'Open'))

const openingVisibleCount = ref(5)
const closingVisibleCount = ref(5)
const hasMoreOpeningServer = ref(true)
const hasMoreClosingServer = ref(true)
const loadingMoreOpening = ref(false)
const loadingMoreClosing = ref(false)

const openingPage = ref(1)
const visibleOpeningEntries = computed(() => {
  const start = (openingPage.value - 1) * 5
  return state.openingEntries.slice(start, start + 5)
})
const visibleClosingEntries = computed(() => state.closingEntries.slice(0, closingVisibleCount.value))
const canLoadMoreOpening = computed(
  () => openingVisibleCount.value < state.openingEntries.length || (hasMoreOpeningServer.value && state.openingEntries.length >= 20)
)
const canLoadMoreClosing = computed(
  () => closingVisibleCount.value < state.closingEntries.length || (hasMoreClosingServer.value && state.closingEntries.length >= 20)
)

async function loadMoreOpening() {
  if (openingVisibleCount.value + 10 <= state.openingEntries.length) {
    openingVisibleCount.value += 10
    return
  }
  loadingMoreOpening.value = true
  try {
    hasMoreOpeningServer.value = await loadMoreShiftEntries('opening', 20)
  } finally {
    openingVisibleCount.value += 10
    loadingMoreOpening.value = false
  }
}

async function loadMoreClosing() {
  if (closingVisibleCount.value + 10 <= state.closingEntries.length) {
    closingVisibleCount.value += 10
    return
  }
  loadingMoreClosing.value = true
  try {
    hasMoreClosingServer.value = await loadMoreShiftEntries('closing', 20)
  } finally {
    closingVisibleCount.value += 10
    loadingMoreClosing.value = false
  }
}

async function submitOpening() {
  const profile = selectedProfile.value || state.profiles[0]?.name || ''
  try {
    const entry = await createOpeningEntryInErp(profile, state.openingCash)
    if (entry?.already_open) {
      toast(`${entry.profile} is already open (${entry.id})`, 'info')
    } else {
      if (entry) state.openingEntries.unshift(entry)
      toast(`POS Opening Entry ${entry?.id || ''} submitted`, 'ok')
    }
    state.sessionOpen = true
  } catch (e) {
    toast(`Failed to open shift: ${e.message}`, 'err')
  }
}

const todayStr = () => new Date().toISOString().slice(0, 10)

function exportGstCsv() {
  const rate = Number(state.settings.taxRate || 18)
  const half = rate / 2
  const rows = [['Invoice', 'Date', 'Customer', 'Taxable Value', `CGST (${half}%)`, `SGST (${half}%)`, 'Total Tax', 'Grand Total']]
  for (const inv of todayPaidOrders.value) {
    const tot = orderTotal(inv)
    const taxable = tot / (1 + rate / 100)
    const tax = tot - taxable
    rows.push([
      inv.id,
      inv.date || todayStr(),
      inv.cust,
      taxable.toFixed(2),
      (tax / 2).toFixed(2),
      (tax / 2).toFixed(2),
      tax.toFixed(2),
      tot.toFixed(2),
    ])
  }
  const csv = rows.map((r) => r.map((v) => `"${v}"`).join(',')).join('\n')
  const a = document.createElement('a')
  a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }))
  a.download = 'velopos-gst-summary.csv'
  a.click()
  toast('Exported GST Summary CSV', 'ok')
}

function orderTotal(o) {
  if (o.total != null) return Number(o.total)
  return o.items.reduce((s, i) => s + i.price * (1 - (i.discountPct || 0) / 100) * i.qty, 0) * (1 + state.settings.taxRate / 100)
}

const todayPaidOrders = computed(() => {
  const today = todayStr()
  return state.orders.filter((o) => o.status === 'Paid' && (!o.date || o.date === today))
})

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
const netSalesExclTax = computed(() => todaySales.value / (1 + state.settings.taxRate / 100))
const taxCollected = computed(() => todaySales.value - netSalesExclTax.value)
const returnsTotal = computed(() => {
  const today = todayStr()
  return state.orders
    .filter((o) => o.status === 'Return' && (!o.date || o.date === today))
    .reduce((s, o) => s + orderTotal(o), 0)
})

const denoms = reactive([
  { value: 500, count: 0 },
  { value: 200, count: 0 },
  { value: 100, count: 0 },
  { value: 50, count: 0 },
  { value: 20, count: 0 },
  { value: 10, count: 0 },
  { value: 5, count: 0 },
  { value: 1, count: 0 },
])

const countedCash = computed(() => denoms.reduce((s, d) => s + d.value * (Number(d.count) || 0), 0))
const expectedCash = computed(() => state.openingCash + payBreakdown.value.Cash)
const variance = computed(() => countedCash.value - expectedCash.value)

function resetDenoms() {
  denoms.forEach((d) => (d.count = 0))
}

async function submitClosing() {
  try {
    const res = await createClosingEntryInErp(countedCash.value)
    state.sessionOpen = false
    state.openingEntries.forEach((op) => {
      if (op.status === 'Open') op.status = 'Closed'
    })
    if (res?.entry) state.closingEntries.unshift(res.entry)
    toast(`POS Closing Entry ${res?.closing_entry || ''} submitted (Counted: ${c.value}${countedCash.value.toFixed(2)})`, 'ok')
  } catch (e) {
    toast(`Closing failed: ${e.message}`, 'err')
  }
}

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

function exportReportCsv() {
  const rows = [['Item', 'Qty Sold', 'Revenue']]
  for (const it of topItems.value) rows.push([it.name, it.qty, it.rev.toFixed(2)])
  const csv = rows.map((r) => r.join(',')).join('\n')
  const a = document.createElement('a')
  a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }))
  a.download = 'velopos-sales-report.csv'
  a.click()
  toast('Report CSV exported', 'ok')
}

const advancedStats = computed(() => {
  let revenue = 0
  let cogs = 0
  let units = 0
  const cashiers = {}
  const categories = {}
  const customerCounts = {}

  for (const inv of todayPaidOrders.value) {
    const cashier = inv.cashier || state.cashier.name || 'Cashier'
    const invoiceTotal = orderTotal(inv)
    if (!cashiers[cashier]) cashiers[cashier] = { name: cashier, count: 0, sales: 0 }
    cashiers[cashier].count += 1
    cashiers[cashier].sales += invoiceTotal
    customerCounts[inv.cust] = (customerCounts[inv.cust] || 0) + 1

    for (const item of inv.items || []) {
      const product = state.products.find((p) => p.item_code === item.item_code || p.name === item.name)
      const lineRevenue = Number(item.price || 0) * (1 - Number(item.discountPct || 0) / 100) * Number(item.qty || 1)
      const unitCost = product?.cost ? Number(product.cost) : Number(item.price || 0) * 0.7
      revenue += lineRevenue
      cogs += unitCost * Number(item.qty || 1)
      units += Number(item.qty || 1)
      const category = product?.cat || 'General'
      categories[category] = (categories[category] || 0) + lineRevenue
    }
  }

  const profit = Math.max(0, revenue - cogs)
  const margin = revenue > 0 ? (profit / revenue) * 100 : 0
  const repeatBuyers = state.customers.filter((c) => (c.orders || 0) >= 2).length
  const repeatRate = state.customers.length ? Math.round((repeatBuyers / state.customers.length) * 100) : 0

  return {
    revenue,
    cogs,
    profit,
    margin,
    repeatRate,
    cashiers: Object.values(cashiers).sort((a, b) => b.sales - a.sales),
    categories: Object.entries(categories).map(([name, value]) => ({ name, value, pct: revenue > 0 ? Math.round((value / revenue) * 100) : 0 })).sort((a, b) => b.value - a.value),
  }
})
</script>
