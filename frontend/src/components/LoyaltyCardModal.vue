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
          <div id="vp-loyalty-title" style="font-size: 16px; font-weight: 700">Free Loyalty Membership &amp; QR Cards</div>
          <div class="vp-muted">Silver · Gold · Platinum purchase-based upgrades, points, discounts &amp; Offers PDF</div>
        </div>
        <button type="button" class="icon-btn" aria-label="Close" @click="closeModal">
          <i class="ti ti-x"></i>
        </button>
      </div>

      <div class="vp-body">
        <div class="vp-grid vp-no-print">
          <div>
            <label for="vp-card-select">Select existing customer</label>
            <select id="vp-card-select" v-model="selectedCustomerId" @change="onDropdownSelect">
              <option value="">-- Choose a customer ({{ allCustomers.length }}) --</option>
              <option v-for="cu in allCustomers" :key="cu.name" :value="cu.name">
                {{ cu.customer_name || cu.name }}{{ cu.mobile_no ? ` (${cu.mobile_no})` : '' }} · {{ cu.custom_membership_type || 'Silver' }}{{ cu.custom_loyalty_card_no ? ` · ${cu.custom_loyalty_card_no}` : '' }}
              </option>
            </select>
          </div>
          <div>
            <label for="vp-card-member">Membership plan (100% Free)</label>
            <select id="vp-card-member" v-model="membershipLevel">
              <option value="Silver">Silver (FREE · ₹0)</option>
              <option value="Gold">Gold (FREE · ₹10,000+ Spend)</option>
              <option value="Platinum">Platinum (FREE · ₹25,000+ Spend)</option>
            </select>
          </div>
        </div>

        <div class="vp-plan-box vp-no-print" :class="`plan-${membershipLevel.toLowerCase()}`">
          <div class="vp-plan-head">
            <div>
              <div style="font-size: 11.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; color: var(--text-muted)">
                100% Free Membership Plan
              </div>
              <div style="font-size: 15px; font-weight: 700; margin-top: 2px">
                {{ activePlan.name }} · {{ activePlan.subtitle }}
              </div>
            </div>
            <div class="vp-plan-tabs" role="tablist" aria-label="Membership plans">
              <button
                v-for="tier in planTiers"
                :key="tier"
                type="button"
                class="vp-plan-tab"
                :class="{ active: membershipLevel === tier }"
                @click="membershipLevel = tier"
              >
                {{ tier }}
              </button>
            </div>
          </div>
          <div class="vp-plan-metrics">
            <div class="vp-plan-metric">
              <div class="vp-plan-metric-lbl">Fee</div>
              <div class="vp-plan-metric-val" style="color: var(--success)">{{ activePlan.fee }}</div>
            </div>
            <div class="vp-plan-metric">
              <div class="vp-plan-metric-lbl">Unlock Spend</div>
              <div class="vp-plan-metric-val">
                {{ activePlan.minSpend === 0 ? '₹0 Instant' : `₹${activePlan.minSpend.toLocaleString('en-IN')}+` }}
              </div>
            </div>
            <div class="vp-plan-metric">
              <div class="vp-plan-metric-lbl">Loyalty Points</div>
              <div class="vp-plan-metric-val">{{ activePlan.pointsPer100 }}x / ₹100</div>
            </div>
            <div class="vp-plan-metric">
              <div class="vp-plan-metric-lbl">Discount</div>
              <div class="vp-plan-metric-val">{{ activePlan.discountPct }}% OFF</div>
            </div>
          </div>
          <div class="vp-plan-desc">{{ activePlan.description }}</div>
          <div class="vp-plan-benefits">
            <div v-for="(b, idx) in activePlan.benefits" :key="idx" class="vp-plan-benefit">
              <i class="ti ti-circle-check"></i>
              <span>{{ b }}</span>
            </div>
          </div>
        </div>

        <div class="vp-grid vp-no-print" style="grid-template-columns: 1fr auto">
          <div>
            <label for="vp-card-search">Search by name, mobile, or card number</label>
            <input
              id="vp-card-search"
              ref="searchInputEl"
              v-model="searchQuery"
              placeholder="Customer name, mobile, or card number"
              @keyup.enter="searchCustomers"
            />
          </div>
          <div style="display: flex; align-items: flex-end">
            <button type="button" class="btn btn-primary" style="min-height: 40px" @click="toggleNewCustomer">
              <i :class="showNewCustomer ? 'ti ti-x' : 'ti ti-user-plus'"></i>
              {{ showNewCustomer ? 'Cancel' : 'New Customer' }}
            </button>
          </div>
        </div>

        <div v-if="showNewCustomer" class="vp-result vp-no-print" style="display: flex; flex-direction: column; gap: 10px">
          <div style="font-weight: 700">Create New Customer</div>
          <div class="vp-grid">
            <div>
              <label for="vp-new-cust-name">Full Name</label>
              <input id="vp-new-cust-name" v-model="newCust.name" placeholder="e.g. Karthik Rao" />
            </div>
            <div>
              <label for="vp-new-cust-phone">Phone Number</label>
              <input id="vp-new-cust-phone" v-model="newCust.phone" placeholder="98765 43210" />
            </div>
          </div>
          <div class="vp-grid">
            <div>
              <label for="vp-new-cust-group">Customer Group</label>
              <select id="vp-new-cust-group" v-model="newCust.group">
                <option v-for="g in customerGroupOptions" :key="g" :value="g">{{ g }}</option>
              </select>
            </div>
            <div>
              <label for="vp-new-cust-bday">Birthday (2x Bonus Month)</label>
              <input id="vp-new-cust-bday" v-model="newCust.birthday" type="date" />
            </div>
          </div>
          <div class="vp-grid" style="align-items: flex-end">
            <div>
              <label for="vp-new-cust-ref">Referral Code (Optional · +{{ state.loyaltyConfig.referralBonusPts }} pts each)</label>
              <input id="vp-new-cust-ref" v-model="newCust.referral" placeholder="e.g. REF-ARJU4521" />
            </div>
            <div>
              <button type="button" class="btn btn-primary" style="width: 100%; height: 38px; justify-content: center" :disabled="creatingCust" @click="createNewCustomer">
                <i class="ti ti-check"></i> {{ creatingCust ? 'Saving…' : 'Create & Select' }}
              </button>
            </div>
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
          <div style="display: flex; justify-content: space-between; align-items: center; gap: 8px; flex-wrap: wrap">
            <div>
              <div style="font-weight: 700">{{ selected.customer_name || selected.name }}</div>
              <div class="vp-muted">{{ selected.mobile_no || 'No mobile number' }} · {{ selected.customer_group || '' }}</div>
            </div>
            <span class="vp-tier-pill" :class="`tier-${selectedStats.curTier.toLowerCase()}`">
              {{ selectedStats.curTier }} · {{ selectedStats.plan.discountPct }}% OFF · {{ selectedStats.plan.pointsPer100 }}x PTS
            </span>
          </div>
          <div style="margin-top: 7px">
            Card: <b>{{ selected.custom_loyalty_card_no || 'Not issued' }}</b> · Points:
            <b>{{ selectedStats.pts }} pts (₹{{ selectedStats.pts }})</b> · Total Spend:
            <b>₹{{ selectedStats.spent.toLocaleString('en-IN') }}</b>
          </div>
          <div class="vp-progress-wrap">
            <div style="display: flex; justify-content: space-between; font-size: 12px; font-weight: 600">
              <span>
                {{
                  selectedStats.prog.nextTier
                    ? `Purchase Upgrade Progress → ${selectedStats.prog.nextTier} (FREE)`
                    : 'Maximum Platinum VIP Tier Unlocked'
                }}
              </span>
              <span>{{ selectedStats.prog.pct }}%</span>
            </div>
            <div class="vp-progress-track">
              <div class="vp-progress-fill" :style="{ width: selectedStats.prog.pct + '%' }"></div>
            </div>
            <div class="vp-muted">
              {{
                selectedStats.prog.nextTier
                  ? `Spend ₹${selectedStats.prog.remaining.toLocaleString('en-IN')} more to auto-upgrade to ${selectedStats.prog.nextTier} Plan (+${MEMBERSHIP_PLANS[selectedStats.prog.nextTier].upgradeBonus} bonus pts).`
                  : 'Enjoying maximum 10% VIP discount and 3x loyalty points on every purchase.'
              }}
            </div>
          </div>
          <div v-if="hasIssuedCard" class="vp-muted" style="margin-top: 4px">
            Card active. {{ isLevelUnchanged ? 'Change membership level above to update manually, or upgrades happen automatically via purchases.' : 'Click Update membership to apply selected level.' }}
          </div>
        </div>

        <div v-if="selected?.custom_loyalty_card_no" id="vp-card-print-area">
          <div class="vp-card" :class="`tier-${(selected.custom_membership_type || 'Silver').toLowerCase()}`">
            <div style="display: flex; justify-content: space-between; align-items: flex-start; gap: 12px">
              <div>
                <small>VELOPOS · FREE MEMBERSHIP</small>
                <div style="font-size: 17px; font-weight: 700; margin-top: 5px">
                  {{ (selected.custom_membership_type || 'Silver').toUpperCase() }} MEMBER
                </div>
                <div class="vp-card-badges">
                  <span class="vp-card-badge">{{ (MEMBERSHIP_PLANS[selected.custom_membership_type || 'Silver'] || MEMBERSHIP_PLANS.Silver).discountPct }}% OFF</span>
                  <span class="vp-card-badge">{{ (MEMBERSHIP_PLANS[selected.custom_membership_type || 'Silver'] || MEMBERSHIP_PLANS.Silver).pointsPer100 }}x PTS</span>
                  <span class="vp-card-badge">FREE PLAN</span>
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
              <small>{{ (selected.custom_card_status || 'Active').toUpperCase() }} MEMBER · {{ selectedStats.pts }} PTS</small>
            </div>
          </div>
        </div>

        <div class="vp-actions vp-no-print">
          <button type="button" class="btn btn-primary" :disabled="!selected || isLevelUnchanged" @click="issueCard">
            <i :class="hasIssuedCard ? 'ti ti-refresh' : 'ti ti-credit-card'"></i>
            {{ hasIssuedCard ? 'Update membership' : 'Issue FREE QR card' }}
          </button>
          <button type="button" class="btn btn-secondary" @click="shareMembershipPdf">
            <i class="ti ti-file-type-pdf"></i> Plan &amp; Offers PDF
          </button>
          <button
            type="button"
            class="btn btn-secondary"
            :disabled="!selected?.custom_loyalty_card_no"
            @click="shareAndSendWhatsApp"
          >
            <i class="ti ti-share"></i> Share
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
          All 3 membership plans are 100% free and upgrade automatically based on cumulative POS purchases. Synced with ERPNext Customer records when online.
        </div>
        <div v-if="statusMsg" class="vp-muted" role="status" :style="{ color: statusErr ? 'var(--danger)' : '' }">
          {{ statusMsg }}
        </div>
      </div>
    </div>

    <div
      v-if="pdfPreviewHtml"
      class="vp-pdf-overlay vp-no-print"
      :style="isCardLinkMode ? 'background: #f8fafc; padding: 12px;' : ''"
      @click.self="!isCardLinkMode && (pdfPreviewHtml = '')"
    >
      <div class="vp-pdf-shell">
        <div class="vp-head">
          <div>
            <div style="font-size: 15px; font-weight: 700">{{ pdfPreviewTitle }}</div>
            <div class="vp-muted">Print / Save as PDF or download as standalone HTML</div>
          </div>
          <div style="display: flex; gap: 8px; align-items: center">
            <button type="button" class="btn btn-primary btn-sm" @click="printPreviewFrame">
              <i class="ti ti-printer"></i> Print / Save PDF
            </button>
            <button
              v-if="selected?.custom_loyalty_card_no"
              type="button"
              class="btn btn-success btn-sm"
              @click="shareToWhatsApp"
            >
              <i class="ti ti-brand-whatsapp"></i> Send WhatsApp
            </button>
            <button
              v-if="selected?.custom_loyalty_card_no"
              type="button"
              class="btn btn-secondary btn-sm"
              title="Use SMS if customer is not on WhatsApp"
              @click="shareViaSms"
            >
              <i class="ti ti-message"></i> Send SMS
            </button>
            <button v-if="!isCardLinkMode" type="button" class="icon-btn" aria-label="Close preview" @click="pdfPreviewHtml = ''">
              <i class="ti ti-x"></i>
            </button>
          </div>
        </div>
        <iframe
          ref="pdfFrameEl"
          class="vp-pdf-frame"
          :srcdoc="pdfPreviewHtml"
          title="Membership Plan Details and Offers PDF"
        ></iframe>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, nextTick, onBeforeUnmount } from 'vue'
import {
  usePosStore,
  MEMBERSHIP_PLANS,
  TIER_ORDER,
  resolveCustomerTier,
  getTierProgress,
  applyMemberDiscount,
  nextExpiryDate,
  ensureRefCode,
  applyReferral,
} from '../stores/posStore'

const { state, createCustomerInErp, toast } = usePosStore()

const searchQuery = ref('')
const membershipLevel = ref('Silver')
const allCustomers = ref([])
const selectedCustomerId = ref('')
const matches = ref([])
const searched = ref(false)
const selected = ref(null)
const scanning = ref(false)
const statusMsg = ref('')
const statusErr = ref(false)
const showNewCustomer = ref(false)
const creatingCust = ref(false)
const newCust = reactive({ name: '', phone: '', group: 'Retail', birthday: '', referral: '' })

const customerGroupOptions = computed(() =>
  state.customerGroups.length ? state.customerGroups : ['Retail', 'Commercial', 'Government']
)

const planTiers = TIER_ORDER

const activePlan = computed(() => MEMBERSHIP_PLANS[membershipLevel.value] || MEMBERSHIP_PLANS.Silver)
const hasIssuedCard = computed(() => Boolean(selected.value?.custom_loyalty_card_no))
const isLevelUnchanged = computed(
  () => hasIssuedCard.value && (selected.value?.custom_membership_type || 'Silver') === membershipLevel.value
)

const pdfPreviewHtml = ref('')
const pdfPreviewTitle = ref('')
const pdfFrameEl = ref(null)

function findStoreCustomer(c) {
  if (!c) return null
  return state.customers.find((l) => (l.customer_id || l.name) === c.name || l.name === c.customer_name) || null
}

const selectedStats = computed(() => {
  const sc = findStoreCustomer(selected.value)
  const spent = Number(sc?.spent ?? selected.value?.spent ?? 0)
  const pts = Number(sc?.loyalty ?? selected.value?.loyalty ?? 0)
  const curTier = selected.value
    ? resolveCustomerTier({ custom_membership_type: selected.value.custom_membership_type, spent })
    : membershipLevel.value
  const prog = getTierProgress(spent, curTier)
  return { spent, pts, curTier, plan: MEMBERSHIP_PLANS[curTier] || MEMBERSHIP_PLANS.Silver, prog }
})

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

const LOCAL_CARDS_KEY = 'velopos_loyalty_cards_v1'

function readLocalCards() {
  try {
    return JSON.parse(localStorage.getItem(LOCAL_CARDS_KEY) || '{}')
  } catch {
    return {}
  }
}

function writeLocalCard(custName, cardData) {
  try {
    const map = readLocalCards()
    map[custName] = cardData
    localStorage.setItem(LOCAL_CARDS_KEY, JSON.stringify(map))
  } catch {}
}

function mapStoreCustomers() {
  const localCards = readLocalCards()
  return state.customers.map((c) => {
    const key = c.customer_id || c.name
    const saved = localCards[key] || localCards[c.name] || {}
    return {
      name: key,
      customer_name: c.name,
      mobile_no: c.phone === '—' ? '' : c.phone,
      customer_group: c.group,
      spent: c.spent || 0,
      loyalty: c.loyalty || 0,
      custom_loyalty_card_no: c.custom_loyalty_card_no || saved.custom_loyalty_card_no || '',
      custom_membership_type: resolveCustomerTier({
        custom_membership_type: c.custom_membership_type || saved.custom_membership_type,
        spent: c.spent,
      }),
      custom_card_status: c.custom_card_status || saved.custom_card_status || '',
    }
  })
}

async function loadAllCustomers() {
  if (!state.backendConnected) {
    allCustomers.value = mapStoreCustomers()
  } else {
    try {
      const list = await erpApi('/api/method/velopos.api.get_loyalty_customers')
      allCustomers.value = Array.isArray(list) ? list : []
    } catch {
      try {
        const list = await erpApi(
          `/api/resource/Customer?${new URLSearchParams({
            fields: CARD_FIELDS,
            filters: JSON.stringify([['Customer', 'disabled', '=', 0]]),
            order_by: 'customer_name asc',
            limit_page_length: '200',
          })}`
        )
        allCustomers.value = Array.isArray(list) ? list : []
      } catch {
        allCustomers.value = mapStoreCustomers()
      }
    }
  }
  if (selected.value) {
    const fresh = allCustomers.value.find((c) => c.name === selected.value.name)
    if (fresh) selectCustomer(fresh)
  } else if (state.selectedCustomer && allCustomers.value.length) {
    const cur = allCustomers.value.find(
      (c) =>
        c.name === (state.selectedCustomer.customer_id || state.selectedCustomer.name) ||
        c.customer_name === state.selectedCustomer.name
    )
    if (cur) selectCustomer(cur)
  }
}

function onDropdownSelect() {
  const found = allCustomers.value.find((c) => c.name === selectedCustomerId.value)
  if (found) selectCustomer(found)
}

function toggleNewCustomer() {
  showNewCustomer.value = !showNewCustomer.value
  if (showNewCustomer.value && !newCust.group) {
    newCust.group = customerGroupOptions.value[0] || 'Retail'
  }
}

async function createNewCustomer() {
  if (!newCust.name.trim()) {
    setStatus('Customer name is required.', true)
    return
  }
  creatingCust.value = true
  try {
    const cname = newCust.name.trim()
    const initials = cname
      .split(' ')
      .map((w) => w[0])
      .join('')
      .toUpperCase()
      .slice(0, 2)
    let created = null
    if (state.backendConnected) {
      created = await createCustomerInErp({ name: cname, phone: newCust.phone, group: newCust.group })
    }
    const custId = created?.customer_id || cname
    const storeRow = {
      name: created?.name || cname,
      customer_id: custId,
      phone: created?.phone || newCust.phone || '—',
      group: created?.group || newCust.group,
      spent: 0,
      orders: 0,
      loyalty: 0,
      wallet: 0,
      birthday: newCust.birthday || '',
      pointsExpiry: nextExpiryDate(),
      last: '—',
      initials,
    }
    ensureRefCode(storeRow)
    const refRes = applyReferral(newCust.referral, storeRow)
    state.customers.unshift(storeRow)
    const cardRow = {
      name: custId,
      customer_name: storeRow.name,
      mobile_no: newCust.phone || '',
      customer_group: storeRow.group,
      custom_loyalty_card_no: '',
      custom_membership_type: membershipLevel.value,
      custom_card_status: '',
    }
    allCustomers.value.unshift(cardRow)
    selectCustomer(cardRow)
    newCust.name = ''
    newCust.phone = ''
    newCust.birthday = ''
    newCust.referral = ''
    showNewCustomer.value = false
    setStatus(`Created & selected ${storeRow.name}. Click Issue / Update card to generate their card.`)
    toast(
      refRes
        ? `Customer ${storeRow.name} created! +${refRes.pts} referral bonus pts to both!`
        : `Customer ${storeRow.name} created`,
      'ok'
    )
  } catch (e) {
    setStatus(`Failed to create customer: ${e.message}`, true)
  } finally {
    creatingCust.value = false
  }
}

const isCardLinkMode = Boolean(new URLSearchParams(window.location.search).get('card'))
const urlCardHandled = ref(false)
watch(
  () => state.customers.length,
  async (len) => {
    if (urlCardHandled.value || !len) return
    const cardParam = new URLSearchParams(window.location.search).get('card')
    if (!cardParam) return
    urlCardHandled.value = true
    state.loyaltyModalOpen = true
    await loadAllCustomers()
    const match = customers.value.find((c) => (c.custom_loyalty_card_no || '').toLowerCase() === cardParam.toLowerCase())
      || state.customers.find((c) => (c.custom_loyalty_card_no || '').toLowerCase() === cardParam.toLowerCase())
    if (match) {
      selected.value = match
      await nextTick()
      await renderQr(match.custom_loyalty_card_no)
      openOffersPdfPreview()
    }
  },
  { immediate: true }
)

watch(
  () => state.loyaltyModalOpen,
  (isOpen) => {
    if (isOpen) {
      loadAllCustomers()
      nextTick(() => {
        searchInputEl.value?.focus()
        if (state.loyaltyAutoScan) {
          state.loyaltyAutoScan = false
          startCamera()
        }
      })
    } else {
      stopCamera()
      pdfPreviewHtml.value = ''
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
        custom_membership_type: c.custom_membership_type || 'Silver',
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
    if (!qrEl.value) return
    qrEl.value.innerHTML = ''
    const qrColor = state.settings.qrColor || '#0f172a'
    new window.QRCode(qrEl.value, {
      text: cardNo,
      width: 92,
      height: 92,
      colorDark: qrColor,
      colorLight: '#ffffff',
      correctLevel: window.QRCode.CorrectLevel.H,
    })
    const canvas = qrEl.value.querySelector('canvas')
    if (canvas) {
      const ctx = canvas.getContext('2d')
      const size = 24
      const cx = canvas.width / 2
      const cy = canvas.height / 2
      const r = size / 2
      const x = cx - r
      const y = cy - r
      ctx.fillStyle = '#ffffff'
      ctx.beginPath()
      ctx.arc(cx, cy, r + 2, 0, Math.PI * 2)
      ctx.fill()
      if (state.settings.storeLogo) {
        const logoImg = new Image()
        logoImg.onload = () => {
          ctx.save()
          ctx.beginPath()
          ctx.arc(cx, cy, r, 0, Math.PI * 2)
          ctx.clip()
          ctx.drawImage(logoImg, x, y, size, size)
          ctx.restore()
          const img = qrEl.value?.querySelector('img')
          if (img) {
            img.src = canvas.toDataURL('image/png')
            canvas.style.display = 'none'
          }
        }
        logoImg.src = state.settings.storeLogo
      } else {
        ctx.fillStyle = state.settings.qrColor || '#4f46e5'
        ctx.beginPath()
        ctx.arc(cx, cy, r, 0, Math.PI * 2)
        ctx.fill()
        ctx.fillStyle = '#ffffff'
        ctx.font = 'bold 11px sans-serif'
        ctx.textAlign = 'center'
        ctx.textBaseline = 'middle'
        ctx.fillText('VP', cx, cy + 0.5)
        const img = qrEl.value.querySelector('img')
        if (img) img.src = canvas.toDataURL('image/png')
      }
    }
  } catch {
    qrEl.value.textContent = cardNo
  }
}

function closeModal() {
  stopCamera()
  pdfPreviewHtml.value = ''
  state.loyaltyModalOpen = false
  state.loyaltyAutoScan = false
}

function selectCustomer(c) {
  selected.value = c
  selectedCustomerId.value = c.name
  const sc = findStoreCustomer(c)
  const tier = resolveCustomerTier({
    custom_membership_type: c.custom_membership_type,
    spent: sc ? sc.spent : c.spent,
  })
  membershipLevel.value = planTiers.includes(tier) ? tier : 'Silver'
  if (c.custom_loyalty_card_no) renderQr(c.custom_loyalty_card_no)
}

function makeCardNo() {
  return `LC-${Date.now().toString().slice(-8)}-${Math.random().toString(36).slice(2, 5).toUpperCase()}`
}

async function issueCard() {
  if (!selected.value) return
  if (isLevelUnchanged.value) {
    setStatus('Card already issued. Change membership level to update.')
    return
  }
  const wasIssued = Boolean(selected.value.custom_loyalty_card_no)
  let card = selected.value.custom_loyalty_card_no || makeCardNo()
  const level = membershipLevel.value
  setStatus(wasIssued ? 'Updating membership level in ERPNext…' : 'Saving loyalty card to ERPNext…')
  try {
    if (state.backendConnected) {
      const saved = await erpApi('/api/method/velopos.api.save_loyalty_card', {
        method: 'POST',
        body: JSON.stringify({
          customer: selected.value.name,
          card_no: card,
          membership_type: level,
          card_status: 'Active',
        }),
      })
      if (saved?.custom_loyalty_card_no) card = saved.custom_loyalty_card_no
    }
    selected.value = {
      ...selected.value,
      custom_loyalty_card_no: card,
      custom_membership_type: level,
      custom_card_status: 'Active',
    }
    writeLocalCard(selected.value.name, {
      custom_loyalty_card_no: card,
      custom_membership_type: level,
      custom_card_status: 'Active',
    })
    const idx = matches.value.findIndex((m) => m.name === selected.value.name)
    if (idx !== -1) matches.value[idx] = selected.value
    const allIdx = allCustomers.value.findIndex((m) => m.name === selected.value.name)
    if (allIdx !== -1) allCustomers.value[allIdx] = selected.value
    const stCust = state.customers.find(
      (c) => (c.customer_id || c.name) === selected.value.name || c.name === selected.value.customer_name
    )
    if (stCust) {
      stCust.custom_loyalty_card_no = card
      stCust.custom_membership_type = level
      stCust.custom_card_status = 'Active'
      if (!wasIssued && !stCust.loyalty) stCust.loyalty = MEMBERSHIP_PLANS[level].upgradeBonus || 25
    }
    await renderQr(card)
    if (wasIssued) {
      setStatus(
        `Membership updated to ${level} Plan (${MEMBERSHIP_PLANS[level].discountPct}% discount, ${MEMBERSHIP_PLANS[level].pointsPer100}x pts) for ${selected.value.customer_name || selected.value.name}.`
      )
      toast(`Membership updated to ${level}`, 'ok')
    } else {
      setStatus(`FREE ${level} QR card ${card} issued to ${selected.value.customer_name || selected.value.name}.`)
      toast(`Loyalty card ${card} issued`, 'ok')
    }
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
      custom_membership_type: local.custom_membership_type || 'Silver',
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

function ensureJsQr() {
  if (window.jsQR) return Promise.resolve(window.jsQR)
  return new Promise((resolve, reject) => {
    const s = document.createElement('script')
    s.src = 'https://cdn.jsdelivr.net/npm/jsqr@1.4.0/dist/jsQR.min.js'
    s.onload = () => (window.jsQR ? resolve(window.jsQR) : reject(new Error('jsQR unavailable')))
    s.onerror = () => reject(new Error('Could not load QR scanner library.'))
    document.head.appendChild(s)
  })
}

async function startCamera() {
  try {
    let detector = null
    let jsQR = null
    if ('BarcodeDetector' in window) {
      const supported = await window.BarcodeDetector.getSupportedFormats()
      const formats = ['qr_code', 'code_128', 'code_39', 'ean_13', 'ean_8', 'upc_a', 'upc_e'].filter((f) =>
        supported.includes(f)
      )
      detector = new window.BarcodeDetector({ formats: formats.length ? formats : ['qr_code'] })
    } else {
      jsQR = await ensureJsQr()
    }
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: 'environment' } }, audio: false })
    scanning.value = true
    await nextTick()
    if (videoEl.value) videoEl.value.srcObject = stream
    const scanCanvas = document.createElement('canvas')
    const scanCtx = scanCanvas.getContext('2d', { willReadFrequently: true })
    const tick = async () => {
      if (!stream || !videoEl.value) return
      try {
        if (videoEl.value.readyState >= 2) {
          let val = ''
          if (detector) {
            const codes = await detector.detect(videoEl.value)
            if (codes.length && codes[0].rawValue) val = codes[0].rawValue
          } else if (jsQR && videoEl.value.videoWidth > 0) {
            scanCanvas.width = videoEl.value.videoWidth
            scanCanvas.height = videoEl.value.videoHeight
            scanCtx.drawImage(videoEl.value, 0, 0, scanCanvas.width, scanCanvas.height)
            const imgData = scanCtx.getImageData(0, 0, scanCanvas.width, scanCanvas.height)
            const code = jsQR(imgData.data, imgData.width, imgData.height, { inversionAttempts: 'dontInvert' })
            if (code?.data) val = code.data
          }
          if (val) {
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

function escHtml(v) {
  return String(v ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}

function buildWhatsAppUrl(cust, level, plan, storeName, points, spent = 0) {
  const rawDigits = String(cust?.mobile_no || '').replace(/\D/g, '')
  const phone = rawDigits.length === 10 ? `91${rawDigits}` : rawDigits
  const cardNo = cust?.custom_loyalty_card_no || 'Pending Activation'
  const cardLink = `${window.location.origin}/velopos?card=${encodeURIComponent(cardNo)}`
  const lines = [
    `*${storeName} · FREE ${level} Loyalty Membership*`,
    ``,
    `Hello *${cust?.customer_name || cust?.name || 'Valued Member'}*,`,
    `Your *100% FREE* ${plan.name} is *${cust?.custom_card_status || 'Active'}*!`,
    ``,
    `*Card Number:* ${cardNo}`,
    `*Discount:* ${plan.discountPct}% OFF · *Points:* ${points} pts`,
    ``,
    `View / Print your Digital QR Card & Offers PDF:`,
    cardLink,
  ]
  const text = encodeURIComponent(lines.join('\n'))
  return phone ? `https://wa.me/${phone}?text=${text}` : `https://wa.me/?text=${text}`
}

function shareViaSms() {
  if (!selected.value?.custom_loyalty_card_no) return
  const cust = selected.value
  const sc = findStoreCustomer(cust)
  const spent = Number(sc?.spent ?? 0)
  const points = Number(sc?.loyalty ?? 0)
  const level = ['Silver', 'Gold', 'Platinum'].includes(cust.custom_membership_type)
    ? cust.custom_membership_type
    : membershipLevel.value
  const plan = MEMBERSHIP_PLANS[level] || MEMBERSHIP_PLANS.Silver
  const storeName = state.settings.company || state.settings.storeName || 'VeloPOS'
  const phone = (cust.mobile_no || sc?.phone || '').replace(/\D/g, '')
  const url = buildWhatsAppUrl(cust, level, plan, storeName, points, spent)
  const textMatch = url.split('?text=')[1] || ''
  const smsUrl = phone ? `sms:${phone}?body=${textMatch}` : `sms:?body=${textMatch}`
  window.open(smsUrl, '_blank', 'noopener')
}

function shareAndSendWhatsApp() {
  if (!selected.value?.custom_loyalty_card_no) return

  const cust = selected.value
  const sc = findStoreCustomer(cust)
  const spent = Number(sc?.spent ?? 0)
  const points = Number(sc?.loyalty ?? 0)
  const level = ['Silver', 'Gold', 'Platinum'].includes(cust.custom_membership_type)
    ? cust.custom_membership_type
    : membershipLevel.value
  const plan = MEMBERSHIP_PLANS[level] || MEMBERSHIP_PLANS.Silver
  const storeName = state.settings.company || state.settings.storeName || 'VeloPOS'
  const waUrl = buildWhatsAppUrl(cust, level, plan, storeName, points, spent)
  const text = new URL(waUrl, window.location.origin).searchParams.get('text') || ''
  const isMobile = /Android|iPhone|iPad|iPod/i.test(navigator.userAgent)

  if (navigator.share) {
    navigator.share({
      title: `${storeName} · ${level} Membership`,
      text,
    }).then(() => {
      setStatus(`Shared membership card for ${cust.customer_name || cust.name}.`)
    }).catch((error) => {
      if (error?.name === 'AbortError') return
      if (isMobile) {
        sendMembershipSms(cust, text)
      } else {
        window.open(waUrl, '_blank', 'noopener')
        setStatus(`Opened WhatsApp share for ${cust.customer_name || cust.name}.`)
      }
    })
    return
  }

  if (isMobile) {
    sendMembershipSms(cust, text)
  } else {
    window.open(waUrl, '_blank', 'noopener')
    setStatus(`Opened WhatsApp share for ${cust.customer_name || cust.name}.`)
  }
}

function sendMembershipSms(cust, text) {
  const digits = String(cust?.mobile_no || '').replace(/\D/g, '')
  const phone = digits.length === 10 ? `91${digits}` : digits
  const separator = /iPhone|iPad|iPod/i.test(navigator.userAgent) ? '&' : '?'
  const smsUrl = phone
    ? `sms:${phone}${separator}body=${encodeURIComponent(text)}`
    : `sms:${separator}body=${encodeURIComponent(text)}`
  window.location.href = smsUrl
  setStatus(`Opening SMS for ${cust?.customer_name || cust?.name || 'member'}.`)
}

function buildOffersPdfHtml() {
  const cust = selected.value || {
    name: 'Valued Customer',
    customer_name: 'Valued Customer',
    mobile_no: '—',
    customer_group: 'Retail',
    custom_loyalty_card_no: '',
    custom_membership_type: membershipLevel.value,
    custom_card_status: 'Preview',
  }
  const sc = findStoreCustomer(selected.value)
  const spent = Number(sc?.spent ?? cust.spent ?? 0)
  const points = Number(sc?.loyalty ?? cust.loyalty ?? 0)
  const level = ['Silver', 'Gold', 'Platinum'].includes(cust.custom_membership_type)
    ? cust.custom_membership_type
    : membershipLevel.value
  const plan = MEMBERSHIP_PLANS[level] || MEMBERSHIP_PLANS.Silver
  const storeName = state.settings.company || state.settings.storeName || 'VeloPOS'
  const issueDate = new Date().toLocaleDateString('en-IN', {
    day: '2-digit',
    month: 'short',
    year: 'numeric',
  })
  const prog = getTierProgress(spent, level)

  const qrCanvas = qrEl.value?.querySelector('canvas')
  const qrImg = qrEl.value?.querySelector('img')
  const qrSrc = qrCanvas ? qrCanvas.toDataURL('image/png') : qrImg?.src || ''

  const tierColors = {
    Silver: {
      accent: '#475569',
      soft: '#f1f5f9',
      grad: 'linear-gradient(130deg, #334155, #64748b 58%, #94a3b8)',
    },
    Gold: {
      accent: '#b45309',
      soft: '#fef3c7',
      grad: 'linear-gradient(130deg, #78350f, #b45309 55%, #eab308)',
    },
    Platinum: {
      accent: '#5b21b6',
      soft: '#ede9fe',
      grad: 'linear-gradient(130deg, #0f172a, #312e81 55%, #7c3aed)',
    },
  }[level]

  const benefitsHtml = plan.benefits
    .map((b) => `<li><span class="chk">&#10003;</span><span>${escHtml(b)}</span></li>`)
    .join('')

  const qrBlock = qrSrc
    ? `<img src="${qrSrc}" alt="QR Code" style="width:92px;height:92px;display:block;" />`
    : `<div style="width:92px;height:92px;display:flex;align-items:center;justify-content:center;font-size:10px;color:#111;text-align:center;font-weight:700;">${escHtml(cust.custom_loyalty_card_no || 'ISSUE CARD')}</div>`
  const waUrl = buildWhatsAppUrl(cust, level, plan, storeName, points, spent)

  const planRows = planTiers
    .map((k) => {
      const pl = MEMBERSHIP_PLANS[k]
      const isCur = k === level
      return `<tr class="${isCur ? 'cur-row' : ''}"><td><strong>${escHtml(k)}</strong>${isCur ? ' <span class="mini-tag">Active</span>' : ''}</td><td><span class="free-tag">${escHtml(pl.fee)}</span></td><td>${pl.minSpend === 0 ? '₹0 (Instant)' : `₹${pl.minSpend.toLocaleString('en-IN')}+`}</td><td><strong>${pl.pointsPer100} pt${pl.pointsPer100 > 1 ? 's' : ''}</strong> / ₹100</td><td><strong>${pl.discountPct}% OFF</strong></td><td>+${pl.upgradeBonus} pts</td></tr>`
    })
    .join('')

  const ladderHtml = planTiers
    .map((k) => {
      const pl = MEMBERSHIP_PLANS[k]
      const reached = spent >= pl.minSpend || k === level
      return `<div class="step ${k === level ? 'active' : reached ? 'done' : ''}"><div class="step-top"><strong>${escHtml(k)}</strong><span>${pl.minSpend === 0 ? '₹0 · Free' : `₹${pl.minSpend.toLocaleString('en-IN')}+`}</span></div><div class="step-sub">${pl.discountPct}% Off · ${pl.pointsPer100}x Pts · +${pl.upgradeBonus} Bonus</div></div>`
    })
    .join('')

  const upgradeMsg = prog.nextTier
    ? `Spend <strong>₹${prog.remaining.toLocaleString('en-IN')}</strong> more in purchases to auto-upgrade FREE to <strong>${escHtml(prog.nextTier)} Plan</strong> (${MEMBERSHIP_PLANS[prog.nextTier].discountPct}% off, ${MEMBERSHIP_PLANS[prog.nextTier].pointsPer100}x pts).`
    : `Congratulations! You have unlocked our highest <strong>Platinum VIP</strong> tier with maximum 10% discount &amp; 3x loyalty points.`

  return `<!doctype html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <title>${escHtml(cust.customer_name || cust.name)} - ${escHtml(level)} Free Membership & Offers</title>
  <style>
    @page { size: A4; margin: 12mm; }
    * { box-sizing: border-box; }
    body { font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; color: #0f172a; margin: 0; padding: 18px; background: #f1f5f9; -webkit-print-color-adjust: exact; print-color-adjust: exact; }
    .toolbar { max-width: 760px; margin: 0 auto 12px; display: flex; justify-content: flex-end; gap: 8px; flex-wrap: wrap; }
    .toolbar button { border: 0; background: #1e293b; color: #fff; padding: 8px 14px; border-radius: 8px; font-size: 12.5px; font-weight: 600; cursor: pointer; }
    .toolbar .wa { background: #16a34a; }
    .sheet { max-width: 760px; margin: 0 auto; background: #fff; border: 1px solid #e2e8f0; border-radius: 14px; padding: 24px 28px; }
    .header { display: flex; justify-content: space-between; align-items: flex-start; border-bottom: 2px solid #e2e8f0; padding-bottom: 14px; margin-bottom: 16px; gap: 12px; }
    .store { font-size: 21px; font-weight: 800; letter-spacing: -0.02em; }
    .sub { font-size: 12px; color: #64748b; margin-top: 3px; }
    .tier-pill { background: ${tierColors.soft}; color: ${tierColors.accent}; border: 1px solid ${tierColors.accent}50; padding: 6px 13px; border-radius: 999px; font-size: 11.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; white-space: nowrap; }
    .section { margin-bottom: 16px; }
    .sec-title { font-size: 10.5px; font-weight: 800; text-transform: uppercase; letter-spacing: 0.08em; color: #64748b; margin-bottom: 8px; }
    .info-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 10px; padding: 12px 14px; }
    .info-lbl { font-size: 10.5px; color: #64748b; }
    .info-val { font-size: 13px; font-weight: 700; margin-top: 2px; word-break: break-word; }
    .ladder { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin-bottom: 8px; }
    .step { border: 1px solid #e2e8f0; border-radius: 10px; padding: 9px 11px; background: #f8fafc; }
    .step.done { border-color: #10b98166; background: #ecfdf5; }
    .step.active { border-color: ${tierColors.accent}; background: ${tierColors.soft}; box-shadow: 0 0 0 1px ${tierColors.accent}40; }
    .step-top { display: flex; justify-content: space-between; align-items: center; font-size: 12.5px; }
    .step-sub { font-size: 11px; color: #475569; margin-top: 3px; }
    .prog-bar { height: 8px; background: #e2e8f0; border-radius: 999px; overflow: hidden; margin: 6px 0; }
    .prog-fill { height: 100%; width: ${prog.pct}%; background: ${tierColors.accent}; border-radius: 999px; }
    .prog-note { font-size: 12px; color: #334155; }
    table { width: 100%; border-collapse: collapse; font-size: 12px; border: 1px solid #e2e8f0; border-radius: 10px; overflow: hidden; }
    th { background: #f8fafc; text-align: left; padding: 8px 10px; font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.05em; color: #64748b; border-bottom: 1px solid #e2e8f0; }
    td { padding: 8px 10px; border-bottom: 1px solid #e2e8f0; }
    tr:last-child td { border-bottom: 0; }
    tr.cur-row td { background: ${tierColors.soft}; }
    .free-tag { background: #dcfce7; color: #166534; font-weight: 700; font-size: 10.5px; padding: 2px 7px; border-radius: 999px; }
    .mini-tag { background: ${tierColors.accent}; color: #fff; font-size: 9.5px; font-weight: 700; padding: 1px 6px; border-radius: 999px; margin-left: 4px; }
    .plan-card { border: 1px solid #e2e8f0; border-left: 4px solid ${tierColors.accent}; border-radius: 10px; padding: 13px 16px; background: #fcfcfd; }
    .plan-name { font-size: 15px; font-weight: 700; }
    .plan-desc { font-size: 12.5px; color: #475569; margin: 4px 0 9px; }
    .benefits { list-style: none; padding: 0; margin: 0; display: grid; gap: 6px; }
    .benefits li { display: flex; align-items: center; gap: 8px; font-size: 12.5px; }
    .chk { width: 18px; height: 18px; border-radius: 50%; background: ${tierColors.soft}; color: ${tierColors.accent}; display: inline-flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 800; flex-shrink: 0; }
    .bottom-grid { display: grid; grid-template-columns: 1.15fr 0.85fr; gap: 14px; align-items: stretch; }
    .card-attach { background: ${tierColors.grad}; color: #fff; border-radius: 14px; padding: 16px 18px; min-height: 185px; display: flex; flex-direction: column; justify-content: space-between; }
    .card-top { display: flex; justify-content: space-between; align-items: flex-start; gap: 10px; }
    .card-qr { background: #fff; padding: 6px; border-radius: 8px; }
    .card-no { font-size: 18px; font-weight: 800; letter-spacing: 0.07em; }
    .card-small { font-size: 10.5px; opacity: 0.88; letter-spacing: 0.08em; }
    .card-pills { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 6px; }
    .card-pill { background: rgba(255,255,255,0.2); border: 1px solid rgba(255,255,255,0.3); font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 999px; }
    .guide-stack { display: flex; flex-direction: column; gap: 8px; }
    .guide-box { border: 1px solid #e2e8f0; border-radius: 10px; padding: 9px 11px; font-size: 11.5px; color: #475569; line-height: 1.4; background: #f8fafc; }
    .guide-box strong { display: block; color: #0f172a; margin-bottom: 2px; font-size: 12px; }
    @media print { body { background: #fff; padding: 0; } .toolbar { display: none !important; } .sheet { border: 0; padding: 0; max-width: none; } }
  </style>
</head>
<body>
  <div class="sheet">
    <div class="header">
      <div>
        <div class="store">${escHtml(storeName)} · Free Membership &amp; Offers</div>
        <div class="sub">Silver · Gold · Platinum Purchase-Based Loyalty Program · Issued ${escHtml(issueDate)}</div>
      </div>
      <div class="tier-pill">${escHtml(level)} · ${escHtml(plan.fee)}</div>
    </div>

    <div class="section">
      <div class="sec-title">Member Summary</div>
      <div class="info-grid">
        <div><div class="info-lbl">Customer</div><div class="info-val">${escHtml(cust.customer_name || cust.name)}</div></div>
        <div><div class="info-lbl">Mobile</div><div class="info-val">${escHtml(cust.mobile_no || '—')}</div></div>
        <div><div class="info-lbl">Card Number</div><div class="info-val">${escHtml(cust.custom_loyalty_card_no || 'Not Issued')}</div></div>
        <div><div class="info-lbl">Active Tier</div><div class="info-val">${escHtml(level)} (${plan.discountPct}% Off)</div></div>
        <div><div class="info-lbl">Total Purchases</div><div class="info-val">₹${spent.toLocaleString('en-IN')}</div></div>
        <div><div class="info-lbl">Loyalty Balance</div><div class="info-val">${points} pts (₹${points})</div></div>
        <div><div class="info-lbl">Earn Rate</div><div class="info-val">${plan.pointsPer100}x / ₹100</div></div>
        <div><div class="info-lbl">Status</div><div class="info-val">${escHtml(cust.custom_card_status || 'Active')}</div></div>
      </div>
    </div>

    <div class="section">
      <div class="sec-title">Purchase-Based Free Upgrade Path</div>
      <div class="ladder">${ladderHtml}</div>
      <div class="prog-bar"><div class="prog-fill"></div></div>
      <div class="prog-note">${upgradeMsg}</div>
    </div>

    <div class="section">
      <div class="sec-title">All 3 Free Membership Plans &amp; Offers Comparison</div>
      <table>
        <thead><tr><th>Plan</th><th>Fee</th><th>Purchase Unlock</th><th>Loyalty Points</th><th>Discount</th><th>Bonus</th></tr></thead>
        <tbody>${planRows}</tbody>
      </table>
    </div>

    <div class="section">
      <div class="sec-title">Your Active Plan Benefits &amp; Offers</div>
      <div class="plan-card">
        <div class="plan-name">${escHtml(plan.name)} · ${escHtml(plan.subtitle)}</div>
        <div class="plan-desc">${escHtml(plan.description)}</div>
        <ul class="benefits">${benefitsHtml}</ul>
      </div>
    </div>

    <div class="section" style="margin-bottom:0">
      <div class="sec-title">Digital QR Membership Card &amp; How It Works</div>
      <div class="bottom-grid">
        <div class="card-attach">
          <div class="card-top">
            <div>
              <div class="card-small">${escHtml(storeName.toUpperCase())} · FREE MEMBERSHIP</div>
              <div style="font-size:17px;font-weight:800;margin-top:4px">${escHtml(level.toUpperCase())} MEMBER</div>
              <div class="card-pills">
                <span class="card-pill">${plan.discountPct}% OFF</span>
                <span class="card-pill">${plan.pointsPer100}x POINTS</span>
                <span class="card-pill">FREE</span>
              </div>
            </div>
            <div class="card-qr">${qrBlock}</div>
          </div>
          <div>
            <div class="card-no">${escHtml(cust.custom_loyalty_card_no || 'ISSUE AT DESK')}</div>
            <div style="font-size:13px;margin-top:3px;font-weight:600">${escHtml(cust.customer_name || cust.name)}</div>
            <div class="card-small">${escHtml((cust.custom_card_status || 'Active').toUpperCase())} · ${points} PTS AVAILABLE</div>
          </div>
        </div>
        <div class="guide-stack">
          <div class="guide-box"><strong>1. Scan QR or Share Card No</strong>Show this digital QR card (or tell your card number / mobile) to the cashier before billing.</div>
          <div class="guide-box"><strong>2. Instant Discount &amp; Points</strong>Get ${plan.discountPct}% instant ${escHtml(level)} discount and earn ${plan.pointsPer100}x points per ₹100 spent.</div>
          <div class="guide-box"><strong>3. Redeem Anytime (1 pt = ₹1)</strong>Redeem your points directly on checkout, and auto-upgrade FREE to Gold (₹10,000) &amp; Platinum (₹25,000).</div>
        </div>
      </div>
    </div>
  </div>
</body>
</html>`
}

function downloadOffersHtml() {
  const html = pdfPreviewHtml.value || buildOffersPdfHtml()
  const name = ((selected.value && (selected.value.customer_name || selected.value.name)) || 'VeloPOS')
    .replace(/[^a-z0-9]+/gi, '-')
    .toLowerCase()
  const blob = new Blob([html], { type: 'text/html;charset=utf-8' })
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = `${name}-membership-offers.html`
  link.click()
  toast('Downloaded Membership & Offers HTML', 'ok')
}

function printPreviewFrame() {
  try {
    if (pdfFrameEl.value?.contentWindow) {
      pdfFrameEl.value.contentWindow.focus()
      pdfFrameEl.value.contentWindow.print()
      return
    }
  } catch {}
  window.print()
}

function shareMembershipPdf() {
  const html = buildOffersPdfHtml()
  const name = (selected.value && (selected.value.customer_name || selected.value.name)) || 'All Plans'
  pdfPreviewTitle.value = `${name} · Plan Details & Offers PDF`
  pdfPreviewHtml.value = html
  setStatus('Opened Plan Details & Offers PDF preview. Use Print / Save as PDF or Download HTML.')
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
  applyMemberDiscount(state.selectedCustomer)
  closeModal()
  state.activePage = 'pos'
  const tier = resolveCustomerTier(state.selectedCustomer)
  toast(`Selected ${state.selectedCustomer.name} (${tier} · ${MEMBERSHIP_PLANS[tier].discountPct}% off)`, 'ok')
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
#vp-loyalty-modal .vp-plan-box {
  border: 1px solid var(--border);
  border-left: 4px solid #64748b;
  background: var(--bg-elevated);
  border-radius: 12px;
  padding: 12px 14px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  transition: border-color 0.2s ease;
}
#vp-loyalty-modal .vp-plan-box.plan-silver {
  border-left-color: #64748b;
}
#vp-loyalty-modal .vp-plan-box.plan-gold {
  border-left-color: #d97706;
}
#vp-loyalty-modal .vp-plan-box.plan-platinum {
  border-left-color: #6d28d9;
}
#vp-loyalty-modal .vp-plan-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}
#vp-loyalty-modal .vp-plan-tabs {
  display: flex;
  gap: 6px;
}
#vp-loyalty-modal .vp-plan-tab {
  border: 1px solid var(--border);
  background: var(--bg-surface);
  color: var(--text-secondary);
  border-radius: 999px;
  padding: 4px 12px;
  font-size: 12px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.15s ease;
}
#vp-loyalty-modal .vp-plan-tab:hover {
  border-color: var(--accent);
  color: var(--text-primary);
}
#vp-loyalty-modal .vp-plan-box.plan-silver .vp-plan-tab.active {
  background: #475569;
  border-color: #475569;
  color: #fff;
}
#vp-loyalty-modal .vp-plan-box.plan-gold .vp-plan-tab.active {
  background: #b45309;
  border-color: #b45309;
  color: #fff;
}
#vp-loyalty-modal .vp-plan-box.plan-platinum .vp-plan-tab.active {
  background: #5b21b6;
  border-color: #5b21b6;
  color: #fff;
}
#vp-loyalty-modal .vp-plan-desc {
  font-size: 12.5px;
  color: var(--text-secondary);
}
#vp-loyalty-modal .vp-plan-benefits {
  display: flex;
  flex-direction: column;
  gap: 5px;
}
#vp-loyalty-modal .vp-plan-benefit {
  display: flex;
  align-items: center;
  gap: 7px;
  font-size: 12.5px;
  color: var(--text-primary);
}
#vp-loyalty-modal .vp-plan-box.plan-silver .vp-plan-benefit i {
  color: #64748b;
}
#vp-loyalty-modal .vp-plan-box.plan-gold .vp-plan-benefit i {
  color: #d97706;
}
#vp-loyalty-modal .vp-plan-box.plan-platinum .vp-plan-benefit i {
  color: #7c3aed;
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
#vp-loyalty-modal .vp-plan-metrics {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 8px;
  margin: 4px 0;
}
#vp-loyalty-modal .vp-plan-metric {
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 7px 9px;
  text-align: center;
}
#vp-loyalty-modal .vp-plan-metric-lbl {
  font-size: 10px;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--text-muted);
  font-weight: 600;
}
#vp-loyalty-modal .vp-plan-metric-val {
  font-size: 13px;
  font-weight: 700;
  color: var(--text-primary);
  margin-top: 2px;
}
#vp-loyalty-modal .vp-progress-wrap {
  margin-top: 8px;
  padding-top: 8px;
  border-top: 1px dashed var(--border);
}
#vp-loyalty-modal .vp-progress-track {
  height: 8px;
  border-radius: 
   999px;
  background: rgba(139, 92, 246, 0.2);
  color: #c4b5fd;
}
[data-theme='light'] #vp-loyalty-modal .vp-tier-pill.tier-silver {
  color: #334155;
}
[data-theme='light'] #vp-loyalty-modal .vp-tier-pill.tier-gold {
  color: #b45309;
}
[data-theme='light'] #vp-loyalty-modal .vp-tier-pill.tier-platinum {
  color: #6d28d9;
}
#vp-loyalty-modal .vp-card-badges {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  margin-top: 8px;
}
#vp-loyalty-modal .vp-card-badge {
  background: rgba(255, 255, 255, 0.18);
  border: 1px solid rgba(255, 255, 255, 0.28);
  color: #fff;
  font-size: 10.5px;
  font-weight: 700;
  padding: 2px 8px;
  border-radius: 999px;
  letter-spacing: 0.03em;
}
#vp-loyalty-modal .vp-pdf-overlay {
  position: fixed;
  inset: 0;
  z-index: 110;
  background: rgba(15, 23, 42, 0.65);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 16px;
}
#vp-loyalty-modal .vp-pdf-shell {
  width: min(860px, 100%);
  height: min(90vh, 820px);
  background: var(--bg-surface);
  border: 1px solid var(--border);
  border-radius: 14px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: 0 24px 70px rgba(0, 0, 0, 0.4);
}
#vp-loyalty-modal .vp-pdf-frame {
  flex: 1;
  width: 100%;
  border: 0;
  background: #fff;
}
@media (max-width: 560px) {
  #vp-loyalty-modal .vp-plan-metrics {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>
