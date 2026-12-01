import { reactive, computed } from 'vue'

const THEME_STORAGE_KEY = 'velopos_theme'

export const THEMES = [
  { id: '', label: 'Ocean Dark', color: '#4f8dff' },
  { id: 'light', label: 'Light', color: '#2f6fef' },
  { id: 'emerald', label: 'Emerald', color: '#2ecc8a' },
  { id: 'violet', label: 'Violet', color: '#a78bfa' },
  { id: 'rose', label: 'Rose', color: '#f472b6' },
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
  cashiers: [],
  companies: [],
  customerGroups: [],
  itemGroups: [],
  taxTemplates: [],
  currencies: [],
  settings: {
    company: '',
    currency: '₹',
    taxTemplate: 'GST 18% (In-State)',
    taxRate: 18,
    roundingMethod: 'Round to nearest ₹1',
    rounding: true,
    offlineMode: true,
    barcodeScanner: true,
    autoPrint: false,
    loyaltyProgram: true,
    validateStock: false,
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
  toasts: [],
  backendConnected: false,
  loading: true,
})

const categories = computed(() => ['All', ...new Set(state.products.map((p) => p.cat))])

const cartCount = computed(() => state.cart.reduce((sum, i) => sum + i.qty, 0))
const cartSubtotal = computed(() => state.cart.reduce((sum, i) => sum + i.price * i.qty, 0))
const cartDiscount = computed(() => (cartSubtotal.value * state.discountPct) / 100)
const cartTax = computed(() => ((cartSubtotal.value - cartDiscount.value) * state.settings.taxRate) / 100)
const cartTotal = computed(() => {
  const raw = cartSubtotal.value - cartDiscount.value + cartTax.value
  return state.settings.rounding ? Math.round(raw) : raw
})

const todaySales = computed(() =>
  state.orders
    .filter((o) => o.status === 'Paid')
    .reduce((sum, o) => sum + o.items.reduce((s, i) => s + i.price * i.qty, 0) * (1 + state.settings.taxRate / 100), 0)
)
const paidTxCount = computed(() => state.orders.filter((o) => o.status === 'Paid').length)
const lowStockCount = computed(() => state.products.filter((p) => p.stock <= p.reorder).length)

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

function addToCart(product) {
  if (state.settings.validateStock && product.stock <= 0) {
    toast(`${product.name} is out of stock`, 'err')
    return
  }
  const existing = state.cart.find((i) => i.id === product.id)
  if (existing) {
    if (state.settings.validateStock && existing.qty >= product.stock) {
      toast(`Only ${product.stock} in stock for ${product.name}`, 'warn')
      return
    }
    existing.qty++
  } else {
    state.cart.push({ ...product, qty: 1 })
  }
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

async function frappePost(method, body) {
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
    throw new Error(err.exception || err.message || 'Request failed')
  }
  return res.json()
}

async function completeCheckout(paymentMethod) {
  if (!state.cart.length) return null
  if (!state.selectedCustomer) {
    toast('Please select a customer before checkout', 'warn')
    return null
  }
  const now = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })
  const payload = {
    cust: state.selectedCustomer.name,
    customer_id: state.selectedCustomer.customer_id || state.selectedCustomer.name,
    phone: state.selectedCustomer.phone && state.selectedCustomer.phone !== '—' ? state.selectedCustomer.phone : '',
    time: now,
    date: new Date().toISOString().slice(0, 10),
    items: state.cart.map((i) => ({ name: i.name, item_code: i.item_code, qty: i.qty, price: i.price })),
    pay: paymentMethod,
    total: cartTotal.value,
    status: 'Paid',
  }

  try {
    const data = await frappePost('velopos.api.create_pos_invoice', { order: payload })
    const invId = data.message?.invoice || `POS-INV-${Date.now().toString().slice(-4)}`
    const createdOrder = { ...payload, id: invId }
    state.orders.unshift(createdOrder)
    for (const ci of state.cart) {
      const prod = state.products.find((p) => p.id === ci.id)
      if (prod) prod.stock = Math.max(0, prod.stock - ci.qty)
    }
    clearCart()
    toast(`Invoice ${invId} submitted in ERPNext (${paymentMethod})`, 'ok')
    return createdOrder
  } catch (e) {
    toast(`ERPNext Invoice error: ${e.message}`, 'err')
    return null
  }
}

async function createCustomerInErp(cust) {
  const data = await frappePost('velopos.api.create_customer', cust)
  return data.message
}

async function createItemInErp(item) {
  const data = await frappePost('velopos.api.create_item', item)
  return data.message
}

async function createProfileInErp(profile) {
  const data = await frappePost('velopos.api.create_pos_profile', profile)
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
    if (Array.isArray(msg.cashiers) && msg.cashiers.length) state.cashiers = msg.cashiers
    else if (msg.user) state.cashiers = [msg.user]
    if (msg.company) state.settings.company = msg.company
    if (Array.isArray(msg.companies)) state.companies = msg.companies
    if (Array.isArray(msg.customer_groups)) state.customerGroups = msg.customer_groups
    if (Array.isArray(msg.item_groups)) state.itemGroups = msg.item_groups
    if (Array.isArray(msg.tax_templates)) state.taxTemplates = msg.tax_templates
    if (Array.isArray(msg.currencies)) state.currencies = msg.currencies
    if (msg.currency) state.settings.currency = msg.currency
    if (msg.settings && typeof msg.settings === 'object') {
      Object.assign(state.settings, msg.settings)
    }
    state.products = Array.isArray(msg.items) ? msg.items : []
    state.customers = Array.isArray(msg.customers) ? msg.customers : []
    if (state.customers.length && !state.selectedCustomer) {
      state.selectedCustomer = state.customers[0]
    }
    state.orders = Array.isArray(msg.invoices) ? msg.invoices : []
    state.profiles = Array.isArray(msg.profiles) ? msg.profiles : []
    state.openingEntries = Array.isArray(msg.opening_entries) ? msg.opening_entries : []
  } catch {
    state.backendConnected = false
  } finally {
    state.loading = false
  }
}

export const store = {
  state,
  categories,
  cartCount,
  cartSubtotal,
  cartDiscount,
  cartTax,
  cartTotal,
  todaySales,
  paidTxCount,
  lowStockCount,
  setTheme,
  toast,
  addToCart,
  changeQty,
  clearCart,
  holdCurrentOrder,
  resumeHeldOrder,
  completeCheckout,
  createCustomerInErp,
  createItemInErp,
  createProfileInErp,
  toggleProfileInErp,
  submitInvoiceInErp,
  cancelInvoiceInErp,
  returnInvoiceInErp,
  saveSettingsInErp,
  createOpeningEntryInErp,
  createClosingEntryInErp,
  loadFromFrappe,
}
