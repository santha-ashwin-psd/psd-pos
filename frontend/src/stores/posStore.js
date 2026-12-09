import { reactive, computed } from 'vue'

const THEME_STORAGE_KEY = 'velopos_theme'

export const THEMES = [
  { id: '', label: 'Midnight Indigo', color: '#6366f1' },
  { id: 'light', label: 'Light Indigo', color: '#4f46e5' },
  { id: 'emerald', label: 'Emerald', color: '#10b981' },
  { id: 'violet', label: 'Violet', color: '#8b5cf6' },
  { id: 'rose', label: 'Rose', color: '#ec4899' },
]

export function usePosStore() {
  return store
}

const initialUser = typeof window !== 'undefined' && window.frappe_user ? window.frappe_user : ''

const state = reactive({
  activePage: 'dashboard',
  theme: localStorage.getItem(THEME_STORAGE_KEY) || '',
  searchQuery: '',
  selectedCategory: 'All',
  sessionOpen: true,
  openingCash: 0,
  cashier: {
    name: initialUser || 'Cashier',
    role: initialUser || '',
    initials: initialUser ? initialUser.slice(0, 2).toUpperCase() : 'C',
  },
  posRole: 'Cashier',
  permissions: {
    can_settings: false,
    can_profiles: false,
    can_reports: false,
    can_inventory: false,
    can_purchases: false,
    can_loyalty: false,
    can_returns: false,
    can_cancel: false,
    can_discount: false,
    can_edit_rate: false,
  },
  rolePermissions: {},
  staffUsers: [],
  cashiers: [],
  companies: [],
  customerGroups: [],
  itemGroups: [],
  taxTemplates: [],
  taxTemplateRates: {},
  warehouses: [],
  priceLists: [],
  currencies: [],
  uoms: ['Nos'],
  settings: {
    company: '',
    currency: '₹',
    taxTemplate: 'GST 18% (In-State)',
    taxRate: 18,
    roundingMethod: 'Round to nearest ₹1',
    rounding: true,
    returnDaysLimit: 30,
    storeLogo: "data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'><path d='M18 12h18c10 0 16 5 16 14s-6 14-16 14h-8l-3 14H15L22 12z' fill='%23312e81'/><path d='M25 20h15c8 0 13 4 13 11s-5 11-13 11h-7l-2 10h-9l6-32z' fill='%234f46e5' opacity='0.9'/></svg>",
    qrColor: '#c2c1c4ff',
    itemDiscount: true,
    orderDiscount: true,
    holdOrders: true,
    creditPayment: false,
    offlineMode: true,
    barcodeScanner: true,
    autoPrint: false,
    loyaltyProgram: true,
    validateStock: false,
    upiId: 'velopos@upi',
  },
  products: [],
  cart: [],
  discountPct: 0,
  selectedCustomer: null,
  customers: [],
  orders: [],
  heldOrders: [],
  profiles: [],
  openingEntries: [],
  closingEntries: [],
  loyaltyModalOpen: false,
  loyaltyAutoScan: false,
  lastOrder: null,
  appliedCoupon: null,
  offlineSimulated: false,
  offlineQueue: [],
  suppliers: [],
  purchaseOrders: [],
  coupons: [
    { code: 'WELCOME100', type: 'flat', value: 100, minSpend: 500, active: true, uses: 0 },
    { code: 'FESTIVAL10', type: 'pct', value: 10, minSpend: 1000, active: true, uses: 0 },
  ],
  promotions: [
    {
      id: 'PR-B1G1',
      name: 'Buy 1 Get 1 Free (Beverages)',
      type: 'b1g1',
      cats: ['Beverages'],
      minSpend: 0,
      value: 0,
      active: false,
    },
    {
      id: 'PR-B2G1',
      name: 'Buy 2 Get 1 Free (Beverages & Snacks)',
      type: 'b2g1',
      cats: ['Beverages', 'Snacks'],
      minSpend: 0,
      value: 0,
      active: true,
    },
    {
      id: 'PR-FLAT150',
      name: 'Flat ₹150 Off on ₹2,000+',
      type: 'flat',
      cats: [],
      minSpend: 2000,
      value: 150,
      active: true,
    },
    {
      id: 'PR-HAPPY5',
      name: 'Happy Hour 5% Extra Off',
      type: 'pct',
      cats: [],
      minSpend: 500,
      value: 5,
      active: false,
    },
  ],
  giftCards: [],
  loyaltyConfig: {
    birthday2x: true,
    festivalActive: true,
    festivalName: 'Year-End Festival Bonus',
    festivalMinSpend: 1500,
    festivalBonusPts: 50,
    referralBonusPts: 50,
    pointsExpiryMonths: 12,
  },
  toasts: [],
  backendConnected: false,
  loading: true,
})

const categories = computed(() => ['All', ...new Set(state.products.map((p) => p.cat))])

const cartCount = computed(() => state.cart.reduce((sum, i) => sum + i.qty, 0))
const cartSubtotal = computed(() =>
  state.cart.reduce((sum, i) => sum + i.price * (1 - (i.discountPct || 0) / 100) * i.qty, 0)
)
const cartDiscount = computed(() => (cartSubtotal.value * state.discountPct) / 100)
const cartPromo = computed(() => {
  let total = 0
  const applied = []
  const base = Math.max(0, cartSubtotal.value - cartDiscount.value)
  if (!state.cart.length) return { amount: 0, applied }
  for (const p of state.promotions || []) {
    if (!p.active) continue
    if (p.type === 'b2g1') {
      const units = []
      for (const it of state.cart) {
        if (!p.cats || !p.cats.length || p.cats.includes(it.cat)) {
          const net = it.price * (1 - (it.discountPct || 0) / 100)
          for (let q = 0; q < it.qty; q++) units.push(net)
        }
      }
      if (units.length >= 3) {
        units.sort((a, b) => a - b)
        const freeCnt = Math.floor(units.length / 3)
        const disc = units.slice(0, freeCnt).reduce((a, b) => a + b, 0)
        if (disc > 0) {
          total += disc
          applied.push(`${p.name} (-${state.settings.currency}${disc.toFixed(0)})`)
        }
      }
    } else if (p.type === 'flat' && base >= Number(p.minSpend || 0)) {
      const disc = Math.min(base - total, Number(p.value || 0))
      if (disc > 0) {
        total += disc
        applied.push(`${p.name} (-${state.settings.currency}${disc.toFixed(0)})`)
      }
    } else if (p.type === 'b1g1') {
      const units = []
      for (const it of state.cart) {
        if (!p.cats || !p.cats.length || p.cats.includes(it.cat)) {
          const net = it.price * (1 - (it.discountPct || 0) / 100)
          for (let q = 0; q < it.qty; q++) units.push(net)
        }
      }
      if (units.length >= 2) {
        units.sort((a, b) => a - b)
        const freeCnt = Math.floor(units.length / 2)
        const disc = units.slice(0, freeCnt).reduce((a, b) => a + b, 0)
        if (disc > 0) {
          total += disc
          applied.push(`${p.name} (-${state.settings.currency}${disc.toFixed(0)})`)
        }
      }
    } else if (p.type === 'pct' && base >= Number(p.minSpend || 0)) {
      const disc = Math.max(0, ((base - total) * Number(p.value || 0)) / 100)
      if (disc > 0) {
        total += disc
        applied.push(`${p.name} (-${state.settings.currency}${disc.toFixed(0)})`)
      }
    }
  }
  if (state.appliedCoupon && state.appliedCoupon.active && base >= Number(state.appliedCoupon.minSpend || 0)) {
    const cp = state.appliedCoupon
    const cDisc =
      cp.type === 'pct'
        ? Math.max(0, ((base - total) * Number(cp.value || 0)) / 100)
        : Math.min(Math.max(0, base - total), Number(cp.value || 0))
    if (cDisc > 0) {
      total += cDisc
      applied.push(`Coupon ${cp.code} (-${state.settings.currency}${cDisc.toFixed(0)})`)
    }
  }
  return { amount: Number(total.toFixed(2)), applied }
})
const cartTax = computed(
  () => (Math.max(0, cartSubtotal.value - cartDiscount.value - cartPromo.value.amount) * state.settings.taxRate) / 100
)
const cartTotal = computed(() => {
  const raw = Math.max(0, cartSubtotal.value - cartDiscount.value - cartPromo.value.amount) + cartTax.value
  return state.settings.rounding ? Math.round(raw) : raw
})

const todayStr = () => new Date().toISOString().slice(0, 10)

const todaySales = computed(() => {
  const today = todayStr()
  return state.orders
    .filter((o) => o.status === 'Paid' && (!o.date || o.date === today))
    .reduce((sum, o) => {
      if (o.total != null) return sum + Number(o.total)
      return sum + o.items.reduce((s, i) => s + i.price * (1 - (i.discountPct || 0) / 100) * i.qty, 0) * (1 + state.settings.taxRate / 100)
    }, 0)
})
const paidTxCount = computed(() => {
  const today = todayStr()
  return state.orders.filter((o) => o.status === 'Paid' && (!o.date || o.date === today)).length
})
const lowStockCount = computed(() => state.products.filter((p) => p.stock <= p.reorder).length)

const LOCAL_BATCHES_KEY = 'velopos_batches_v1'

export function batchDaysLeft(exp) {
  if (!exp) return 9999
  const t = new Date(`${exp}T23:59:59`).getTime()
  return Math.ceil((t - Date.now()) / 86400000)
}

export function batchStatus(b) {
  const d = batchDaysLeft(b && b.expiry_date)
  return d <= 0 ? 'Expired' : d <= 30 ? 'Near Expiry' : 'Valid'
}

export function productBatches(p) {
  return Array.isArray(p && p.batches)
    ? [...p.batches].sort((a, b) => String(a.expiry_date || '9999-12-31').localeCompare(String(b.expiry_date || '9999-12-31')))
    : []
}

export function fefoBatch(p) {
  return productBatches(p).find((b) => Number(b.qty || 0) > 0 && batchDaysLeft(b.expiry_date) > 0) || null
}

export function expirySummary(p) {
  const bs = productBatches(p).filter((b) => Number(b.qty || 0) > 0)
  if (!bs.length) {
    return { count: 0, expiredCount: 0, nearCount: 0, nearestExpiry: '', nearestDays: 9999, allExpired: false }
  }
  let exp = 0
  let near = 0
  for (const b of bs) {
    const d = batchDaysLeft(b.expiry_date)
    if (d <= 0) exp++
    else if (d <= 30) near++
  }
  const first = bs[0]
  return {
    count: bs.length,
    expiredCount: exp,
    nearCount: near,
    nearestExpiry: first.expiry_date || '',
    nearestDays: batchDaysLeft(first.expiry_date),
    allExpired: exp === bs.length,
  }
}

export function saveBatches() {
  try {
    const map = {}
    for (const p of state.products) {
      if (Array.isArray(p.batches) && p.batches.length) {
        map[p.item_code] = { has_batch_no: Boolean(p.has_batch_no), batches: p.batches }
      }
    }
    localStorage.setItem(LOCAL_BATCHES_KEY, JSON.stringify(map))
  } catch { }
}

export function loadBatches() {
  try {
    const map = JSON.parse(localStorage.getItem(LOCAL_BATCHES_KEY) || '{}')
    for (const p of state.products) {
      if (map[p.item_code] && Array.isArray(map[p.item_code].batches)) {
        p.has_batch_no = true
        p.batches = map[p.item_code].batches
      }
    }
  } catch { }
}

export const allBatches = computed(() => {
  const out = []
  for (const p of state.products) {
    for (const b of productBatches(p)) {
      const d = batchDaysLeft(b.expiry_date)
      out.push({
        item_id: p.id,
        item_code: p.item_code,
        item_name: p.name,
        batch_id: b.batch_id,
        mfg_date: b.mfg_date || '',
        expiry_date: b.expiry_date || '',
        qty: Number(b.qty || 0),
        days: d,
        status: d <= 0 ? 'Expired' : d <= 30 ? 'Near Expiry' : 'Valid',
      })
    }
  }
  return out.sort((a, b) => a.days - b.days)
})

export const expiryAlerts = computed(() => allBatches.value.filter((b) => b.qty > 0 && b.days <= 30))

export async function createBatchInErp(payload) {
  const prod = state.products.find((p) => p.item_code === payload.item_code || p.id === payload.item_id)
  if (!prod) throw new Error('Item not found')
  const entry = {
    batch_id: String(payload.batch_id || '').trim(),
    mfg_date: payload.mfg_date || '',
    expiry_date: payload.expiry_date || '',
    qty: Math.max(0, Number(payload.qty) || 0),
  }
  if (!entry.batch_id || !entry.expiry_date) throw new Error('Batch ID and Expiry Date are required')
  if (state.backendConnected) {
    try {
      await frappePost('velopos.api.create_batch', {
        item_code: prod.item_code,
        batch_id: entry.batch_id,
        manufacturing_date: entry.mfg_date,
        expiry_date: entry.expiry_date,
        qty: entry.qty,
      })
    } catch { }
  }
  prod.has_batch_no = true
  if (!Array.isArray(prod.batches)) prod.batches = []
  const ex = prod.batches.find((b) => b.batch_id === entry.batch_id)
  if (ex) {
    ex.qty = Number(ex.qty || 0) + entry.qty
    ex.expiry_date = entry.expiry_date
    ex.mfg_date = entry.mfg_date || ex.mfg_date
  } else {
    prod.batches.push(entry)
  }
  prod.stock = Number(prod.stock || 0) + entry.qty
  saveBatches()
  return entry
}

export function writeOffBatch(itemCode, batchId) {
  const prod = state.products.find((p) => p.item_code === itemCode)
  if (!prod || !Array.isArray(prod.batches)) return
  const b = prod.batches.find((x) => x.batch_id === batchId)
  if (!b || b.qty <= 0) return
  const lost = Number(b.qty || 0)
  b.qty = 0
  prod.stock = Math.max(0, Number(prod.stock || 0) - lost)
  saveBatches()
  toast(`Written off ${lost} expired unit(s) from batch ${batchId}`, 'warn')
}

function setTheme(themeId) {
  state.theme = themeId
  localStorage.setItem(THEME_STORAGE_KEY, themeId)
  if (themeId) {
    document.documentElement.setAttribute('data-theme', themeId)
  } else {
    document.documentElement.removeAttribute('data-theme')
  }
}

function toast(msg, type = 'info') {
  const id = Date.now() + Math.random()
  state.toasts.push({ id, msg, type })
  setTimeout(() => {
    const idx = state.toasts.findIndex((t) => t.id === id)
    if (idx !== -1) state.toasts.splice(idx, 1)
  }, 3200)
}

function addToCart(product, extra = {}) {
  if (state.settings.validateStock && product.stock <= 0) {
    toast(`${product.name} is out of stock`, 'err')
    return
  }
  let chosenBatch = extra.batch_no || ''
  if (Array.isArray(product.batches) && product.batches.length) {
    if (chosenBatch) {
      const mb = product.batches.find((b) => b.batch_id === chosenBatch)
      if (mb && batchDaysLeft(mb.expiry_date) <= 0) {
        toast(`Expired stock blocked: Batch ${chosenBatch} expired on ${mb.expiry_date}`, 'err')
        return
      }
    } else {
      const fefo = fefoBatch(product)
      if (!fefo) {
        toast(`Expired stock warning: All batches of ${product.name} are expired or empty`, 'err')
        return
      }
      chosenBatch = fefo.batch_id
      const dl = batchDaysLeft(fefo.expiry_date)
      if (dl <= 30) toast(`Near-expiry FEFO batch ${chosenBatch} (${dl}d left) selected for ${product.name}`, 'warn')
    }
  }
  const existing = state.cart.find((i) => i.id === product.id)
  if (existing) {
    if (state.settings.validateStock && existing.qty >= product.stock) {
      toast(`Only ${product.stock} in stock for ${product.name}`, 'warn')
      return
    }
    existing.qty++
    if (chosenBatch) existing.batch_no = chosenBatch
    if (extra.serial_no) existing.serial_no = existing.serial_no ? `${existing.serial_no}\n${extra.serial_no}` : extra.serial_no
  } else {
    state.cart.push({
      ...product,
      qty: 1,
      discountPct: extra.discountPct ?? product.discountPct ?? 0,
      uom: product.uom || 'Nos',
      batch_no: chosenBatch,
      serial_no: extra.serial_no || '',
    })
  }
}

function updateCartItem(productId, patch) {
  const item = state.cart.find((i) => i.id === productId)
  if (!item) return
  if (patch.qty !== undefined) {
    const q = Math.max(0, Number(patch.qty) || 0)
    if (q <= 0) {
      removeFromCart(productId)
      return
    }
    const prod = state.products.find((p) => p.id === productId)
    if (state.settings.validateStock && prod && q > prod.stock) {
      toast(`Max available stock is ${prod.stock}`, 'warn')
      return
    }
    item.qty = q
  }
  if (patch.price !== undefined) item.price = Math.max(0, Number(patch.price) || 0)
  if (patch.discountPct !== undefined) item.discountPct = Math.max(0, Math.min(100, Number(patch.discountPct) || 0))
  if (patch.uom !== undefined) item.uom = patch.uom
  if (patch.batch_no !== undefined) item.batch_no = patch.batch_no
  if (patch.serial_no !== undefined) item.serial_no = patch.serial_no
}

function removeFromCart(productId) {
  const idx = state.cart.findIndex((i) => i.id === productId)
  if (idx !== -1) state.cart.splice(idx, 1)
}

function changeQty(productId, delta) {
  const idx = state.cart.findIndex((i) => i.id === productId)
  if (idx === -1) return
  const item = state.cart[idx]
  const prod = state.products.find((p) => p.id === productId)
  const nextQty = item.qty + delta
  if (nextQty <= 0) {
    state.cart.splice(idx, 1)
  } else if (state.settings.validateStock && prod && nextQty > prod.stock) {
    toast(`Max available stock is ${prod.stock}`, 'warn')
  } else {
    item.qty = nextQty
  }
}

function clearCart() {
  state.cart = []
  state.discountPct = 0
  state.appliedCoupon = null
}

function holdCurrentOrder() {
  if (!state.cart.length) return
  state.heldOrders.unshift({
    id: `HOLD-${Date.now().toString().slice(-4)}`,
    cust: state.selectedCustomer?.name || 'Walk-in Customer',
    time: new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }),
    items: state.cart.map((i) => ({ ...i })),
  })
  clearCart()
  toast('Order placed on hold', 'warn')
}

function resumeHeldOrder(holdId) {
  const idx = state.heldOrders.findIndex((h) => h.id === holdId)
  if (idx === -1) return
  const [held] = state.heldOrders.splice(idx, 1)
  state.cart = held.items.map((i) => ({ ...i }))
  toast(`Resumed ${held.id}`, 'ok')
}

const LOCAL_CARDS_KEY = 'velopos_loyalty_cards_v1'

export const MEMBERSHIP_PLANS = reactive({
  Silver: {
    key: 'Silver',
    name: 'Silver Plan',
    subtitle: 'Free Entry · Everyday Rewards',
    fee: 'FREE (₹0)',
    minSpend: 0,
    nextTier: 'Gold',
    nextSpend: 10000,
    pointsPer100: 1,
    discountPct: 2,
    upgradeBonus: 25,
    description:
      '100% free entry membership activated instantly on your first visit. Earn points on every bill and unlock automatic Gold & Platinum upgrades through purchases.',
    benefits: [
      '100% Free enrollment — ₹0 joining or annual fee',
      'Earn 1 loyalty point per ₹100 spent (1 pt = ₹1 value)',
      '2% instant member discount on eligible POS bills',
      '25 welcome bonus points + digital QR membership card',
      'Auto-upgrade to Gold FREE once purchases reach ₹10,000',
    ],
  },
  Gold: {
    key: 'Gold',
    name: 'Gold Plan',
    subtitle: '₹10,000+ Spend · Preferred Member',
    fee: 'FREE Upgrade',
    minSpend: 10000,
    nextTier: 'Platinum',
    nextSpend: 25000,
    pointsPer100: 2,
    discountPct: 5,
    upgradeBonus: 100,
    description:
      'Unlocked automatically and FREE when cumulative purchases reach ₹10,000. Enjoy double points, 5% instant savings, and priority service.',
    benefits: [
      'FREE automatic upgrade at ₹10,000 cumulative spend',
      'Earn 2x loyalty points (2 pts per ₹100 spent)',
      '5% instant member discount on eligible POS bills',
      '100 upgrade bonus points + 2x birthday month points',
      'Priority checkout lane & extended 30-day easy returns',
    ],
  },
  Platinum: {
    key: 'Platinum',
    name: 'Platinum Plan',
    subtitle: '₹25,000+ Spend · VIP Elite',
    fee: 'FREE Upgrade',
    minSpend: 25000,
    nextTier: null,
    nextSpend: null,
    pointsPer100: 3,
    discountPct: 10,
    upgradeBonus: 250,
    description:
      'Top-tier VIP membership unlocked automatically and FREE at ₹25,000 cumulative spend. Maximum 3x rewards, 10% storewide discount, and exclusive VIP offers.',
    benefits: [
      'FREE automatic upgrade at ₹25,000 cumulative spend',
      'Earn 3x loyalty points (3 pts per ₹100 spent)',
      '10% VIP discount across storewide POS purchases',
      '250 upgrade bonus points + exclusive festival flash offers',
      'Free express returns/exchanges & early access to new arrivals',
    ],
  },
})

export const TIER_ORDER = ['Silver', 'Gold', 'Platinum']

export function tierForSpend(spent) {
  const amt = Number(spent || 0)
  if (amt >= 25000) return 'Platinum'
  if (amt >= 10000) return 'Gold'
  return 'Silver'
}

export function resolveCustomerTier(cust) {
  const explicit = cust?.custom_membership_type || cust?.tier
  const bySpend = tierForSpend(cust?.spent)
  return TIER_ORDER.indexOf(explicit) > TIER_ORDER.indexOf(bySpend) ? explicit : bySpend
}

export function getTierProgress(spent, tier) {
  const n = Number(spent || 0)
  const plan = MEMBERSHIP_PLANS[tier] || MEMBERSHIP_PLANS[tierForSpend(n)] || MEMBERSHIP_PLANS.Silver
  if (!plan.nextTier || !plan.nextSpend) {
    return { tier: plan.key, nextTier: null, spent: n, remaining: 0, pct: 100 }
  }
  const remaining = Math.max(0, plan.nextSpend - n)
  const min = plan.minSpend || 0
  const span = Math.max(1, plan.nextSpend - min)
  const pct = Math.max(0, Math.min(100, Math.round(((n - min) / span) * 100)))
  return { tier: plan.key, nextTier: plan.nextTier, spent: n, remaining, pct }
}

export function applyMemberDiscount(cust) {
  if (!cust || !state.settings.orderDiscount) return
  const tier = resolveCustomerTier(cust)
  const plan = MEMBERSHIP_PLANS[tier]
  if (plan && state.permissions.can_discount) {
    state.discountPct = plan.discountPct
  }
}

export function persistLocalCard(custKey, patch) {
  try {
    const map = JSON.parse(localStorage.getItem(LOCAL_CARDS_KEY) || '{}')
    map[custKey] = { ...(map[custKey] || {}), ...patch }
    localStorage.setItem(LOCAL_CARDS_KEY, JSON.stringify(map))
  } catch { }
}

const LOCAL_EXTRAS_KEY = 'velopos_loyalty_extras_v1'

export function saveExtras() {
  try {
    localStorage.setItem(
      LOCAL_EXTRAS_KEY,
      JSON.stringify({
        giftCards: state.giftCards,
        loyaltyConfig: state.loyaltyConfig,
        promotions: state.promotions,
        coupons: state.coupons,
        suppliers: state.suppliers,
        purchaseOrders: state.purchaseOrders,
        offlineQueue: state.offlineQueue,
      })
    )
  } catch { }
}

export function loadExtras() {
  try {
    const d = JSON.parse(localStorage.getItem(LOCAL_EXTRAS_KEY) || 'null')
    if (d) {
      if (Array.isArray(d.giftCards) && d.giftCards.length) state.giftCards = d.giftCards
      if (d.loyaltyConfig) Object.assign(state.loyaltyConfig, d.loyaltyConfig)
      if (Array.isArray(d.promotions) && d.promotions.length) state.promotions = d.promotions
      if (Array.isArray(d.coupons) && d.coupons.length) state.coupons = d.coupons
      if (Array.isArray(d.suppliers) && d.suppliers.length) state.suppliers = d.suppliers
      if (Array.isArray(d.purchaseOrders) && d.purchaseOrders.length) state.purchaseOrders = d.purchaseOrders
      if (Array.isArray(d.offlineQueue)) state.offlineQueue = d.offlineQueue
    }
  } catch { }
}

export async function syncOfflineQueue() {
  if (!state.offlineQueue.length) {
    toast('No offline invoices pending sync', 'info')
    return
  }
  if (state.offlineSimulated || !navigator.onLine) {
    toast('Currently offline — turn off Offline Simulation or reconnect internet to sync', 'warn')
    return
  }
  let synced = 0
  const rem = []
  for (const inv of state.offlineQueue) {
    try {
      if (state.backendConnected) {
        const res = await frappePost('velopos.api.create_pos_invoice', { order: inv })
        const newId = res?.message?.invoice || inv.id
        const existing = state.orders.find((o) => o.id === inv.id)
        if (existing) {
          existing.id = newId
          existing.offline = false
        }
      } else {
        const existing = state.orders.find((o) => o.id === inv.id)
        if (existing) existing.offline = false
      }
      synced++
    } catch {
      rem.push(inv)
    }
  }
  state.offlineQueue = rem
  saveExtras()
  toast(`Synced ${synced} offline invoice(s)${rem.length ? ` (${rem.length} remaining)` : ''}`, 'ok')
}

if (typeof window !== 'undefined') {
  window.addEventListener('online', () => {
    if (state.offlineQueue.length && !state.offlineSimulated) syncOfflineQueue()
  })
}

export function ensureQrLibrary() {
  return new Promise((resolve, reject) => {
    if (window.QRCode) {
      resolve()
      return
    }
    const sc = document.createElement('script')
    sc.src = 'https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js'
    sc.onload = () => (window.QRCode ? resolve() : reject(new Error('QR unavailable')))
    sc.onerror = () => reject(new Error('QR load failed'))
    document.head.appendChild(sc)
  })
}

export function sendWhatsAppReceipt(order) {
  if (!order) return
  const cur = state.settings.currency || '₹'
  const co = state.settings.company || 'VeloPOS'
  const c = state.customers.find((x) => x.name === order.cust || x.customer_id === order.customer_id)
  const ph = String(order.phone || (c && c.phone) || '').replace(/\D/g, '')
  const wa = ph.length === 10 ? '91' + ph : ph
  const tier = c ? resolveCustomerTier(c) : 'Silver'
  const prog = c ? getTierProgress(c.spent, tier) : null
  const lines = [
    `*${co} · Digital Tax Receipt*`,
    `Invoice: *${order.id}* · ${order.date || ''} ${order.time || ''}`,
    `Customer: *${order.cust}* (${tier} Member)`,
    '',
    '*Items:*',
    ...(order.items || []).map(
      (it) =>
        `• ${it.name} × ${it.qty} = ${cur}${(Number(it.price || 0) * (1 - Number(it.discountPct || 0) / 100) * Number(it.qty || 1)).toFixed(2)}`
    ),
    '',
  ]
  if (order.promoAmount > 0) lines.push(`Promo Savings: -${cur}${Number(order.promoAmount).toFixed(2)}`)
  lines.push(`*Total Paid (${order.pay}): ${cur}${Number(order.total || 0).toFixed(2)}*`)
  if (c) {
    lines.push(`Loyalty Balance: *${c.loyalty || 0} pts* (${cur}${c.loyalty || 0})`)
    if (prog && prog.nextTier) {
      lines.push(`Next FREE Upgrade: Spend ${cur}${prog.remaining.toLocaleString('en-IN')} more for *${prog.nextTier}*!`)
    }
  }
  lines.push('', 'Thank you for shopping with us!')
  const url = wa
    ? `https://wa.me/${wa}?text=${encodeURIComponent(lines.join('\n'))}`
    : `https://wa.me/?text=${encodeURIComponent(lines.join('\n'))}`
  window.open(url, '_blank', 'noopener')
  toast(`Opened WhatsApp receipt for ${order.id}`, 'ok')
}

export function ensureRefCode(cust) {
  if (!cust) return ''
  if (cust.referralCode) return cust.referralCode
  const base = (cust.name || 'VP').replace(/[^A-Za-z]/g, '').slice(0, 4).toUpperCase() || 'VELO'
  const num = String(
    (Math.abs([...String(cust.customer_id || cust.name || '1')].reduce((a, ch) => a * 31 + ch.charCodeAt(0), 7)) % 9000) + 1000
  )
  cust.referralCode = `REF-${base}${num}`
  return cust.referralCode
}

export function isBirthdayMonth(cust) {
  if (!cust || !cust.birthday) return false
  const m = parseInt(String(cust.birthday).split('-')[1], 10)
  return m === new Date().getMonth() + 1
}

export function daysToExpiry(cust) {
  if (!cust || !cust.pointsExpiry) return 999
  return Math.ceil((new Date(cust.pointsExpiry).getTime() - Date.now()) / 86400000)
}

export function nextExpiryDate() {
  const d = new Date()
  d.setMonth(d.getMonth() + (Number(state.loyaltyConfig.pointsExpiryMonths) || 12))
  return d.toISOString().slice(0, 10)
}

export function applyReferral(code, newCust) {
  const clean = String(code || '').trim().toUpperCase()
  if (!clean) return null
  const ref = state.customers.find((c) => ensureRefCode(c).toUpperCase() === clean)
  if (!ref || ref === newCust) return null
  const pts = Number(state.loyaltyConfig.referralBonusPts || 50)
  ref.loyalty = (ref.loyalty || 0) + pts
  ref.referrals = (ref.referrals || 0) + 1
  newCust.loyalty = (newCust.loyalty || 0) + pts
  newCust.referredBy = ref.name
  return { referrer: ref.name, pts }
}

export function issueGiftCard(amount, holder, note = '') {
  const amt = Math.max(100, Number(amount) || 500)
  const code = `GC-${Date.now().toString().slice(-4)}-${Math.random().toString(36).slice(2, 6).toUpperCase()}`
  const exp = new Date()
  exp.setFullYear(exp.getFullYear() + 1)
  const card = {
    code,
    amount: amt,
    balance: amt,
    holder: holder || 'Open Bearer',
    note,
    status: 'Active',
    issued: new Date().toISOString().slice(0, 10),
    expiry: exp.toISOString().slice(0, 10),
  }
  state.giftCards.unshift(card)
  saveExtras()
  return card
}

export function findGiftCard(code) {
  const clean = String(code || '').trim().toUpperCase()
  return state.giftCards.find((g) => g.code.toUpperCase() === clean && g.status === 'Active' && g.balance > 0) || null
}

export function creditWallet(custName, amt) {
  const c = state.customers.find((x) => x.name === custName || x.customer_id === custName)
  if (!c) return false
  c.wallet = Number(((c.wallet || 0) + Number(amt || 0)).toFixed(2))
  if (state.selectedCustomer && (state.selectedCustomer.customer_id || state.selectedCustomer.name) === (c.customer_id || c.name)) {
    state.selectedCustomer.wallet = c.wallet
  }
  persistLocalCard(c.customer_id || c.name, { wallet: c.wallet })
  return true
}

export async function frappePost(method, body) {
  const res = await fetch(`/api/method/${method}`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'X-Frappe-CSRF-Token': window.csrf_token || '',
    },
    body: JSON.stringify(body),
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({}))
    let msg = err.exception || err.message || 'Request failed'
    if (err._server_messages) {
      try {
        const msgs = JSON.parse(err._server_messages)
        const first = typeof msgs[0] === 'string' ? JSON.parse(msgs[0]) : msgs[0]
        if (first?.message) msg = first.message.replace(/<[^>]+>/g, '')
      } catch { }
    }
    throw new Error(msg)
  }
  return res.json()
}

async function completeCheckout(paymentOrOpts) {
  if (!state.cart.length) return null
  if (!state.selectedCustomer) {
    toast('Please select a customer before checkout', 'warn')
    return null
  }
  const opts = typeof paymentOrOpts === 'string' ? { pay: paymentOrOpts } : paymentOrOpts || {}
  const saveAsDraft = Boolean(opts.saveAsDraft)
  const payments = Array.isArray(opts.payments) && opts.payments.length ? opts.payments : null
  const primaryPay = payments
    ? payments.length > 1
      ? payments.map((p) => p.mode_of_payment).join(' + ')
      : payments[0].mode_of_payment
    : opts.pay || 'Cash'

  const loyaltyPoints = Math.max(0, Math.floor(Number(opts.loyaltyPoints || 0)))
  const loyaltyAmount = Math.max(0, Number(opts.loyaltyAmount || 0))
  const walletAmount = Math.max(0, Number(opts.walletAmount || 0))
  const giftCardAmount = Math.max(0, Number(opts.giftCardAmount || 0))
  const giftCardCode = opts.giftCardCode || ''
  const netTotal = Math.max(0, cartTotal.value - loyaltyAmount - walletAmount - giftCardAmount)

  const now = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  const payload = {
    cust: state.selectedCustomer.name,
    customer_id: state.selectedCustomer.customer_id || state.selectedCustomer.name,
    phone: state.selectedCustomer.phone && state.selectedCustomer.phone !== '—' ? state.selectedCustomer.phone : '',
    time: now,
    date: new Date().toISOString().slice(0, 10),
    items: state.cart.map((i) => ({
      name: i.name,
      item_code: i.item_code,
      qty: i.qty,
      price: i.price,
      discountPct: i.discountPct || 0,
      uom: i.uom || 'Nos',
      batch_no: i.batch_no || '',
      serial_no: i.serial_no || '',
    })),
    pay: primaryPay,
    payments: payments || [{ mode_of_payment: primaryPay, amount: netTotal }],
    discountPct: state.discountPct || 0,
    promoDiscount: cartPromo.value.amount || 0,
    promoAmount: cartPromo.value.amount || 0,
    promoNames: cartPromo.value.applied || [],
    couponCode: state.appliedCoupon?.code || '',
    couponDiscount: state.appliedCoupon ? Number(state.appliedCoupon.value || 0) : 0,
    giftCardCode,
    giftCardAmount,
    walletAmount,
    loyalty_points: loyaltyPoints,
    loyalty_amount: loyaltyAmount,
    writeOff: Number(opts.writeOff || 0),
    total: netTotal,
    status: saveAsDraft ? 'Draft' : 'Paid',
  }

  try {
    const isOffline = state.offlineSimulated || !navigator.onLine
    let invId = `${isOffline ? 'OFF' : 'POS'}-INV-${Date.now().toString().slice(-4)}`
    let queuedOffline = false
    let erpLoyaltyPts = null
    if (state.backendConnected && !isOffline) {
      try {
        const data = await frappePost('velopos.api.create_pos_invoice', { order: payload })
        invId = data.message?.invoice || invId
        if (data.message?.loyalty_points != null) erpLoyaltyPts = Number(data.message.loyalty_points)
      } catch (err) {
        if (!navigator.onLine && state.settings.offlineMode) {
          queuedOffline = true
          invId = `OFF-INV-${Date.now().toString().slice(-4)}`
        } else {
          throw err
        }
      }
    } else if (isOffline && state.settings.offlineMode) {
      queuedOffline = true
    }
    const createdOrder = {
      ...payload,
      id: invId,
      cashier: state.cashier.name || 'Cashier',
      offline: queuedOffline,
    }
    if (queuedOffline) {
      state.offlineQueue.unshift(createdOrder)
      saveExtras()
    }
    if (state.appliedCoupon) {
      state.appliedCoupon.uses = (state.appliedCoupon.uses || 0) + 1
      saveExtras()
    }
    state.lastOrder = createdOrder
    state.orders.unshift(createdOrder)
    if (!saveAsDraft) {
      for (const ci of state.cart) {
        const prod = state.products.find((p) => p.id === ci.id)
        if (prod) {
          prod.stock = Math.max(0, prod.stock - ci.qty)
          if (Array.isArray(prod.batches) && prod.batches.length) {
            const tb = (ci.batch_no && prod.batches.find((b) => b.batch_id === ci.batch_no)) || fefoBatch(prod)
            if (tb) tb.qty = Math.max(0, Number(tb.qty || 0) - ci.qty)
          }
        }
      }
      saveBatches()
      const prevTier = resolveCustomerTier(state.selectedCustomer)
      const tierCfg = MEMBERSHIP_PLANS[prevTier] || MEMBERSHIP_PLANS.Silver
      const billAmt = cartTotal.value
      const isBday = state.loyaltyConfig.birthday2x && isBirthdayMonth(state.selectedCustomer)
      const baseEarned = Math.floor(billAmt / 100) * tierCfg.pointsPer100
      const earned = isBday ? baseEarned * 2 : baseEarned
      const festBonus =
        state.loyaltyConfig.festivalActive && billAmt >= Number(state.loyaltyConfig.festivalMinSpend || 1500)
          ? Number(state.loyaltyConfig.festivalBonusPts || 50)
          : 0
      if (walletAmount > 0) {
        state.selectedCustomer.wallet = Math.max(0, Number(((state.selectedCustomer.wallet || 0) - walletAmount).toFixed(2)))
        const custInList = state.customers.find((c) => (c.customer_id || c.name) === (state.selectedCustomer.customer_id || state.selectedCustomer.name))
        if (custInList) custInList.wallet = state.selectedCustomer.wallet
      }
      if (giftCardCode && giftCardAmount > 0) {
        const gc = findGiftCard(giftCardCode)
        if (gc) {
          gc.balance = Math.max(0, Number((gc.balance - giftCardAmount).toFixed(2)))
          if (gc.balance <= 0) gc.status = 'Redeemed'
          saveExtras()
        }
      }
      state.selectedCustomer.spent = (state.selectedCustomer.spent || 0) + billAmt
      state.selectedCustomer.orders = (state.selectedCustomer.orders || 0) + 1
      if (erpLoyaltyPts !== null) state.selectedCustomer.loyalty = erpLoyaltyPts
      state.selectedCustomer.pointsExpiry = nextExpiryDate()
      const newTier = resolveCustomerTier(state.selectedCustomer)
      let bonus = 0
      const custKey = state.selectedCustomer.customer_id || state.selectedCustomer.name
      if (TIER_ORDER.indexOf(newTier) > TIER_ORDER.indexOf(prevTier)) {
        state.selectedCustomer.custom_membership_type = newTier
        bonus = MEMBERSHIP_PLANS[newTier].upgradeBonus || 0
        if (state.backendConnected && state.selectedCustomer.custom_loyalty_card_no) {
          frappePost('velopos.api.save_loyalty_card', {
            customer: custKey,
            card_no: state.selectedCustomer.custom_loyalty_card_no,
            membership_type: newTier,
            card_status: 'Active',
          }).catch(() => { })
        }
        toast(`Upgraded ${state.selectedCustomer.name} to ${newTier} Plan (FREE)! +${bonus} bonus pts`, 'ok')
      }
      state.selectedCustomer.loyalty = Math.max(
        0,
        (state.selectedCustomer.loyalty || 0) - loyaltyPoints + earned + festBonus + bonus
      )
      persistLocalCard(custKey, {
        custom_membership_type: state.selectedCustomer.custom_membership_type || newTier,
        wallet: state.selectedCustomer.wallet || 0,
        pointsExpiry: state.selectedCustomer.pointsExpiry,
      })
    }
    clearCart()
    applyMemberDiscount(state.selectedCustomer)
    toast(
      saveAsDraft
        ? `Draft invoice ${invId} saved`
        : `Invoice ${invId} submitted in ERPNext (${primaryPay})`,
      'ok'
    )
    return createdOrder
  } catch (e) {
    toast(`ERPNext Invoice error: ${e.message}`, 'err')
    return null
  }
}

async function lookupBarcodeInErp(code) {
  const data = await frappePost('velopos.api.lookup_barcode', { code })
  return data.message
}

async function createCustomerInErp(cust) {
  const data = await frappePost('velopos.api.create_customer', cust)
  return data.message
}

async function createItemInErp(item) {
  const data = await frappePost('velopos.api.create_item', item)
  return data.message
}

async function bulkImportItemsInErp(rows) {
  const data = await frappePost('velopos.api.bulk_import_items', { rows })
  return data.message
}

async function bulkImportCustomersInErp(rows) {
  const data = await frappePost('velopos.api.bulk_import_customers', { rows })
  return data.message
}

async function createProfileInErp(profile) {
  const data = await frappePost('velopos.api.create_pos_profile', profile)
  return data.message
}

async function updateProfileInErp(profile) {
  const data = await frappePost('velopos.api.update_pos_profile', profile)
  return data.message
}

async function toggleProfileInErp(name, active) {
  await frappePost('velopos.api.toggle_pos_profile', { name, active: active ? 1 : 0 })
}

async function submitInvoiceInErp(invoiceId) {
  return frappePost('velopos.api.submit_pos_invoice', { invoice_id: invoiceId })
}

async function cancelInvoiceInErp(invoiceId) {
  return frappePost('velopos.api.cancel_pos_invoice', { invoice_id: invoiceId })
}

async function returnInvoiceInErp(invoiceId, reason = '') {
  return frappePost('velopos.api.create_return_invoice', { invoice_id: invoiceId, reason })
}

async function saveSettingsInErp(settings) {
  return frappePost('velopos.api.save_pos_settings', { settings })
}

async function saveRolePermissionsInErp(rolePermissions) {
  const data = await frappePost('velopos.api.save_role_permissions', { role_permissions: rolePermissions })
  if (data.message?.role_permissions) {
    state.rolePermissions = data.message.role_permissions
    if (state.rolePermissions[state.posRole]) {
      state.permissions = { ...state.permissions, ...state.rolePermissions[state.posRole] }
    }
  }
  return data.message
}

async function assignUserPosRoleInErp(userId, posRole) {
  const data = await frappePost('velopos.api.assign_user_pos_role', { user_id: userId, pos_role: posRole })
  return data.message
}

async function createOpeningEntryInErp(posProfile, openingAmount) {
  const data = await frappePost('velopos.api.create_pos_opening_entry', {
    pos_profile: posProfile,
    opening_amount: openingAmount,
  })
  return data.message
}

async function createClosingEntryInErp(closingAmount) {
  const data = await frappePost('velopos.api.create_pos_closing_entry', {
    closing_amount: closingAmount,
  })
  return data.message
}

async function loadMoreShiftEntries(entryType = 'opening', pageLength = 20) {
  const list = entryType === 'closing' ? state.closingEntries : state.openingEntries
  const data = await frappePost('velopos.api.get_shift_entries', {
    entry_type: entryType,
    start: list.length,
    page_length: pageLength,
  })
  const msg = data.message || {}
  const rows = Array.isArray(msg.entries) ? msg.entries : []
  const existing = new Set(list.map((e) => e.id))
  for (const r of rows) {
    if (!existing.has(r.id)) list.push(r)
  }
  return Boolean(msg.has_more)
}

async function loadFromFrappe() {
  state.loading = true
  try {
    const res = await fetch('/api/method/velopos.api.get_pos_bootstrap')
    if (!res.ok) return
    const data = await res.json()
    const msg = data.message
    if (!msg) return
    state.backendConnected = true
    if (msg.user) state.cashier = msg.user
    if (msg.pos_role) state.posRole = msg.pos_role
    if (msg.permissions) state.permissions = { ...state.permissions, ...msg.permissions }
    if (msg.role_permissions) state.rolePermissions = msg.role_permissions
    if (Array.isArray(msg.staff_users)) state.staffUsers = msg.staff_users
    if (Array.isArray(msg.cashiers) && msg.cashiers.length) state.cashiers = msg.cashiers
    else if (msg.user) state.cashiers = [msg.user]
    if (msg.company) state.settings.company = msg.company
    if (Array.isArray(msg.companies)) state.companies = msg.companies
    if (Array.isArray(msg.customer_groups)) state.customerGroups = msg.customer_groups
    if (Array.isArray(msg.item_groups)) state.itemGroups = msg.item_groups
    if (Array.isArray(msg.tax_templates)) state.taxTemplates = msg.tax_templates
    if (msg.tax_template_rates && typeof msg.tax_template_rates === 'object') state.taxTemplateRates = msg.tax_template_rates
    if (Array.isArray(msg.warehouses)) state.warehouses = msg.warehouses
    if (Array.isArray(msg.price_lists)) state.priceLists = msg.price_lists
    if (Array.isArray(msg.currencies)) state.currencies = msg.currencies
    if (Array.isArray(msg.uoms) && msg.uoms.length) state.uoms = msg.uoms
    if (msg.currency) state.settings.currency = msg.currency
    if (Array.isArray(msg.suppliers)) state.suppliers = msg.suppliers
    if (Array.isArray(msg.purchase_orders)) state.purchaseOrders = msg.purchase_orders
    if (Array.isArray(msg.coupons) && msg.coupons.length) state.coupons = msg.coupons
    if (msg.loyalty_program?.collection_rules?.length) {
      for (const r of msg.loyalty_program.collection_rules) {
        const key = Object.keys(MEMBERSHIP_PLANS).find((k) => k.toLowerCase() === (r.tier_name || '').toLowerCase())
        if (key && MEMBERSHIP_PLANS[key]) {
          const cf = Number(r.collection_factor || 100)
          const ptsPer100 = cf > 0 ? Math.round((100 / cf) * 100) / 100 : 1
          MEMBERSHIP_PLANS[key].minSpend = Number(r.min_spent || 0)
          MEMBERSHIP_PLANS[key].pointsPer100 = ptsPer100
          MEMBERSHIP_PLANS[key].earnRateLabel = `${ptsPer100}x pts per ₹100`
        }
      }
    }
    if (msg.settings && typeof msg.settings === 'object') {
      Object.assign(state.settings, msg.settings)
    }
    state.products = Array.isArray(msg.items) ? msg.items : []
    if (Array.isArray(msg.batches) && msg.batches.length) {
      const byItem = {}
      for (const b of msg.batches) {
        const k = b.item || b.item_code
        if (!byItem[k]) byItem[k] = []
        byItem[k].push({
          batch_id: b.name || b.batch_id,
          mfg_date: b.manufacturing_date || b.mfg_date || '',
          expiry_date: b.expiry_date || '',
          qty: Number(b.batch_qty ?? b.qty ?? 0),
        })
      }
      for (const p of state.products) {
        if (byItem[p.item_code]) {
          p.has_batch_no = true
          p.batches = byItem[p.item_code]
        }
      }
    }
    loadBatches()
    state.customers = Array.isArray(msg.customers) ? msg.customers : []
    try {
      const savedCards = JSON.parse(localStorage.getItem(LOCAL_CARDS_KEY) || '{}')
      for (const cu of state.customers) {
        const lc = savedCards[cu.customer_id || cu.name]
        if (lc && lc.wallet != null) cu.wallet = Number(lc.wallet || 0)
      }
    } catch {}
    if (state.customers.length && !state.selectedCustomer) {
      state.selectedCustomer = state.customers[0]
    }
    state.orders = Array.isArray(msg.invoices) ? msg.invoices : []
    state.profiles = Array.isArray(msg.profiles) ? msg.profiles : []
    state.openingEntries = Array.isArray(msg.opening_entries) ? msg.opening_entries : []
    state.closingEntries = Array.isArray(msg.closing_entries) ? msg.closing_entries : []
    const openEntry = state.openingEntries.find((e) => e.status === 'Open')
    if (openEntry) {
      state.sessionOpen = true
      state.openingCash = Number(openEntry.amount || 0)
    } else if (state.openingEntries.length) {
      state.sessionOpen = false
      state.openingCash = 0
    }
  } catch {
    state.backendConnected = false
  } finally {
    loadExtras()
    state.loading = false
  }
}

export const store = {
  state,
  categories,
  cartCount,
  cartSubtotal,
  cartDiscount,
  cartPromo,
  cartTax,
  cartTotal,
  todaySales,
  paidTxCount,
  lowStockCount,
  setTheme,
  toast,
  addToCart,
  updateCartItem,
  removeFromCart,
  changeQty,
  clearCart,
  holdCurrentOrder,
  resumeHeldOrder,
  completeCheckout,
  lookupBarcodeInErp,
  createCustomerInErp,
  createItemInErp,
  bulkImportItemsInErp,
  bulkImportCustomersInErp,
  createProfileInErp,
  updateProfileInErp,
  toggleProfileInErp,
  submitInvoiceInErp,
  cancelInvoiceInErp,
  returnInvoiceInErp,
  saveSettingsInErp,
  saveRolePermissionsInErp,
  assignUserPosRoleInErp,
  createOpeningEntryInErp,
  createClosingEntryInErp,
  loadMoreShiftEntries,
  loadFromFrappe,
}
