<template>
  <div class="content" style="display: flex; flex-direction: column; gap: 16px">
    <div style="display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap">
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">Loyalty &amp; Rewards Hub</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">
          Membership analytics, digital gift cards, store credit wallets, referrals &amp; automated WhatsApp reminders
        </div>
      </div>
      <div style="display: flex; gap: 8px; flex-wrap: wrap">
        <button class="btn btn-primary btn-sm" @click="state.loyaltyModalOpen = true">
          <i class="ti ti-id-badge-2"></i> QR Cards &amp; Offers PDF
        </button>
      </div>
    </div>

    <div class="status-tabs">
      <button class="stab" :class="{ active: tab === 'analytics' }" @click="tab = 'analytics'">
        <i class="ti ti-chart-pie"></i> Analytics
      </button>
      <button class="stab" :class="{ active: tab === 'giftcards' }" @click="tab = 'giftcards'">
        <i class="ti ti-gift-card"></i> Gift Cards &amp; Wallets
        <span class="badge" style="background: var(--bg-surface)">{{ activeGcCount }}</span>
      </button>
      <button class="stab" :class="{ active: tab === 'referrals' }" @click="tab = 'referrals'">
        <i class="ti ti-sparkles"></i> Birthday, Festival &amp; Referrals
      </button>
      <button class="stab" :class="{ active: tab === 'promos' }" @click="tab = 'promos'">
        <i class="ti ti-discount-2"></i> Combo &amp; BOGO Offers
        <span class="badge badge-ok">{{ state.promotions.filter((p) => p.active).length }}</span>
      </button>
      <button class="stab" :class="{ active: tab === 'alerts' }" @click="tab = 'alerts'">
        <i class="ti ti-bell-ringing"></i> Upgrade &amp; Expiry Alerts
        <span class="badge badge-warn">{{ alerts.length }}</span>
      </button>
    </div>

    <!-- Analytics Tab -->
    <template v-if="tab === 'analytics'">
      <div class="kpi-strip kpi-strip-4">
        <div class="kpi-card">
          <div>
            <div class="kpi-lbl">Total Members</div>
            <div class="kpi-val">{{ tierStats.total }}</div>
          </div>
          <div class="kpi-icon"><i class="ti ti-users"></i></div>
        </div>
        <div class="kpi-card">
          <div>
            <div class="kpi-lbl">Points Pool</div>
            <div class="kpi-val">{{ tierStats.pts }} pts</div>
          </div>
          <div class="kpi-icon" style="background: var(--success-soft); color: var(--success)">
            <i class="ti ti-stars"></i>
          </div>
        </div>
        <div class="kpi-card">
          <div>
            <div class="kpi-lbl">Store Credit Pool</div>
            <div class="kpi-val">{{ cur }}{{ tierStats.wal.toLocaleString('en-IN') }}</div>
          </div>
          <div class="kpi-icon" style="background: var(--warning-soft); color: var(--warning)">
            <i class="ti ti-wallet"></i>
          </div>
        </div>
        <div class="kpi-card">
          <div>
            <div class="kpi-lbl">Active Gift Cards</div>
            <div class="kpi-val">{{ cur }}{{ activeGcVal.toLocaleString('en-IN') }}</div>
          </div>
          <div class="kpi-icon" style="background: var(--accent-soft); color: var(--accent)">
            <i class="ti ti-gift-card"></i>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700">Membership Tier Distribution (100% Free Plans)</span>
          <span class="badge badge-info">
            Silver {{ tierStats.Silver }} · Gold {{ tierStats.Gold }} · Platinum {{ tierStats.Platinum }}
          </span>
        </div>
        <div class="card-body" style="display: flex; flex-direction: column; gap: 10px">
          <div
            style="
              display: flex;
              height: 14px;
              border-radius: 999px;
              overflow: hidden;
              background: var(--bg-elevated);
              border: 1px solid var(--border);
            "
          >
            <div :style="{ width: tierStats.pctS + '%', background: '#64748b' }" :title="`Silver: ${tierStats.Silver}`"></div>
            <div :style="{ width: tierStats.pctG + '%', background: '#d97706' }" :title="`Gold: ${tierStats.Gold}`"></div>
            <div :style="{ width: tierStats.pctP + '%', background: '#7c3aed' }" :title="`Platinum: ${tierStats.Platinum}`"></div>
          </div>
          <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px">
            <div class="dp-card" style="margin: 0; border-left: 3px solid #64748b">
              <div style="font-weight: 700">Silver · FREE (₹0)</div>
              <div style="font-size: 12px; color: var(--text-muted)">
                {{ tierStats.Silver }} members ({{ tierStats.pctS }}%) · 2% off · 1x pts
              </div>
            </div>
            <div class="dp-card" style="margin: 0; border-left: 3px solid #d97706">
              <div style="font-weight: 700">Gold · ₹10,000+ Spend</div>
              <div style="font-size: 12px; color: var(--text-muted)">
                {{ tierStats.Gold }} members ({{ tierStats.pctG }}%) · 5% off · 2x pts
              </div>
            </div>
            <div class="dp-card" style="margin: 0; border-left: 3px solid #7c3aed">
              <div style="font-weight: 700">Platinum · ₹25,000+ Spend</div>
              <div style="font-size: 12px; color: var(--text-muted)">
                {{ tierStats.Platinum }} members ({{ tierStats.pctP }}%) · 10% off · 3x pts
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700">Top VIP Members &amp; Spend Progress</span>
          <span class="badge badge-ok">{{ state.customers.length }} Members</span>
        </div>
        <table class="data-table">
          <thead>
            <tr>
              <th>Member</th>
              <th>Tier</th>
              <th>Total Spend</th>
              <th>Points</th>
              <th>Wallet</th>
              <th>Next Free Upgrade</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="cu in pagedSpenders" :key="cu.name">
              <td style="font-weight: 600">
                {{ cu.name }}
                <span v-if="isBirthdayMonth(cu)" class="badge badge-warn">🎂 Bday 2x</span>
              </td>
              <td>
                <span class="badge badge-info">
                  {{ resolveCustomerTier(cu) }} ({{ MEMBERSHIP_PLANS[resolveCustomerTier(cu)].discountPct }}%)
                </span>
              </td>
              <td style="font-family: var(--font-mono); font-weight: 600">
                {{ cur }}{{ Number(cu.spent || 0).toLocaleString('en-IN') }}
              </td>
              <td>
                <span class="badge badge-ok">{{ cu.loyalty || 0 }} pts</span>
              </td>
              <td style="font-family: var(--font-mono)">{{ cur }}{{ Number(cu.wallet || 0).toFixed(0) }}</td>
              <td style="font-size: 12px; color: var(--text-muted)">
                <template v-if="getTierProgress(cu.spent, resolveCustomerTier(cu)).nextTier">
                  {{ cur }}{{ getTierProgress(cu.spent, resolveCustomerTier(cu)).remaining.toLocaleString('en-IN') }} to
                  <b>{{ getTierProgress(cu.spent, resolveCustomerTier(cu)).nextTier }}</b>
                </template>
                <span v-else style="color: var(--success); font-weight: 600">Top Tier Unlocked</span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <PagerBar v-model="vipPage" :total="topSpenders.length" :page-size="10" />
    </template>

    <!-- Gift Cards & Wallets Tab -->
    <template v-else-if="tab === 'giftcards'">
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px">
        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Issue Digital Gift Card</span>
            <span class="badge badge-info">POS Redeemable</span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 10px">
            <div>
              <label class="form-label">Gift Card Value ({{ cur }})</label>
              <input v-model.number="gcAmt" type="number" min="100" step="100" class="form-control" />
            </div>
            <div style="display: flex; gap: 6px; flex-wrap: wrap">
              <button v-for="amt in [500, 1000, 2000, 5000]" :key="amt" class="btn btn-secondary btn-sm" @click="gcAmt = amt">
                {{ cur }}{{ amt }}
              </button>
            </div>
            <div>
              <label class="form-label">Recipient / Holder Name</label>
              <select v-model="gcHolder" class="form-control">
                <option value="">-- Choose customer --</option>
                <option v-for="cu in state.customers" :key="cu.name" :value="cu.name">{{ cu.name }}</option>
              </select>
            </div>
            <div>
              <label class="form-label">Occasion / Note</label>
              <input v-model="gcNote" class="form-control" placeholder="e.g. Diwali Gift / Birthday Voucher" />
            </div>
            <button class="btn btn-primary" @click="createGc">
              <i class="ti ti-gift-card"></i> Generate Gift Card
            </button>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Store Credit Wallet Top-Up</span>
            <span class="badge badge-ok">Instant Credit</span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 10px">
            <div>
              <label class="form-label">Select Customer</label>
              <select v-model="walCust" class="form-control">
                <option value="">-- Choose customer --</option>
                <option v-for="cu in state.customers" :key="cu.name" :value="cu.name">
                  {{ cu.name }} (Bal: {{ cur }}{{ cu.wallet || 0 }})
                </option>
              </select>
            </div>
            <div>
              <label class="form-label">Credit Amount ({{ cur }})</label>
              <input v-model.number="walAmt" type="number" min="1" class="form-control" />
            </div>
            <button class="btn btn-success" @click="topupWallet">
              <i class="ti ti-wallet"></i> Add to Store Credit Wallet
            </button>
            <div style="font-size: 12px; color: var(--text-muted)">
              Tip: Returns can also be refunded straight into a customer's wallet from the Returns page, and redeemed at POS checkout.
            </div>
          </div>
        </div>
      </div>

      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700">Issued Gift Cards</span>
          <span class="badge badge-info">{{ state.giftCards.length }} Cards</span>
        </div>
        <table class="data-table">
          <thead>
            <tr>
              <th>Code</th>
              <th>Holder</th>
              <th>Balance / Value</th>
              <th>Expiry</th>
              <th>Status</th>
              <th style="text-align: right">Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="g in state.giftCards" :key="g.code">
              <td style="font-family: var(--font-mono); font-weight: 700; color: var(--accent)">{{ g.code }}</td>
              <td>
                <div style="font-weight: 600">{{ g.holder }}</div>
                <div style="font-size: 11px; color: var(--text-muted)">{{ g.note || 'Store Gift Voucher' }}</div>
              </td>
              <td style="font-family: var(--font-mono)">
                <b>{{ cur }}{{ g.balance }}</b> / {{ cur }}{{ g.amount }}
              </td>
              <td style="font-size: 12px; color: var(--text-muted)">{{ g.expiry }}</td>
              <td>
                <span class="badge" :class="g.status === 'Active' ? 'badge-ok' : 'badge-info'">{{ g.status }}</span>
              </td>
              <td style="text-align: right">
                <button class="btn btn-secondary btn-sm" @click="copyText(g.code, 'Gift Card Code')">
                  <i class="ti ti-copy"></i> Copy
                </button>
              </td>
            </tr>
            <tr v-if="!state.giftCards.length">
              <td colspan="6" style="text-align: center; padding: 20px; color: var(--text-muted)">
                No gift cards issued yet
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <PagerBar v-model="vipPage" :total="topSpenders.length" :page-size="10" />
    </template>

    <!-- Birthday, Festival & Referrals Tab -->
    <template v-else-if="tab === 'referrals'">
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px">
        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Birthday &amp; Festival Automation</span>
            <button class="btn btn-primary btn-sm" @click="saveCfg">Save</button>
          </div>
          <div class="card-body">
            <div class="toggle-row">
              <div>
                <div class="toggle-title">Birthday Month 2x Loyalty Points</div>
                <div class="toggle-desc">Automatically double earned points during customer's birth month</div>
              </div>
              <label class="toggle-switch">
                <input v-model="state.loyaltyConfig.birthday2x" type="checkbox" />
                <span class="toggle-slider"></span>
              </label>
            </div>
            <div class="toggle-row">
              <div>
                <div class="toggle-title">Festival Flash Bonus Campaign</div>
                <div class="toggle-desc">Award extra bonus points on qualifying bills at POS checkout</div>
              </div>
              <label class="toggle-switch">
                <input v-model="state.loyaltyConfig.festivalActive" type="checkbox" />
                <span class="toggle-slider"></span>
              </label>
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 12px">
              <div>
                <label class="form-label">Festival Min Bill ({{ cur }})</label>
                <input v-model.number="state.loyaltyConfig.festivalMinSpend" type="number" min="0" class="form-control" />
              </div>
              <div>
                <label class="form-label">Festival Bonus Pts</label>
                <input v-model.number="state.loyaltyConfig.festivalBonusPts" type="number" min="0" class="form-control" />
              </div>
              <div>
                <label class="form-label">Referral Bonus (Pts Each)</label>
                <input v-model.number="state.loyaltyConfig.referralBonusPts" type="number" min="0" class="form-control" />
              </div>
              <div>
                <label class="form-label">Points Validity (Months)</label>
                <input v-model.number="state.loyaltyConfig.pointsExpiryMonths" type="number" min="1" class="form-control" />
              </div>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Refer &amp; Earn Codes</span>
            <span class="badge badge-ok">+{{ state.loyaltyConfig.referralBonusPts }} pts each</span>
          </div>
          <table class="data-table">
            <thead>
              <tr>
                <th>Member</th>
                <th>Referral Code</th>
                <th>Referrals</th>
                <th style="text-align: right">Share</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="cu in state.customers" :key="cu.name">
                <td style="font-weight: 600">{{ cu.name }}</td>
                <td style="font-family: var(--font-mono); color: var(--accent); font-weight: 600">
                  {{ ensureRefCode(cu) }}
                </td>
                <td>{{ cu.referrals || 0 }}</td>
                <td style="text-align: right">
                  <button class="btn btn-secondary btn-sm" @click="copyText(ensureRefCode(cu), 'Referral Code')">
                    <i class="ti ti-copy"></i> Copy
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </template>

    <!-- Combo & BOGO Offers Tab -->
    <template v-else-if="tab === 'promos'">
      <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 16px">
        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Create POS Auto-Offer / Combo</span>
            <span class="badge badge-info">Auto-Applies in Cart</span>
          </div>
          <div class="card-body" style="display: flex; flex-direction: column; gap: 10px">
            <div>
              <label class="form-label">Offer Name</label>
              <input v-model="prName" class="form-control" placeholder="e.g. Weekend Flat ₹200 Off" />
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
              <div>
                <label class="form-label">Offer Type</label>
                <select v-model="prType" class="form-control">
                  <option value="flat">Flat ₹ Off</option>
                  <option value="pct">Extra % Off</option>
                  <option value="b2g1">Buy 2 Get 1 Free</option>
                </select>
              </div>
              <div>
                <label class="form-label">Min Order ({{ cur }})</label>
                <input v-model.number="prMin" type="number" min="0" class="form-control" />
              </div>
            </div>
            <div v-if="prType !== 'b2g1'">
              <label class="form-label">{{ prType === 'pct' ? 'Discount (%)' : `Discount Amount (${cur})` }}</label>
              <input v-model.number="prVal" type="number" min="1" class="form-control" />
            </div>
            <button class="btn btn-primary" @click="addPromo">
              <i class="ti ti-plus"></i> Activate Auto-Offer
            </button>
          </div>
        </div>

        <div class="card">
          <div class="card-head">
            <span style="font-weight: 700">Active &amp; Paused POS Offers</span>
            <span class="badge badge-ok">{{ state.promotions.length }} Rules</span>
          </div>
          <table class="data-table">
            <thead>
              <tr>
                <th>Offer</th>
                <th>Rule</th>
                <th style="text-align: right">Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in state.promotions" :key="p.id">
                <td style="font-weight: 600">{{ p.name }}</td>
                <td style="font-size: 12px; color: var(--text-muted)">
                  {{
                    p.type === 'b2g1'
                      ? 'Cheapest 3rd item FREE'
                      : p.type === 'flat'
                        ? `-${cur}${p.value} on ${cur}${p.minSpend}+`
                        : `-${p.value}% on ${cur}${p.minSpend}+`
                  }}
                </td>
                <td style="text-align: right">
                  <button class="btn btn-sm" :class="p.active ? 'btn-success' : 'btn-secondary'" @click="togglePromo(p)">
                    {{ p.active ? 'Active' : 'Paused' }}
                  </button>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <!-- Coupon Codes -->
      <div class="card" style="margin-top: 16px">
        <div class="card-head">
          <span style="font-weight: 700"><i class="ti ti-ticket"></i> Coupon Codes</span>
          <span class="badge badge-info">{{ (state.coupons || []).length }} Coupons</span>
        </div>
        <div class="card-body" style="display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 10px; align-items: end">
          <div>
            <label class="form-label">Coupon Code</label>
            <input v-model="cpCode" class="form-control" placeholder="e.g. SAVE50" style="text-transform: uppercase" />
          </div>
          <div>
            <label class="form-label">Type</label>
            <select v-model="cpType" class="form-control">
              <option value="flat">Flat {{ cur }} Off</option>
              <option value="pct">% Off</option>
            </select>
          </div>
          <div>
            <label class="form-label">Value</label>
            <input v-model.number="cpVal" type="number" min="1" class="form-control" />
          </div>
          <div>
            <label class="form-label">Min Spend ({{ cur }})</label>
            <input v-model.number="cpMin" type="number" min="0" class="form-control" />
          </div>
          <button class="btn btn-primary" style="height: 38px" @click="addCoupon">
            <i class="ti ti-plus"></i> Add Coupon
          </button>
        </div>
        <table class="data-table">
          <thead>
            <tr>
              <th>Code</th>
              <th>Rule</th>
              <th>Uses</th>
              <th style="text-align: right">Status</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="cp in state.coupons || []" :key="cp.code">
              <td style="font-family: var(--font-mono); font-weight: 700; color: var(--accent)">{{ cp.code }}</td>
              <td style="font-size: 12px; color: var(--text-muted)">
                {{ cp.type === 'pct' ? `${cp.value}% OFF` : `${cur}${cp.value} OFF` }} on {{ cur }}{{ cp.minSpend || 0 }}+
              </td>
              <td>{{ cp.uses || 0 }}</td>
              <td style="text-align: right">
                <button class="btn btn-sm" :class="cp.active ? 'btn-success' : 'btn-secondary'" @click="toggleCoupon(cp)">
                  {{ cp.active ? 'Active' : 'Paused' }}
                </button>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </template>

    <!-- Upgrade & Expiry Alerts Tab -->
    <template v-else-if="tab === 'alerts'">
      <div class="card">
        <div class="card-head">
          <span style="font-weight: 700">Purchase-Upgrade, Birthday &amp; Points Expiry Alerts</span>
          <span class="badge badge-warn">{{ alerts.length }} Actionable</span>
        </div>
        <table class="data-table">
          <thead>
            <tr>
              <th>Member</th>
              <th>Tier</th>
              <th>Alert Details</th>
              <th>Points / Expiry</th>
              <th style="text-align: right">WhatsApp</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in alerts" :key="item.c.name">
              <td style="font-weight: 600">
                <div>{{ item.c.name }}</div>
                <div style="font-size: 11px; color: var(--text-muted)">{{ item.c.phone }}</div>
              </td>
              <td><span class="badge badge-info">{{ item.tier }}</span></td>
              <td style="font-size: 12px">
                <div v-if="item.bday" style="color: var(--warning); font-weight: 600">
                  🎂 Birthday Month — 2x Bonus Points Active
                </div>
                <div v-if="item.nearUpgrade" style="color: var(--success)">
                  ✨ Only {{ cur }}{{ item.prog.remaining.toLocaleString('en-IN') }} away from FREE {{ item.prog.nextTier }} upgrade
                </div>
                <div v-if="item.expiringSoon" style="color: var(--danger)">
                  ⏰ {{ item.c.loyalty }} pts expiring in {{ Math.max(1, item.days) }} days
                </div>
              </td>
              <td style="font-family: var(--font-mono); font-size: 12px">
                {{ item.c.loyalty || 0 }} pts · {{ item.c.pointsExpiry || '—' }}
              </td>
              <td style="text-align: right">
                <button class="btn btn-success btn-sm" @click="sendWaReminder(item)">
                  <i class="ti ti-brand-whatsapp"></i> Send Reminder
                </button>
              </td>
            </tr>
            <tr v-if="!alerts.length">
              <td colspan="5" style="text-align: center; padding: 24px; color: var(--text-muted)">
                All members are up to date — no pending alerts.
              </td>
            </tr>
          </tbody>
        </table>
      </div>
      <PagerBar v-model="vipPage" :total="topSpenders.length" :page-size="10" />
    </template>
  </div>
</template>

<script setup>
import PagerBar from './PagerBar.vue'
import { ref, computed } from 'vue'
import {
  usePosStore,
  MEMBERSHIP_PLANS,
  resolveCustomerTier,
  getTierProgress,
  saveExtras,
  ensureRefCode,
  isBirthdayMonth,
  daysToExpiry,
  issueGiftCard,
  creditWallet,
  frappePost,
} from '../stores/posStore'

const { state, toast } = usePosStore()
const tab = ref('analytics')
const cur = computed(() => state.settings.currency || '₹')

const gcAmt = ref(500)
const gcHolder = ref('')
const gcNote = ref('')
const prName = ref('')
const prType = ref('flat')
const prMin = ref(1000)
const prVal = ref(100)
const walCust = ref('')
const walAmt = ref(500)

const tierStats = computed(() => {
  const c = { Silver: 0, Gold: 0, Platinum: 0 }
  let pts = 0
  let wal = 0
  let spent = 0
  for (const x of state.customers) {
    const t = resolveCustomerTier(x)
    c[t] = (c[t] || 0) + 1
    pts += Number(x.loyalty || 0)
    wal += Number(x.wallet || 0)
    spent += Number(x.spent || 0)
  }
  const total = Math.max(1, state.customers.length)
  return {
    ...c,
    total: state.customers.length,
    pts,
    wal,
    spent,
    pctS: Math.round((c.Silver / total) * 100),
    pctG: Math.round((c.Gold / total) * 100),
    pctP: Math.round((c.Platinum / total) * 100),
  }
})

const topSpenders = computed(() => [...state.customers].sort((a, b) => (b.spent || 0) - (a.spent || 0)).slice(0, 8))
const activeGcCount = computed(() => state.giftCards.filter((g) => g.status === 'Active' && g.balance > 0).length)
const activeGcVal = computed(() =>
  state.giftCards.filter((g) => g.status === 'Active').reduce((a, g) => a + Number(g.balance || 0), 0)
)

const alerts = computed(() =>
  state.customers
    .map((c) => {
      const tier = resolveCustomerTier(c)
      const prog = getTierProgress(c.spent, tier)
      const days = daysToExpiry(c)
      const bday = isBirthdayMonth(c)
      return {
        c,
        tier,
        prog,
        days,
        bday,
        nearUpgrade: Boolean(prog.nextTier && prog.remaining <= 5000),
        expiringSoon: days <= 45 && (c.loyalty || 0) > 0,
      }
    })
    .filter((x) => x.nearUpgrade || x.expiringSoon || x.bday)
)

function createGc() {
  const card = issueGiftCard(gcAmt.value, gcHolder.value.trim(), gcNote.value.trim())
  if (card && state.backendConnected) {
    frappePost('velopos.api.save_coupon_code', {
      code: card.code,
      discount_type: 'flat',
      value: Number(card.value || gcAmt.value || 0),
      min_spend: 0,
      coupon_type: 'Gift Card',
      customer: card.holder || '',
      valid_upto: card.expiry || '',
    }).catch(() => {})
  }
  gcHolder.value = ''
  gcNote.value = ''
  toast(`Issued Gift Card ${card.code} (${cur.value}${card.amount})`, 'ok')
}

function copyText(txt, lbl = 'Code') {
  try {
    if (navigator.clipboard) {
      navigator.clipboard.writeText(txt)
    } else {
      const t = document.createElement('textarea')
      t.value = txt
      document.body.appendChild(t)
      t.select()
      document.execCommand('copy')
      document.body.removeChild(t)
    }
    toast(`${lbl} copied: ${txt}`, 'ok')
  } catch {
    toast(txt, 'info')
  }
}

function topupWallet() {
  if (!walCust.value) {
    toast('Select a customer first', 'warn')
    return
  }
  const amt = Math.max(1, Number(walAmt.value) || 0)
  creditWallet(walCust.value, amt)
  toast(`Added ${cur.value}${amt} store credit to ${walCust.value}`, 'ok')
}

function sendWaReminder(item) {
  const c = item.c
  const ph = String(c.phone || '').replace(/\D/g, '')
  const wa = ph.length === 10 ? '91' + ph : ph
  const lines = [`*${state.settings.company || 'VeloPOS'} · Loyalty Update*`, '', `Hi *${c.name}*,`]
  if (item.bday) {
    lines.push('🎂 Happy Birthday Month! Enjoy *2x Bonus Loyalty Points* on all visits this month!')
  }
  if (item.nearUpgrade) {
    lines.push(
      `✨ You are only *${cur.value}${item.prog.remaining.toLocaleString('en-IN')}* away from a *FREE upgrade to ${item.prog.nextTier} Plan* (${MEMBERSHIP_PLANS[item.prog.nextTier].discountPct}% OFF + ${MEMBERSHIP_PLANS[item.prog.nextTier].pointsPer100}x pts)!`
    )
  }
  if (item.expiringSoon) {
    lines.push(
      `⏰ Reminder: Your *${c.loyalty} loyalty points (${cur.value}${c.loyalty})* expire in *${Math.max(1, item.days)} days* (${c.pointsExpiry}). Redeem them on your next visit!`
    )
  }
  lines.push('', `Your Referral Code: *${ensureRefCode(c)}* (Share & earn +${state.loyaltyConfig.referralBonusPts} pts each!)`)
  const url = wa
    ? `https://wa.me/${wa}?text=${encodeURIComponent(lines.join('\n'))}`
    : `https://wa.me/?text=${encodeURIComponent(lines.join('\n'))}`
  window.open(url, '_blank', 'noopener')
  toast(`Opened WhatsApp reminder for ${c.name}`, 'ok')
}

function saveCfg() {
  saveExtras()
  toast('Loyalty automation settings saved', 'ok')
}

function addPromo() {
  if (!prName.value.trim()) {
    toast('Offer name is required', 'warn')
    return
  }
  state.promotions.unshift({
    id: 'PR-' + Date.now().toString().slice(-4),
    name: prName.value.trim(),
    type: prType.value,
    cats: [],
    minSpend: Number(prMin.value) || 0,
    value: Number(prVal.value) || 0,
    active: true,
  })
  prName.value = ''
  saveExtras()
  toast('Auto-offer created & activated for POS', 'ok')
}

function togglePromo(p) {
  p.active = !p.active
  saveExtras()
  toast(`${p.name} ${p.active ? 'enabled' : 'paused'}`, 'ok')
}
const cpCode = ref('')
const cpType = ref('flat')
const cpVal = ref(50)
const cpMin = ref(200)
async function addCoupon() {
  const code = cpCode.value.trim().toUpperCase()
  if (!code) return toast('Enter a coupon code', 'warn')
  if ((state.coupons || []).some((c) => c.code.toUpperCase() === code)) return toast('Coupon code already exists', 'warn')
  if (state.backendConnected) {
    try {
      const res = await frappePost('velopos.api.save_coupon_code', {
        code,
        discount_type: cpType.value,
        value: Number(cpVal.value || 0),
        min_spend: Number(cpMin.value || 0),
      })
      if (res.message?.coupon) state.coupons.unshift(res.message.coupon)
      cpCode.value = ''
      saveExtras()
      toast(`Coupon ${code} saved to ERPNext`, 'ok')
      return
    } catch (e) {
      return toast(e.message || 'Failed to save coupon', 'err')
    }
  }
  state.coupons.unshift({ code, type: cpType.value, value: Number(cpVal.value || 0), minSpend: Number(cpMin.value || 0), active: true, uses: 0 })
  cpCode.value = ''
  saveExtras()
  toast(`Coupon ${code} added`, 'ok')
}

async function toggleCoupon(cp) {
  cp.active = !cp.active
  if (state.backendConnected) {
    frappePost('velopos.api.toggle_coupon_code', { code: cp.code, active: cp.active ? 1 : 0 }).catch(() => {})
  }
  saveExtras()
}

const vipPage = ref(1)
const pagedSpenders = computed(() => {
  const start = (vipPage.value - 1) * 10
  return topSpenders.value.slice(start, start + 10)
})
</script>
