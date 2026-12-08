<template>
  <div class="content" style="display: flex; flex-direction: column; gap: 16px">
    <div>
      <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">Returns & Credit Notes</div>
      <div style="font-size: 12.5px; color: var(--text-muted)">Process customer returns and issue credit notes</div>
    </div>

    <div class="kpi-strip">
      <div class="kpi-card">
        <div>
          <div class="kpi-lbl">Returns Recorded</div>
          <div class="kpi-val">{{ returnOrders.length }}</div>
        </div>
        <div class="kpi-icon" style="background: var(--warning-soft); color: var(--warning)">
          <i class="ti ti-arrow-back-up"></i>
        </div>
      </div>
      <div class="kpi-card">
        <div>
          <div class="kpi-lbl">Refunded Amount</div>
          <div class="kpi-val">{{ c }}{{ totalRefunded.toFixed(0) }}</div>
        </div>
        <div class="kpi-icon" style="background: var(--danger-soft); color: var(--danger)">
          <i class="ti ti-currency-rupee"></i>
        </div>
      </div>
      <div class="kpi-card">
        <div>
          <div class="kpi-lbl">Restocked Units</div>
          <div class="kpi-val">{{ restockedUnits }}</div>
        </div>
        <div class="kpi-icon" style="background: var(--success-soft); color: var(--success)">
          <i class="ti ti-package"></i>
        </div>
      </div>
    </div>
    <div class="card">
      <div class="card-head">
        <div style="font-weight: 700; display: flex; align-items: center; gap: 8px">
          <i class="ti ti-arrow-back-up" style="color: var(--accent)"></i>
          Process Return / Credit Note
        </div>
      </div>
      <div class="card-body" style="display: flex; flex-direction: column; gap: 14px">
        <div style="display: flex; gap: 10px; align-items: flex-end; flex-wrap: wrap">
          <div style="flex: 1; min-width: 220px">
            <label class="form-label">Select Paid Invoice</label>
            <select v-model="selectedInvId" class="form-control">
              <option value="">-- Choose an invoice --</option>
              <option v-for="o in paidOrders" :key="o.id" :value="o.id">
                {{ o.id }} · {{ o.cust }} ({{ c }}{{ calcTotal(o).toFixed(2) }})
              </option>
            </select>
          </div>
          <div style="flex: 1; min-width: 200px">
            <label class="form-label">Return Reason</label>
            <select v-model="reason" class="form-control">
              <option>Damaged / Defective</option>
              <option>Wrong Item</option>
              <option>Customer Changed Mind</option>
              <option>Expired Stock</option>
            </select>
          </div>
        </div>

        <div
          v-if="targetOrder"
          class="card"
          style="background: var(--bg-elevated); border-left: 3px solid var(--accent)"
        >
          <div class="card-head" style="background: var(--bg-surface)">
            <span style="font-weight: 600">{{ targetOrder.id }} — {{ targetOrder.cust }}</span>
            <span class="badge badge-paid">{{ targetOrder.pay }}</span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 10px">
            <div
              v-for="(it, idx) in targetOrder.items"
              :key="idx"
              style="display: flex; justify-content: space-between; font-size: 13px; background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px; padding: 9px 12px; font-weight: 500"
            >
              <span>{{ it.name }} × {{ it.qty }}</span>
              <span style="font-family: var(--font-mono)">{{ c }}{{ (it.price * it.qty).toFixed(2) }}</span>
            </div>
            <div
              class="sum-total"
              style="font-size: 15px; background: var(--bg-surface); border: 1px solid var(--border); border-radius: 8px; padding: 10px 12px"
            >
              <span>Refund Amount (incl. GST)</span>
              <span style="color: var(--warning)">{{ c }}{{ calcTotal(targetOrder).toFixed(2) }}</span>
            </div>
            <label style="display: flex; align-items: center; gap: 8px; font-size: 12.5px; font-weight: 600; cursor: pointer">
              <input v-model="toWallet" type="checkbox" />
              Refund directly to Customer Store Credit Wallet
            </label>
            <div style="display: flex; justify-content: flex-end; gap: 8px; margin-top: 6px">
              <button class="btn btn-secondary" @click="selectedInvId = ''">Reset</button>
              <button class="btn btn-primary" @click="submitReturn">
                <i class="ti ti-check"></i> Issue Credit Note
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>

    <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 16px">
      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700"><i class="ti ti-receipt-refund"></i> Refund & Restock Options</span>
          <span class="badge badge-info">ERPNext Credit Note</span>
        </div>
        <div class="card-body" style="display: flex; flex-direction: column; gap: 10px">
          <div class="dp-row"><span>Refund Mode</span><b>Original Payment / Cash</b></div>
          <div class="dp-row"><span>Update Stock (Restock)</span><span class="badge badge-ok">Enabled</span></div>
          <div class="dp-row"><span>Authorized Role</span><span class="badge badge-info">{{ state.posRole }}</span></div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700"><i class="ti ti-info-circle"></i> Return Policy</span>
          <span class="badge badge-ok">Active</span>
        </div>
        <div class="card-body" style="display: flex; flex-direction: column; gap: 8px; font-size: 12.5px; color: var(--text-muted)">
          <div>• Full or partial returns create a linked Credit Note against the original POS Invoice.</div>
          <div>• Items returned through POS are automatically restocked in ERPNext.</div>
          <div>• Only Store Manager, Administrator, or CEO can issue refunds.</div>
        </div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <span style="font-weight: 700">Recent Returns & Credit Notes</span>
        <span class="badge badge-info">{{ returnOrders.length }} Records</span>
      </div>
      <table class="data-table">
        <thead>
          <tr>
            <th>Invoice #</th>
            <th>Customer</th>
            <th>Time</th>
            <th>Payment</th>
            <th style="text-align: right">Amount</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="ro in pagedReturns" :key="ro.id">
            <td style="font-family: var(--font-mono); font-weight: 600; color: var(--accent)">{{ ro.id }}</td>
            <td style="font-weight: 500">{{ ro.cust }}</td>
            <td style="color: var(--text-muted)">{{ ro.time }}</td>
            <td>{{ ro.pay }}</td>
            <td style="text-align: right; font-family: var(--font-mono); font-weight: 600">-{{ c }}{{ calcTotal(ro).toFixed(2) }}</td>
            <td><span class="badge badge-danger">Returned</span></td>
          </tr>
          <tr v-if="!returnOrders.length">
            <td colspan="6" style="text-align: center; padding: 24px; color: var(--text-muted)">
              No returns recorded yet
            </td>
          </tr>
        </tbody>
      </table>
    </div>
    <PagerBar v-model="retPage" :total="returnOrders.length" :page-size="12" />
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import PagerBar from './PagerBar.vue'
import { usePosStore, creditWallet } from '../stores/posStore'

const retPage = ref(1)
const pagedReturns = computed(() => {
  const start = (retPage.value - 1) * 12
  return returnOrders.value.slice(start, start + 12)
})

const { state, toast, returnInvoiceInErp } = usePosStore()
const c = computed(() => state.settings.currency)
const selectedInvId = ref('')
const reason = ref('Damaged / Defective')
const toWallet = ref(false)

const paidOrders = computed(() => state.orders.filter((o) => o.status === 'Paid'))
const returnOrders = computed(() => state.orders.filter((o) => o.status === 'Return'))
const totalRefunded = computed(() => returnOrders.value.reduce((s, o) => s + calcTotal(o), 0))
const restockedUnits = computed(() =>
  returnOrders.value.reduce((s, o) => s + o.items.reduce((q, i) => q + i.qty, 0), 0)
)
const targetOrder = computed(() => state.orders.find((o) => o.id === selectedInvId.value) || null)

function calcTotal(o) {
  const sub = o.items.reduce((s, i) => s + i.price * i.qty, 0)
  return sub * (1 + state.settings.taxRate / 100)
}

async function submitReturn() {
  if (!targetOrder.value) return
  const limitDays = Number(state.settings.returnDaysLimit || 0)
  if (limitDays > 0 && targetOrder.value.date) {
    const diffDays = Math.floor((Date.now() - new Date(targetOrder.value.date).getTime()) / 86400000)
    if (diffDays > limitDays) {
      toast(`Return period expired (${limitDays}-day limit)`, 'warn')
      return
    }
  }
  try {
    await returnInvoiceInErp(targetOrder.value.id, reason.value)
    targetOrder.value.status = 'Return'
    const refundAmt = calcTotal(targetOrder.value)
    if (toWallet.value) {
      creditWallet(targetOrder.value.cust, refundAmt)
      toast(`Credited ${c.value}${refundAmt.toFixed(2)} to ${targetOrder.value.cust}'s Store Credit Wallet`, 'ok')
    } else {
      toast(`Credit Note issued in ERPNext for ${targetOrder.value.id} (${reason.value})`, 'ok')
    }
    selectedInvId.value = ''
  } catch (e) {
    toast(`Credit Note failed: ${e.message}`, 'err')
  }
}
</script>
