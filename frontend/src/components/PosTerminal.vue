<template>
  <div class="pos-layout">
    <!-- Left: KPI + Categories + Product Grid -->
    <div class="pos-left">
      <div class="kpi-strip">
        <div class="kpi-card">
          <div>
            <div class="kpi-lbl">Today's Sales</div>
            <div class="kpi-val">{{ c }}{{ todaySales.toFixed(0) }}</div>
          </div>
          <div class="kpi-icon"><i class="ti ti-currency-rupee"></i></div>
        </div>
        <div class="kpi-card">
          <div>
            <div class="kpi-lbl">Transactions</div>
            <div class="kpi-val">{{ paidTxCount }}</div>
          </div>
          <div class="kpi-icon" style="background: var(--success-soft); color: var(--success)">
            <i class="ti ti-receipt"></i>
          </div>
        </div>
        <div class="kpi-card">
          <div>
            <div class="kpi-lbl">Low Stock</div>
            <div class="kpi-val">{{ lowStockCount }}</div>
          </div>
          <div class="kpi-icon" style="background: var(--warning-soft); color: var(--warning)">
            <i class="ti ti-alert-triangle"></i>
          </div>
        </div>
      </div>

      <div class="cat-bar">
        <button
          v-for="cat in categories"
          :key="cat"
          class="cat-pill"
          :class="{ active: state.selectedCategory === cat }"
          @click="state.selectedCategory = cat"
        >
          {{ cat }}
        </button>
      </div>

      <div class="product-grid">
        <div
          v-for="p in filteredProducts"
          :key="p.id"
          class="prod-card"
          :class="{
            'in-cart': cartQty(p.id) > 0,
            'out-of-stock': state.settings.validateStock && p.stock <= 0,
          }"
          @click="addToCart(p)"
        >
          <span v-if="cartQty(p.id) > 0" class="prod-qty-badge">{{ cartQty(p.id) }}</span>
          <div class="prod-emoji">
            <img v-if="p.image" :src="p.image" :alt="p.name" />
            <span v-else-if="p.emoji">{{ p.emoji }}</span>
            <i v-else class="ti ti-package"></i>
          </div>
          <div class="prod-name">{{ p.name }}</div>
          <div class="prod-sku">{{ p.item_code }}</div>
          <div class="prod-foot">
            <span class="prod-price">{{ c }}{{ p.price }}</span>
            <span class="prod-stock" :class="{ low: p.stock <= p.reorder }">
              {{ p.stock }} left
            </span>
          </div>
        </div>
      </div>
    </div>

    <!-- Right: Docked Cart Panel -->
    <aside class="cart-panel" :class="{ open: mobileCartOpen }">
      <div class="cart-head">
        <div class="cart-title">
          <i class="ti ti-shopping-cart"></i>
          Current Order
          <span class="badge badge-info">{{ cartCount }}</span>
        </div>
        <div style="display: flex; gap: 6px">
          <button class="btn btn-secondary btn-sm" title="Apply Discount" @click="showDiscountModal = true">
            <i class="ti ti-discount-2"></i>
            {{ state.discountPct ? state.discountPct + '%' : 'Disc' }}
          </button>
          <button
            v-if="state.cart.length"
            class="btn btn-danger btn-sm"
            title="Clear Cart"
            @click="clearCart"
          >
            <i class="ti ti-trash"></i>
          </button>
        </div>
      </div>

      <div class="cart-cust" @click="showCustomerModal = true">
        <div class="avatar">{{ state.selectedCustomer?.initials || '?' }}</div>
        <div style="flex: 1; min-width: 0">
          <div style="font-size: 13px; font-weight: 600">{{ state.selectedCustomer?.name || 'Select Customer' }}</div>
          <div style="font-size: 11px; color: var(--text-muted)">
            {{ state.selectedCustomer ? `${state.selectedCustomer.group} · ${state.selectedCustomer.loyalty} pts` : 'Click to pick customer' }}
          </div>
        </div>
        <i class="ti ti-chevron-right" style="color: var(--text-muted)"></i>
      </div>

      <div v-if="!state.cart.length" class="cart-empty">
        <i class="ti ti-shopping-cart-off" style="font-size: 36px; opacity: 0.45"></i>
        <div style="font-weight: 600; color: var(--text-secondary)">Cart is empty</div>
        <div style="font-size: 12px">Click any item on the left or scan a barcode to start billing.</div>
      </div>

      <div v-else class="cart-items">
        <div v-for="item in state.cart" :key="item.id" class="cart-item">
          <div class="prod-emoji" style="width: 34px; height: 34px; font-size: 16px">
            <img v-if="item.image" :src="item.image" :alt="item.name" />
            <span v-else-if="item.emoji">{{ item.emoji }}</span>
            <i v-else class="ti ti-package"></i>
          </div>
          <div style="flex: 1; min-width: 0">
            <div style="font-size: 13px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">
              {{ item.name }}
            </div>
            <div style="font-size: 11px; color: var(--text-muted)">{{ c }}{{ item.price }} each</div>
          </div>
          <div class="qty-ctl">
            <button class="qty-btn" @click="changeQty(item.id, -1)">−</button>
            <span class="qty-num">{{ item.qty }}</span>
            <button class="qty-btn" @click="changeQty(item.id, 1)">+</button>
          </div>
          <div style="min-width: 58px; text-align: right; font-family: var(--font-mono); font-weight: 600; font-size: 13px">
            {{ c }}{{ (item.price * item.qty).toFixed(0) }}
          </div>
        </div>
      </div>

      <div class="cart-footer">
        <div class="sum-row">
          <span>Subtotal</span>
          <span>{{ c }}{{ cartSubtotal.toFixed(2) }}</span>
        </div>
        <div v-if="cartDiscount > 0" class="sum-row" style="color: var(--success)">
          <span>Discount ({{ state.discountPct }}%)</span>
          <span>-{{ c }}{{ cartDiscount.toFixed(2) }}</span>
        </div>
        <div class="sum-row">
          <span>Tax ({{ state.settings.taxRate }}% GST)</span>
          <span>{{ c }}{{ cartTax.toFixed(2) }}</span>
        </div>
        <div class="sum-total">
          <span>Total</span>
          <span>{{ c }}{{ cartTotal.toFixed(2) }}</span>
        </div>

        <div class="cart-actions">
          <button class="btn btn-secondary" :disabled="!state.cart.length" @click="holdCurrentOrder">
            <i class="ti ti-player-pause"></i> Hold
          </button>
          <button
            class="btn btn-primary"
            :disabled="!state.cart.length || !state.sessionOpen"
            @click="openPaymentModal"
          >
            <i class="ti ti-cash"></i> Pay {{ c }}{{ cartTotal.toFixed(0) }}
          </button>
        </div>
      </div>
    </aside>

    <!-- Customer Picker Modal -->
    <div v-if="showCustomerModal" class="modal-backdrop" @click.self="showCustomerModal = false">
      <div class="modal-box" style="max-width: 460px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px">
              <i class="ti ti-users"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">Select Customer</div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                Assign a customer to the current order
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showCustomerModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 10px">
          <div style="display: flex; gap: 8px; align-items: center">
            <input v-model="custFilter" class="form-control" placeholder="Search customer by name or phone..." />
            <button class="btn btn-primary btn-sm" @click="creatingCust = !creatingCust; if (creatingCust && !quickCust.group) quickCust.group = state.customerGroups[0] || ''">
              <i :class="creatingCust ? 'ti ti-arrow-left' : 'ti ti-user-plus'"></i>
              {{ creatingCust ? 'Back' : 'New' }}
            </button>
          </div>

          <template v-if="creatingCust">
            <div class="dp-card" style="margin-bottom: 0; display: flex; flex-direction: column; gap: 10px">
              <div>
                <label class="form-label">Full Name</label>
                <input v-model="quickCust.name" class="form-control" placeholder="e.g. Karthik Rao" />
              </div>
              <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
                <div>
                  <label class="form-label">Phone Number</label>
                  <input v-model="quickCust.phone" class="form-control" placeholder="98765 43210" />
                </div>
                <div>
                  <label class="form-label">Customer Group</label>
                  <select v-model="quickCust.group" class="form-control">
                    <option v-for="cg in state.customerGroups" :key="cg" :value="cg">{{ cg }}</option>
                  </select>
                </div>
              </div>
              <div style="display: flex; justify-content: flex-end; gap: 8px; margin-top: 4px">
                <button class="btn btn-secondary btn-sm" @click="creatingCust = false">Cancel</button>
                <button class="btn btn-primary btn-sm" @click="createQuickCustomer">
                  <i class="ti ti-check"></i> Create & Select
                </button>
              </div>
            </div>
          </template>

          <template v-else>
            <div
              v-for="cust in filteredCustomers"
              :key="cust.name"
              class="cart-cust"
              style="margin: 0"
              @click="selectCustomer(cust)"
            >
              <div class="avatar">{{ cust.initials }}</div>
              <div style="flex: 1">
                <div style="font-weight: 600">{{ cust.name }}</div>
                <div style="font-size: 11.5px; color: var(--text-muted)">{{ cust.phone }} · {{ cust.group }}</div>
              </div>
              <span class="badge badge-info">{{ cust.loyalty }} pts</span>
            </div>
          </template>
        </div>
      </div>
    </div>

    <!-- Discount Modal -->
    <div v-if="showDiscountModal" class="modal-backdrop" @click.self="showDiscountModal = false">
      <div class="modal-box" style="max-width: 390px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px">
              <i class="ti ti-discount-2"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">Order Discount</div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                Apply a percentage discount to this order
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showDiscountModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body">
          <label class="form-label">Discount Percentage (%)</label>
          <input v-model.number="discountInput" type="number" min="0" max="100" class="form-control" />
          <div style="display: flex; gap: 6px; margin-top: 10px">
            <button v-for="pct in [0, 5, 10, 15, 20]" :key="pct" class="btn btn-secondary btn-sm" @click="discountInput = pct">
              {{ pct }}%
            </button>
          </div>
        </div>
        <div class="modal-foot">
          <button class="btn btn-secondary" @click="showDiscountModal = false">Cancel</button>
          <button class="btn btn-primary" @click="applyDiscount">
            <i class="ti ti-check"></i> Apply Discount
          </button>
        </div>
      </div>
    </div>

    <!-- Payment Modal -->
    <div v-if="showPayModal" class="modal-backdrop" @click.self="showPayModal = false">
      <div class="modal-box" style="max-width: 460px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px; background: var(--success-soft); color: var(--success)">
              <i class="ti ti-cash"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">Complete Payment</div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                Select payment method and confirm billing
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showPayModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 14px">
          <div style="text-align: center; padding: 12px; background: var(--bg-elevated); border-radius: var(--radius-md)">
            <div style="font-size: 11.5px; color: var(--text-muted); text-transform: uppercase">Amount Due</div>
            <div style="font-size: 28px; font-weight: 700; font-family: var(--font-mono); color: var(--accent)">
              {{ c }}{{ cartTotal.toFixed(2) }}
            </div>
          </div>

          <div>
            <label class="form-label">Payment Method</label>
            <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px">
              <button
                v-for="m in ['Cash', 'Card', 'UPI']"
                :key="m"
                class="btn"
                :class="payMethod === m ? 'btn-primary' : 'btn-secondary'"
                @click="payMethod = m"
              >
                <i :class="m === 'Cash' ? 'ti ti-cash' : m === 'Card' ? 'ti ti-credit-card' : 'ti ti-qrcode'"></i>
                {{ m }}
              </button>
            </div>
          </div>

          <div v-if="payMethod === 'Cash'">
            <label class="form-label">Cash Tendered</label>
            <input v-model.number="tendered" type="number" class="form-control" />
            <div style="display: flex; gap: 6px; margin-top: 8px">
              <button class="btn btn-secondary btn-sm" @click="tendered = cartTotal">Exact</button>
              <button v-for="amt in [100, 500, 1000, 2000]" :key="amt" class="btn btn-secondary btn-sm" @click="tendered = amt">
                {{ c }}{{ amt }}
              </button>
            </div>
            <div style="margin-top: 10px; display: flex; justify-content: space-between; font-size: 14px; font-weight: 600">
              <span>Change Due</span>
              <span style="font-family: var(--font-mono); color: var(--success)">
                {{ c }}{{ Math.max(0, tendered - cartTotal).toFixed(2) }}
              </span>
            </div>
          </div>
        </div>
        <div class="modal-foot">
          <button class="btn btn-secondary" @click="showPayModal = false">Cancel</button>
          <button class="btn btn-success" @click="confirmPayment">
            <i class="ti ti-check"></i> Confirm & Print
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { usePosStore } from '../stores/posStore'

defineProps({ mobileCartOpen: Boolean })

const {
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
  addToCart,
  changeQty,
  clearCart,
  holdCurrentOrder,
  completeCheckout,
  createCustomerInErp,
  toast,
} = usePosStore()

const c = computed(() => state.settings.currency)

const filteredProducts = computed(() => {
  const q = state.searchQuery.trim().toLowerCase()
  return state.products.filter(
    (p) =>
      (state.selectedCategory === 'All' || p.cat === state.selectedCategory) &&
      (!q || p.name.toLowerCase().includes(q) || p.item_code.toLowerCase().includes(q))
  )
})

function cartQty(id) {
  return state.cart.find((i) => i.id === id)?.qty || 0
}

const showCustomerModal = ref(false)
const custFilter = ref('')
const creatingCust = ref(false)
const quickCust = reactive({ name: '', phone: '', group: 'Retail' })
const filteredCustomers = computed(() => {
  const q = custFilter.value.toLowerCase()
  return state.customers.filter((cu) => cu.name.toLowerCase().includes(q) || cu.phone.includes(q))
})
function selectCustomer(cust) {
  state.selectedCustomer = cust
  showCustomerModal.value = false
  creatingCust.value = false
  toast(`Customer set to ${cust.name}`)
}

async function createQuickCustomer() {
  if (!quickCust.name.trim()) {
    toast('Customer name is required', 'warn')
    return
  }
  const initials = quickCust.name
    .split(' ')
    .map((w) => w[0])
    .join('')
    .toUpperCase()
    .slice(0, 2)
  try {
    const res = await createCustomerInErp({ name: quickCust.name.trim(), phone: quickCust.phone, group: quickCust.group })
    const created = {
      name: res?.name || quickCust.name.trim(),
      customer_id: res?.customer_id || quickCust.name.trim(),
      phone: res?.phone || quickCust.phone || '—',
      group: res?.group || quickCust.group,
      spent: 0,
      orders: 0,
      loyalty: 0,
      last: '—',
      initials,
    }
    state.customers.unshift(created)
    state.selectedCustomer = created
    quickCust.name = ''
    quickCust.phone = ''
    creatingCust.value = false
    showCustomerModal.value = false
    toast(`Created & selected ${created.name}`, 'ok')
  } catch (e) {
    toast(`Failed to create customer: ${e.message}`, 'err')
  }
}

const showDiscountModal = ref(false)
const discountInput = ref(state.discountPct)
function applyDiscount() {
  state.discountPct = Math.max(0, Math.min(100, Number(discountInput.value) || 0))
  showDiscountModal.value = false
  toast(`Discount set to ${state.discountPct}%`)
}

const showPayModal = ref(false)
const payMethod = ref('Cash')
const tendered = ref(0)

function openPaymentModal() {
  tendered.value = cartTotal.value
  showPayModal.value = true
}

async function confirmPayment() {
  await completeCheckout(payMethod.value)
  showPayModal.value = false
}
</script>
