<template>
  <div class="content" style="display: flex; flex-direction: column; gap: 16px">
    <div style="display: flex; align-items: center; justify-content: space-between; gap: 12px; flex-wrap: wrap">
      <div>
        <div style="font-size: 18px; font-weight: 700; letter-spacing: -0.2px">Access Control & Role Permissions</div>
        <div style="font-size: 12.5px; color: var(--text-muted)">
          Manage role hierarchy (CEO → Administrator → Store Manager → Cashier) & staff access
        </div>
      </div>
      <button class="btn btn-primary btn-sm" :disabled="saving" @click="savePermissions">
        <i class="ti ti-device-floppy"></i> {{ saving ? 'Saving…' : 'Save Permissions' }}
      </button>
    </div>

    <div class="kpi-strip kpi-strip-4">
      <div class="kpi-card">
        <div>
          <div class="kpi-lbl">Tier 1 · Top</div>
          <div class="kpi-val" style="font-size: 17px">CEO</div>
        </div>
        <div class="kpi-icon"><i class="ti ti-crown"></i></div>
      </div>
      <div class="kpi-card">
        <div>
          <div class="kpi-lbl">Tier 2 · System</div>
          <div class="kpi-val" style="font-size: 17px">Administrator</div>
        </div>
        <div class="kpi-icon" style="background: var(--success-soft); color: var(--success)">
          <i class="ti ti-shield-check"></i>
        </div>
      </div>
      <div class="kpi-card">
        <div>
          <div class="kpi-lbl">Tier 3 · Store</div>
          <div class="kpi-val" style="font-size: 17px">Store Manager</div>
        </div>
        <div class="kpi-icon" style="background: var(--warning-soft); color: var(--warning)">
          <i class="ti ti-building-store"></i>
        </div>
      </div>
      <div class="kpi-card">
        <div>
          <div class="kpi-lbl">Tier 4 · Counter</div>
          <div class="kpi-val" style="font-size: 17px">Cashier</div>
        </div>
        <div class="kpi-icon"><i class="ti ti-user"></i></div>
      </div>
    </div>

    <div class="card">
      <div class="card-head">
        <span style="font-weight: 700">Role Permission Matrix</span>
        <span class="badge badge-info">4 Roles</span>
      </div>
      <table class="data-table">
        <thead>
          <tr>
            <th>Feature / Action</th>
            <th v-for="r in ROLES" :key="r" style="text-align: center">{{ r }}</th>
          </tr>
        </thead>
        <tbody>
          <template v-for="grp in PERM_GROUPS" :key="grp.section">
            <tr style="background: var(--bg-elevated)">
              <td :colspan="ROLES.length + 1" style="font-size: 10.5px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.6px; color: var(--text-muted); padding: 7px 16px">
                {{ grp.section }}
              </td>
            </tr>
            <tr v-for="p in grp.items" :key="p.key">
              <td style="font-weight: 600">{{ p.label }}</td>
              <td v-for="r in ROLES" :key="r" style="text-align: center">
                <label class="toggle-switch">
                  <input
                    type="checkbox"
                    :checked="Boolean(localMatrix[r]?.[p.key])"
                    @change="togglePerm(r, p.key, $event.target.checked)"
                  />
                  <span class="toggle-slider"></span>
                </label>
              </td>
            </tr>
          </template>
        </tbody>
      </table>
    </div>

    <div class="card">
      <div class="card-head">
        <span style="font-weight: 700">Staff Role Assignment</span>
        <span class="badge badge-ok">{{ state.staffUsers.length }} Users</span>
      </div>
      <table class="data-table">
        <thead>
          <tr>
            <th>Staff Name</th>
            <th>Login ID</th>
            <th>Role</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="u in state.staffUsers" :key="u.user_id">
            <td style="font-weight: 600">{{ u.name }}</td>
            <td style="color: var(--text-muted)">{{ u.user_id }}</td>
            <td>
              <select
                :value="u.pos_role"
                class="form-control"
                style="width: 170px"
                :disabled="u.user_id === 'Administrator'"
                @change="changeUserRole(u, $event.target.value)"
              >
                <option v-for="r in ROLES" :key="r" :value="r">{{ r }}</option>
              </select>
            </td>
            <td><span class="badge badge-ok">Active</span></td>
          </tr>
          <tr v-if="!state.staffUsers.length">
            <td colspan="4" style="text-align: center; padding: 20px; color: var(--text-muted)">
              No system users found
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, watch } from 'vue'
import { usePosStore } from '../stores/posStore'

const { state, saveRolePermissionsInErp, assignUserPosRoleInErp, toast } = usePosStore()

const ROLES = ['CEO', 'Administrator', 'Store Manager', 'Cashier']
const PERM_GROUPS = [
  {
    section: 'POS Operations',
    items: [
      { key: 'can_discount', label: 'Apply Order & Item Discounts' },
      { key: 'can_edit_rate', label: 'Override Item Unit Rate' },
    ],
  },
  {
    section: 'Invoices & Returns',
    items: [
      { key: 'can_returns', label: 'Returns / Credit Note' },
      { key: 'can_cancel', label: 'Cancel Submitted Invoices' },
    ],
  },
  {
    section: 'Inventory & Config',
    items: [
      { key: 'can_inventory', label: 'Inventory & Item Creation' },
      { key: 'can_purchases', label: 'Suppliers & Purchase Orders (GRN)' },
      { key: 'can_loyalty', label: 'Loyalty & Rewards Hub (Gift Cards & Offers)' },
      { key: 'can_profiles', label: 'POS Profiles Management' },
      { key: 'can_settings', label: 'POS Settings (System Config)' },
    ],
  },
  {
    section: 'Reports & Admin',
    items: [
      { key: 'can_reports', label: 'Daily Sales Report & Export' },
    ],
  },
]

const localMatrix = reactive({})
function syncFromStore() {
  for (const r of ROLES) {
    localMatrix[r] = { ...(state.rolePermissions[r] || {}) }
  }
}
syncFromStore()
watch(() => state.rolePermissions, syncFromStore, { deep: true })

function togglePerm(role, key, val) {
  if (!localMatrix[role]) localMatrix[role] = {}
  localMatrix[role][key] = val
}

const saving = ref(false)
async function savePermissions() {
  saving.value = true
  try {
    await saveRolePermissionsInErp(localMatrix)
    toast('Role permissions saved', 'ok')
  } catch (e) {
    toast(`Save failed: ${e.message}`, 'err')
  } finally {
    saving.value = false
  }
}

async function changeUserRole(user, nextRole) {
  try {
    await assignUserPosRoleInErp(user.user_id, nextRole)
    user.pos_role = nextRole
    toast(`Assigned ${nextRole} to ${user.name}`, 'ok')
  } catch (e) {
    toast(`Role update failed: ${e.message}`, 'err')
  }
}
</script>
