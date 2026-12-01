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
              {{ c }}{{ payBreakdown.Cash.toFixed(0) }} · {{ c }}{{ payBreakdown.Card.toFixed(0) }} · {{ c }}{{ payBreakdown.UPI.toFixed(0) }}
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
    </template>

    <!-- POS OPENING ENTRY -->
    <template v-else-if="mode === 'opening'">
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">POS Opening Entry</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">Start a new POS shift and record opening cash float</div>
      </div>

      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px">
        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">New Opening Shift</span>
            <span class="badge" :class="state.sessionOpen ? 'badge-ok' : 'badge-danger'">
              {{ state.sessionOpen ? 'Session Open' : 'Session Closed' }}
            </span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 12px">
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
            <button class="btn btn-primary" style="margin-top: 4px" @click="submitOpening">
              <i class="ti ti-lock-open"></i> Open POS Shift
            </button>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Recent Opening Entries</span>
            <span class="badge badge-info">{{ state.openingEntries.length }}</span>
          </div>
          <table class="data-table">
            <thead>
              <tr>
                <th>Entry ID</th>
                <th>Profile</th>
                <th>Opening Cash</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="op in state.openingEntries" :key="op.id">
                <td style="font-weight: 600; color: var(--accent)">{{ op.id }}</td>
                <td>{{ op.profile }}</td>
                <td style="font-weight: 600">{{ c }}{{ op.amount.toFixed(2) }}</td>
                <td><span class="badge" :class="op.status === 'Open' ? 'badge-ok' : 'badge-info'">{{ op.status }}</span></td>
              </tr>
              <tr v-if="!state.openingEntries.length">
                <td colspan="4" style="text-align: center; color: var(--text-muted); padding: 24px">No opening entries yet</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <!-- POS CLOSING ENTRY -->
    <template v-else>
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">POS Closing Entry</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">Reconcile shift totals and count cash denominations</div>
      </div>
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px">
        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Shift Summary</span>
            <span class="badge" :class="state.sessionOpen ? 'badge-ok' : 'badge-danger'">
              {{ state.sessionOpen ? 'Open' : 'Closed' }}
            </span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 8px">
            <div class="dp-row"><span>Opening Cash</span><span>{{ c }}{{ state.openingCash.toFixed(2) }}</span></div>
            <div class="dp-row"><span>Cash Sales</span><span>{{ c }}{{ payBreakdown.Cash.toFixed(2) }}</span></div>
            <div class="dp-row"><span>Card Sales</span><span>{{ c }}{{ payBreakdown.Card.toFixed(2) }}</span></div>
            <div class="dp-row"><span>UPI Sales</span><span>{{ c }}{{ payBreakdown.UPI.toFixed(2) }}</span></div>
            <div class="sum-total" style="font-size: 15px">
              <span>Expected Cash in Drawer</span>
              <span>{{ c }}{{ expectedCash.toFixed(2) }}</span>
            </div>
            <div class="dp-row" style="font-weight: 600">
              <span>Counted Cash</span>
              <span style="color: var(--accent)">{{ c }}{{ countedCash.toFixed(2) }}</span>
            </div>
            <div class="dp-row" style="font-weight: 700">
              <span>Variance</span>
              <span :style="{ color: variance === 0 ? 'var(--success)' : 'var(--warning)' }">
                {{ variance >= 0 ? '+' : '' }}{{ c }}{{ variance.toFixed(2) }}
              </span>
            </div>
            <button class="btn btn-primary" style="margin-top: 8px" @click="submitClosing">
              <i class="ti ti-lock"></i> Submit POS Closing Entry
            </button>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Cash Denomination Counter</span>
            <button class="btn btn-secondary btn-sm" @click="resetDenoms">Reset</button>
          </div>
          <div class="card-body">
            <div class="denom-grid">
              <div v-for="d in denoms" :key="d.value" class="denom-box">
                <span style="font-family: var(--font-mono); font-weight: 700">{{ c }}{{ d.value }}</span>
                <input
                  v-model.number="d.count"
                  type="number"
                  min="0"
                  class="form-control"
                  style="width: 72px; padding: 5px 8px; text-align: right"
                />
              </div>
            </div>
          </div>
        </div>
      </div>
    </template>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { usePosStore } from '../stores/posStore'

defineProps({ mode: { type: String, default: 'daily' } })

const { state, todaySales, paidTxCount, createOpeningEntryInErp, createClosingEntryInErp, toast } = usePosStore()
const c = computed(() => state.settings.currency)
const selectedProfile = ref(state.profiles[0]?.name || '')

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

const payBreakdown = computed(() => {
  const totals = { Cash: 0, Card: 0, UPI: 0 }
  for (const o of state.orders) {
    if (o.status !== 'Paid') continue
    const tot = o.items.reduce((s, i) => s + i.price * i.qty, 0) * (1 + state.settings.taxRate / 100)
    if (totals[o.pay] !== undefined) totals[o.pay] += tot
  }
  return totals
})

const hourlyData = computed(() => {
  const buckets = {}
  for (const o of state.orders) {
    if (o.status !== 'Paid' || !o.time) continue
    const hour = o.time.split(':')[0] + 'h'
    const tot = o.items.reduce((s, i) => s + i.price * i.qty, 0) * (1 + state.settings.taxRate / 100)
    buckets[hour] = (buckets[hour] || 0) + tot
  }
  return Object.entries(buckets).map(([label, val]) => ({ label, val }))
})

const maxHour = computed(() => Math.max(1, ...hourlyData.value.map((b) => b.val)))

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
    toast(`POS Closing Entry ${res?.closing_entry || ''} submitted (Counted: ${c.value}${countedCash.value.toFixed(2)})`, 'ok')
  } catch (e) {
    toast(`Closing failed: ${e.message}`, 'err')
  }
}

const topItems = computed(() => {
  const map = {}
  for (const o of state.orders) {
    if (o.status !== 'Paid') continue
    for (const it of o.items) {
      if (!map[it.name]) map[it.name] = { name: it.name, qty: 0, rev: 0 }
      map[it.name].qty += it.qty
      map[it.name].rev += it.price * it.qty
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
</script>
