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
    itemDiscount: true,
    orderDiscount: true,
    holdOrders: true,
    creditPayment: false,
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
  closingEntries: [],
  loyaltyModalOpen: false,
  loyaltyAutoScan: false,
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
const cartTax = computed(() => ((cartSubtotal.value - cartDiscount.value) * state.settings.taxRate) / 100)
const cartTotal = computed(() => {
  const raw = cartSubtotal.value - cartDiscount.value + cartTax.value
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
  const existing = state.cart.find((i) => i.id === product.id)
  if (existing) {
    if (state.settings.validateStock && existing.qty >= product.stock) {
      toast(`Only ${product.stock} in stock for ${product.name}`, 'warn')
      return
    }
    existing.qty++
    if (extra.batch_no) existing.batch_no = extra.batch_no
    if (extra.serial_no) existing.serial_no = existing.serial_no ? `${existing.serial_no}\n${extra.serial_no}` : extra.serial_no
  } else {
    state.cart.push({
      ...product,
      qty: 1,
      discountPct: extra.discountPct ?? product.discountPct ?? 0,
      uom: product.uom || 'Nos',
      batch_no: extra.batch_no || '',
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
    let msg = err.exception || err.message || 'Request failed'
    if (err._server_messages) {
      try {
        const msgs = JSON.parse(err._server_messages)
        const first = typeof msgs[0] === 'string' ? JSON.parse(msgs[0]) : msgs[0]
        if (first?.message) msg = first.message.replace(/<[^>]+>/g, '')
      } catch {}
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
  const netTotal = Math.max(0, cartTotal.value - loyaltyAmount)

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
    loyalty_points: loyaltyPoints,
    loyalty_amount: loyaltyAmount,
    writeOff: Number(opts.writeOff || 0),
    total: netTotal,
    status: saveAsDraft ? 'Draft' : 'Paid',
  }

  try {
    const data = await frappePost('velopos.api.create_pos_invoice', { order: payload })
    const invId = data.message?.invoice || `POS-INV-${Date.now().toString().slice(-4)}`
    const createdOrder = { ...payload, id: invId }
    state.orders.unshift(createdOrder)
    if (!saveAsDraft) {
      for (const ci of state.cart) {
        const prod = state.products.find((p) => p.id === ci.id)
        if (prod) prod.stock = Math.max(0, prod.stock - ci.qty)
      }
      const earned = Math.floor(netTotal / 25)
      state.selectedCustomer.loyalty = Math.max(0, (state.selectedCustomer.loyalty || 0) - loyaltyPoints + earned)
      state.selectedCustomer.spent = (state.selectedCustomer.spent || 0) + netTotal
      state.selectedCustomer.orders = (state.selectedCustomer.orders || 0) + 1
    }
    clearCart()
    toast(
      saveAsDraft ? `Draft invoice ${invId} saved` : `Invoice ${invId} submitted in ERPNext (${primaryPay})`,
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
