<template>
  <div class="content" style="display: flex; flex-direction: column; gap: 14px; max-width: 820px">
    <div>
      <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">Returns & Credit Notes</div>
      <div style="font-size: 12.5px; color: var(--text-muted)">Process customer returns and issue credit notes</div>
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

        <div v-if="targetOrder" class="card" style="background: var(--bg-elevated)">
          <div class="card-head">
            <span style="font-weight: 600">{{ targetOrder.id }} — {{ targetOrder.cust }}</span>
            <span class="badge badge-paid">{{ targetOrder.pay }}</span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 8px">
            <div
              v-for="(it, idx) in targetOrder.items"
              :key="idx"
              style="display: flex; justify-content: space-between; font-size: 13px"
            >
              <span>{{ it.name }} × {{ it.qty }}</span>
              <span style="font-family: var(--font-mono)">{{ c }}{{ (it.price * it.qty).toFixed(2) }}</span>
            </div>
            <div class="sum-total" style="font-size: 15px">
              <span>Refund Amount (incl. GST)</span>
              <span style="color: var(--warning)">{{ c }}{{ calcTotal(targetOrder).toFixed(2) }}</span>
            </div>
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
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { usePosStore } from '../stores/posStore'

const { state, toast, returnInvoiceInErp } = usePosStore()
const c = computed(() => state.settings.currency)
const selectedInvId = ref('')
const reason = ref('Damaged / Defective')

const paidOrders = computed(() => state.orders.filter((o) => o.status === 'Paid'))
const targetOrder = computed(() => state.orders.find((o) => o.id === selectedInvId.value) || null)

function calcTotal(o) {
  const sub = o.items.reduce((s, i) => s + i.price * i.qty, 0)
  return sub * (1 + state.settings.taxRate / 100)
}

async function submitReturn() {
  if (!targetOrder.value) return
  try {
    await returnInvoiceInErp(targetOrder.value.id, reason.value)
    targetOrder.value.status = 'Return'
    toast(`Credit Note issued in ERPNext for ${targetOrder.value.id} (${reason.value})`, 'ok')
    selectedInvId.value = ''
  } catch (e) {
    toast(`Credit Note failed: ${e.message}`, 'err')
  }
}
</script>
