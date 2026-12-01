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
          <button class="nav-item" :class="{ active: state.activePage === 'returns' }" @click="goPage('returns')">
            <i class="ti ti-arrow-back-up nav-icon"></i>
            Returns / Credit Note
          </button>
        </div>

        <div class="sidebar-section">
          <div class="sidebar-section-label">Shift & Reports</div>
          <button class="nav-item" :class="{ active: state.activePage === 'daily' }" @click="goPage('daily')">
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
          <button class="nav-item" :class="{ active: state.activePage === 'inventory' }" @click="goPage('inventory')">
            <i class="ti ti-box nav-icon"></i>
            Inventory & Items
            <span v-if="lowStockCount" class="nav-badge warn">{{ lowStockCount }}</span>
          </button>
          <button class="nav-item" :class="{ active: state.activePage === 'profiles' }" @click="goPage('profiles')">
            <i class="ti ti-id-badge-2 nav-icon"></i>
            POS Profiles
            <span class="nav-badge ok">{{ state.profiles.length }}</span>
          </button>
          <button class="nav-item" :class="{ active: state.activePage === 'settings' }" @click="goPage('settings')">
            <i class="ti ti-settings nav-icon"></i>
            POS Settings
          </button>
        </div>
      </div>

      <div class="sidebar-footer">
        <div class="user-row" title="Switch cashier" @click="showCashierModal = true">
          <div class="avatar">{{ state.cashier.initials }}</div>
          <div class="user-info">
            <div class="user-name">{{ state.cashier.name }}</div>
            <div class="user-role">{{ state.cashier.role }}</div>
          </div>
          <span class="status-dot" :class="{ closed: !state.sessionOpen }"></span>
        </div>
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

        <div class="search-wrap">
          <i class="ti ti-search search-icon"></i>
          <input
            v-model="state.searchQuery"
            class="search-input"
            type="text"
            placeholder="Search items, invoices, customers…"
          />
        </div>

        <div class="topbar-right">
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

          <!-- Held Orders -->
          <button class="icon-btn" title="Held Orders" @click="showHoldModal = true">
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

    <!-- Cashier Switcher Modal -->
    <div v-if="showCashierModal" class="modal-backdrop" @click.self="showCashierModal = false">
      <div class="modal-box" style="max-width: 390px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px">
              <i class="ti ti-user-check"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">Switch Cashier</div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                Select active cashier for this terminal
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showCashierModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 8px">
          <div
            v-for="ca in state.cashiers"
            :key="ca.name"
            class="cart-cust"
            style="margin: 0"
            @click="state.cashier = ca; showCashierModal = false; toast('Switched cashier to ' + ca.name, 'ok')"
          >
            <div class="avatar">{{ ca.initials }}</div>
            <div style="flex: 1">
              <div style="font-weight: 600">{{ ca.name }}</div>
              <div style="font-size: 11.5px; color: var(--text-muted)">{{ ca.role }}</div>
            </div>
            <span v-if="state.cashier.name === ca.name" class="badge badge-ok">Active</span>
          </div>
        </div>
      </div>
    </div>

    <!-- Toasts -->
    <div class="toast-box">
      <div v-for="t in state.toasts" :key="t.id" class="toast" :class="t.type">{{ t.msg }}</div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { usePosStore, THEMES } from './stores/posStore'
import DashboardView from './components/DashboardView.vue'
import PosTerminal from './components/PosTerminal.vue'
import OrdersView from './components/OrdersView.vue'
import ReturnsView from './components/ReturnsView.vue'
import DailyClosingView from './components/DailyClosingView.vue'
import MasterDataView from './components/MasterDataView.vue'

const { state, cartCount, lowStockCount, setTheme, resumeHeldOrder, loadFromFrappe, toast } = usePosStore()

const sidebarOpen = ref(false)
const mobileCartOpen = ref(false)
const themeMenuOpen = ref(false)
const showHoldModal = ref(false)
const showSessionModal = ref(false)
const showCashierModal = ref(false)

const PAGE_META = {
  dashboard: { title: 'Dashboard', bread: 'Overview › POS Dashboard' },
  pos: { title: 'Point of Sale', bread: 'Selling › POS Terminal' },
  orders: { title: 'Orders & Invoices', bread: 'Selling › POS Invoices' },
  returns: { title: 'Returns & Credit Notes', bread: 'Selling › Returns' },
  daily: { title: 'Daily Sales Report', bread: 'Shift & Reports › Daily Summary' },
  opening: { title: 'POS Opening Entry', bread: 'Shift & Reports › Shift Open' },
  closing: { title: 'POS Closing Entry', bread: 'Shift & Reports › Shift Close' },
  customers: { title: 'Customers', bread: 'Master Data › Customers' },
  inventory: { title: 'Inventory & Items', bread: 'Master Data › Stock Lookup' },
  profiles: { title: 'POS Profiles', bread: 'Configuration › POS Profiles' },
  settings: { title: 'POS Settings', bread: 'Configuration › Settings' },
}

const currentPageMeta = computed(() => PAGE_META[state.activePage] || PAGE_META.pos)
const currentThemeLabel = computed(() => THEMES.find((t) => t.id === state.theme)?.label || 'Ocean Dark')

function goPage(page) {
  state.activePage = page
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

onMounted(() => {
  setTheme(state.theme)
  loadFromFrappe()
})
</script>
