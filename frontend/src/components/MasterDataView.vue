<template>
  <!-- CUSTOMERS -->
  <div v-if="section === 'customers'" class="content" style="display: flex; flex-direction: column; gap: 14px">
    <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 10px">
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">Customers ({{ filteredCustomers.length }})</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">Customer directory, purchase history & loyalty points</div>
      </div>
      <div style="display: flex; gap: 8px; align-items: center">
        <button class="btn btn-secondary btn-sm" @click="openBulkImport('customers')">
          <i class="ti ti-upload"></i> Bulk Import
        </button>
        <button class="btn btn-primary btn-sm" @click="newCust.group = state.customerGroups[0] || ''; showNewCustModal = true">
          <i class="ti ti-user-plus"></i> New Customer
        </button>
      </div>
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
            v-for="cu in pagedCustomers"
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

    <PagerBar v-model="custPage" :total="filteredCustomers.length" :page-size="12" />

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
        <button class="btn btn-secondary btn-sm" @click="openBulkImport('items')">
          <i class="ti ti-upload"></i> Bulk Import
        </button>
        <button class="btn btn-secondary btn-sm" @click="openPoModal">
          <i class="ti ti-truck-delivery"></i> Auto-Reorder PO ({{ state.products.filter((p) => p.stock <= p.reorder).length }})
        </button>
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
          <tr
            v-for="p in pagedItems"
            :key="p.id"
            :class="{ selected: selItem?.id === p.id }"
            style="cursor: pointer"
            @click="selItem = p"
          >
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

    <PagerBar v-model="itemPage" :total="filteredItems.length" :page-size="12" />

    <!-- Item Slide-Over Drawer -->
    <div v-if="selItem" class="drawer-backdrop" @click.self="selItem = null">
      <aside class="drawer-panel">
        <div class="dp-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="prod-emoji" style="width: 38px; height: 38px; font-size: 18px">
              <img v-if="selItem.image" :src="selItem.image" :alt="selItem.name" />
              <span v-else-if="selItem.emoji">{{ selItem.emoji }}</span>
              <i v-else class="ti ti-package"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px">{{ selItem.name }}</div>
              <div style="font-size: 11.5px; color: var(--text-muted); font-family: var(--font-mono)">{{ selItem.item_code }}</div>
            </div>
          </div>
          <button class="icon-btn" @click="selItem = null"><i class="ti ti-x"></i></button>
        </div>
        <div class="dp-scroll">
          <div class="dp-hero">
            <div>
              <div style="font-size: 11px; font-weight: 600; text-transform: uppercase; letter-spacing: 0.5px; color: var(--text-muted)">
                Selling Price
              </div>
              <div style="font-size: 24px; font-weight: 700; font-family: var(--font-mono); color: var(--accent)">
                {{ c }}{{ selItem.discountPct ? (selItem.price * (1 - selItem.discountPct / 100)).toFixed(2) : selItem.price }}
              </div>
              <div v-if="selItem.discountPct" style="font-size: 12px; color: var(--text-muted)">
                <span style="text-decoration: line-through">{{ c }}{{ selItem.price }}</span>
                <span class="badge badge-ok" style="margin-left: 6px">-{{ selItem.discountPct }}%</span>
              </div>
            </div>
            <span
              class="badge"
              :class="selItem.stock <= 0 ? 'badge-danger' : selItem.stock <= selItem.reorder ? 'badge-warn' : 'badge-ok'"
            >
              {{ selItem.stock <= 0 ? 'Out of Stock' : selItem.stock <= selItem.reorder ? 'Low Stock' : 'In Stock' }}
            </span>
          </div>

          <div class="dp-card" style="margin-bottom: 0">
            <div class="dp-sec-lbl">Item Details</div>
            <div class="dp-row"><span>Category</span><b>{{ selItem.cat }}</b></div>
            <div class="dp-row"><span>UOM</span><b>{{ selItem.uom || 'Nos' }}</b></div>
            <div class="dp-row"><span>Current Stock</span><b style="font-family: var(--font-mono)">{{ selItem.stock }}</b></div>
            <div class="dp-row"><span>Reorder Level</span><b style="font-family: var(--font-mono)">{{ selItem.reorder }}</b></div>
            <div v-if="selItem.barcodes?.length" class="dp-row">
              <span>Barcodes</span>
              <b style="font-family: var(--font-mono)">{{ selItem.barcodes.join(', ') }}</b>
            </div>
          </div>
        </div>
        <div class="dp-acts" style="background: var(--bg-surface)">
          <button class="btn btn-primary btn-sm" style="flex: 1" @click="addItemToPos(selItem)">
            <i class="ti ti-shopping-cart-plus"></i> Add to POS Cart
          </button>
        </div>
      </aside>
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
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <div>
              <label class="form-label">Selling Price ({{ c }})</label>
              <input v-model.number="newItem.price" type="number" min="0" class="form-control" />
            </div>
            <div>
              <label class="form-label">Item Discount (%)</label>
              <input v-model.number="newItem.discountPct" type="number" min="0" max="100" class="form-control" />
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
            <th>Customer</th>
            <th>Payment Methods</th>
            <th>Users</th>
            <th>Created By</th>
            <th>Status</th>
            <th style="text-align: right">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="pr in state.profiles" :key="pr.name">
            <td style="font-weight: 600">{{ pr.name }}</td>
            <td>{{ pr.warehouse }}</td>
            <td>{{ pr.priceList }}</td>
            <td>{{ pr.customer || '—' }}</td>
            <td>{{ pr.payments }}</td>
            <td style="font-size: 12px; color: var(--text-muted)">
              {{ pr.users?.length ? pr.users.join(', ') : 'All Users' }}
            </td>
            <td style="font-size: 12px; color: var(--text-muted)">
              {{ pr.owner_name || pr.owner || '—' }}
            </td>
            <td>
              <span class="badge" :class="pr.active ? 'badge-ok' : 'badge-warn'">
                {{ pr.active ? 'Active' : 'Inactive' }}
              </span>
            </td>
            <td style="text-align: right; white-space: nowrap">
              <button
                class="btn btn-secondary btn-sm"
                style="margin-right: 6px"
                title="View & Edit POS Profile"
                @click="openEditProfile(pr)"
              >
                <i class="ti ti-eye"></i>
              </button>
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

    <!-- New / Edit POS Profile Modal -->
    <div v-if="showNewProfileModal" class="modal-backdrop" @click.self="showNewProfileModal = false">
      <div class="modal-box" style="max-width: 560px">
        <div class="modal-head">
          <div style="display: flex; align-items: center; gap: 10px">
            <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px">
              <i class="ti ti-id-badge-2"></i>
            </div>
            <div>
              <div style="font-weight: 700; font-size: 15px; line-height: 1.2">
                {{ editingProfileName ? 'Edit POS Profile' : 'New POS Profile' }}
              </div>
              <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
                {{ editingProfileOwner ? `Created by ${editingProfileOwner} · ` : '' }}Synced directly with ERPNext POS Profile
              </div>
            </div>
          </div>
          <button class="icon-btn" @click="showNewProfileModal = false"><i class="ti ti-x"></i></button>
        </div>
        <div class="modal-body" style="display: flex; flex-direction: column; gap: 12px; max-height: 70vh; overflow-y: auto">
          <div>
            <label class="form-label">Profile Name</label>
            <input
              v-model="newProfile.name"
              class="form-control"
              :disabled="Boolean(editingProfileName)"
              placeholder="e.g. Store 2 · Counter A"
            />
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <div>
              <label class="form-label">Warehouse</label>
              <select v-if="state.warehouses.length" v-model="newProfile.warehouse" class="form-control">
                <option v-for="wh in state.warehouses" :key="wh" :value="wh">{{ wh }}</option>
              </select>
              <input v-else v-model="newProfile.warehouse" class="form-control" placeholder="Stores - P" />
            </div>
            <div>
              <label class="form-label">Price List</label>
              <select v-if="state.priceLists.length" v-model="newProfile.priceList" class="form-control">
                <option v-for="pl in state.priceLists" :key="pl" :value="pl">{{ pl }}</option>
              </select>
              <input v-else v-model="newProfile.priceList" class="form-control" placeholder="Standard Selling" />
            </div>
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <div>
              <label class="form-label">Default Customer</label>
              <select v-model="newProfile.customer" class="form-control">
                <option value="">None</option>
                <option v-for="cu in state.customers" :key="cu.customer_id || cu.name" :value="cu.customer_id || cu.name">
                  {{ cu.name }}
                </option>
              </select>
            </div>
            <div>
              <label class="form-label">Tax Template</label>
              <select v-model="newProfile.taxes_and_charges" class="form-control">
                <option value="">None</option>
                <option v-for="t in state.taxTemplates" :key="t" :value="t">{{ t }}</option>
              </select>
            </div>
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr 1fr; gap: 10px">
            <div>
              <label class="form-label">Currency</label>
              <select v-model="newProfile.currency" class="form-control">
                <option v-for="cu in state.currencies" :key="cu.name" :value="cu.name">
                  {{ cu.name }}{{ cu.symbol ? ` (${cu.symbol})` : '' }} — {{ cu.currency_name || cu.name }}
                </option>
              </select>
            </div>
            <div>
              <label class="form-label">Write-off Limit</label>
              <input v-model.number="newProfile.write_off_limit" type="number" min="0" step="0.01" class="form-control" />
            </div>
            <div>
              <label class="form-label">Payment Methods</label>
              <input v-model="newProfile.payments" class="form-control" placeholder="Cash, Card, UPI" />
            </div>
          </div>
          <div v-if="state.staffUsers.length">
            <label class="form-label">Applicable Users (leave empty for all users)</label>
            <div style="display: flex; flex-wrap: wrap; gap: 6px; padding-top: 2px">
              <button
                v-for="u in state.staffUsers"
                :key="u.user_id"
                type="button"
                class="btn btn-sm"
                :class="newProfile.users.includes(u.user_id) ? 'btn-primary' : 'btn-secondary'"
                @click="toggleProfileUser(u.user_id)"
              >
                {{ u.name }}
              </button>
            </div>
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; padding-top: 8px; border-top: 1px solid var(--border)">
            <label class="toggle-row" style="padding: 4px 0; border: none">
              <span style="font-size: 12.5px">Active Profile</span>
              <span class="toggle-switch"><input v-model="newProfile.active" type="checkbox" /><span class="toggle-slider"></span></span>
            </label>
            <label class="toggle-row" style="padding: 4px 0; border: none">
              <span style="font-size: 12.5px">Update Stock</span>
              <span class="toggle-switch"><input v-model="newProfile.update_stock" type="checkbox" /><span class="toggle-slider"></span></span>
            </label>
            <label class="toggle-row" style="padding: 4px 0; border: none">
              <span style="font-size: 12.5px">Allow Discount Change</span>
              <span class="toggle-switch"><input v-model="newProfile.allow_discount_change" type="checkbox" /><span class="toggle-slider"></span></span>
            </label>
            <label class="toggle-row" style="padding: 4px 0; border: none">
              <span style="font-size: 12.5px">Allow Rate Change</span>
              <span class="toggle-switch"><input v-model="newProfile.allow_rate_change" type="checkbox" /><span class="toggle-slider"></span></span>
            </label>
            <label class="toggle-row" style="padding: 4px 0; border: none">
              <span style="font-size: 12.5px">Validate Stock on Save</span>
              <span class="toggle-switch"><input v-model="newProfile.validate_stock_on_save" type="checkbox" /><span class="toggle-slider"></span></span>
            </label>
            <label class="toggle-row" style="padding: 4px 0; border: none">
              <span style="font-size: 12.5px">Hide Unavailable Items</span>
              <span class="toggle-switch"><input v-model="newProfile.hide_unavailable_items" type="checkbox" /><span class="toggle-slider"></span></span>
            </label>
          </div>
        </div>
        <div class="modal-foot">
          <button class="btn btn-secondary" @click="showNewProfileModal = false">Cancel</button>
          <button class="btn btn-primary" @click="saveProfile">
            <i class="ti ti-check"></i> {{ editingProfileName ? 'Save Changes' : 'Create Profile' }}
          </button>
        </div>
      </div>
    </div>
  </div>

  <!-- POS SETTINGS -->
  <div v-else class="content" style="padding: 20px 24px 36px">
    <div style="display: flex; flex-direction: column; gap: 18px">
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
              <option v-for="cur in currencyOptions" :key="cur.code" :value="cur.symbol">
                {{ cur.label }}
              </option>
            </select>
          </div>
          <div>
            <label class="form-label">Tax Template</label>
            <select v-model="state.settings.taxTemplate" class="form-control" @change="syncTaxRate">
              <option value="">None (No Tax Template)</option>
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
          <div>
            <label class="form-label">Return Days Limit</label>
            <input v-model.number="state.settings.returnDaysLimit" type="number" min="0" class="form-control" placeholder="30 (0 = unlimited)" />
          </div>
          <div>
            <label class="form-label">Store Logo (QR Code &amp; Color)</label>
            <div style="display: flex; align-items: center; gap: 8px">
              <img v-if="state.settings.storeLogo" :src="state.settings.storeLogo" alt="Logo" style="width: 34px; height: 34px; object-fit: contain; border-radius: 6px; border: 1px solid var(--border); background: #fff; padding: 2px" />
              <input type="file" accept="image/*" class="form-control" style="padding: 5px 8px; font-size: 12px" @change="onLogoUpload" />
              <span v-if="state.settings.qrColor" :style="{ background: state.settings.qrColor }" style="width: 22px; height: 22px; border-radius: 6px; flex-shrink: 0; border: 1px solid var(--border)" :title="`QR Color: ${state.settings.qrColor}`"></span>
              <button v-if="state.settings.storeLogo" type="button" class="btn btn-secondary btn-sm" @click="state.settings.storeLogo = ''; state.settings.qrColor = ''">Clear</button>
            </div>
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

          <div class="toggle-row">
            <div>
              <div class="toggle-title">Item Discount</div>
              <div class="toggle-desc">Allow per-item percentage discount in POS cart</div>
            </div>
            <label class="toggle-switch">
              <input v-model="state.settings.itemDiscount" type="checkbox" />
              <span class="toggle-slider"></span>
            </label>
          </div>

          <div class="toggle-row">
            <div>
              <div class="toggle-title">Order Discount</div>
              <div class="toggle-desc">Allow discount on the entire order</div>
            </div>
            <label class="toggle-switch">
              <input v-model="state.settings.orderDiscount" type="checkbox" />
              <span class="toggle-slider"></span>
            </label>
          </div>

          <div class="toggle-row">
            <div>
              <div class="toggle-title">Hold Orders</div>
              <div class="toggle-desc">Park an order and recall it later</div>
            </div>
            <label class="toggle-switch">
              <input v-model="state.settings.holdOrders" type="checkbox" />
              <span class="toggle-slider"></span>
            </label>
          </div>

          <div class="toggle-row">
            <div>
              <div class="toggle-title">Credit Payment Mode</div>
              <div class="toggle-desc">Allow on-account / credit payment option at checkout</div>
            </div>
            <label class="toggle-switch">
              <input v-model="state.settings.creditPayment" type="checkbox" />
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

  <!-- Bulk Import CSV Modal (Items & Customers) -->
  <div v-if="bulkImportMode" class="modal-backdrop" @click.self="bulkImportMode = ''">
    <div class="modal-box" style="max-width: 620px">
      <div class="modal-head">
        <div style="display: flex; align-items: center; gap: 10px">
          <div class="kpi-icon" style="width: 32px; height: 32px; font-size: 16px">
            <i class="ti ti-upload"></i>
          </div>
          <div>
            <div style="font-weight: 700; font-size: 15px; line-height: 1.2">
              Bulk Import {{ bulkImportMode === 'items' ? 'Items' : 'Customers' }} (CSV)
            </div>
            <div style="font-size: 11.5px; font-weight: 400; color: var(--text-muted)">
              {{ bulkImportMode === 'items'
                ? 'Columns: item_code, name, category, price, discount_pct, stock, uom, barcode'
                : 'Columns: name, phone, group' }}
            </div>
          </div>
        </div>
        <button class="icon-btn" @click="bulkImportMode = ''"><i class="ti ti-x"></i></button>
      </div>
      <div class="modal-body" style="display: flex; flex-direction: column; gap: 12px">
        <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap">
          <label class="btn btn-secondary btn-sm" style="cursor: pointer">
            <i class="ti ti-file-spreadsheet"></i> Choose CSV File
            <input type="file" accept=".csv,text/csv" style="display: none" @change="onBulkCsvSelected" />
          </label>
          <button class="btn btn-secondary btn-sm" @click="downloadSampleCsv">
            <i class="ti ti-download"></i> Download Sample CSV
          </button>
          <span v-if="bulkRows.length" class="badge badge-info">{{ bulkRows.length }} rows ready</span>
        </div>

        <div v-if="bulkRows.length" class="card" style="max-height: 240px; overflow: auto">
          <table class="data-table">
            <thead>
              <tr>
                <th v-for="col in bulkHeaders" :key="col">{{ col }}</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="(row, idx) in bulkRows.slice(0, 8)" :key="idx">
                <td v-for="col in bulkHeaders" :key="col">{{ row[col] }}</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else style="text-align: center; padding: 24px; color: var(--text-muted); border: 1px dashed var(--border); border-radius: var(--radius-md)">
          Upload a `.csv` file or download the sample template to get started.
        </div>
      </div>
      <div class="modal-foot">
        <button class="btn btn-secondary" @click="bulkImportMode = ''">Cancel</button>
        <button class="btn btn-primary" :disabled="!bulkRows.length || bulkImporting" @click="runBulkImport">
          <i class="ti ti-check"></i> {{ bulkImporting ? 'Importing…' : `Import ${bulkRows.length || ''} Rows` }}
        </button>
      </div>
    </div>
  </div>

  <!-- Low-Stock Auto-Reorder & Supplier PO Draft Modal -->
  <div v-if="poOpen" class="modal-backdrop" @click.self="poOpen = false">
    <div class="modal-box" style="max-width: 640px">
      <div class="modal-head">
        <div>
          <div style="font-weight: 700; font-size: 15px">Low-Stock Auto-Reorder &amp; Supplier PO Draft</div>
          <div style="font-size: 11.5px; color: var(--text-muted)">
            Suggested order quantities for items at or below reorder threshold
          </div>
        </div>
        <button class="icon-btn" @click="poOpen = false"><i class="ti ti-x"></i></button>
      </div>
      <div class="modal-body" style="display: flex; flex-direction: column; gap: 12px">
        <div>
          <label class="form-label">Supplier Name</label>
          <input v-model="poSupplier" class="form-control" />
        </div>
        <div v-if="poDraft.length" class="card">
          <table class="data-table">
            <thead>
              <tr>
                <th>Item</th>
                <th>Stock / Min</th>
                <th>Order Qty</th>
                <th style="text-align: right">Est. Cost</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="row in poDraft" :key="row.id">
                <td>
                  <div style="font-weight: 600">{{ row.name }}</div>
                  <div style="font-size: 11px; color: var(--text-muted)">{{ row.item_code }}</div>
                </td>
                <td style="color: var(--warning); font-family: var(--font-mono)">{{ row.stock }} / {{ row.reorder }}</td>
                <td>
                  <input v-model.number="row.orderQty" type="number" min="0" class="form-control" style="width: 82px" />
                </td>
                <td style="text-align: right; font-family: var(--font-mono); font-weight: 600">
                  {{ c }}{{ (row.orderQty * row.unitCost).toFixed(0) }}
                </td>
              </tr>
            </tbody>
          </table>
        </div>
        <div v-else style="padding: 20px; text-align: center; color: var(--text-muted)">
          All inventory items are well stocked above their reorder threshold.
        </div>
      </div>
      <div class="modal-foot" style="justify-content: space-between">
        <button class="btn btn-secondary btn-sm" @click="exportPoCsv">
          <i class="ti ti-download"></i> Export PO CSV
        </button>
        <div style="display: flex; gap: 8px">
          <button class="btn btn-secondary" @click="poOpen = false">Close</button>
          <button v-if="poDraft.length" class="btn btn-success" @click="receivePoStock">
            <i class="ti ti-check"></i> Receive &amp; Restock
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { usePosStore, THEMES } from '../stores/posStore'
import PagerBar from './PagerBar.vue'

defineProps({ section: { type: String, required: true } })

const {
  state,
  categories,
  setTheme,
  toast,
  addToCart,
  createCustomerInErp,
  createItemInErp,
  bulkImportItemsInErp,
  bulkImportCustomersInErp,
  createProfileInErp,
  updateProfileInErp,
  toggleProfileInErp,
  saveSettingsInErp,
} = usePosStore()
const c = computed(() => state.settings.currency)

const companyOptions = computed(() => {
  if (state.companies.length) return state.companies
  return state.settings.company ? [state.settings.company] : []
})

const currencyOptions = computed(() => {
  return state.currencies.map((cu) => ({
    code: cu.name,
    symbol: cu.symbol || cu.name,
    label: `${cu.name}${cu.symbol ? ` (${cu.symbol})` : ''} — ${cu.currency_name || cu.name}`,
  }))
})

const taxTemplateOptions = computed(() => state.taxTemplates)

function syncTaxRate() {
  if (!state.settings.taxTemplate) {
    state.settings.taxRate = 0
    return
  }
  state.settings.taxRate = state.taxTemplateRates[state.settings.taxTemplate] ?? 0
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

const custPage = ref(1)
const itemPage = ref(1)
const selItem = ref(null)
function addItemToPos(item) {
  addToCart(item)
  selItem.value = null
  state.activePage = 'pos'
  toast(`Added ${item.name} to cart`, 'ok')
}
const pagedCustomers = computed(() => {
  const start = (custPage.value - 1) * 12
  return filteredCustomers.value.slice(start, start + 12)
})
const pagedItems = computed(() => {
  const start = (itemPage.value - 1) * 12
  return filteredItems.value.slice(start, start + 12)
})
watch(() => state.searchQuery, () => {
  custPage.value = 1
  itemPage.value = 1
})
watch(invCat, () => {
  itemPage.value = 1
})

const showNewItemModal = ref(false)
const newItem = reactive({ name: '', item_code: '', cat: 'Snacks', price: 50, discountPct: 0, stock: 25, reorder: 10, image: '' })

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
const editingProfileName = ref('')
const editingProfileOwner = ref('')
const newProfile = reactive({
  name: '',
  warehouse: '',
  priceList: 'Standard Selling',
  currency: 'INR',
  payments: 'Cash, Card, UPI',
  customer: '',
  taxes_and_charges: '',
  write_off_limit: 0,
  users: [],
  active: true,
  update_stock: true,
  allow_discount_change: true,
  allow_rate_change: false,
  validate_stock_on_save: false,
  hide_unavailable_items: false,
})

function openNewProfile() {
  editingProfileName.value = ''
  editingProfileOwner.value = ''
  newProfile.name = ''
  newProfile.warehouse = state.warehouses[0] || ''
  newProfile.priceList = state.priceLists[0] || 'Standard Selling'
  newProfile.currency = 'INR'
  newProfile.payments = 'Cash, Card, UPI'
  newProfile.customer = ''
  newProfile.taxes_and_charges = state.settings.taxTemplate || ''
  newProfile.write_off_limit = 0
  newProfile.users = []
  newProfile.active = true
  newProfile.update_stock = true
  newProfile.allow_discount_change = Boolean(state.settings.orderDiscount || state.settings.itemDiscount)
  newProfile.allow_rate_change = false
  newProfile.validate_stock_on_save = Boolean(state.settings.validateStock)
  newProfile.hide_unavailable_items = false
  showNewProfileModal.value = true
}

function openEditProfile(pr) {
  editingProfileName.value = pr.name
  editingProfileOwner.value = pr.owner_name || pr.owner || ''
  newProfile.name = pr.name
  newProfile.warehouse = pr.warehouse && pr.warehouse !== '—' ? pr.warehouse : (state.warehouses[0] || '')
  newProfile.priceList = pr.priceList || state.priceLists[0] || 'Standard Selling'
  newProfile.currency = pr.currency || 'INR'
  newProfile.payments = pr.payments || 'Cash'
  newProfile.customer = pr.customer || ''
  newProfile.taxes_and_charges = pr.taxes_and_charges || ''
  newProfile.write_off_limit = Number(pr.write_off_limit || 0)
  newProfile.users = Array.isArray(pr.users) ? [...pr.users] : []
  newProfile.active = Boolean(pr.active)
  newProfile.update_stock = pr.update_stock !== undefined ? Boolean(pr.update_stock) : true
  newProfile.allow_discount_change = Boolean(pr.allow_discount_change)
  newProfile.allow_rate_change = Boolean(pr.allow_rate_change)
  newProfile.validate_stock_on_save = Boolean(pr.validate_stock_on_save)
  newProfile.hide_unavailable_items = Boolean(pr.hide_unavailable_items)
  showNewProfileModal.value = true
}

function toggleProfileUser(userId) {
  const idx = newProfile.users.indexOf(userId)
  if (idx === -1) newProfile.users.push(userId)
  else newProfile.users.splice(idx, 1)
}

async function saveProfile() {
  if (!newProfile.name.trim()) {
    toast('Profile name is required', 'warn')
    return
  }
  const payload = {
    name: newProfile.name.trim(),
    warehouse: newProfile.warehouse,
    price_list: newProfile.priceList,
    currency: newProfile.currency,
    payments: newProfile.payments,
    customer: newProfile.customer,
    taxes_and_charges: newProfile.taxes_and_charges,
    write_off_limit: Number(newProfile.write_off_limit || 0),
    users: [...newProfile.users],
    active: newProfile.active ? 1 : 0,
    update_stock: newProfile.update_stock ? 1 : 0,
    allow_discount_change: newProfile.allow_discount_change ? 1 : 0,
    allow_rate_change: newProfile.allow_rate_change ? 1 : 0,
    validate_stock_on_save: newProfile.validate_stock_on_save ? 1 : 0,
    hide_unavailable_items: newProfile.hide_unavailable_items ? 1 : 0,
  }
  try {
    if (editingProfileName.value) {
      const updated = await updateProfileInErp(payload)
      const idx = state.profiles.findIndex((p) => p.name === editingProfileName.value)
      if (idx !== -1) state.profiles[idx] = updated
      showNewProfileModal.value = false
      toast(`POS Profile "${payload.name}" synced to ERPNext`, 'ok')
    } else {
      const created = await createProfileInErp(payload)
      state.profiles.unshift(created)
      showNewProfileModal.value = false
      toast(`POS Profile "${payload.name}" created in ERPNext`, 'ok')
    }
  } catch (e) {
    toast(`Failed to save POS Profile: ${e.message}`, 'err')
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
      discount_pct: newItem.discountPct,
      stock: newItem.stock,
      image: newItem.image,
    })
    state.products.unshift({
      id: Date.now(),
      item_code: created?.item_code || newItem.item_code,
      name: created?.name || newItem.name.trim(),
      cat: created?.cat || newItem.cat || 'General',
      price: Number(newItem.price) || 0,
      discountPct: Number(created?.discountPct ?? newItem.discountPct) || 0,
      stock: Number(newItem.stock) || 0,
      reorder: Number(newItem.reorder) || 10,
      image: created?.image || newItem.image || '',
    })
    newItem.name = ''
    newItem.item_code = ''
    newItem.discountPct = 0
    newItem.image = ''
    showNewItemModal.value = false
    toast('Item saved to ERPNext', 'ok')
  } catch (e) {
    toast(`Failed to save item: ${e.message}`, 'err')
  }
}

const bulkImportMode = ref('')
const bulkRows = ref([])
const bulkHeaders = ref([])
const bulkImporting = ref(false)

function openBulkImport(mode) {
  bulkImportMode.value = mode
  bulkRows.value = []
  bulkHeaders.value = []
}

function downloadSampleCsv() {
  const content =
    bulkImportMode.value === 'items'
      ? 'item_code,name,category,price,discount_pct,stock,uom,barcode\nSNK-101,Salted Peanuts,Snacks,35,5,40,Nos,89012345001\nBEV-101,Mango Smoothie,Beverages,90,0,25,Nos,89012345002\n'
      : 'name,phone,group\nKarthik Rao,9876543210,Retail\nNeha Verma,9811122233,VIP\n'
  const a = document.createElement('a')
  a.href = URL.createObjectURL(new Blob([content], { type: 'text/csv' }))
  a.download = bulkImportMode.value === 'items' ? 'velopos-items-sample.csv' : 'velopos-customers-sample.csv'
  a.click()
}

function onBulkCsvSelected(e) {
  const file = e.target.files?.[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    const lines = String(reader.result || '')
      .split(/\r?\n/)
      .map((l) => l.trim())
      .filter(Boolean)
    if (lines.length < 2) {
      toast('CSV must have a header row and at least 1 data row', 'warn')
      return
    }
    const headers = lines[0].split(',').map((h) => h.trim())
    const parsed = lines.slice(1).map((line) => {
      const vals = line.split(',').map((v) => v.trim())
      const obj = {}
      headers.forEach((h, idx) => {
        obj[h] = vals[idx] ?? ''
      })
      return obj
    })
    bulkHeaders.value = headers
    bulkRows.value = parsed
  }
  reader.readAsText(file)
}

async function runBulkImport() {
  if (!bulkRows.value.length) return
  bulkImporting.value = true
  try {
    if (bulkImportMode.value === 'items') {
      const res = await bulkImportItemsInErp(bulkRows.value)
      for (const it of res?.items || []) {
        state.products.unshift({ id: Date.now() + Math.random(), ...it })
      }
      toast(`Imported ${res?.created || 0} items (${res?.skipped || 0} skipped)`, 'ok')
    } else {
      const res = await bulkImportCustomersInErp(bulkRows.value)
      for (const cu of res?.customers || []) {
        state.customers.unshift(cu)
      }
      toast(`Imported ${res?.created || 0} customers (${res?.skipped || 0} skipped)`, 'ok')
    }
    bulkImportMode.value = ''
    bulkRows.value = []
  } catch (e) {
    toast(`Bulk import failed: ${e.message}`, 'err')
  } finally {
    bulkImporting.value = false
  }
}

const poOpen = ref(false)
const poSupplier = ref('Primary Wholesale Supplier')
const poDraft = ref([])

function openPoModal() {
  poDraft.value = state.products
    .filter((p) => p.stock <= p.reorder)
    .map((p) => ({
      id: p.id,
      item_code: p.item_code,
      name: p.name,
      stock: p.stock,
      reorder: p.reorder,
      unitCost: Math.round(p.price * 0.72),
      orderQty: Math.max(10, p.reorder * 3 - p.stock),
    }))
  poOpen.value = true
}

function exportPoCsv() {
  if (!poDraft.value.length) {
    toast('No low-stock items to reorder', 'info')
    return
  }
  const rows = [['Supplier', 'SKU', 'Item', 'Current Stock', 'Order Qty', 'Est Unit Cost', 'Line Total']]
  for (const r of poDraft.value) {
    if (r.orderQty > 0) {
      rows.push([poSupplier.value, r.item_code, r.name, r.stock, r.orderQty, r.unitCost, (r.orderQty * r.unitCost).toFixed(2)])
    }
  }
  const csv = rows.map((r) => r.map((v) => `"${v}"`).join(',')).join('\n')
  const a = document.createElement('a')
  a.href = URL.createObjectURL(new Blob([csv], { type: 'text/csv' }))
  a.download = 'velopos-supplier-po-draft.csv'
  a.click()
  toast('Exported Supplier PO Draft CSV', 'ok')
}

function receivePoStock() {
  let cnt = 0
  for (const r of poDraft.value) {
    const prod = state.products.find((p) => p.id === r.id)
    if (prod && r.orderQty > 0) {
      prod.stock += Number(r.orderQty)
      cnt++
    }
  }
  poOpen.value = false
  toast(`Restocked ${cnt} low-stock item(s) from ${poSupplier.value}`, 'ok')
}
function onLogoUpload(e) {
  const file = e.target.files?.[0]
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    const dataUrl = String(reader.result || '')
    const img = new Image()
    img.onload = () => {
      // Resize to 96x96 PNG so it fits cleanly in Frappe settings
      const out = document.createElement('canvas')
      out.width = 96; out.height = 96
      const octx = out.getContext('2d')
      octx.drawImage(img, 0, 0, 96, 96)
      state.settings.storeLogo = out.toDataURL('image/png')

      const c = document.createElement('canvas')
      c.width = 32; c.height = 32
      const ctx = c.getContext('2d')
      ctx.drawImage(img, 0, 0, 32, 32)
      const data = ctx.getImageData(0, 0, 32, 32).data
      let r = 0, g = 0, b = 0, cnt = 0
      for (let i = 0; i < data.length; i += 4) {
        if (data[i + 3] < 128) continue
        if (data[i] > 235 && data[i + 1] > 235 && data[i + 2] > 235) continue
        r += data[i]; g += data[i + 1]; b += data[i + 2]; cnt++
      }
      if (cnt > 0) {
        const hex = '#' + [r, g, b].map((v) => Math.round(v / cnt).toString(16).padStart(2, '0')).join('')
        state.settings.qrColor = hex
      }
    }
    img.src = dataUrl
  }
  reader.readAsDataURL(file)
}
</script>
