<template>
  <div class="content" style="display: flex; flex-direction: column; gap: 16px">
    <div style="display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap">
      <div>
        <div style="font-size: 18px; font-weight: 700">Suppliers &amp; Purchase Management</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">
          Suppliers, purchase orders, goods received and purchase history
        </div>
      </div>
      <button class="btn btn-secondary btn-sm" @click="exportHistory">
        <i class="ti ti-download"></i> Export Purchase CSV
      </button>
    </div>

    <div class="kpi-strip">
      <div class="kpi-card">
        <div><div class="kpi-lbl">Suppliers</div><div class="kpi-val">{{ state.suppliers.length }}</div></div>
        <div class="kpi-icon"><i class="ti ti-truck"></i></div>
      </div>
      <div class="kpi-card">
        <div><div class="kpi-lbl">Pending POs</div><div class="kpi-val">{{ pendingCount }}</div></div>
        <div class="kpi-icon" style="background: var(--warning-soft); color: var(--warning)"><i class="ti ti-clipboard-list"></i></div>
      </div>
      <div class="kpi-card">
        <div><div class="kpi-lbl">Received Purchase Value</div><div class="kpi-val">{{ cur }}{{ totalSpent.toLocaleString('en-IN') }}</div></div>
        <div class="kpi-icon" style="background: var(--success-soft); color: var(--success)"><i class="ti ti-package-import"></i></div>
      </div>
    </div>

    <div class="status-tabs">
      <button class="stab" :class="{ active: tab === 'pos' }" @click="tab = 'pos'">Purchase Orders &amp; GRN</button>
      <button class="stab" :class="{ active: tab === 'suppliers' }" @click="tab = 'suppliers'">Suppliers ({{ state.suppliers.length }})</button>
      <button class="stab" :class="{ active: tab === 'history' }" @click="tab = 'history'">Purchase History</button>
    </div>

    <template v-if="tab === 'pos'">
      <div class="card">
        <div class="card-head"><span style="font-weight: 700">Create Purchase Order</span><span class="badge badge-info">Links to Stock &amp; Batch</span></div>
        <div class="card-body" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(145px, 1fr)); gap: 10px; align-items: end">
          <div><label class="form-label">Supplier</label><select v-model="po.supplier" class="form-control"><option value="">-- Select --</option><option v-for="s in state.suppliers" :key="s.id" :value="s.name">{{ s.name }}</option></select></div>
          <div><label class="form-label">Item</label><select v-model="po.item_code" class="form-control" @change="pickItem"><option value="">-- Select --</option><option v-for="p in state.products" :key="p.item_code" :value="p.item_code">{{ p.name }}</option></select></div>
          <div><label class="form-label">Qty</label><input v-model.number="po.qty" type="number" min="1" class="form-control" /></div>
          <div><label class="form-label">Unit Cost ({{ cur }})</label><input v-model.number="po.unit_cost" type="number" min="1" class="form-control" /></div>
          <div><label class="form-label">Batch ID</label><input v-model="po.batch_id" class="form-control" placeholder="BCH-2026-99" /></div>
          <div><label class="form-label">Expiry Date</label><input v-model="po.expiry_date" type="date" class="form-control" /></div>
          <button class="btn btn-primary" style="min-height: 36px" @click="createPo"><i class="ti ti-plus"></i> Create PO</button>
        </div>
      </div>

      <div class="card">
        <div class="card-head"><span style="font-weight: 700">Purchase Orders &amp; Goods Receipt</span><span class="badge badge-warn">{{ pendingCount }} Pending</span></div>
        <table class="data-table">
          <thead><tr><th>PO #</th><th>Supplier</th><th>Item</th><th>Qty</th><th>Batch / Exp</th><th style="text-align:right">Total</th><th>Status</th><th style="text-align:right">Action</th></tr></thead>
          <tbody>
            <tr v-for="p in pagedPOs" :key="p.id">
              <td style="font-family:var(--font-mono);font-weight:600;color:var(--accent)">{{ p.id }}</td>
              <td>{{ p.supplier }}</td><td style="font-weight:600">{{ p.item_name }}</td><td>{{ p.qty }}</td>
              <td style="font-size:12px;color:var(--text-muted)">{{ p.batch_id ? `${p.batch_id} (${p.expiry_date || '—'})` : '—' }}</td>
              <td style="text-align:right;font-family:var(--font-mono);font-weight:600">{{ cur }}{{ Number(p.total || 0).toLocaleString('en-IN') }}</td>
              <td><span class="badge" :class="p.status === 'Received' ? 'badge-ok' : 'badge-warn'">{{ p.status }}</span></td>
              <td style="text-align:right"><button v-if="p.status !== 'Received'" class="btn btn-success btn-sm" @click="receivePo(p)"><i class="ti ti-check"></i> Receive GRN</button><span v-else style="font-size:11.5px;color:var(--text-muted)">Stock Updated</span></td>
            </tr>
            <tr v-if="!state.purchaseOrders.length"><td colspan="8" style="text-align:center;padding:24px;color:var(--text-muted)">No purchase orders yet</td></tr>
          </tbody>
        </table>
      </div>
      <PagerBar v-model="poPage" :total="state.purchaseOrders.length" :page-size="12" />
    </template>

    <template v-else-if="tab === 'suppliers'">
      <div class="card">
        <div class="card-head"><span style="font-weight:700">Add New Supplier</span></div>
        <div class="card-body" style="display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px;align-items:end">
          <div><label class="form-label">Supplier Name</label><input v-model="supplier.name" class="form-control" placeholder="Supplier name" /></div>
          <div><label class="form-label">Contact Person</label><input v-model="supplier.contact" class="form-control" placeholder="Name" /></div>
          <div><label class="form-label">Phone</label><input v-model="supplier.phone" class="form-control" placeholder="9876543210" /></div>
          <div><label class="form-label">GSTIN</label><input v-model="supplier.gstin" class="form-control" placeholder="33XXXXX..." /></div>
          <button class="btn btn-primary" style="min-height:36px" @click="addSupplier">Add Supplier</button>
        </div>
      </div>
      <div class="card">
        <div class="card-head"><span style="font-weight:700">Supplier Directory</span></div>
        <table class="data-table"><thead><tr><th>Supplier</th><th>Contact</th><th>Phone</th><th>GSTIN</th><th>Terms</th><th>Orders</th></tr></thead><tbody><tr v-for="s in state.suppliers" :key="s.id"><td style="font-weight:600">{{ s.name }}</td><td>{{ s.contact }}</td><td>{{ s.phone }}</td><td style="font-family:var(--font-mono);font-size:12px">{{ s.gstin }}</td><td><span class="badge badge-info">{{ s.terms }}</span></td><td>{{ s.orders || 0 }}</td></tr></tbody></table>
      </div>
    </template>

    <template v-else>
      <div class="card">
        <div class="card-head"><span style="font-weight:700">Purchase History</span></div>
        <table class="data-table"><thead><tr><th>PO #</th><th>Date</th><th>Supplier</th><th>Item</th><th>Qty</th><th style="text-align:right">Amount</th></tr></thead><tbody><tr v-for="p in receivedOrders" :key="p.id"><td style="font-family:var(--font-mono);color:var(--accent);font-weight:600">{{ p.id }}</td><td>{{ p.received_date || p.date }}</td><td>{{ p.supplier }}</td><td style="font-weight:600">{{ p.item_name }}</td><td>{{ p.qty }}</td><td style="text-align:right;font-family:var(--font-mono);font-weight:600">{{ cur }}{{ Number(p.total || 0).toLocaleString('en-IN') }}</td></tr><tr v-if="!receivedOrders.length"><td colspan="6" style="text-align:center;padding:24px;color:var(--text-muted)">No received purchase orders</td></tr></tbody></table>
      </div>
    </template>
  </div>
</template>

<script setup>
import PagerBar from './PagerBar.vue'
import { computed, reactive, ref } from 'vue'
import { usePosStore, saveExtras, createBatchInErp, frappePost } from '../stores/posStore'

const { state, toast } = usePosStore()
const cur = computed(() => state.settings.currency || '₹')
const tab = ref('pos')

function seedPurchasingData() {
  if (!state.suppliers.length) {
    state.suppliers = [
      { id: 'SUP-001', name: 'Kaveri Agro Distributors', contact: 'Ramesh Kumar', phone: '9840112233', gstin: '33AABCK1234F1Z5', terms: 'Net 15', orders: 14 },
      { id: 'SUP-002', name: 'Madurai Spice & Oils Co.', contact: 'Lakshmi Devi', phone: '9789445566', gstin: '33AACCM9988D1Z2', terms: 'COD', orders: 9 },
      { id: 'SUP-003', name: 'Southern Tech Accessories', contact: 'Arjun Vel', phone: '9944778899', gstin: '33AAECS5566G1Z8', terms: 'Net 30', orders: 6 },
    ]
  }
  if (!state.purchaseOrders.length) {
    state.purchaseOrders = [
      { id: 'PO-2026-014', supplier: 'Kaveri Agro Distributors', date: '2026-12-06', item_code: 'PRC-004', item_name: 'Herbal Sandalwood Wellness Kit', qty: 15, unit_cost: 1280, total: 19200, batch_id: 'BCH-WEL-1227', expiry_date: '2027-12-15', status: 'Ordered' },
      { id: 'PO-2026-013', supplier: 'Madurai Spice & Oils Co.', date: '2026-12-03', item_code: 'GRC-002', item_name: 'Organic Cold-Pressed Gingelly Oil 1L', qty: 20, unit_cost: 460, total: 9200, batch_id: 'BCH-OIL-0927', expiry_date: '2027-09-15', status: 'Received' },
    ]
  }
}
seedPurchasingData()

const pendingCount = computed(() => state.purchaseOrders.filter((p) => p.status === 'Ordered').length)
const totalSpent = computed(() => state.purchaseOrders.filter((p) => p.status === 'Received').reduce((a, b) => a + Number(b.total || 0), 0))
const receivedOrders = computed(() => state.purchaseOrders.filter((p) => p.status === 'Received'))

const supplier = reactive({ name: '', contact: '', phone: '', gstin: '', terms: 'Net 15' })
const po = reactive({ supplier: '', item_code: '', qty: 10, unit_cost: 0, batch_id: '', expiry_date: '' })

async function addSupplier() {
  const name = supplier.name.trim()
  const gstin = supplier.gstin.trim()
  if (!name) return toast('Supplier name is required', 'warn')
  if (state.suppliers.some((s) => s.name.toLowerCase() === name.toLowerCase() || (gstin && s.gstin === gstin))) return toast('Duplicate supplier name or GSTIN', 'warn')
  if (state.backendConnected) {
    try {
      const res = await frappePost('velopos.api.create_supplier', { name, phone: supplier.phone.trim(), gstin })
      if (res.message?.supplier) state.suppliers.unshift(res.message.supplier)
      supplier.name = ''; supplier.contact = ''; supplier.phone = ''; supplier.gstin = ''
      toast('Supplier saved to ERPNext', 'ok')
      return
    } catch (e) { return toast(e.message || 'Failed to save supplier', 'err') }
  }
  state.suppliers.unshift({ id: 'SUP-' + Date.now().toString().slice(-4), name, contact: supplier.contact || '—', phone: supplier.phone || '—', gstin: gstin || '—', terms: supplier.terms || 'Net 15', orders: 0 })
  supplier.name = ''; supplier.contact = ''; supplier.phone = ''; supplier.gstin = ''
  saveExtras(); toast('Supplier saved', 'ok')
}

function pickItem() {
  const item = state.products.find((p) => p.item_code === po.item_code)
  if (item) po.unit_cost = Math.round(Number(item.price || 0) * 0.7)
}

async function createPo() {
  if (!po.supplier || !po.item_code) return toast('Select supplier and item', 'warn')
  const item = state.products.find((p) => p.item_code === po.item_code)
  const qty = Math.max(1, Number(po.qty) || 1)
  const unitCost = Math.max(1, Number(po.unit_cost) || Math.round(Number(item?.price || 100) * 0.7))
  if (state.backendConnected) {
    try {
      const res = await frappePost('velopos.api.create_purchase_order', { supplier: po.supplier, item_code: po.item_code, qty, rate: unitCost })
      if (res.message?.po) state.purchaseOrders.unshift(res.message.po)
      po.batch_id = ''; po.expiry_date = ''
      toast('Purchase Order created in ERPNext', 'ok')
      return
    } catch (e) { return toast(e.message || 'Failed to create PO', 'err') }
  }
  state.purchaseOrders.unshift({ id: 'PO-' + Date.now().toString().slice(-6), supplier: po.supplier, date: new Date().toISOString().slice(0, 10), item_code: po.item_code, item_name: item?.name || po.item_code, qty, unit_cost: unitCost, total: qty * unitCost, batch_id: po.batch_id.trim(), expiry_date: po.expiry_date, status: 'Ordered' })
  const supplierRow = state.suppliers.find((s) => s.name === po.supplier); if (supplierRow) supplierRow.orders = (supplierRow.orders || 0) + 1
  po.batch_id = ''; po.expiry_date = ''
  saveExtras(); toast('Purchase Order created', 'ok')
}

async function receivePo(p) {
  if (p.status === 'Received') return
  if (state.backendConnected && p.id && !p.id.startsWith('PO-')) {
    try {
      await frappePost('velopos.api.receive_purchase_order', { po_name: p.id })
    } catch (e) { return toast(e.message || 'Failed to receive GRN in ERPNext', 'err') }
  }
  const item = state.products.find((x) => x.item_code === p.item_code)
  if (item) {
    if (p.batch_id && p.expiry_date) {
      try { await createBatchInErp({ item_code: item.item_code, batch_id: p.batch_id, expiry_date: p.expiry_date, qty: p.qty }) } catch (e) { toast(e.message, 'err'); return }
    } else item.stock = Number(item.stock || 0) + Number(p.qty || 0)
  }
  p.status = 'Received'; p.received_date = new Date().toISOString().slice(0, 10)
  saveExtras(); toast(`GRN completed: +${p.qty} ${p.item_name} added to stock`, 'ok')
}

function exportHistory() {
  const rows = [['PO #','Date','Supplier','Item','Qty','Unit Cost','Total','Batch','Status']]
  for (const p of state.purchaseOrders) rows.push([p.id,p.date,p.supplier,p.item_name,p.qty,p.unit_cost,p.total,p.batch_id || '—',p.status])
  const csv = rows.map((r) => r.map((v) => `"${v}"`).join(',')).join('\n')
  const a = document.createElement('a'); a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' })); a.download = 'velopos-purchase-history.csv'; a.click()
  toast('Exported Purchase History CSV', 'ok')
}
const poPage = ref(1)
const pagedPOs = computed(() => {
  const start = (poPage.value - 1) * 12
  return state.purchaseOrders.slice(start, start + 12)
})
</script>
