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

      <div v-if="state.settings.barcodeScanner" style="display: flex; gap: 8px; align-items: center">
        <div class="search-wrap" style="max-width: none; flex: 1">
          <i class="ti ti-barcode search-icon"></i>
          <input
            ref="barcodeInputEl"
            v-model="barcodeInput"
            class="search-input"
            type="text"
            placeholder="Scan barcode, serial no, batch, or item code and press Enter…"
            @keyup.enter="handleBarcodeScan"
          />
        </div>
        <button class="btn btn-secondary btn-sm" title="Scan with camera" @click="openCameraScanner">
          <i class="ti ti-scan"></i> Scan
        </button>
        <button class="btn btn-primary btn-sm" @click="handleBarcodeScan">
          <i class="ti ti-plus"></i> Add
        </button>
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
          v-for="p in pagedProducts"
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
          <div style="display: flex; align-items: center; justify-content: space-between; gap: 4px">
            <span class="prod-sku">{{ p.item_code }}</span>
            <span
              v-if="expirySummary(p).expiredCount > 0"
              class="badge badge-danger"
              style="padding: 1px 5px; font-size: 9.5px"
            >
              Expired
            </span>
            <span
              v-else-if="expirySummary(p).nearCount > 0"
              class="badge badge-warn"
              style="padding: 1px 5px; font-size: 9.5px"
            >
              Exp {{ expirySummary(p).nearestDays }}d
            </span>
          </div>
          <div class="prod-foot">
            <span class="prod-price" style="display: flex; align-items: center; gap: 5px; flex-wrap: wrap">
              <template v-if="p.discountPct">
                <span>{{ c }}{{ (p.price * (1 - p.discountPct / 100)).toFixed(2).replace(/\.00$/, '') }}</span>
                <span style="text-decoration: line-through; color: var(--text-muted); font-size: 11px; font-weight: 500">
                  {{ c }}{{ p.price }}
                </span>
                <span class="badge badge-ok" style="padding: 1px 5px; font-size: 10px">-{{ p.discountPct }}%</span>
              </template>
              <template v-else>{{ c }}{{ p.price }}</template>
            </span>
            <span class="prod-stock" :class="{ low: p.stock <= p.reorder }">
              {{ p.stock }} left
            </span>
          </div>
        </div>
      </div>

      <PagerBar v-model="prodPage" :total="filteredProducts.length" :page-size="15" />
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
          <button
            v-if="state.permissions.can_discount && state.settings.orderDiscount"
            class="btn btn-secondary btn-sm"
            title="Apply Discount"
            @click="showDiscountModal = true"
          >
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
            {{
              state.selectedCustomer
                ? `${resolveCustomerTier(state.selectedCustomer)} (${MEMBERSHIP_PLANS[resolveCustomerTier(state.selectedCustomer)].discountPct}% off) · ${state.selectedCustomer.loyalty} pts`
                : 'Click to pick customer'
            }}
          </div>
        </div>
        <i class="ti ti-chevron-right" style="color: var(--text-muted)"></i>
      </div>
      <button
        type="button"
        class="btn btn-secondary btn-sm"
        style="margin: 8px 12px 0; width: calc(100% - 24px); justify-content: center"
        @click="state.loyaltyAutoScan = true; state.loyaltyModalOpen = true"
      >
        <i class="ti ti-scan"></i> Scan Loyalty Card
      </button>

      <div v-if="!state.cart.length" class="cart-empty">
        <i class="ti ti-shopping-cart-off" style="font-size: 36px; opacity: 0.45"></i>
        <div style="font-weight: 600; color: var(--text-secondary)">Cart is empty</div>
        <div style="font-size: 12px">Click any item on the left or scan a barcode to start billing.</div>
      </div>

      <div v-else class="cart-items">
        <div
          v-for="item in state.cart"
          :key="item.id"
          class="cart-item"
          style="flex-direction: column; align-items: stretch; gap: 6px"
        >
          <div style="display: flex; align-items: center; gap: 10px; min-width: 0">
            <div class="prod-emoji" style="width: 34px; height: 34px; font-size: 16px; flex-shrink: 0; cursor: pointer" @click="openItemEditor(item)">
              <img v-if="item.image" :src="item.image" :alt="item.name" />
              <span v-else-if="item.emoji">{{ item.emoji }}</span>
              <i v-else class="ti ti-package"></i>
            </div>
            <div style="flex: 1; min-width: 0; cursor: pointer" title="Click to edit rate, discount, UOM or batch" @click="openItemEditor(item)">
              <div style="font-size: 13px; font-weight: 600; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">
                {{ item.name }}
              </div>
              <div style="font-size: 11px; color: var(--text-muted)">{{ item.uom || 'Nos' }}</div>
            </div>
            <div style="font-family: var(--font-mono); font-weight: 700; font-size: 13.5px; flex-shrink: 0">
              {{ c }}{{ (item.price * (1 - (item.discountPct || 0) / 100) * item.qty).toFixed(2).replace(/\.00$/, '') }}
            </div>
          </div>

          <div style="display: flex; align-items: center; justify-content: space-between; gap: 8px; padding-left: 44px">
            <div style="font-size: 11px; color: var(--text-muted); display: flex; align-items: center; gap: 5px; flex-wrap: wrap">
              <template v-if="item.discountPct">
                <span style="color: var(--text-primary); font-weight: 600">{{ c }}{{ (item.price * (1 - item.discountPct / 100)).toFixed(2).replace(/\.00$/, '') }}</span>
                <span style="text-decoration: line-through">{{ c }}{{ item.price }}</span>
                <span class="badge badge-ok" style="padding: 1px 5px; font-size: 10px">-{{ item.discountPct }}%</span>
              </template>
              <span v-else>{{ c }}{{ item.price }} each</span>
            </div>

            <div style="display: flex; align-items: center; gap: 6px; flex-shrink: 0">
              <div class="qty-ctl">
                <button class="qty-btn" @click="changeQty(item.id, -1)">−</button>
                <span class="qty-num">{{ item.qty }}</span>
                <button class="qty-btn" @click="changeQty(item.id, 1)">+</button>
              </div>
              <button
                class="icon-btn"
                style="width: 26px; height: 26px; font-size: 13px"
                title="Edit item / Add discount"
                @click="openItemEditor(item)"
              >
                <i class="ti ti-discount-2"></i>
              </button>
            </div>
          </div>
        </div>
      </div>

      <div class="cart-footer">
        <div style="display: flex; gap: 6px; margin-bottom: 8px">
          <div
            v-if="state.appliedCoupon"
            style="
              flex: 1;
              display: flex;
              align-items: center;
              justify-content: space-between;
              background: var(--success-soft);
              color: var(--success);
              padding: 4px 8px;
              border-radius: 6px;
              font-size: 11.5px;
              font-weight: 600;
            "
          >
            <span>Coupon: {{ state.appliedCoupon.code }}</span>
            <button
              type="button"
              style="background: none; border: 0; color: inherit; cursor: pointer; font-weight: 700"
              @click="clearCpn"
            >
              ×
            </button>
          </div>
          <div v-else style="display: flex; gap: 5px; flex: 1">
            <input
              v-model="cpnCode"
              class="form-control"
              placeholder="Coupon (WELCOME100)"
              style="padding: 5px 8px; font-size: 12px"
              @keyup.enter="applyCpn"
            />
            <button type="button" class="btn btn-secondary btn-sm" @click="applyCpn">Apply</button>
          </div>
        </div>
        <div class="sum-row">
          <span>Subtotal</span>
          <span>{{ c }}{{ cartSubtotal.toFixed(2) }}</span>
        </div>
        <div v-if="cartDiscount > 0" class="sum-row" style="color: var(--success)">
          <span>Discount ({{ state.discountPct }}%)</span>
          <span>-{{ c }}{{ cartDiscount.toFixed(2) }}</span>
        </div>
        <div v-if="cartPromo.amount > 0" class="sum-row" style="color: var(--success); font-weight: 600">
          <span>Auto-Promo ({{ cartPromo.applied.length }})</span>
          <span>-{{ c }}{{ cartPromo.amount.toFixed(2) }}</span>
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
          <button
            v-if="state.settings.holdOrders"
            class="btn btn-secondary"
            :disabled="!state.cart.length"
            @click="holdCurrentOrder"
          >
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

        <button
          v-if="state.cart.length"
          type="button"
          class="btn btn-secondary btn-sm"
          style="width: 100%; margin-top: 7px"
          @click="openCustScreen"
        >
          <i class="ti ti-qrcode"></i> Customer Display &amp; Dynamic UPI QR
        </button>

        <div
          v-if="state.lastOrder"
          style="
            margin-top: 8px;
            padding: 7px 9px;
            background: var(--bg-elevated);
            border: 1px solid var(--border);
            border-radius: var(--radius-sm);
            display: flex;
            align-items: center;
            justify-content: space-between;
            gap: 6px;
            font-size: 11.5px;
          "
        >
          <span style="font-weight: 600; color: var(--success)">Last: {{ state.lastOrder.id }}</span>
          <div style="display: flex; gap: 5px">
            <button
              type="button"
              class="btn btn-secondary btn-sm"
              style="padding: 3px 7px; font-size: 11px"
              @click="printReceipt(state.lastOrder, state.settings, state.cashier.name)"
            >
              Print
            </button>
            <button
              type="button"
              class="btn btn-success btn-sm"
              style="padding: 3px 7px; font-size: 11px"
              @click="sendWhatsAppReceipt(state.lastOrder)"
            >
              WhatsApp
            </button>
          </div>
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
            <div style="font-size: 12px; color: var(--text-muted)">
              {{ filteredCustomers.length }} customer{{ filteredCustomers.length === 1 ? '' : 's' }} found
            </div>
            <div style="max-height: 420px; overflow-y: auto; display: flex; flex-direction: column; gap: 8px">
            <div
              v-for="cust in pagedCustomers"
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
            </div>
            <PagerBar v-model="custPage" :total="filteredCustomers.length" :page-size="20" />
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

    <!-- Payment Modal (Split / Multi-Mode + Draft) -->
    <div v-if="showPayModal" class="modal-backdrop" @click.self="showPayModal = false">
      <div class="modal-box" style="max-width: 480px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px; background: var(--success-soft); color: var(--success)">
              <i class="ti ti-cash"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">Complete Payment</div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                Single or split payment across modes
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showPayModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 12px">
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <div style="text-align: center; padding: 10px; background: var(--bg-elevated); border-radius: var(--radius-md)">
              <div style="font-size: 11px; color: var(--text-muted); text-transform: uppercase">Amount Due</div>
              <div style="font-size: 22px; font-weight: 700; font-family: var(--font-mono); color: var(--accent)">
                {{ c }}{{ payableTotal.toFixed(2) }}
              </div>
            </div>
            <div style="text-align: center; padding: 10px; background: var(--bg-elevated); border-radius: var(--radius-md)">
              <div style="font-size: 11px; color: var(--text-muted); text-transform: uppercase">
                {{ splitChangeDue > 0 ? 'Change Due' : 'Remaining' }}
              </div>
              <div
                style="font-size: 22px; font-weight: 700; font-family: var(--font-mono)"
                :style="{ color: splitChangeDue > 0 ? 'var(--success)' : splitRemaining > 0 ? 'var(--warning)' : 'var(--success)' }"
              >
                {{ c }}{{ (splitChangeDue > 0 ? splitChangeDue : splitRemaining).toFixed(2) }}
              </div>
            </div>
          </div>

          <div
            v-if="state.settings.loyaltyProgram && (state.selectedCustomer?.loyalty || 0) > 0"
            class="dp-card"
            style="margin: 0; display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap"
          >
            <div>
              <div style="font-size: 12.5px; font-weight: 600">
                <i class="ti ti-gift" style="color: var(--accent)"></i> Redeem Loyalty Points
              </div>
              <div style="font-size: 11px; color: var(--text-muted)">
                Available: {{ state.selectedCustomer.loyalty }} pts ({{ c }}{{ state.selectedCustomer.loyalty }})
              </div>
            </div>
            <div style="display: flex; align-items: center; gap: 6px">
              <input
                v-model.number="loyaltyPtsToRedeem"
                type="number"
                min="0"
                :max="maxRedeemablePts"
                class="form-control"
                style="width: 84px"
                @input="onLoyaltyChange"
              />
              <button class="btn btn-secondary btn-sm" @click="applyMaxLoyalty">Max</button>
            </div>
          </div>

          <div
            v-if="(state.selectedCustomer?.wallet || 0) > 0"
            class="dp-card"
            style="margin: 0; display: flex; align-items: center; justify-content: space-between; gap: 10px; flex-wrap: wrap"
          >
            <div>
              <div style="font-size: 12.5px; font-weight: 600">
                <i class="ti ti-wallet" style="color: var(--success)"></i> Store Credit Wallet
              </div>
              <div style="font-size: 11px; color: var(--text-muted)">
                Balance: {{ c }}{{ state.selectedCustomer.wallet }}
              </div>
            </div>
            <div style="display: flex; align-items: center; gap: 6px">
              <input
                v-model.number="walUse"
                type="number"
                min="0"
                :max="walMax"
                class="form-control"
                style="width: 84px"
                @input="onWal"
              />
              <button class="btn btn-secondary btn-sm" @click="applyMaxWal">Max</button>
            </div>
          </div>

          <div
            class="dp-card"
            style="margin: 0; display: flex; align-items: center; justify-content: space-between; gap: 8px; flex-wrap: wrap"
          >
            <div style="flex: 1; min-width: 160px">
              <div style="font-size: 12.5px; font-weight: 600">
                <i class="ti ti-ticket" style="color: var(--warning)"></i> Gift Card / Voucher
              </div>
              <div v-if="gcApplied" style="font-size: 11px; color: var(--success)">
                Applied {{ gcApplied.code }}: -{{ c }}{{ gcAmt.toFixed(2) }} (Bal {{ c }}{{ gcApplied.balance }})
              </div>
              <div v-else style="font-size: 11px; color: var(--text-muted)">
                Enter GC-XXXX code to redeem
                <div v-if="customerGiftCards.length" style="display: flex; gap: 4px; flex-wrap: wrap; margin-top: 4px">
                  <button
                    v-for="g in customerGiftCards"
                    :key="g.code"
                    type="button"
                    class="badge badge-warn"
                    style="cursor: pointer; border: 0"
                    @click="gcInput = g.code; applyGc()"
                  >
                    {{ g.code }} ({{ c }}{{ g.balance }})
                  </button>
                </div>
              </div>
            </div>
            <div style="display: flex; align-items: center; gap: 6px">
              <input
                v-model="gcInput"
                class="form-control"
                placeholder="GC-XXXX-XXXX"
                style="width: 126px"
              />
              <button v-if="!gcApplied" class="btn btn-secondary btn-sm" @click="applyGc">Apply</button>
              <button v-else class="btn btn-secondary btn-sm" @click="clearGc">Remove</button>
            </div>
          </div>

          <div v-for="m in paymentModes" :key="m" style="display: flex; align-items: center; gap: 8px">
            <button
              class="btn btn-sm"
              style="width: 92px; justify-content: flex-start"
              :class="payAmounts[m] > 0 ? 'btn-primary' : 'btn-secondary'"
              @click="setSinglePayment(m)"
            >
              <i :class="m === 'Cash' ? 'ti ti-cash' : m === 'Card' ? 'ti ti-credit-card' : m === 'Credit' ? 'ti ti-file-invoice' : 'ti ti-qrcode'"></i>
              {{ m }}
            </button>
            <input v-model.number="payAmounts[m]" type="number" min="0" step="any" class="form-control" style="flex: 1" />
            <button class="btn btn-secondary btn-sm" title="Fill remaining balance" @click="fillRemaining(m)">Fill</button>
          </div>

          <div v-if="payAmounts.Card > 0" style="display: flex; align-items: center; gap: 8px">
            <span style="font-size: 12px; color: var(--text-muted); white-space: nowrap">Card Ref #</span>
            <input v-model="cardRefNo" class="form-control" placeholder="Optional EDC / Approval #" style="flex: 1" />
          </div>

          <div style="display: flex; gap: 6px; flex-wrap: wrap">
            <button v-for="amt in [100, 500, 1000, 2000]" :key="amt" class="btn btn-secondary btn-sm" @click="payAmounts.Cash = amt">
              Cash {{ c }}{{ amt }}
            </button>
          </div>
        </div>
        <div class="modal-foot" style="justify-content: space-between">
          <button class="btn btn-secondary" @click="saveDraftOrder">
            <i class="ti ti-file-text"></i> Save Draft
          </button>
          <div style="display: flex; gap: 8px">
            <button class="btn btn-secondary" @click="showPayModal = false">Cancel</button>
            <button class="btn btn-success" :disabled="totalPaid <= 0 && payableTotal > 0" @click="confirmPayment">
              <i class="ti ti-check"></i> {{ state.settings.autoPrint ? 'Confirm & Print' : 'Confirm Payment' }}
            </button>
          </div>
        </div>
      </div>

      <PagerBar v-model="prodPage" :total="filteredProducts.length" :page-size="12" />
    </div>

    <!-- Cart Item Editor + Numpad Modal -->
    <div v-if="editingItem" class="modal-backdrop" @click.self="editingItem = null">
      <div class="modal-box" style="max-width: 420px">
        <div class="modal-head">
          <div>
            <div style="font-weight: 700; font-size: 15px">{{ editingItem.name }}</div>
            <div style="font-size: 11.5px; color: var(--text-muted)">{{ editingItem.item_code }}</div>
          </div>
          <button class="icon-btn" @click="editingItem = null"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 12px">
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <div>
              <label class="form-label">Quantity</label>
              <input v-model.number="itemForm.qty" type="number" min="1" class="form-control" />
            </div>
            <div>
              <label class="form-label">Unit Rate ({{ c }})</label>
              <input v-model.number="itemForm.price" type="number" min="0" step="any" class="form-control" :disabled="!state.permissions.can_edit_rate" />
            </div>
            <div>
              <label class="form-label">Item Discount (%)</label>
              <input
                v-model.number="itemForm.discountPct"
                type="number"
                min="0"
                max="100"
                class="form-control"
                :disabled="!state.permissions.can_discount || !state.settings.itemDiscount"
              />
            </div>
            <div>
              <label class="form-label">UOM</label>
              <select v-model="itemForm.uom" class="form-control">
                <option v-for="u in uomOptions" :key="u" :value="u">{{ u }}</option>
              </select>
            </div>
          </div>

          <div v-if="editingItem.has_batch_no || editingItem.has_serial_no || itemForm.batch_no || itemForm.serial_no" style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <div>
              <label class="form-label">Batch No (FEFO)</label>
              <select
                v-if="Array.isArray(editingItem.batches) && editingItem.batches.length"
                v-model="itemForm.batch_no"
                class="form-control"
              >
                <option value="">Auto FEFO</option>
                <option
                  v-for="b in productBatches(editingItem)"
                  :key="b.batch_id"
                  :value="b.batch_id"
                  :disabled="batchDaysLeft(b.expiry_date) <= 0 || b.qty <= 0"
                >
                  {{ b.batch_id }} · Exp {{ b.expiry_date }} ({{ batchDaysLeft(b.expiry_date) <= 0 ? 'EXPIRED' : `${batchDaysLeft(b.expiry_date)}d` }}) · Qty {{ b.qty }}
                </option>
              </select>
              <input v-else v-model="itemForm.batch_no" type="text" class="form-control" placeholder="Optional" />
            </div>
            <div>
              <label class="form-label">Serial No</label>
              <input v-model="itemForm.serial_no" type="text" class="form-control" placeholder="Optional" />
            </div>
          </div>

          <!-- Quick Qty Numpad -->
          <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 6px">
            <button v-for="n in [1, 2, 3, 5, 10, 12, 20, 50]" :key="n" class="btn btn-secondary btn-sm" @click="itemForm.qty = n">
              ×{{ n }}
            </button>
          </div>
        </div>
        <div class="modal-foot" style="justify-content: space-between">
          <button class="btn btn-danger btn-sm" @click="deleteEditingItem">
            <i class="ti ti-trash"></i> Remove
          </button>
          <div style="display: flex; gap: 8px">
            <button class="btn btn-secondary" @click="editingItem = null">Cancel</button>
            <button class="btn btn-primary" @click="saveItemEdit">
              <i class="ti ti-check"></i> Update Item
            </button>
          </div>
        </div>
      </div>

      <PagerBar v-model="prodPage" :total="filteredProducts.length" :page-size="12" />
    </div>
    <!-- Camera Barcode Scanner Modal -->
    <div v-if="showCameraModal" class="modal-backdrop" @click.self="closeCameraScanner">
      <div class="modal-box" style="max-width: 420px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px">
              <i class="ti ti-scan"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">Camera Barcode Scanner</div>
              <div style="font-size: 11.5px; color: var(--text-muted)">Point camera at a product barcode</div>
            </div>
          </div>
          <button class="icon-btn" @click="closeCameraScanner"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body">
          <video ref="cameraVideoEl" autoplay playsinline muted style="width: 100%; border-radius: var(--radius-md); background: #000; max-height: 280px; object-fit: cover"></video>
        </div>
        <div class="modal-foot">
          <button class="btn btn-secondary" @click="closeCameraScanner">Close</button>
        </div>
      </div>
    </div>

    <!-- Customer Display & Dynamic UPI QR Modal -->
    <div v-if="custScreenOpen" class="modal-backdrop" @click.self="custScreenOpen = false">
      <div class="modal-box" style="max-width: 560px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px; background: var(--accent-soft); color: var(--accent)">
              <i class="ti ti-qrcode"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">Customer Display &amp; Dynamic UPI QR</div>
              <div style="font-size: 11.5px; color: var(--text-muted)">Live bill summary &amp; scan-to-pay UPI QR</div>
            </div>
          </div>
          <button class="icon-btn" @click="custScreenOpen = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: grid; grid-template-columns: 1fr auto; gap: 16px; align-items: center">
          <div>
            <div style="font-size: 12px; color: var(--text-muted)">{{ state.company || state.settings.company || 'VeloPOS' }}</div>
            <div style="font-size: 28px; font-weight: 800; font-family: var(--font-mono); color: var(--accent); margin: 4px 0">
              {{ c }}{{ Number(payableTotal || cartTotal).toFixed(2) }}
            </div>
            <div style="font-size: 12px; color: var(--text-muted); margin-bottom: 10px">
              {{ cartCount }} item(s) · Tax {{ c }}{{ cartTax.toFixed(2) }}
              <span v-if="cartPromo.amount > 0" style="color: var(--success)"> · Saved {{ c }}{{ cartPromo.amount.toFixed(0) }}</span>
            </div>
            <div style="max-height: 120px; overflow-y: auto; border: 1px solid var(--border); border-radius: var(--radius-sm); padding: 8px; font-size: 12px; margin-bottom: 10px">
              <div v-for="it in state.cart" :key="it.id" style="display: flex; justify-content: space-between; padding: 2px 0">
                <span>{{ it.name }} × {{ it.qty }}</span>
                <span style="font-family: var(--font-mono)">{{ c }}{{ (it.price * (1 - (it.discountPct || 0) / 100) * it.qty).toFixed(2) }}</span>
              </div>
            </div>
            <div v-if="state.selectedCustomer" style="font-size: 12px; background: var(--bg-elevated); padding: 8px 10px; border-radius: var(--radius-sm)">
              <div style="font-weight: 600">
                {{ state.selectedCustomer.name }} · {{ resolveCustomerTier(state.selectedCustomer) }} Member
              </div>
              <div style="color: var(--success); margin-top: 2px">
                Earning +{{
                  Math.floor(cartTotal / 100) *
                  (MEMBERSHIP_PLANS[resolveCustomerTier(state.selectedCustomer)] || MEMBERSHIP_PLANS.Silver).pointsPer100 *
                  (state.loyaltyConfig.birthday2x && isBirthdayMonth(state.selectedCustomer) ? 2 : 1)
                }} loyalty pts on this bill
              </div>
            </div>
          </div>
          <div style="background: #fff; padding: 14px; border-radius: 12px; text-align: center; color: #0f172a; border: 1px solid var(--border)">
            <div
              ref="upiQrEl"
              style="width: 156px; height: 156px; margin: 0 auto; display: flex; align-items: center; justify-content: center"
            ></div>
            <div style="font-size: 12px; font-weight: 700; margin-top: 8px">{{ state.settings.upiId || 'velopos@upi' }}</div>
            <div style="font-size: 11px; color: #64748b">
              Exact Pay: {{ c }}{{ Number(payableTotal || cartTotal).toFixed(2) }}
            </div>
          </div>
        </div>
        <div class="modal-foot" style="justify-content: space-between">
          <div style="display: flex; align-items: center; gap: 6px">
            <span style="font-size: 11.5px; color: var(--text-muted)">UPI ID:</span>
            <input
              v-model="state.settings.upiId"
              class="form-control"
              style="width: 160px; padding: 4px 8px; font-size: 12px"
              @change="openCustScreen"
            />
          </div>
          <div style="display: flex; gap: 8px">
            <button class="btn btn-secondary btn-sm" @click="custScreenOpen = false">Close</button>
            <button
              class="btn btn-success btn-sm"
              @click="custScreenOpen = false; openPaymentModal(); setSinglePayment('UPI')"
            >
              Mark Paid via UPI
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, nextTick, onBeforeUnmount } from 'vue'
import {
  usePosStore,
  MEMBERSHIP_PLANS,
  resolveCustomerTier,
  applyMemberDiscount,
  ensureQrLibrary,
  sendWhatsAppReceipt,
  findGiftCard,
  isBirthdayMonth,
  expirySummary,
  productBatches,
  batchDaysLeft,
} from '../stores/posStore'
import { printReceipt } from '../utils/receiptPrinter'
import PagerBar from './PagerBar.vue'

defineProps({ mobileCartOpen: Boolean })

const {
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
  addToCart,
  updateCartItem,
  removeFromCart,
  changeQty,
  clearCart,
  holdCurrentOrder,
  completeCheckout,
  lookupBarcodeInErp,
  createCustomerInErp,
  toast,
} = usePosStore()

const c = computed(() => state.settings.currency)

const prodPage = ref(1)
const filteredProducts = computed(() => {
  const q = state.searchQuery.trim().toLowerCase()
  return state.products.filter(
    (p) =>
      (state.selectedCategory === 'All' || p.cat === state.selectedCategory) &&
      (!q || p.name.toLowerCase().includes(q) || p.item_code.toLowerCase().includes(q))
  )
})
const pagedProducts = computed(() => {
  const start = (prodPage.value - 1) * 12
  return filteredProducts.value.slice(start, start + 12)
})
watch(() => filteredProducts.value.length, () => {
  if (prodPage.value > Math.max(1, Math.ceil(filteredProducts.value.length / 12))) prodPage.value = 1
})
watch([() => state.selectedCategory, () => state.searchQuery], () => {
  prodPage.value = 1
})

function cartQty(id) {
  return state.cart.find((i) => i.id === id)?.qty || 0
}

const showCustomerModal = ref(false)
const custFilter = ref('')
const custPage = ref(1)
const creatingCust = ref(false)
const quickCust = reactive({ name: '', phone: '', group: 'Retail' })
const filteredCustomers = computed(() => {
  const q = custFilter.value.trim().toLowerCase()
  return state.customers.filter((cu) =>
    String(cu.name || '').toLowerCase().includes(q) ||
    String(cu.phone || '').includes(q)
  )
})
const pagedCustomers = computed(() => {
  const start = (custPage.value - 1) * 20
  return filteredCustomers.value.slice(start, start + 20)
})
watch(custFilter, () => {
  custPage.value = 1
})
watch(filteredCustomers, () => {
  const totalPages = Math.max(1, Math.ceil(filteredCustomers.value.length / 20))
  if (custPage.value > totalPages) custPage.value = totalPages
})
watch(() => state.selectedCustomer, (newCust) => {
  if (newCust) {
    const tier = resolveCustomerTier(newCust)
    toast(`Customer switched to ${newCust.name} (${tier})`, 'ok')
  }
})

function selectCustomer(cust) {
  state.selectedCustomer = cust
  showCustomerModal.value = false
  creatingCust.value = false
  applyMemberDiscount(cust)
  const tier = resolveCustomerTier(cust)
  const plan = MEMBERSHIP_PLANS[tier]
  toast(`${cust.name} selected (${tier} · ${plan.discountPct}% member disc)`, 'ok')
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

const barcodeInput = ref('')
const barcodeInputEl = ref(null)
async function handleBarcodeScan() {
  const code = barcodeInput.value.trim()
  if (!code) {
    barcodeInputEl.value?.focus()
    toast('Scan or enter a barcode / item code first', 'info')
    return
  }
  const lower = code.toLowerCase()
  const local = state.products.find(
    (p) =>
      p.item_code?.toLowerCase() === lower ||
      p.name?.toLowerCase() === lower ||
      (Array.isArray(p.barcodes) && p.barcodes.some((b) => b.toLowerCase() === lower))
  )
  if (local) {
    addToCart(local)
    barcodeInput.value = ''
    barcodeInputEl.value?.focus()
    toast(`Added ${local.name}`, 'ok')
    return
  }
  try {
    const res = await lookupBarcodeInErp(code)
    if (res?.item_code) {
      const prod = state.products.find((p) => p.item_code === res.item_code)
      if (prod) {
        addToCart(prod, { batch_no: res.batch_no || '', serial_no: res.serial_no || '' })
        barcodeInput.value = ''
        barcodeInputEl.value?.focus()
        toast(`Scanned ${prod.name}`, 'ok')
        return
      }
    }
    toast(`No item found for "${code}"`, 'warn')
  } catch (e) {
    toast(`Barcode lookup failed: ${e.message}`, 'err')
  }
}

const showCameraModal = ref(false)
const cameraVideoEl = ref(null)
let cameraStream = null
let scanTimer = null

async function openCameraScanner() {
  if (!('BarcodeDetector' in window)) {
    toast('Camera BarcodeDetector is not supported in this browser — use a USB scanner or type the code', 'warn')
    return
  }
  if (!navigator.mediaDevices?.getUserMedia) {
    toast('Camera access requires HTTPS or localhost', 'warn')
    return
  }
  showCameraModal.value = true
  await nextTick()
  try {
    cameraStream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } })
    if (cameraVideoEl.value) {
      cameraVideoEl.value.srcObject = cameraStream
    }
    const detector = new window.BarcodeDetector()
    scanTimer = setInterval(async () => {
      if (!cameraVideoEl.value || cameraVideoEl.value.readyState < 2) return
      try {
        const codes = await detector.detect(cameraVideoEl.value)
        if (codes.length && codes[0].rawValue) {
          barcodeInput.value = codes[0].rawValue
          closeCameraScanner()
          await handleBarcodeScan()
        }
      } catch {
        // ignore transient frame decode errors
      }
    }, 300)
  } catch (e) {
    closeCameraScanner()
    toast(`Camera error: ${e.message}`, 'err')
  }
}

function closeCameraScanner() {
  if (scanTimer) {
    clearInterval(scanTimer)
    scanTimer = null
  }
  if (cameraStream) {
    cameraStream.getTracks().forEach((t) => t.stop())
    cameraStream = null
  }
  showCameraModal.value = false
}

onBeforeUnmount(closeCameraScanner)

const editingItem = ref(null)
const itemForm = reactive({ qty: 1, price: 0, discountPct: 0, uom: 'Nos', batch_no: '', serial_no: '' })
const uomOptions = computed(() => {
  const list = state.uoms?.length ? [...state.uoms] : ['Nos']
  if (itemForm.uom && !list.includes(itemForm.uom)) list.unshift(itemForm.uom)
  return list
})
function openItemEditor(item) {
  editingItem.value = item
  itemForm.qty = item.qty
  itemForm.price = item.price
  itemForm.discountPct = item.discountPct || 0
  itemForm.uom = item.uom || 'Nos'
  itemForm.batch_no = item.batch_no || ''
  itemForm.serial_no = item.serial_no || ''
}
function saveItemEdit() {
  if (!editingItem.value) return
  if (itemForm.batch_no && Array.isArray(editingItem.value.batches)) {
    const mb = editingItem.value.batches.find((b) => b.batch_id === itemForm.batch_no)
    if (mb && batchDaysLeft(mb.expiry_date) <= 0) {
      toast(`Cannot select expired batch ${itemForm.batch_no} (expired ${mb.expiry_date})`, 'err')
      return
    }
  }
  updateCartItem(editingItem.value.id, { ...itemForm })
  editingItem.value = null
}

const cpnCode = ref('')
function applyCpn() {
  const code = cpnCode.value.trim().toUpperCase()
  if (!code) return
  const found = (state.coupons || []).find((cu) => cu.code.toUpperCase() === code && cu.active)
  if (!found) {
    toast(`Invalid or inactive coupon "${code}"`, 'warn')
    return
  }
  if (cartSubtotal.value < Number(found.minSpend || 0)) {
    toast(`Coupon ${found.code} requires min order ${c.value}${found.minSpend}`, 'warn')
    return
  }
  state.appliedCoupon = found
  cpnCode.value = ''
  toast(`Coupon ${found.code} applied!`, 'ok')
}
function clearCpn() {
  state.appliedCoupon = null
}
function deleteEditingItem() {
  if (!editingItem.value) return
  removeFromCart(editingItem.value.id)
  editingItem.value = null
}

const showPayModal = ref(false)
const loyaltyPtsToRedeem = ref(0)
const walUse = ref(0)
const gcInput = ref('')
const gcApplied = ref(null)
const maxRedeemablePts = computed(() =>
  Math.min(state.selectedCustomer?.loyalty || 0, Math.floor(cartTotal.value))
)
const cardRefNo = ref('')
const customerGiftCards = computed(() => {
  const cname = (state.selectedCustomer?.name || '').toLowerCase()
  if (!cname) return []
  return (state.giftCards || []).filter((g) => (g.holder || '').toLowerCase() === cname && Number(g.balance || 0) > 0 && g.status !== 'Redeemed')
})
const redeemedPts = computed(() =>
  Math.max(0, Math.min(maxRedeemablePts.value, Math.floor(Number(loyaltyPtsToRedeem.value) || 0)))
)
const walMax = computed(() =>
  Math.min(Number(state.selectedCustomer?.wallet || 0), Math.max(0, cartTotal.value - redeemedPts.value))
)
const walAmt = computed(() => Math.max(0, Math.min(walMax.value, Number(walUse.value) || 0)))
const gcAmt = computed(() =>
  gcApplied.value ? Math.min(gcApplied.value.balance, Math.max(0, cartTotal.value - redeemedPts.value - walAmt.value)) : 0
)
const payableTotal = computed(() => Math.max(0, cartTotal.value - redeemedPts.value - walAmt.value - gcAmt.value))

const paymentModes = computed(() =>
  state.settings.creditPayment ? ['Cash', 'Card', 'UPI', 'Credit'] : ['Cash', 'Card', 'UPI']
)
const payAmounts = reactive({ Cash: 0, Card: 0, UPI: 0, Credit: 0 })
const totalPaid = computed(
  () =>
    (Number(payAmounts.Cash) || 0) +
    (Number(payAmounts.Card) || 0) +
    (Number(payAmounts.UPI) || 0) +
    (Number(payAmounts.Credit) || 0)
)
const splitRemaining = computed(() => Math.max(0, payableTotal.value - totalPaid.value))
const splitChangeDue = computed(() => Math.max(0, totalPaid.value - payableTotal.value))

function openPaymentModal() {
  loyaltyPtsToRedeem.value = 0
  walUse.value = 0
  gcInput.value = ''
  gcApplied.value = null
  payAmounts.Cash = cartTotal.value
  payAmounts.Card = 0
  payAmounts.UPI = 0
  payAmounts.Credit = 0
  showPayModal.value = true
}

function onLoyaltyChange() {
  if (loyaltyPtsToRedeem.value > maxRedeemablePts.value) loyaltyPtsToRedeem.value = maxRedeemablePts.value
  if (loyaltyPtsToRedeem.value < 0) loyaltyPtsToRedeem.value = 0
  setSinglePayment('Cash')
}

function applyMaxLoyalty() {
  loyaltyPtsToRedeem.value = maxRedeemablePts.value
  setSinglePayment('Cash')
}

function onWal() {
  if (walUse.value > walMax.value) walUse.value = walMax.value
  if (walUse.value < 0) walUse.value = 0
  setSinglePayment('Cash')
}

function applyMaxWal() {
  walUse.value = walMax.value
  setSinglePayment('Cash')
}

function applyGc() {
  const found = findGiftCard(gcInput.value)
  if (!found) {
    toast('Invalid or empty gift card code', 'warn')
    return
  }
  gcApplied.value = found
  setSinglePayment('Cash')
  toast(`Gift card ${found.code} applied (₹${found.balance} available)`, 'ok')
}

function clearGc() {
  gcApplied.value = null
  gcInput.value = ''
  setSinglePayment('Cash')
}

function setSinglePayment(mode) {
  payAmounts.Cash = 0
  payAmounts.Card = 0
  payAmounts.UPI = 0
  payAmounts.Credit = 0
  payAmounts[mode] = payableTotal.value
}

function fillRemaining(mode) {
  const other = totalPaid.value - (Number(payAmounts[mode]) || 0)
  if (other >= payableTotal.value && !(Number(payAmounts[mode]) || 0)) {
    setSinglePayment(mode)
    return
  }
  payAmounts[mode] = Math.max(0, Number((payableTotal.value - other).toFixed(2)))
}

function buildPaymentsPayload() {
  const list = []
  for (const mode of paymentModes.value) {
    const amt = Number(payAmounts[mode]) || 0
    if (amt > 0) list.push({ mode_of_payment: mode, amount: amt })
  }
  return list
}

async function confirmPayment() {
  const created = await completeCheckout({
    payments: buildPaymentsPayload(),
    loyaltyPoints: redeemedPts.value,
    loyaltyAmount: redeemedPts.value,
    walletAmount: walAmt.value,
    giftCardCode: gcApplied.value ? gcApplied.value.code : '',
    giftCardAmount: gcAmt.value,
  })
  showPayModal.value = false
  if (created && state.settings.autoPrint) {
    printReceipt(created, state.settings, state.cashier.name)
  }
}

async function saveDraftOrder() {
  await completeCheckout({
    payments: buildPaymentsPayload(),
    loyaltyPoints: redeemedPts.value,
    loyaltyAmount: redeemedPts.value,
    walletAmount: walAmt.value,
    giftCardCode: gcApplied.value ? gcApplied.value.code : '',
    giftCardAmount: gcAmt.value,
    saveAsDraft: true,
  })
  showPayModal.value = false
}

const custScreenOpen = ref(false)
const upiQrEl = ref(null)
const upiPayUrl = computed(() => {
  const pa = encodeURIComponent(state.settings.upiId || 'velopos@upi')
  const pn = encodeURIComponent(state.settings.company || 'VeloPOS')
  const am = Number(payableTotal.value || cartTotal.value || 0).toFixed(2)
  return `upi://pay?pa=${pa}&pn=${pn}&am=${am}&cu=INR&tn=VeloPOS-Bill`
})

async function openCustScreen() {
  custScreenOpen.value = true
  await nextTick()
  if (!upiQrEl.value) return
  upiQrEl.value.innerHTML = ''
  try {
    await ensureQrLibrary()
    new window.QRCode(upiQrEl.value, {
      text: upiPayUrl.value,
      width: 156,
      height: 156,
      correctLevel: window.QRCode.CorrectLevel.M,
    })
  } catch {
    upiQrEl.value.textContent = state.settings.upiId || 'velopos@upi'
  }
}
</script>
