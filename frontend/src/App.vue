<template>
  <div class="app">
    <div class="sidebar-backdrop" :class="{ open: sidebarOpen }" @click="sidebarOpen = false"></div>

    <!-- SIDEBAR -->
    <nav class="sidebar" :class="{ open: sidebarOpen }">
      <div class="sidebar-logo" @click="goPage('dashboard')">
        <div class="logo-mark">VP</div>
        <div>
          <div class="logo-text">VeloPOS</div>
          <div class="logo-sub">ERPNext · Selling</div>
        </div>
      </div>

      <div class="sidebar-scroll">
        <div class="sidebar-section">
          <div class="sidebar-section-label">Overview</div>
          <button class="nav-item" :class="{ active: state.activePage === 'dashboard' }" @click="goPage('dashboard')">
            <i class="ti ti-layout-dashboard nav-icon"></i>
            Dashboard
          </button>
        </div>

        <div class="sidebar-section">
          <div class="sidebar-section-label">POS</div>
          <button class="nav-item" :class="{ active: state.activePage === 'pos' }" @click="goPage('pos')">
            <i class="ti ti-shopping-cart nav-icon"></i>
            Point of Sale
          </button>
          <button class="nav-item" :class="{ active: state.activePage === 'orders' }" @click="goPage('orders')">
            <i class="ti ti-receipt nav-icon"></i>
            Orders & Invoices
            <span class="nav-badge">{{ state.orders.length }}</span>
          </button>
          <button
            v-if="state.permissions.can_returns"
            class="nav-item"
            :class="{ active: state.activePage === 'returns' }"
            @click="goPage('returns')"
          >
            <i class="ti ti-arrow-back-up nav-icon"></i>
            Returns / Credit Note
          </button>
        </div>

        <div class="sidebar-section">
          <div class="sidebar-section-label">Shift & Reports</div>
          <button
            v-if="state.permissions.can_reports"
            class="nav-item"
            :class="{ active: state.activePage === 'daily' }"
            @click="goPage('daily')"
          >
            <i class="ti ti-chart-bar nav-icon"></i>
            Daily Sales Report
          </button>
          <button class="nav-item" :class="{ active: state.activePage === 'opening' }" @click="goPage('opening')">
            <i class="ti ti-lock-open nav-icon"></i>
            POS Opening Entry
          </button>
          <button class="nav-item" :class="{ active: state.activePage === 'closing' }" @click="goPage('closing')">
            <i class="ti ti-lock nav-icon"></i>
            POS Closing Entry
          </button>
        </div>

        <div class="sidebar-section">
          <div class="sidebar-section-label">Master Data & Config</div>
          <button class="nav-item" :class="{ active: state.activePage === 'customers' }" @click="goPage('customers')">
            <i class="ti ti-users nav-icon"></i>
            Customers
          </button>
          <button v-if="state.permissions.can_loyalty" class="nav-item" :class="{ active: state.activePage === 'loyalty' }" @click="goPage('loyalty')">
            <i class="ti ti-crown nav-icon"></i>
            Loyalty &amp; Rewards
          </button>
          <button
            v-if="state.permissions.can_purchases"
            class="nav-item"
            :class="{ active: state.activePage === 'inventory' }"
            @click="goPage('inventory')"
          >
            <i class="ti ti-box nav-icon"></i>
            Inventory & Items
            <span v-if="lowStockCount" class="nav-badge warn">{{ lowStockCount }}</span>
          </button>
          <button
            v-if="state.permissions.can_purchases"
            class="nav-item"
            :class="{ active: state.activePage === 'purchases' }"
            @click="goPage('purchases')"
          >
            <i class="ti ti-truck-delivery nav-icon"></i>
            Suppliers &amp; Purchases
            <span v-if="pendingPurchaseCount" class="nav-badge warn">{{ pendingPurchaseCount }}</span>
          </button>
          <button
            v-if="state.permissions.can_profiles"
            class="nav-item"
            :class="{ active: state.activePage === 'profiles' }"
            @click="goPage('profiles')"
          >
            <i class="ti ti-id-badge-2 nav-icon"></i>
            POS Profiles
            <span class="nav-badge ok">{{ state.profiles.length }}</span>
          </button>
          <button
            v-if="state.permissions.can_settings"
            class="nav-item"
            :class="{ active: state.activePage === 'settings' }"
            @click="goPage('settings')"
          >
            <i class="ti ti-settings nav-icon"></i>
            POS Settings
          </button>
        </div>

        <div v-if="state.posRole === 'CEO' || state.posRole === 'Administrator'" class="sidebar-section">
          <div class="sidebar-section-label">Security</div>
          <button
            class="nav-item"
            :class="{ active: state.activePage === 'access' }"
            @click="goPage('access')"
          >
            <i class="ti ti-shield-lock nav-icon"></i>
            Access Control
            <span class="nav-badge ok">4</span>
          </button>
        </div>
      </div>

      <div class="sidebar-footer" style="display: flex; align-items: center; gap: 6px">
        <div class="user-row" style="flex: 1; min-width: 0" title="Account & Role" @click="showCashierModal = true">
          <div class="avatar">{{ state.cashier.initials }}</div>
          <div class="user-info">
            <div class="user-name">{{ state.cashier.name }}</div>
            <div class="user-role">{{ state.posRole }}</div>
          </div>
          <span class="status-dot" :class="{ closed: !state.sessionOpen }"></span>
        </div>
        <button class="icon-btn" title="Logout" @click="logoutUser">
          <i class="ti ti-logout"></i>
        </button>
      </div>
    </nav>

    <!-- MAIN -->
    <div class="main">
      <!-- TOPBAR -->
      <header class="topbar">
        <button class="menu-toggle" @click="sidebarOpen = !sidebarOpen" aria-label="Toggle menu">
          <i class="ti ti-menu-2"></i>
        </button>

        <div>
          <div class="page-title">{{ currentPageMeta.title }}</div>
          <div class="page-breadcrumb">{{ currentPageMeta.bread }}</div>
        </div>

        <div v-if="searchPlaceholder" class="search-wrap">
          <i class="ti ti-search search-icon"></i>
          <input
            v-model="state.searchQuery"
            class="search-input"
            type="text"
            :placeholder="searchPlaceholder"
          />
        </div>

        <div class="topbar-right" :style="searchPlaceholder ? {} : { marginLeft: 'auto' }">
          <!-- Theme Switcher -->
          <div class="theme-wrap">
            <button class="theme-btn" @click="themeMenuOpen = !themeMenuOpen">
              <span class="theme-dot"></span>
              {{ currentThemeLabel }}
              <i class="ti ti-chevron-down" style="font-size: 13px"></i>
            </button>
            <div v-if="themeMenuOpen" class="theme-dropdown">
              <div
                v-for="t in THEMES"
                :key="t.id"
                class="theme-opt"
                :class="{ active: state.theme === t.id }"
                @click="setTheme(t.id); themeMenuOpen = false"
              >
                <span class="theme-swatch" :style="{ background: t.color }"></span>
                {{ t.label }}
              </div>
            </div>
          </div>

          <!-- Loyalty Cards -->
          <button class="btn btn-secondary btn-sm" title="Loyalty Membership Cards" @click="state.loyaltyModalOpen = true">
            <i class="ti ti-id-badge-2"></i> Loyalty Cards
          </button>

          <!-- Held Orders -->
          <button v-if="state.settings.holdOrders" class="icon-btn" title="Held Orders" @click="showHoldModal = true">
            <i class="ti ti-player-pause"></i>
            <span v-if="state.heldOrders.length" class="icon-badge">{{ state.heldOrders.length }}</span>
          </button>

          <!-- Mobile Cart Toggle -->
          <button
            v-if="state.activePage === 'pos'"
            class="icon-btn mobile-cart-btn"
            title="Toggle Cart"
            @click="mobileCartOpen = !mobileCartOpen"
          >
            <i class="ti ti-shopping-cart"></i>
            <span v-if="cartCount" class="icon-badge">{{ cartCount }}</span>
          </button>

          <!-- Session Pill -->
          <button class="btn btn-sm" :class="state.sessionOpen ? 'btn-primary' : 'btn-danger'" @click="showSessionModal = true">
            <i :class="state.sessionOpen ? 'ti ti-circle-check' : 'ti ti-lock'"></i>
            {{ state.sessionOpen ? 'Session Open' : 'Session Closed' }}
          </button>

        </div>
      </header>

      <!-- ACTIVE PAGE -->
      <DashboardView v-if="state.activePage === 'dashboard'" />
      <PosTerminal v-else-if="state.activePage === 'pos'" :mobile-cart-open="mobileCartOpen" />
      <OrdersView v-else-if="state.activePage === 'orders'" />
      <ReturnsView v-else-if="state.activePage === 'returns'" />
      <DailyClosingView v-else-if="state.activePage === 'daily'" mode="daily" />
      <DailyClosingView v-else-if="state.activePage === 'opening'" mode="opening" />
      <DailyClosingView v-else-if="state.activePage === 'closing'" mode="closing" />
      <LoyaltyHubView v-else-if="state.activePage === 'loyalty'" />
      <PurchasesView v-else-if="state.activePage === 'purchases'" />
      <AccessControlView v-else-if="state.activePage === 'access'" />
      <MasterDataView v-else :section="state.activePage" />
    </div>

    <!-- Held Orders Modal -->
    <div v-if="showHoldModal" class="modal-backdrop" @click.self="showHoldModal = false">
      <div class="modal-box" style="max-width: 440px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px; background: var(--warning-soft); color: var(--warning)">
              <i class="ti ti-player-pause"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">Held Orders ({{ state.heldOrders.length }})</div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                Resume a previously held order
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showHoldModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 10px">
          <div v-if="!state.heldOrders.length" style="text-align: center; color: var(--text-muted); padding: 20px">
            No orders currently on hold.
          </div>
          <div
            v-for="h in state.heldOrders"
            :key="h.id"
            class="cart-item"
            style="justify-content: space-between"
          >
            <div>
              <div style="font-weight: 700; font-family: var(--font-mono)">{{ h.id }} · {{ h.cust }}</div>
              <div style="font-size: 11.5px; color: var(--text-muted)">{{ h.items.length }} items · {{ h.time }}</div>
            </div>
            <button class="btn btn-primary btn-sm" @click="resumeHeld(h.id)">
              <i class="ti ti-player-play"></i> Resume
            </button>
          </div>
        </div>
      </div>
    </div>

    <!-- Session Modal -->
    <div v-if="showSessionModal" class="modal-backdrop" @click.self="showSessionModal = false">
      <div class="modal-box" style="max-width: 400px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px">
              <i :class="state.sessionOpen ? 'ti ti-lock-open' : 'ti ti-lock'"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">POS Opening / Session</div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                Manage shift status & opening cash float
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showSessionModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 12px">
          <div class="dp-card" style="margin-bottom: 0">
            <div class="dp-row">
              <span>Status</span>
              <span class="badge" :class="state.sessionOpen ? 'badge-ok' : 'badge-danger'">
                {{ state.sessionOpen ? 'Open' : 'Closed' }}
              </span>
            </div>
            <div class="dp-row"><span>Cashier</span><span>{{ state.cashier.name }}</span></div>
          </div>
          <div>
            <label class="form-label">Opening Cash Float</label>
            <input v-model.number="state.openingCash" type="number" class="form-control" />
          </div>
        </div>
        <div class="modal-foot">
          <button class="btn btn-secondary" @click="showSessionModal = false">Cancel</button>
          <button
            class="btn"
            :class="state.sessionOpen ? 'btn-danger' : 'btn-success'"
            @click="toggleSession"
          >
            {{ state.sessionOpen ? 'Close Session' : 'Open Session' }}
          </button>
        </div>
      </div>
    </div>

    <!-- Logged-in Account & Role Modal -->
    <div v-if="showCashierModal" class="modal-backdrop" @click.self="showCashierModal = false">
      <div class="modal-box" style="max-width: 390px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px">
              <i class="ti ti-user-check"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">Account & Role</div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                Signed-in ERPNext session
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showCashierModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 12px">
          <div class="cart-cust" style="margin: 0; cursor: default">
            <div class="avatar">{{ state.cashier.initials }}</div>
            <div style="flex: 1">
              <div style="font-weight: 600">{{ state.cashier.name }}</div>
              <div style="font-size: 11.5px; color: var(--text-muted)">{{ state.cashier.user_id || state.cashier.role }}</div>
            </div>
            <span class="badge badge-info">{{ state.posRole }}</span>
          </div>
          <div class="dp-card" style="margin: 0">
            <div class="dp-row"><span>Role Tier</span><b>{{ state.posRole }}</b></div>
            <div class="dp-row">
              <span>Shift Status</span>
              <span class="badge" :class="state.sessionOpen ? 'badge-ok' : 'badge-danger'">
                {{ state.sessionOpen ? 'Open' : 'Closed' }}
              </span>
            </div>
          </div>
        </div>
        <div class="modal-foot" style="justify-content: space-between">
          <button class="btn btn-danger btn-sm" @click="logoutUser">
            <i class="ti ti-logout"></i> Logout & Switch Account
          </button>
          <button class="btn btn-secondary btn-sm" @click="showCashierModal = false">Close</button>
        </div>
      </div>
    </div>

    <!-- Toasts -->
    <div class="toast-box">
      <div v-for="t in state.toasts" :key="t.id" class="toast" :class="t.type">{{ t.msg }}</div>
    </div>

    <LoyaltyCardModal />
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { usePosStore, THEMES, syncOfflineQueue } from './stores/posStore'
import DashboardView from './components/DashboardView.vue'
import PosTerminal from './components/PosTerminal.vue'
import OrdersView from './components/OrdersView.vue'
import ReturnsView from './components/ReturnsView.vue'
import DailyClosingView from './components/DailyClosingView.vue'
import AccessControlView from './components/AccessControlView.vue'
import MasterDataView from './components/MasterDataView.vue'
import LoyaltyHubView from './components/LoyaltyHubView.vue'
import LoyaltyCardModal from './components/LoyaltyCardModal.vue'
import PurchasesView from './components/PurchasesView.vue'

const { state, cartCount, lowStockCount, setTheme, resumeHeldOrder, loadFromFrappe, toast } = usePosStore()

const sidebarOpen = ref(false)
const mobileCartOpen = ref(false)
const themeMenuOpen = ref(false)
const showHoldModal = ref(false)
const showSessionModal = ref(false)
const showCashierModal = ref(false)
const pendingPurchaseCount = computed(() => state.purchaseOrders.filter((p) => p.status === 'Ordered').length)

const PAGE_META = {
  dashboard: { title: 'Dashboard', bread: 'Overview › POS Dashboard' },
  pos: { title: 'Point of Sale', bread: 'Selling › POS Terminal' },
  orders: { title: 'Orders & Invoices', bread: 'Selling › POS Invoices' },
  returns: { title: 'Returns & Credit Notes', bread: 'Selling › Returns' },
  daily: { title: 'Daily Sales Report', bread: 'Shift & Reports › Daily Summary' },
  opening: { title: 'POS Opening Entry', bread: 'Shift & Reports › Shift Open' },
  closing: { title: 'POS Closing Entry', bread: 'Shift & Reports › Shift Close' },
  customers: { title: 'Customers', bread: 'Master Data › Customers' },
  loyalty: { title: 'Loyalty & Rewards', bread: 'Loyalty › Gift Cards, Offers & Analytics' },
  inventory: { title: 'Inventory & Items', bread: 'Master Data › Stock Lookup' },
  purchases: { title: 'Suppliers & Purchases', bread: 'Procurement › Suppliers, POs & GRN' },
  profiles: { title: 'POS Profiles', bread: 'Configuration › POS Profiles' },
  settings: { title: 'POS Settings', bread: 'Configuration › Settings' },
  access: { title: 'Access Control', bread: 'Security › Role & Permission Management' },
}

const SEARCH_PLACEHOLDERS = {
  pos: 'Search items by name or SKU…',
  orders: 'Search invoices by # or customer…',
  customers: 'Search customers by name or phone…',
  inventory: 'Search inventory by name or SKU…',
}

const searchPlaceholder = computed(() => SEARCH_PLACEHOLDERS[state.activePage] || '')
const currentPageMeta = computed(() => PAGE_META[state.activePage] || PAGE_META.pos)
const currentThemeLabel = computed(() => THEMES.find((t) => t.id === state.theme)?.label || 'Ocean Dark')

const PAGE_PERM = {
  returns: 'can_returns',
  daily: 'can_reports',
  inventory: 'can_inventory',
  profiles: 'can_profiles',
  settings: 'can_settings',
}

function goPage(page) {
  const perm = PAGE_PERM[page]
  if (perm && !state.permissions[perm]) {
    toast(`Access denied for role ${state.posRole}`, 'warn')
    return
  }
  state.activePage = page
  state.searchQuery = ''
  sidebarOpen.value = false
}

function resumeHeld(id) {
  resumeHeldOrder(id)
  showHoldModal.value = false
  state.activePage = 'pos'
}

function toggleSession() {
  state.sessionOpen = !state.sessionOpen
  showSessionModal.value = false
  toast(state.sessionOpen ? 'POS Session opened' : 'POS Session closed', state.sessionOpen ? 'ok' : 'warn')
}

function toggleOfflineMode() {
  state.offlineSimulated = !state.offlineSimulated
  toast(state.offlineSimulated ? 'Offline Billing Mode ON — bills will queue locally' : 'Back Online — ready to sync', state.offlineSimulated ? 'warn' : 'ok')
}

async function logoutUser() {
  try {
    await fetch('/api/method/logout', {
      method: 'POST',
      headers: { 'X-Frappe-CSRF-Token': window.csrf_token || '' },
    })
  } catch {
    // proceed to login redirect even if request fails
  }
  window.location.href = '/login?redirect-to=/velopos'
}

async function syncOfflineInvoices() {
  await syncOfflineQueue()
}

onMounted(() => {
  setTheme(state.theme)
  loadFromFrappe()
})
</script>
