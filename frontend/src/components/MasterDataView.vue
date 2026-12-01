<template>
  <!-- CUSTOMERS -->
  <div v-if="section === 'customers'" class="content" style="display: flex; flex-direction: column; gap: 14px">
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px">
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">Customers ({{ filteredCustomers.length }})</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">Customer directory, purchase history & loyalty points</div>
      </div>
      <button class="btn btn-primary btn-sm" @click="newCust.group = state.customerGroups[0] || ''; showNewCustModal = true">
        <i class="ti ti-user-plus"></i> New Customer
      </button>
    </div>
    <div class="card" style="flex: 1; overflow: auto">
      <table class="data-table">
        <thead>
          <tr>
            <th>Customer</th>
            <th>Phone</th>
            <th>Group</th>
            <th>Orders</th>
            <th>Total Spent</th>
            <th>Loyalty</th>
          </tr>
        </thead>
        <tbody>
          <tr
            v-for="cu in filteredCustomers"
            :key="cu.name"
            :class="{ selected: selCust?.name === cu.name }"
            style="cursor: pointer"
            @click="selCust = cu"
          >
            <td>
              <div style="display: flex; align-items: center; gap: 9px">
                <div class="avatar">{{ cu.initials }}</div>
                <span style="font-weight: 600">{{ cu.name }}</span>
              </div>
            </td>
            <td style="color: var(--text-muted)">{{ cu.phone }}</td>
            <td><span class="badge badge-info">{{ cu.group }}</span></td>
            <td>{{ cu.orders }}</td>
            <td style="font-family: var(--font-mono); font-weight: 600">{{ c }}{{ cu.spent }}</td>
            <td><span class="badge badge-ok">{{ cu.loyalty }} pts</span></td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- Customer Slide-Over Drawer -->
    <div v-if="selCust" class="drawer-backdrop" @click.self="selCust = null">
      <aside class="drawer-panel">
        <div class="dp-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="avatar">{{ selCust.initials }}</div>
            <div>
              <div style="font-weight: 700; font-size: 15px">{{ selCust.name }}</div>
              <div style="font-size: 11.5px; color: var(--text-muted)">Customer Details</div>
            </div>
          </div>
          <button class="icon-btn" @click="selCust = null"><i class="ti ti-x"></i></button>
        </div>
        <div class="dp-scroll">
          <div class="dp-hero">
            <div>
              <div style="font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; color: var(--text-muted)">
                Total Spent
              </div>
              <div class="dp-hero-amt">{{ c }}{{ selCust.spent }}</div>
              <div style="font-size: 11.5px; color: var(--text-secondary); margin-top: 2px">
                {{ selCust.orders }} orders · {{ selCust.loyalty }} loyalty pts
              </div>
            </div>
            <span class="badge badge-info">{{ selCust.group }}</span>
          </div>

          <div class="dp-card" style="margin-bottom: 0">
            <div class="dp-sec-lbl">Contact & Activity</div>
            <div class="dp-row"><span>Phone</span><span>{{ selCust.phone }}</span></div>
            <div class="dp-row"><span>Customer Group</span><span>{{ selCust.group }}</span></div>
            <div class="dp-row"><span>Total Orders</span><span>{{ selCust.orders }}</span></div>
            <div class="dp-row"><span>Loyalty Points</span><span>{{ selCust.loyalty }} pts</span></div>
            <div class="dp-row"><span>Last Visit</span><span>{{ selCust.last }}</span></div>
          </div>
        </div>
        <div class="dp-acts">
          <button class="btn btn-primary btn-sm" style="flex: 1" @click="useCustomerInPos(selCust)">
            <i class="ti ti-shopping-cart"></i> Select for POS
          </button>
        </div>
      </aside>
    </div>

    <div v-if="showNewCustModal" class="modal-backdrop" @click.self="showNewCustModal = false">
      <div class="modal-box" style="max-width: 440px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px">
              <i class="ti ti-user-plus"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">New Customer</div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                Register a customer for POS billing & loyalty
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showNewCustModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 13px">
          <div>
            <label class="form-label">Full Name</label>
            <input v-model="newCust.name" class="form-control" placeholder="e.g. Karthik Rao" />
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <div>
              <label class="form-label">Phone Number</label>
              <input v-model="newCust.phone" class="form-control" placeholder="98765 43210" />
            </div>
            <div>
              <label class="form-label">Customer Group</label>
              <select v-model="newCust.group" class="form-control">
                <option v-for="cg in state.customerGroups" :key="cg" :value="cg">{{ cg }}</option>
              </select>
            </div>
          </div>
        </div>
        <div class="modal-foot">
          <button class="btn btn-secondary" @click="showNewCustModal = false">Cancel</button>
          <button class="btn btn-primary" @click="saveCustomer">
            <i class="ti ti-check"></i> Save Customer
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- INVENTORY / ITEMS -->
  <div v-else-if="section === 'inventory'" class="content" style="display: flex; flex-direction: column; gap: 14px">
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px">
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">Inventory & Items</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">Track stock levels, reorder alerts & pricing</div>
      </div>
      <div style="display: flex; gap: 8px; align-items: center">
        <select v-model="invCat" class="form-control" style="width: 150px">
          <option v-for="cat in categories" :key="cat" :value="cat">{{ cat }}</option>
        </select>
        <button class="btn btn-primary btn-sm" @click="newItem.cat = state.itemGroups[0] || ''; showNewItemModal = true">
          <i class="ti ti-plus"></i> Add Item
        </button>
      </div>
    </div>

    <div class="card">
      <table class="data-table">
        <thead>
          <tr>
            <th>Item</th>
            <th>SKU</th>
            <th>Category</th>
            <th>Price</th>
            <th>Stock</th>
            <th>Reorder</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in filteredItems" :key="p.id">
            <td>
              <div style="display: flex; align-items: center; gap: 10px">
                <div class="prod-emoji" style="width: 32px; height: 32px; font-size: 15px">
                  <img v-if="p.image" :src="p.image" :alt="p.name" />
                  <span v-else-if="p.emoji">{{ p.emoji }}</span>
                  <i v-else class="ti ti-package"></i>
                </div>
                <span style="font-weight: 600">{{ p.name }}</span>
              </div>
            </td>
            <td style="font-family: var(--font-mono); color: var(--text-muted)">{{ p.item_code }}</td>
            <td>{{ p.cat }}</td>
            <td style="font-family: var(--font-mono); font-weight: 600">{{ c }}{{ p.price }}</td>
            <td style="font-family: var(--font-mono)">{{ p.stock }}</td>
            <td style="color: var(--text-muted)">{{ p.reorder }}</td>
            <td>
              <span class="badge" :class="p.stock <= 0 ? 'badge-danger' : p.stock <= p.reorder ? 'badge-warn' : 'badge-ok'">
                {{ p.stock <= 0 ? 'Out of Stock' : p.stock <= p.reorder ? 'Low Stock' : 'In Stock' }}
              </span>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="showNewItemModal" class="modal-backdrop" @click.self="showNewItemModal = false">
      <div class="modal-box" style="max-width: 460px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px">
              <i class="ti ti-package"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">Add New Item</div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                Add a product to POS & inventory
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showNewItemModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 13px">
          <div>
            <label class="form-label">Item Image</label>
            <label class="img-upload-box">
              <div class="img-upload-preview">
                <img v-if="newItem.image" :src="newItem.image" alt="Item preview" />
                <i v-else class="ti ti-photo-plus"></i>
              </div>
              <div style="flex: 1; min-width: 0">
                <div style="font-size: 13px; font-weight: 600; color: var(--text-primary)">
                  {{ newItem.image ? 'Change item image' : 'Upload item image' }}
                </div>
                <div style="font-size: 11.5px; color: var(--text-muted)">PNG, JPG or WEBP</div>
              </div>
              <button
                v-if="newItem.image"
                type="button"
                class="btn btn-secondary btn-sm"
                @click.prevent="newItem.image = ''"
              >
                Remove
              </button>
              <input type="file" accept="image/*" style="display: none" @change="onItemImageChange" />
            </label>
          </div>
          <div>
            <label class="form-label">Item Name</label>
            <input v-model="newItem.name" class="form-control" placeholder="e.g. Iced Latte" />
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <div>
              <label class="form-label">SKU / Item Code</label>
              <input v-model="newItem.item_code" class="form-control" placeholder="e.g. BEV-004" />
            </div>
            <div>
              <label class="form-label">Category</label>
              <select v-model="newItem.cat" class="form-control">
                <option v-for="ig in state.itemGroups" :key="ig" :value="ig">{{ ig }}</option>
              </select>
            </div>
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px">
            <div>
              <label class="form-label">Selling Price ({{ c }})</label>
              <input v-model.number="newItem.price" type="number" min="0" class="form-control" />
            </div>
            <div>
              <label class="form-label">Opening Stock</label>
              <input v-model.number="newItem.stock" type="number" min="0" class="form-control" />
            </div>
            <div>
              <label class="form-label">Reorder Level</label>
              <input v-model.number="newItem.reorder" type="number" min="0" class="form-control" />
            </div>
          </div>
        </div>
        <div class="modal-foot">
          <button class="btn btn-secondary" @click="showNewItemModal = false">Cancel</button>
          <button class="btn btn-primary" @click="saveItem">
            <i class="ti ti-check"></i> Save Item
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- POS PROFILES -->
  <div v-else-if="section === 'profiles'" class="content" style="display: flex; flex-direction: column; gap: 14px">
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px">
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px; display: flex; align-items: center; gap: 8px">
          POS Profiles
          <span class="badge badge-ok">{{ state.profiles.length }} Configured</span>
        </div>
        <div style="font-size: 12.5px; color: var(--text-muted)">Configure terminal warehouses, price lists & payment modes</div>
      </div>
      <button class="btn btn-primary btn-sm" @click="openNewProfile">
        <i class="ti ti-plus"></i> New POS Profile
      </button>
    </div>

    <div class="card">
      <table class="data-table">
        <thead>
          <tr>
            <th>Profile Name</th>
            <th>Warehouse</th>
            <th>Price List</th>
            <th>Currency</th>
            <th>Payment Methods</th>
            <th>Status</th>
            <th style="text-align: right">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="pr in state.profiles" :key="pr.name">
            <td style="font-weight: 600">{{ pr.name }}</td>
            <td>{{ pr.warehouse }}</td>
            <td>{{ pr.priceList }}</td>
            <td style="font-family: var(--font-mono)">{{ pr.currency }}</td>
            <td>{{ pr.payments }}</td>
            <td>
              <span class="badge" :class="pr.active ? 'badge-ok' : 'badge-warn'">
                {{ pr.active ? 'Active' : 'Inactive' }}
              </span>
            </td>
            <td style="text-align: right">
              <button
                class="btn btn-secondary btn-sm"
                @click="toggleProfile(pr)"
              >
                {{ pr.active ? 'Disable' : 'Enable' }}
              </button>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <!-- New POS Profile Modal -->
    <div v-if="showNewProfileModal" class="modal-backdrop" @click.self="showNewProfileModal = false">
      <div class="modal-box" style="max-width: 460px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px">
              <i class="ti ti-id-badge-2"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">New POS Profile</div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                Configure terminal warehouse, price list & payments
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showNewProfileModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 13px">
          <div>
            <label class="form-label">Profile Name</label>
            <input v-model="newProfile.name" class="form-control" placeholder="e.g. Store 2 · Counter A" />
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <div>
              <label class="form-label">Warehouse</label>
              <input v-model="newProfile.warehouse" class="form-control" placeholder="Stores - SR" />
            </div>
            <div>
              <label class="form-label">Price List</label>
              <input v-model="newProfile.priceList" class="form-control" placeholder="Standard Selling" />
            </div>
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <div>
              <label class="form-label">Currency</label>
              <select v-model="newProfile.currency" class="form-control">
                <option value="INR">INR — Indian Rupee</option>
                <option value="USD">USD — US Dollar</option>
                <option value="EUR">EUR — Euro</option>
              </select>
            </div>
            <div>
              <label class="form-label">Payment Methods</label>
              <input v-model="newProfile.payments" class="form-control" placeholder="Cash, Card, UPI" />
            </div>
          </div>
          <div class="toggle-row" style="padding: 8px 0 0; border-top: 1px solid var(--border); border-bottom: none">
            <div>
              <div class="toggle-title">Active Profile</div>
              <div class="toggle-desc">Make this profile available on POS terminals</div>
            </div>
            <label class="toggle-switch">
              <input v-model="newProfile.active" type="checkbox" />
              <span class="toggle-slider"></span>
            </label>
          </div>
        </div>
        <div class="modal-foot">
          <button class="btn btn-secondary" @click="showNewProfileModal = false">Cancel</button>
          <button class="btn btn-primary" @click="saveProfile">
            <i class="ti ti-check"></i> Create Profile
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- POS SETTINGS -->
  <div v-else class="content" style="padding: 20px 24px 36px">
    <div style="max-width: 820px; display: flex; flex-direction: column; gap: 18px">
      <div style="display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap">
        <div>
          <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">POS Settings</div>
          <div style="font-size: 12.5px; color: var(--text-muted)">Global configuration for all POS terminals</div>
        </div>
        <button class="btn btn-primary btn-sm" @click="savePosSettings">
          <i class="ti ti-device-floppy"></i> Save Changes
        </button>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700">General</span>
        </div>
        <div class="card-body" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 16px">
          <div>
            <label class="form-label">Default Company</label>
            <select v-model="state.settings.company" class="form-control">
              <option v-for="comp in companyOptions" :key="comp" :value="comp">{{ comp }}</option>
            </select>
          </div>
          <div>
            <label class="form-label">Currency</label>
            <select v-model="state.settings.currency" class="form-control">
              <option v-for="cur in currencyOptions" :key="cur.symbol" :value="cur.symbol">
                {{ cur.label }}
              </option>
            </select>
          </div>
          <div>
            <label class="form-label">Tax Template</label>
            <select v-model="state.settings.taxTemplate" class="form-control" @change="syncTaxRate">
              <option v-for="tt in taxTemplateOptions" :key="tt" :value="tt">{{ tt }}</option>
            </select>
          </div>
          <div>
            <label class="form-label">Rounding Method</label>
            <select v-model="state.settings.roundingMethod" class="form-control" @change="syncRounding">
              <option>Round to nearest ₹1</option>
              <option>No Rounding</option>
            </select>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700">Features</span>
        </div>
        <div class="card-body" style="padding: 8px 18px">
          <div class="toggle-row">
            <div>
              <div class="toggle-title">Offline Mode</div>
              <div class="toggle-desc">Allow sales when internet is unavailable; sync when back online</div>
            </div>
            <label class="toggle-switch">
              <input v-model="state.settings.offlineMode" type="checkbox" />
              <span class="toggle-slider"></span>
            </label>
          </div>

          <div class="toggle-row">
            <div>
              <div class="toggle-title">Barcode Scanner</div>
              <div class="toggle-desc">Enable USB or Bluetooth barcode scanner input</div>
            </div>
            <label class="toggle-switch">
              <input v-model="state.settings.barcodeScanner" type="checkbox" />
              <span class="toggle-slider"></span>
            </label>
          </div>

          <div class="toggle-row">
            <div>
              <div class="toggle-title">Auto Print Receipt</div>
              <div class="toggle-desc">Automatically send receipt to thermal printer on each sale</div>
            </div>
            <label class="toggle-switch">
              <input v-model="state.settings.autoPrint" type="checkbox" />
              <span class="toggle-slider"></span>
            </label>
          </div>

          <div class="toggle-row">
            <div>
              <div class="toggle-title">Loyalty Points</div>
              <div class="toggle-desc">Track and redeem customer loyalty points at POS</div>
            </div>
            <label class="toggle-switch">
              <input v-model="state.settings.loyaltyProgram" type="checkbox" />
              <span class="toggle-slider"></span>
            </label>
          </div>

          <div class="toggle-row">
            <div>
              <div class="toggle-title">Stock Validation</div>
              <div class="toggle-desc">Block sale if item stock falls to zero</div>
            </div>
            <label class="toggle-switch">
              <input v-model="state.settings.validateStock" type="checkbox" />
              <span class="toggle-slider"></span>
            </label>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700">Appearance & Theme</span>
        </div>
        <div class="card-body" style="display: flex; flex-wrap: wrap; gap: 10px">
          <button
            v-for="t in THEMES"
            :key="t.id"
            class="btn"
            :class="state.theme === t.id ? 'btn-primary' : 'btn-secondary'"
            @click="setTheme(t.id)"
          >
            <span
              class="theme-swatch"
              :style="{
                background: t.color,
                borderColor: state.theme === t.id ? '#fff' : 'rgba(255,255,255,0.2)',
              }"
            ></span>
            {{ t.label }}
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { usePosStore, THEMES } from '../stores/posStore'

defineProps({ section: { type: String, required: true } })

const { state, categories, setTheme, toast, createCustomerInErp, createItemInErp, createProfileInErp, toggleProfileInErp, saveSettingsInErp } = usePosStore()
const c = computed(() => state.settings.currency)

const companyOptions = computed(() => {
  if (state.companies.length) return state.companies
  return state.settings.company ? [state.settings.company] : []
})

const currencyOptions = computed(() => {
  if (state.currencies.length) {
    const seen = new Set()
    return state.currencies
      .map((cu) => ({ symbol: cu.symbol || cu.name, label: `${cu.name} — ${cu.currency_name || cu.name}` }))
      .filter((cu) => {
        if (seen.has(cu.symbol)) return false
        seen.add(cu.symbol)
        return true
      })
  }
  return [
    { symbol: '₹', label: 'INR — Indian Rupee' },
    { symbol: '$', label: 'USD — US Dollar' },
    { symbol: '€', label: 'EUR — Euro' },
  ]
})

const taxTemplateOptions = computed(() => {
  if (state.taxTemplates.length) return state.taxTemplates
  return ['GST 18% (In-State)', 'GST 12% (Standard)', 'GST 5% (Essential)', 'Zero Rated (0%)']
})

function syncTaxRate() {
  const map = {
    'GST 18% (In-State)': 18,
    'GST 12% (Standard)': 12,
    'GST 5% (Essential)': 5,
    'Zero Rated (0%)': 0,
  }
  state.settings.taxRate = map[state.settings.taxTemplate] ?? 18
}

function syncRounding() {
  state.settings.rounding = state.settings.roundingMethod !== 'No Rounding'
}

async function savePosSettings() {
  syncTaxRate()
  syncRounding()
  try {
    await saveSettingsInErp(state.settings)
    toast('POS Settings saved to Frappe', 'ok')
  } catch (e) {
    toast(`Failed to save settings: ${e.message}`, 'err')
  }
}

const selCust = ref(null)
const filteredCustomers = computed(() => {
  const q = state.searchQuery.trim().toLowerCase()
  return state.customers.filter((cu) => !q || cu.name.toLowerCase().includes(q) || cu.phone.includes(q))
})

function useCustomerInPos(cu) {
  state.selectedCustomer = cu
  state.activePage = 'pos'
  toast(`Selected ${cu.name} for POS`, 'ok')
}

const showNewCustModal = ref(false)
const newCust = reactive({ name: '', phone: '', group: 'Retail' })
async function saveCustomer() {
  if (!newCust.name.trim()) return
  const initials = newCust.name
    .split(' ')
    .map((w) => w[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)
  try {
    const res = await createCustomerInErp({ name: newCust.name.trim(), phone: newCust.phone, group: newCust.group })
    state.customers.unshift({
      name: res?.name || newCust.name.trim(),
      customer_id: res?.customer_id || newCust.name.trim(),
      phone: res?.phone || newCust.phone || '—',
      group: res?.group || newCust.group,
      spent: 0,
      orders: 0,
      loyalty: 0,
      last: '—',
      initials,
    })
    newCust.name = ''
    newCust.phone = ''
    showNewCustModal.value = false
    toast('Customer saved to ERPNext', 'ok')
  } catch (e) {
    toast(`Failed to save customer: ${e.message}`, 'err')
  }
}

const invCat = ref('All')
const filteredItems = computed(() => {
  const q = state.searchQuery.trim().toLowerCase()
  return state.products.filter(
    (p) =>
      (invCat.value === 'All' || p.cat === invCat.value) &&
      (!q || p.name.toLowerCase().includes(q) || p.item_code.toLowerCase().includes(q))
  )
})

const showNewItemModal = ref(false)
const newItem = reactive({ name: '', item_code: '', cat: 'Snacks', price: 50, stock: 25, reorder: 10, image: '' })

function onItemImageChange(e) {
  const file = e.target.files?.[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    newItem.image = String(reader.result || '')
  }
  reader.readAsDataURL(file)
}

const showNewProfileModal = ref(false)
const newProfile = reactive({
  name: '',
  warehouse: 'Stores - SR',
  priceList: 'Standard Selling',
  currency: 'INR',
  payments: 'Cash, Card, UPI',
  active: true,
})

function openNewProfile() {
  newProfile.name = ''
  newProfile.warehouse = 'Stores - SR'
  newProfile.priceList = 'Standard Selling'
  newProfile.currency = 'INR'
  newProfile.payments = 'Cash, Card, UPI'
  newProfile.active = true
  showNewProfileModal.value = true
}

async function saveProfile() {
  if (!newProfile.name.trim()) {
    toast('Profile name is required', 'warn')
    return
  }
  try {
    const created = await createProfileInErp({
      name: newProfile.name.trim(),
      warehouse: newProfile.warehouse,
      price_list: newProfile.priceList,
      currency: newProfile.currency,
      payments: newProfile.payments,
      active: newProfile.active ? 1 : 0,
    })
    state.profiles.unshift(created)
    showNewProfileModal.value = false
    toast(`POS Profile "${newProfile.name.trim()}" created in ERPNext`, 'ok')
  } catch (e) {
    toast(`Failed to create POS Profile: ${e.message}`, 'err')
  }
}

async function toggleProfile(pr) {
  const next = !pr.active
  try {
    await toggleProfileInErp(pr.name, next)
    pr.active = next
    toast(`${pr.name} ${next ? 'activated' : 'deactivated'}`, 'ok')
  } catch (e) {
    toast(`Failed to update profile: ${e.message}`, 'err')
  }
}

async function saveItem() {
  if (!newItem.name.trim()) {
    toast('Item name is required', 'warn')
    return
  }
  try {
    const created = await createItemInErp({
      name: newItem.name.trim(),
      item_code: newItem.item_code,
      cat: newItem.cat,
      price: newItem.price,
      stock: newItem.stock,
      image: newItem.image,
    })
    state.products.unshift({
      id: Date.now(),
      item_code: created?.item_code || newItem.item_code,
      name: created?.name || newItem.name.trim(),
      cat: created?.cat || newItem.cat || 'General',
      price: Number(newItem.price) || 0,
      stock: Number(newItem.stock) || 0,
      reorder: Number(newItem.reorder) || 10,
      image: created?.image || newItem.image || '',
    })
    newItem.name = ''
    newItem.item_code = ''
    newItem.image = ''
    showNewItemModal.value = false
    toast('Item saved to ERPNext', 'ok')
  } catch (e) {
    toast(`Failed to save item: ${e.message}`, 'err')
  }
}
</script>
