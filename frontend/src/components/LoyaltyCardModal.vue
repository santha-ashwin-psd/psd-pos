<template>
  <div
    v-if="state.loyaltyModalOpen"
    id="vp-loyalty-modal"
    class="open"
    aria-hidden="false"
    @click.self="closeModal"
  >
    <div class="vp-dialog" role="dialog" aria-modal="true" aria-labelledby="vp-loyalty-title">
      <div class="vp-head">
        <div>
          <div id="vp-loyalty-title" style="font-size: 16px; font-weight: 700">Loyalty Membership</div>
          <div class="vp-muted">Issue cards, scan QR/barcodes and attach cards to ERPNext customers</div>
        </div>
        <button type="button" class="icon-btn" aria-label="Close" @click="closeModal">
          <i class="ti ti-x"></i>
        </button>
      </div>

      <div class="vp-body">
        <div class="vp-grid vp-no-print">
          <div>
            <label for="vp-card-search">Find customer</label>
            <input
              id="vp-card-search"
              ref="searchInputEl"
              v-model="searchQuery"
              placeholder="Customer name, mobile, or card number"
              @keyup.enter="searchCustomers"
            />
          </div>
          <div>
            <label for="vp-card-member">Membership level</label>
            <select id="vp-card-member" v-model="membershipLevel">
              <option>Regular</option>
              <option>Silver</option>
              <option>Gold</option>
              <option>Platinum</option>
            </select>
          </div>
        </div>

        <div class="vp-actions vp-no-print">
          <button type="button" class="btn btn-secondary" @click="searchCustomers">
            <i class="ti ti-search"></i> Search customers
          </button>
          <button type="button" class="btn btn-secondary" @click="startCamera">
            <i class="ti ti-scan"></i> Scan card
          </button>
          <button type="button" class="btn btn-secondary" :disabled="!scanning" @click="stopCamera">
            <i class="ti ti-camera-off"></i> Stop camera
          </button>
        </div>

        <div v-if="scanning" class="vp-result vp-no-print">
          <div style="font-weight: 600; margin-bottom: 8px">Camera scanner</div>
          <video ref="videoEl" autoplay playsinline muted></video>
          <div class="vp-muted" style="margin-top: 6px">
            Point the camera at the customer's QR code or supported barcode. Camera access requires HTTPS or localhost.
          </div>
        </div>

        <div v-if="searched && !matches.length" class="vp-result">
          No matching customers found. Check the name, mobile number or card number.
        </div>

        <div v-if="matches.length" class="vp-result">
          <div style="font-weight: 700; margin-bottom: 8px">Select customer ({{ matches.length }})</div>
          <button
            v-for="cu in matches"
            :key="cu.name"
            type="button"
            class="btn btn-secondary"
            style="display: flex; width: 100%; justify-content: space-between; margin: 5px 0; text-align: left"
            @click="selectCustomer(cu)"
          >
            <span>
              {{ cu.customer_name || cu.name }}
              <small style="display: block; opacity: 0.7">{{ cu.mobile_no || '' }}</small>
            </span>
            <small>{{ cu.custom_loyalty_card_no || 'No card' }}</small>
          </button>
        </div>

        <div v-if="selected" class="vp-result">
          <div style="font-weight: 700">{{ selected.customer_name || selected.name }}</div>
          <div class="vp-muted">{{ selected.mobile_no || 'No mobile number' }} · {{ selected.customer_group || '' }}</div>
          <div style="margin-top: 7px">
            Card: <b>{{ selected.custom_loyalty_card_no || 'Not issued' }}</b>
          </div>
          <div>
            Membership: <b>{{ selected.custom_membership_type || 'Regular' }}</b> · Status:
            <b>{{ selected.custom_card_status || 'Not issued' }}</b>
          </div>
        </div>

        <div v-if="selected?.custom_loyalty_card_no" id="vp-card-print-area">
          <div class="vp-card" :class="`tier-${(selected.custom_membership_type || 'Regular').toLowerCase()}`">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 12px">
              <div>
                <small>VELOPOS · MEMBERSHIP</small>
                <div style="font-size: 17px; font-weight: 700; margin-top: 5px">
                  {{ (selected.custom_membership_type || 'Regular').toUpperCase() }} MEMBER
                </div>
              </div>
              <div
                ref="qrEl"
                style="background: #fff; padding: 6px; border-radius: 6px; min-width: 92px; min-height: 92px; color: #111; font-size: 11px"
              ></div>
            </div>
            <div>
              <strong>{{ selected.custom_loyalty_card_no }}</strong>
              <div style="font-size: 13px; margin-top: 4px">{{ selected.customer_name || selected.name }}</div>
              <small>{{ (selected.custom_card_status || 'Active').toUpperCase() }} MEMBER</small>
            </div>
          </div>
        </div>

        <div class="vp-actions vp-no-print">
          <button type="button" class="btn btn-primary" :disabled="!selected" @click="issueCard">
            <i class="ti ti-credit-card"></i> Issue / Update card
          </button>
          <button
            type="button"
            class="btn btn-secondary"
            :disabled="!selected?.custom_loyalty_card_no"
            @click="printCard"
          >
            <i class="ti ti-printer"></i> Print card
          </button>
          <button type="button" class="btn btn-success" :disabled="!selected" @click="useInPos">
            <i class="ti ti-shopping-cart"></i> Select in POS
          </button>
        </div>

        <div class="vp-muted">
          Customer card number is stored on the ERPNext Customer record. Loyalty points remain managed by the existing ERPNext Loyalty Program.
        </div>
        <div v-if="statusMsg" class="vp-muted" role="status" :style="{ color: statusErr ? 'var(--danger)' : '' }">
          {{ statusMsg }}
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick, onBeforeUnmount } from 'vue'
import { usePosStore } from '../stores/posStore'

const { state, toast } = usePosStore()

const searchQuery = ref('')
const membershipLevel = ref('Regular')
const matches = ref([])
const searched = ref(false)
const selected = ref(null)
const scanning = ref(false)
const statusMsg = ref('')
const statusErr = ref(false)

const searchInputEl = ref(null)
const videoEl = ref(null)
const qrEl = ref(null)

let stream = null
let scanTimer = null

const CARD_FIELDS = JSON.stringify([
  'name',
  'customer_name',
  'mobile_no',
  'customer_group',
  'custom_loyalty_card_no',
  'custom_membership_type',
  'custom_card_status',
])

function setStatus(text, isErr = false) {
  statusMsg.value = text
  statusErr.value = isErr
}

function getCsrf() {
  return window.csrf_token || document.querySelector('meta[name="csrf-token"]')?.content || ''
}

async function erpApi(path, opts = {}) {
  const res = await fetch(path, {
    credentials: 'same-origin',
    ...opts,
    headers: {
      Accept: 'application/json',
      'Content-Type': 'application/json',
      'X-Frappe-CSRF-Token': getCsrf(),
      ...(opts.headers || {}),
    },
  })
  const data = await res.json().catch(() => ({}))
  if (!res.ok) {
    throw new Error(data.exception || data.message || data._server_messages || `HTTP ${res.status}`)
  }
  return data.data ?? data.message ?? data
}

function openModal(autoScan = false) {
  state.loyaltyModalOpen = true
  nextTick(() => {
    searchInputEl.value?.focus()
    if (autoScan) startCamera()
  })
}

function closeModal() {
  stopCamera()
  state.loyaltyModalOpen = false
  state.loyaltyAutoScan = false
}

watch(
  () => state.loyaltyModalOpen,
  (isOpen) => {
    if (isOpen) {
      nextTick(() => {
        searchInputEl.value?.focus()
        if (state.loyaltyAutoScan) {
          state.loyaltyAutoScan = false
          startCamera()
        }
      })
    } else {
      stopCamera()
    }
  }
)

async function searchCustomers() {
  const q = searchQuery.value.trim()
  if (!q) {
    setStatus('Enter a customer name, mobile number or card number.', true)
    return
  }
  searched.value = true
  setStatus('Searching ERPNext customers…')
  if (!state.backendConnected) {
    const ql = q.toLowerCase()
    matches.value = state.customers
      .filter(
        (c) =>
          (c.name || '').toLowerCase().includes(ql) ||
          (c.phone || '').includes(q) ||
          (c.custom_loyalty_card_no || '').toLowerCase() === ql
      )
      .map((c) => ({
        name: c.customer_id || c.name,
        customer_name: c.name,
        mobile_no: c.phone === '—' ? '' : c.phone,
        customer_group: c.group,
        custom_loyalty_card_no: c.custom_loyalty_card_no || '',
        custom_membership_type: c.custom_membership_type || 'Regular',
        custom_card_status: c.custom_card_status || '',
      }))
    setStatus(`${matches.value.length} customer(s) found. Select one to continue.`)
    return
  }
  try {
    const queries = [
      [['Customer', 'customer_name', 'like', `%${q}%`]],
      [['Customer', 'mobile_no', 'like', `%${q}%`]],
      [['Customer', 'custom_loyalty_card_no', '=', q]],
    ]
    const all = (
      await Promise.all(
        queries.map((f) =>
          erpApi(
            `/api/resource/Customer?${new URLSearchParams({
              fields: CARD_FIELDS,
              filters: JSON.stringify(f),
              limit_page_length: '50',
            })}`
          ).catch(() => [])
        )
      )
    ).flat()
    matches.value = [...new Map(all.map((c) => [c.name, c])).values()]
    setStatus(`${matches.value.length} customer(s) found. Select one to continue.`)
  } catch (e) {
    setStatus(`Customer search failed: ${e.message}`, true)
  }
}

function ensureQrLibrary() {
  return new Promise((resolve, reject) => {
    if (window.QRCode) {
      resolve()
      return
    }
    const s = document.createElement('script')
    s.src = 'https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js'
    s.onload = () => (window.QRCode ? resolve() : reject(new Error('QR library unavailable')))
    s.onerror = () => reject(new Error('Could not load QR generator. Check internet access.'))
    document.head.appendChild(s)
  })
}

async function renderQr(cardNo) {
  if (!cardNo) return
  await nextTick()
  if (!qrEl.value) return
  qrEl.value.innerHTML = ''
  try {
    await ensureQrLibrary()
    new window.QRCode(qrEl.value, {
      text: cardNo,
      width: 92,
      height: 92,
      correctLevel: window.QRCode.CorrectLevel.M,
    })
  } catch {
    qrEl.value.textContent = cardNo
  }
}

function selectCustomer(c) {
  selected.value = c
  if (c.custom_membership_type) membershipLevel.value = c.custom_membership_type
  if (c.custom_loyalty_card_no) renderQr(c.custom_loyalty_card_no)
}

function makeCardNo() {
  return `LC-${Date.now().toString().slice(-8)}-${Math.random().toString(36).slice(2, 5).toUpperCase()}`
}

async function issueCard() {
  if (!selected.value) return
  const card = selected.value.custom_loyalty_card_no || makeCardNo()
  const level = membershipLevel.value
  setStatus('Saving loyalty card to ERPNext…')
  try {
    if (state.backendConnected) {
      await erpApi(`/api/resource/Customer/${encodeURIComponent(selected.value.name)}`, {
        method: 'PUT',
        body: JSON.stringify({
          custom_loyalty_card_no: card,
          custom_membership_type: level,
          custom_card_status: 'Active',
        }),
      })
    }
    selected.value = {
      ...selected.value,
      custom_loyalty_card_no: card,
      custom_membership_type: level,
      custom_card_status: 'Active',
    }
    const idx = matches.value.findIndex((m) => m.name === selected.value.name)
    if (idx !== -1) matches.value[idx] = selected.value
    const stCust = state.customers.find(
      (c) => (c.customer_id || c.name) === selected.value.name || c.name === selected.value.customer_name
    )
    if (stCust) {
      stCust.custom_loyalty_card_no = card
      stCust.custom_membership_type = level
      stCust.custom_card_status = 'Active'
    }
    await renderQr(card)
    setStatus(`Loyalty card saved successfully to ${selected.value.name}.`)
    toast(`Loyalty card ${card} saved`, 'ok')
  } catch (e) {
    setStatus(
      `Could not save card. Confirm the three Customer custom fields exist and your ERPNext role can edit Customer. ${e.message}`,
      true
    )
  }
}

async function lookupCard(code) {
  const val = String(code || '').trim()
  if (!val) return
  searchQuery.value = val
  setStatus(`Looking up card ${val}…`)
  if (!state.backendConnected) {
    const local = state.customers.find((c) => c.custom_loyalty_card_no === val)
    if (!local) {
      setStatus(`No customer is linked to card ${val}.`, true)
      return
    }
    selectCustomer({
      name: local.customer_id || local.name,
      customer_name: local.name,
      mobile_no: local.phone === '—' ? '' : local.phone,
      customer_group: local.group,
      custom_loyalty_card_no: local.custom_loyalty_card_no || '',
      custom_membership_type: local.custom_membership_type || 'Regular',
      custom_card_status: local.custom_card_status || '',
    })
    setStatus(`Card found: ${local.name}`)
    return
  }
  try {
    const list = await erpApi(
      `/api/resource/Customer?${new URLSearchParams({
        fields: CARD_FIELDS,
        filters: JSON.stringify([['Customer', 'custom_loyalty_card_no', '=', val]]),
        limit_page_length: '2',
      })}`
    )
    if (!list.length) {
      setStatus(`No customer is linked to card ${val}.`, true)
      return
    }
    selectCustomer(list[0])
    setStatus(`Card found: ${list[0].customer_name || list[0].name}`)
  } catch (e) {
    setStatus(`Card lookup failed. Check Customer custom fields and permissions. ${e.message}`, true)
  }
}

async function startCamera() {
  if (!('BarcodeDetector' in window)) {
    setStatus(
      'This browser does not support the built-in QR/barcode scanner. Use a USB scanner in the card number search box, or open this page in Chrome.',
      true
    )
    return
  }
  try {
    const supported = await window.BarcodeDetector.getSupportedFormats()
    const formats = ['qr_code', 'code_128', 'code_39', 'ean_13', 'ean_8', 'upc_a', 'upc_e'].filter((f) =>
      supported.includes(f)
    )
    const detector = new window.BarcodeDetector({ formats: formats.length ? formats : ['qr_code'] })
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' } }, audio: false })
    scanning.value = true
    await nextTick()
    if (videoEl.value) videoEl.value.srcObject = stream
    const tick = async () => {
      if (!stream || !videoEl.value) return
      try {
        if (videoEl.value.readyState >= 2) {
          const codes = await detector.detect(videoEl.value)
          if (codes.length && codes[0].rawValue) {
            const val = codes[0].rawValue
            stopCamera()
            await lookupCard(val)
            return
          }
        }
      } catch {}
      scanTimer = setTimeout(tick, 350)
    }
    if (videoEl.value) {
      videoEl.value.onloadedmetadata = () => {
        videoEl.value?.play()
        tick()
      }
    }
    setStatus('Camera started. Hold the QR code inside the camera view.')
  } catch (e) {
    setStatus(`Unable to start camera: ${e.message}. Allow camera permission and use HTTPS or localhost.`, true)
    stopCamera()
  }
}

function stopCamera() {
  if (scanTimer) clearTimeout(scanTimer)
  scanTimer = null
  if (stream) {
    stream.getTracks().forEach((t) => t.stop())
    stream = null
  }
  if (videoEl.value) videoEl.value.srcObject = null
  scanning.value = false
}

function printCard() {
  window.print()
}

function useInPos() {
  if (!selected.value) return
  const match = state.customers.find(
    (c) => (c.customer_id || c.name) === selected.value.name || c.name === selected.value.customer_name
  )
  if (match) {
    state.selectedCustomer = match
  } else {
    const cname = selected.value.customer_name || selected.value.name
    const initials = cname
      .split(' ')
      .map((w) => w[0])
      .join('')
      .toUpperCase()
      .slice(0, 2)
    const added = {
      name: cname,
      customer_id: selected.value.name,
      phone: selected.value.mobile_no || '—',
      group: selected.value.customer_group || 'Retail',
      spent: 0,
      orders: 0,
      loyalty: 0,
      last: '—',
      initials,
    }
    state.customers.unshift(added)
    state.selectedCustomer = added
  }
  closeModal()
  state.activePage = 'pos'
  toast(`Selected ${state.selectedCustomer.name} for POS`, 'ok')
}

onBeforeUnmount(stopCamera)
</script>

<style scoped>
#vp-loyalty-modal {
  position: fixed;
  inset: 0;
  z-index: 90;
  background: rgba(15, 23, 42, 0.52);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 18px;
}
#vp-loyalty-modal .vp-dialog {
  width: min(680px, 100%);
  max-height: 92vh;
  overflow: auto;
  background: var(--bg-surface);
  color: var(--text-primary);
  border: 1px solid var(--border);
  border-radius: 16px;
  box-shadow: 0 24px 70px rgba(0, 0, 0, 0.25);
}
#vp-loyalty-modal .vp-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 17px 20px;
  border-bottom: 1px solid var(--border);
  gap: 12px;
}
#vp-loyalty-modal .vp-body {
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  gap: 14px;
}
#vp-loyalty-modal .vp-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
#vp-loyalty-modal label {
  display: block;
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
  margin-bottom: 5px;
}
#vp-loyalty-modal input,
#vp-loyalty-modal select {
  width: 100%;
  min-height: 40px;
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 8px 10px;
  background: var(--bg-elevated);
  color: var(--text-primary);
}
#vp-loyalty-modal .vp-actions {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  align-items: center;
}
#vp-loyalty-modal .vp-result {
  border: 1px solid var(--border);
  background: var(--bg-elevated);
  border-radius: 12px;
  padding: 14px;
}
#vp-loyalty-modal .vp-card {
  background: linear-gradient(130deg, #172554, #1d4ed8 62%, #0f766e);
  color: #fff;
  border-radius: 14px;
  padding: 18px;
  min-height: 185px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  transition: background 0.25s ease;
}
#vp-loyalty-modal .vp-card.tier-silver {
  background: linear-gradient(130deg, #334155, #64748b 58%, #94a3b8);
}
#vp-loyalty-modal .vp-card.tier-gold {
  background: linear-gradient(130deg, #78350f, #b45309 55%, #eab308);
}
#vp-loyalty-modal .vp-card.tier-platinum {
  background: linear-gradient(130deg, #0f172a, #312e81 55%, #7c3aed);
}
#vp-loyalty-modal .vp-card small {
  opacity: 0.8;
  letter-spacing: 0.08em;
}
#vp-loyalty-modal .vp-card strong {
  font-size: 21px;
  letter-spacing: 0.08em;
}
#vp-loyalty-modal .vp-muted {
  font-size: 12px;
  color: var(--text-muted);
}
#vp-loyalty-modal video {
  width: 100%;
  max-height: 260px;
  background: #000;
  border-radius: 10px;
}
@media (max-width: 560px) {
  #vp-loyalty-modal .vp-grid {
    grid-template-columns: 1fr;
  }
}
@media print {
  #vp-loyalty-modal {
    position: static;
    background: #fff;
    padding: 0;
  }
  #vp-loyalty-modal .vp-dialog {
    box-shadow: none;
    border: 0;
    max-height: none;
  }
  #vp-loyalty-modal .vp-head,
  #vp-loyalty-modal .vp-no-print {
    display: none !important;
  }
  #vp-loyalty-modal .vp-body {
    padding: 0;
  }
  #vp-loyalty-modal .vp-card {
    print-color-adjust: exact;
    -webkit-print-color-adjust: exact;
  }
}
</style>
