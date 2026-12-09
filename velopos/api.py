import base64
import json
import frappe
from frappe.utils import nowtime, today

ROLE_HIERARCHY = ("CEO", "Administrator", "Store Manager", "Cashier")

ROLE_PERMISSIONS = {
    "CEO": {
        "can_settings": True,
        "can_profiles": True,
        "can_reports": True,
        "can_inventory": True,
        "can_purchases": True,
        "can_loyalty": True,
        "can_returns": True,
        "can_cancel": True,
        "can_discount": True,
        "can_edit_rate": True,
    },
    "Administrator": {
        "can_settings": True,
        "can_profiles": True,
        "can_reports": True,
        "can_inventory": True,
        "can_purchases": True,
        "can_loyalty": True,
        "can_returns": True,
        "can_cancel": True,
        "can_discount": True,
        "can_edit_rate": True,
    },
    "Store Manager": {
        "can_settings": False,
        "can_profiles": True,
        "can_reports": True,
        "can_inventory": True,
        "can_purchases": True,
        "can_loyalty": True,
        "can_returns": True,
        "can_cancel": True,
        "can_discount": True,
        "can_edit_rate": True,
    },
    "Cashier": {
        "can_settings": False,
        "can_profiles": False,
        "can_reports": False,
        "can_inventory": False,
        "can_purchases": False,
        "can_loyalty": False,
        "can_returns": False,
        "can_cancel": False,
        "can_discount": False,
        "can_edit_rate": False,
    },
}


def _ensure_pos_roles():
    """Ensure CEO, Store Manager, and Cashier Role records exist in Frappe."""
    if frappe.session.user != "Administrator" and "System Manager" not in frappe.get_roles():
        return
    for role_name in ("CEO", "Store Manager", "Cashier"):
        if not frappe.db.exists("Role", role_name):
            try:
                frappe.get_doc({"doctype": "Role", "role_name": role_name, "desk_access": 1}).insert(
                    ignore_permissions=True
                )
            except Exception:
                pass


def _get_role_permissions_matrix():
    matrix = {r: dict(p) for r, p in ROLE_PERMISSIONS.items()}
    raw = frappe.db.get_default("velopos_role_permissions")
    if raw:
        try:
            saved = json.loads(raw)
            for role, perms in saved.items():
                if role in matrix and isinstance(perms, dict):
                    matrix[role].update({k: bool(v) for k, v in perms.items() if k in matrix[role]})
        except Exception:
            pass
    return matrix


def _get_user_pos_role_and_perms(user_id=None):
    """Resolve highest-privilege POS role (CEO > Administrator > Store Manager > Cashier)."""
    uid = user_id or frappe.session.user
    roles = set(frappe.get_roles(uid))
    if uid == "Administrator":
        pos_role = "Administrator"
    elif "CEO" in roles:
        pos_role = "CEO"
    elif "Administrator" in roles or "System Manager" in roles:
        pos_role = "Administrator"
    elif "Store Manager" in roles or "Sales Manager" in roles:
        pos_role = "Store Manager"
    else:
        pos_role = "Cashier"
    matrix = _get_role_permissions_matrix()
    return pos_role, dict(matrix[pos_role])


def _require_perm(perm_key):
    pos_role, perms = _get_user_pos_role_and_perms()
    if not perms.get(perm_key):
        frappe.throw(
            f"Access denied for role {pos_role}: missing permission '{perm_key}'",
            frappe.PermissionError,
        )


def _get_default_company():
    return (
        frappe.defaults.get_user_default("Company")
        or frappe.db.get_single_value("Global Defaults", "default_company")
        or frappe.db.get_value("Company", {}, "name")
        or ""
    )


@frappe.whitelist()
def get_pos_bootstrap():
    """Return live ERPNext items, customers, POS invoices, POS profiles, settings, and users."""
    user_id = frappe.session.user
    full_name = frappe.db.get_value("User", user_id, "full_name") or user_id
    initials = "".join([w[0] for w in full_name.split()[:2]]).upper() or "U"

    company = _get_default_company()
    _ensure_pos_roles()
    pos_role, permissions = _get_user_pos_role_and_perms(user_id)

    currency = frappe.db.get_value("Company", company, "default_currency") if company else "INR"
    currency_symbol = frappe.db.get_value("Currency", currency, "symbol") or currency or "₹"
    companies = frappe.get_all("Company", pluck="name") if frappe.db.exists("DocType", "Company") else []
    customer_groups = (
        frappe.get_all("Customer Group", filters={"is_group": 0}, pluck="name", order_by="name asc")
        if frappe.db.exists("DocType", "Customer Group")
        else []
    )
    item_groups = (
        frappe.get_all("Item Group", filters={"is_group": 0}, pluck="name", order_by="name asc")
        if frappe.db.exists("DocType", "Item Group")
        else []
    )
    tax_template_filters = {"disabled": 0}
    if company:
        tax_template_filters["company"] = company
    tax_templates = (
        frappe.get_all("Sales Taxes and Charges Template", filters=tax_template_filters, pluck="name", order_by="name asc")
        if frappe.db.exists("DocType", "Sales Taxes and Charges Template")
        else []
    )
    tax_template_rates = {}
    if tax_templates and frappe.db.exists("DocType", "Sales Taxes and Charges"):
        for tname in tax_templates:
            rates = frappe.get_all("Sales Taxes and Charges", filters={"parent": tname}, pluck="rate")
            tax_template_rates[tname] = sum(float(r or 0) for r in rates)
    currencies = (
        frappe.get_all("Currency", filters={"enabled": 1}, fields=["name", "symbol", "currency_name"], order_by="name asc", limit_page_length=500)
        if frappe.db.exists("DocType", "Currency")
        else []
    )
    uoms = (
        frappe.get_all("UOM", filters={"enabled": 1}, pluck="name", order_by="name asc", limit_page_length=200)
        if frappe.db.exists("DocType", "UOM")
        else ["Nos"]
    )

    raw_users = frappe.get_all(
        "User",
        filters={"enabled": 1, "user_type": "System User"},
        fields=["name", "full_name"],
        limit_page_length=20,
    )
    cashiers = [
        {
            "name": u.full_name or u.name,
            "role": u.name,
            "initials": "".join([w[0] for w in (u.full_name or u.name).split()[:2]]).upper() or "U",
        }
        for u in raw_users
    ] or [{"name": full_name, "role": user_id, "initials": initials}]

    saved_settings = {}
    raw_cfg = frappe.db.get_default("velopos_settings")
    if raw_cfg:
        try:
            saved_settings = json.loads(raw_cfg)
        except Exception:
            saved_settings = {}
    erp_default_tax = (
        frappe.db.get_value(
            "Sales Taxes and Charges Template",
            {"company": company, "is_default": 1, "disabled": 0},
            "name",
        )
        if company and frappe.db.exists("DocType", "Sales Taxes and Charges Template")
        else None
    )
    if not saved_settings.get("company") and company:
        saved_settings["company"] = company
    if not saved_settings.get("currency") and currency_symbol:
        saved_settings["currency"] = currency_symbol
    if not saved_settings.get("taxTemplate") or saved_settings.get("taxTemplate") not in tax_templates:
        if erp_default_tax:
            saved_settings["taxTemplate"] = erp_default_tax
            saved_settings["taxRate"] = tax_template_rates.get(erp_default_tax, 0)
    elif saved_settings.get("taxTemplate") in tax_template_rates:
        saved_settings["taxRate"] = tax_template_rates[saved_settings["taxTemplate"]]

    items = []
    if frappe.db.exists("DocType", "Item"):
        raw_items = frappe.get_all(
            "Item",
            filters={"disabled": 0, "is_sales_item": 1},
            fields=["name", "item_code", "item_name", "item_group", "standard_rate", "stock_uom", "has_batch_no", "has_serial_no", "image"],
            order_by="item_name asc",
            limit_page_length=200,
        )
        bin_rows = frappe.get_all("Bin", fields=["item_code", "actual_qty"], limit_page_length=1000)
        stock_map = {}
        for b in bin_rows:
            stock_map[b.item_code] = stock_map.get(b.item_code, 0) + float(b.actual_qty or 0)

        barcode_map = {}
        if frappe.db.exists("DocType", "Item Barcode"):
            for bc in frappe.get_all("Item Barcode", fields=["parent", "barcode"], limit_page_length=1000):
                barcode_map.setdefault(bc.parent, []).append(bc.barcode)

        raw_item_disc = frappe.db.get_default("velopos_item_discounts")
        item_disc_map = {}
        if raw_item_disc:
            try:
                item_disc_map = json.loads(raw_item_disc)
            except Exception:
                item_disc_map = {}

        for idx, it in enumerate(raw_items, start=1):
            stock_qty = stock_map.get(it.item_code, 0)
            items.append(
                {
                    "id": idx,
                    "item_code": it.item_code,
                    "name": it.item_name or it.name,
                    "cat": it.item_group or "General",
                    "price": float(it.standard_rate or 0),
                    "discountPct": float(item_disc_map.get(it.item_code, 0)),
                    "uom": it.stock_uom or "Nos",
                    "has_batch_no": int(it.has_batch_no or 0),
                    "has_serial_no": int(it.has_serial_no or 0),
                    "barcodes": barcode_map.get(it.name, []),
                    "stock": float(stock_qty),
                    "reorder": 10,
                    "image": it.image or "",
                }
            )

    customers = []
    if frappe.db.exists("DocType", "Customer"):
        raw_redeemed = frappe.db.get_default("velopos_loyalty_redeemed")
        redeemed_map = {}
        if raw_redeemed:
            try:
                redeemed_map = json.loads(raw_redeemed)
            except Exception:
                redeemed_map = {}

        cust_fields = ["name", "customer_name", "customer_group", "mobile_no", "loyalty_program"]
        for cf in ("custom_loyalty_card_no", "custom_membership_type", "custom_card_status"):
            if frappe.db.has_column("Customer", cf):
                cust_fields.append(cf)

        raw_custs = frappe.get_all(
            "Customer",
            filters={"disabled": 0},
            fields=cust_fields,
            order_by="customer_name asc",
            limit_page_length=200,
        )
        for cu in raw_custs:
            cname = cu.customer_name or cu.name
            c_initials = "".join([w[0] for w in cname.split()[:2]]).upper() or "C"
            inv_stats = frappe.db.sql(
                """SELECT COUNT(name) AS cnt, COALESCE(SUM(grand_total), 0) AS spent, MAX(posting_date) AS last_dt
                   FROM `tabPOS Invoice` WHERE customer = %s AND docstatus = 1""",
                (cu.name,),
                as_dict=True,
            )
            stat = inv_stats[0] if inv_stats else {}
            if cu.loyalty_program and frappe.db.exists("DocType", "Loyalty Point Entry"):
                lp_sum = frappe.db.sql(
                    "SELECT COALESCE(SUM(loyalty_points), 0) FROM `tabLoyalty Point Entry` WHERE customer = %s",
                    (cu.name,),
                )[0][0]
                loyalty_pts = max(0, int(lp_sum or 0))
            else:
                earned = int(float(stat.get("spent") or 0) // 10)
                loyalty_pts = max(0, earned - int(redeemed_map.get(cu.name, 0)))

            customers.append(
                {
                    "name": cname,
                    "customer_id": cu.name,
                    "phone": cu.mobile_no or "—",
                    "group": cu.customer_group or "Retail",
                    "spent": float(stat.get("spent") or 0),
                    "orders": int(stat.get("cnt") or 0),
                    "loyalty": loyalty_pts,
                    "last": str(stat.get("last_dt") or "—"),
                    "initials": c_initials,
                    "custom_loyalty_card_no": cu.get("custom_loyalty_card_no") or "",
                    "custom_membership_type": cu.get("custom_membership_type") or "Silver",
                    "custom_card_status": cu.get("custom_card_status") or "",
                }
            )

    profiles = []
    warehouses = []
    price_lists = []
    if frappe.db.exists("DocType", "Warehouse"):
        wh_filters = {"is_group": 0, "disabled": 0}
        if company:
            wh_filters["company"] = company
        warehouses = frappe.get_all("Warehouse", filters=wh_filters, pluck="name", order_by="name asc", limit_page_length=100)
    if frappe.db.exists("DocType", "Price List"):
        price_lists = frappe.get_all("Price List", filters={"selling": 1, "enabled": 1}, pluck="name", order_by="name asc", limit_page_length=100)

    if frappe.db.exists("DocType", "POS Profile"):
        pr_filters = {"company": company} if company else {}
        raw_profiles = frappe.get_all(
            "POS Profile",
            filters=pr_filters,
            fields=[
                "name",
                "owner",
                "warehouse",
                "selling_price_list",
                "currency",
                "disabled",
                "customer",
                "taxes_and_charges",
                "write_off_limit",
                "update_stock",
                "allow_discount_change",
                "allow_rate_change",
                "validate_stock_on_save",
                "hide_unavailable_items",
            ],
            limit_page_length=50,
        )
        for pr in raw_profiles:
            pay_rows = frappe.get_all(
                "POS Payment Method",
                filters={"parent": pr.name},
                pluck="mode_of_payment",
                order_by="idx asc",
            )
            user_rows = frappe.get_all(
                "POS Profile User",
                filters={"parent": pr.name},
                pluck="user",
                order_by="idx asc",
            )
            profiles.append(
                {
                    "name": pr.name,
                    "owner": pr.owner or "",
                    "owner_name": frappe.db.get_value("User", pr.owner, "full_name") or pr.owner or "—",
                    "warehouse": pr.warehouse or "—",
                    "priceList": pr.selling_price_list or "Standard Selling",
                    "currency": pr.currency or currency,
                    "payments": ", ".join(pay_rows) if pay_rows else "Cash",
                    "active": not bool(pr.disabled),
                    "customer": pr.customer or "",
                    "taxes_and_charges": pr.taxes_and_charges or "",
                    "write_off_limit": float(pr.write_off_limit or 0),
                    "update_stock": bool(pr.update_stock),
                    "allow_discount_change": bool(pr.allow_discount_change),
                    "allow_rate_change": bool(pr.allow_rate_change),
                    "validate_stock_on_save": bool(pr.validate_stock_on_save),
                    "hide_unavailable_items": bool(pr.hide_unavailable_items),
                    "users": user_rows,
                }
            )

    invoices = []
    if frappe.db.exists("DocType", "POS Invoice"):
        raw_invs = frappe.get_all(
            "POS Invoice",
            fields=[
                "name",
                "customer",
                "customer_name",
                "posting_date",
                "posting_time",
                "status",
                "is_return",
                "additional_discount_percentage",
                "loyalty_points",
                "loyalty_amount",
                "grand_total",
                "rounded_total",
                "docstatus",
            ],
            order_by="creation desc",
            limit_page_length=100,
        )
        for inv in raw_invs:
            inv_items = frappe.get_all(
                "POS Invoice Item",
                filters={"parent": inv.name},
                fields=["item_code", "item_name", "qty", "rate", "price_list_rate", "discount_percentage"],
            )
            pay_method = frappe.db.get_value("Sales Invoice Payment", {"parent": inv.name}, "mode_of_payment") or "Cash"
            if inv.docstatus == 2:
                status = "Cancelled"
            elif inv.is_return:
                status = "Return"
            elif inv.docstatus == 0:
                status = "Draft"
            else:
                status = "Paid"
            invoices.append(
                {
                    "id": inv.name,
                    "cust": inv.customer_name or inv.customer,
                    "phone": "",
                    "time": str(inv.posting_time)[:5] if inv.posting_time else "",
                    "date": str(inv.posting_date or ""),
                    "items": [
                        {
                            "name": i.item_name or i.item_code,
                            "item_code": i.item_code,
                            "qty": abs(float(i.qty)),
                            "price": float(i.price_list_rate or i.rate),
                            "discountPct": float(i.discount_percentage or 0),
                        }
                        for i in inv_items
                    ],
                    "discountPct": float(inv.additional_discount_percentage or 0),
                    "loyalty_points": int(inv.loyalty_points or 0),
                    "loyalty_amount": float(inv.loyalty_amount or 0),
                    "total": abs(float(inv.rounded_total or inv.grand_total or 0)),
                    "pay": pay_method,
                    "status": status,
                }
            )

    opening_entries = []
    if frappe.db.exists("DocType", "POS Opening Entry"):
        raw_ops = frappe.get_all(
            "POS Opening Entry",
            fields=["name", "pos_profile", "user", "period_start_date", "status"],
            order_by="creation desc",
            limit_page_length=20,
        )
        for op in raw_ops:
            opening_amount = frappe.db.get_value("POS Opening Entry Detail", {"parent": op.name}, "opening_amount") or 0
            opening_entries.append(
                {
                    "id": op.name,
                    "profile": op.pos_profile,
                    "user": frappe.db.get_value("User", op.user, "full_name") or op.user or "—",
                    "start": str(op.period_start_date)[:16] if op.period_start_date else "",
                    "amount": float(opening_amount),
                    "status": op.status or "Open",
                }
            )

    closing_entries = []
    if frappe.db.exists("DocType", "POS Closing Entry"):
        ce_filters = {"company": company} if company else {}
        raw_ces = frappe.get_all(
            "POS Closing Entry",
            filters=ce_filters,
            fields=["name", "pos_profile", "user", "period_end_date", "grand_total", "net_total", "status", "docstatus"],
            order_by="creation desc",
            limit_page_length=20,
        )
        for ce in raw_ces:
            closing_entries.append(
                {
                    "id": ce.name,
                    "profile": ce.pos_profile or "—",
                    "user": frappe.db.get_value("User", ce.user, "full_name") or ce.user or "—",
                    "end": str(ce.period_end_date)[:16] if ce.period_end_date else "—",
                    "grand_total": float(ce.grand_total or 0),
                    "status": ce.status or ("Submitted" if ce.docstatus == 1 else "Draft"),
                }
            )

    role_permissions = _get_role_permissions_matrix()
    staff_users = [
        {
            "user_id": u.name,
            "name": u.full_name or u.name,
            "pos_role": _get_user_pos_role_and_perms(u.name)[0],
        }
        for u in raw_users
    ]

    lp_data = None
    if company and frappe.db.exists("DocType", "Loyalty Program"):
        lp_name = frappe.db.get_value("Loyalty Program", {"company": company}, "name")
        if lp_name:
            lp_doc = frappe.get_doc("Loyalty Program", lp_name)
            lp_data = {
                "name": lp_doc.name,
                "conversion_factor": float(lp_doc.conversion_factor or 1),
                "collection_rules": [
                    {
                        "tier_name": r.tier_name,
                        "min_spent": float(r.min_spent or 0),
                        "collection_factor": float(r.collection_factor or 100),
                    }
                    for r in (lp_doc.collection_rules or [])
                ],
            }

    erp_suppliers = []
    if frappe.db.exists("DocType", "Supplier"):
        sup_rows = frappe.get_all(
            "Supplier",
            filters={"disabled": 0},
            fields=["name", "supplier_name", "supplier_group", "mobile_no", "tax_id"],
            order_by="modified desc",
            limit_page_length=200,
        )
        for s in sup_rows:
            erp_suppliers.append({
                "id": s.name,
                "name": s.supplier_name or s.name,
                "contact": "",
                "phone": s.mobile_no or "",
                "gstin": s.tax_id or "",
                "terms": s.supplier_group or "Standard",
                "orders": 0,
            })

    erp_pos = []
    if frappe.db.exists("DocType", "Purchase Order"):
        po_rows = frappe.get_all(
            "Purchase Order",
            filters={"docstatus": ["<", 2]},
            fields=["name", "supplier", "transaction_date", "grand_total", "status", "per_received"],
            order_by="modified desc",
            limit_page_length=100,
        )
        for p in po_rows:
            first_item = frappe.db.get_value(
                "Purchase Order Item",
                {"parent": p.name},
                ["item_code", "item_name", "qty", "rate"],
                as_dict=True,
            ) or {}
            is_received = float(p.per_received or 0) >= 100 or p.status in ("Completed", "To Bill")
            erp_pos.append({
                "id": p.name,
                "date": str(p.transaction_date or ""),
                "supplier": p.supplier,
                "item_code": first_item.get("item_code") or "",
                "item_name": first_item.get("item_name") or first_item.get("item_code") or "",
                "qty": float(first_item.get("qty") or 0),
                "unit_cost": float(first_item.get("rate") or 0),
                "total": float(p.grand_total or 0),
                "status": "Received" if is_received else "Pending",
                "received_date": str(p.transaction_date or "") if is_received else "",
            })

    erp_coupons = []
    if frappe.db.exists("DocType", "Coupon Code"):
        cp_rows = frappe.get_all(
            "Coupon Code",
            fields=["name", "coupon_code", "pricing_rule", "used"],
            order_by="modified desc",
            limit_page_length=100,
        )
        for cp in cp_rows:
            pr = frappe.db.get_value(
                "Pricing Rule",
                cp.pricing_rule,
                ["rate_or_discount", "discount_percentage", "discount_amount", "min_amt", "disable"],
                as_dict=True,
            ) if cp.pricing_rule else {}
            pr = pr or {}
            is_pct = (pr.get("rate_or_discount") == "Discount Percentage") or float(pr.get("discount_percentage") or 0) > 0
            erp_coupons.append({
                "code": cp.coupon_code or cp.name,
                "type": "pct" if is_pct else "flat",
                "value": float(pr.get("discount_percentage") if is_pct else pr.get("discount_amount") or 0),
                "minSpend": float(pr.get("min_amt") or 0),
                "active": not bool(pr.get("disable")),
                "uses": int(cp.used or 0),
            })

    return {
        "user": {"name": full_name, "role": pos_role, "user_id": user_id, "initials": initials},
        "pos_role": pos_role,
        "permissions": permissions,
        "role_permissions": role_permissions,
        "staff_users": staff_users,
        "cashiers": cashiers,
        "company": company,
        "companies": companies,
        "customer_groups": customer_groups,
        "item_groups": item_groups,
        "tax_templates": tax_templates,
        "tax_template_rates": tax_template_rates,
        "warehouses": warehouses,
        "price_lists": price_lists,
        "currencies": currencies,
        "uoms": uoms,
        "currency": currency_symbol,
        "settings": saved_settings,
        "items": items,
        "customers": customers,
        "profiles": profiles,
        "invoices": invoices,
        "opening_entries": opening_entries,
        "closing_entries": closing_entries,
        "loyalty_program": lp_data,
        "suppliers": erp_suppliers,
        "purchase_orders": erp_pos,
        "coupons": erp_coupons,
    }


@frappe.whitelist()
def create_customer(name, phone="", group="Retail"):
    """Create a Customer in ERPNext."""
    cust_group = group if frappe.db.exists("Customer Group", group) else (
        frappe.db.get_value("Customer Group", {"is_group": 0}, "name") or "All Customer Groups"
    )
    territory = frappe.db.get_value("Territory", {"is_group": 0}, "name") or "All Territories"
    company = _get_default_company()
    default_lp = (
        frappe.db.get_value("Loyalty Program", {"company": company}, "name")
        if company and frappe.db.exists("DocType", "Loyalty Program")
        else None
    )
    doc_data = {
        "doctype": "Customer",
        "customer_name": name,
        "customer_type": "Individual",
        "customer_group": cust_group,
        "territory": territory,
        "mobile_no": phone,
    }
    if default_lp:
        doc_data["loyalty_program"] = default_lp
    doc = frappe.get_doc(doc_data)
    doc.insert(ignore_permissions=False)
    return {"name": doc.customer_name, "customer_id": doc.name, "phone": phone or "—", "group": cust_group}


def _ensure_loyalty_card_fields():
    """Ensure the three loyalty card Custom Fields exist on Customer."""
    fields = [
        ("custom_loyalty_card_no", "Loyalty Card No", "Data", None),
        ("custom_membership_type", "Membership Level", "Select", "Silver\nGold\nPlatinum"),
        ("custom_card_status", "Card Status", "Select", "Active\nInactive"),
    ]
    created = False
    for fieldname, label, fieldtype, options in fields:
        if frappe.db.exists("Custom Field", {"dt": "Customer", "fieldname": fieldname}):
            continue
        cf = frappe.get_doc(
            {
                "doctype": "Custom Field",
                "dt": "Customer",
                "fieldname": fieldname,
                "label": label,
                "fieldtype": fieldtype,
                "options": options or "",
                "insert_after": "loyalty_program",
            }
        )
        cf.insert(ignore_permissions=True)
        created = True
    if created:
        frappe.clear_cache(doctype="Customer")


@frappe.whitelist()
def get_loyalty_customers():
    """Return active customers with loyalty card fields for the Loyalty Membership modal."""
    if frappe.session.user == "Guest":
        frappe.throw("Please log in to view customers.", frappe.PermissionError)
    cust_fields = ["name", "customer_name", "mobile_no", "customer_group"]
    for cf in ("custom_loyalty_card_no", "custom_membership_type", "custom_card_status"):
        if frappe.db.has_column("Customer", cf):
            cust_fields.append(cf)
    rows = frappe.get_all(
        "Customer",
        filters={"disabled": 0},
        fields=cust_fields,
        order_by="customer_name asc",
        limit_page_length=500,
    )
    for r in rows:
        r["custom_loyalty_card_no"] = r.get("custom_loyalty_card_no") or ""
        r["custom_membership_type"] = r.get("custom_membership_type") or "Silver"
        r["custom_card_status"] = r.get("custom_card_status") or ""
    return rows


@frappe.whitelist()
def save_loyalty_card(customer, card_no, membership_type="Silver", card_status="Active"):
    """Save loyalty card details onto an ERPNext Customer record."""
    if frappe.session.user == "Guest":
        frappe.throw("Please log in to issue a loyalty card.", frappe.PermissionError)
    if not customer or not frappe.db.exists("Customer", customer):
        frappe.throw(f"Customer '{customer}' not found.", frappe.DoesNotExistError)

    _ensure_loyalty_card_fields()
    existing_card = frappe.db.get_value("Customer", customer, "custom_loyalty_card_no")
    final_card = existing_card or card_no
    level = membership_type if membership_type in ("Silver", "Gold", "Platinum") else "Silver"
    status = card_status or "Active"
    frappe.db.set_value(
        "Customer",
        customer,
        {
            "custom_loyalty_card_no": final_card,
            "custom_membership_type": level,
            "custom_card_status": status,
        },
        update_modified=True,
    )
    frappe.db.commit()
    return {
        "name": customer,
        "custom_loyalty_card_no": final_card,
        "custom_membership_type": level,
        "custom_card_status": status,
        "updated_only": bool(existing_card),
    }


@frappe.whitelist()
def create_item(name, item_code="", cat="General", price=0, stock=0, image="", discount_pct=0):
    """Create an Item in ERPNext and optionally attach an uploaded image."""
    _require_perm("can_inventory")
    code = item_code or f"ITM-{frappe.generate_hash(length=5).upper()}"
    grp = cat if frappe.db.exists("Item Group", cat) else (
        frappe.db.get_value("Item Group", {"is_group": 0}, "name") or "All Item Groups"
    )
    uom = frappe.db.get_value("UOM", {"name": "Nos"}, "name") or frappe.db.get_value("UOM", {}, "name") or "Nos"
    doc = frappe.get_doc(
        {
            "doctype": "Item",
            "item_code": code,
            "item_name": name,
            "item_group": grp,
            "stock_uom": uom,
            "is_stock_item": 1,
            "is_sales_item": 1,
            "standard_rate": float(price or 0),
        }
    )
    doc.insert(ignore_permissions=False)

    saved_image_url = ""
    if image and str(image).startswith("data:image/"):
        try:
            header, b64data = str(image).split(",", 1)
            ext = header.split(";")[0].split("/")[-1] or "png"
            file_doc = frappe.get_doc(
                {
                    "doctype": "File",
                    "file_name": f"{doc.item_code}.{ext}",
                    "attached_to_doctype": "Item",
                    "attached_to_name": doc.name,
                    "content": base64.b64decode(b64data),
                    "is_private": 0,
                }
            )
            file_doc.insert(ignore_permissions=True)
            saved_image_url = file_doc.file_url
            frappe.db.set_value("Item", doc.name, "image", saved_image_url)
        except Exception:
            saved_image_url = ""

    disc_val = max(0.0, min(100.0, float(discount_pct or 0)))
    if disc_val > 0:
        raw_item_disc = frappe.db.get_default("velopos_item_discounts")
        try:
            item_disc_map = json.loads(raw_item_disc) if raw_item_disc else {}
        except Exception:
            item_disc_map = {}
        item_disc_map[doc.item_code] = disc_val
        frappe.db.set_default("velopos_item_discounts", json.dumps(item_disc_map))

    opening_qty = float(stock or 0)
    if opening_qty > 0:
        company = _get_default_company()
        warehouse = (
            frappe.db.get_value("POS Profile", {"company": company, "disabled": 0}, "warehouse")
            or frappe.db.get_value("Warehouse", {"company": company, "is_group": 0}, "name")
        )
        if warehouse:
            try:
                se = frappe.get_doc(
                    {
                        "doctype": "Stock Entry",
                        "stock_entry_type": "Material Receipt",
                        "company": company,
                        "posting_date": today(),
                        "items": [
                            {
                                "item_code": doc.item_code,
                                "t_warehouse": warehouse,
                                "qty": opening_qty,
                                "basic_rate": max(1.0, float(price or 0)),
                            }
                        ],
                    }
                )
                se.insert(ignore_permissions=True)
                se.submit()
            except Exception as e:
                frappe.log_error(str(e), "VeloPOS Opening Stock Entry")

    return {
        "item_code": doc.item_code,
        "name": doc.item_name,
        "cat": grp,
        "price": float(price or 0),
        "discountPct": disc_val,
        "stock": float(stock or 0),
        "image": saved_image_url,
    }


def _sync_pos_profile_fields(
    doc,
    company,
    warehouse="",
    price_list="Standard Selling",
    currency="INR",
    payments="Cash",
    active=1,
    customer="",
    taxes_and_charges="",
    write_off_limit=0,
    users=None,
    update_stock=1,
    allow_discount_change=0,
    allow_rate_change=0,
    validate_stock_on_save=0,
    hide_unavailable_items=0,
):
    """Populate and normalize ERPNext POS Profile fields from VeloPOS payload."""
    wh = warehouse if (warehouse and frappe.db.exists("Warehouse", warehouse)) else frappe.db.get_value(
        "Warehouse", {"company": company, "is_group": 0, "disabled": 0}, "name"
    )
    pl = price_list if (price_list and frappe.db.exists("Price List", price_list)) else (
        frappe.db.get_value("Price List", {"selling": 1, "enabled": 1}, "name") or "Standard Selling"
    )
    if not doc.write_off_account:
        doc.write_off_account = frappe.db.get_value("Company", company, "write_off_account") or frappe.db.get_value(
            "Account", {"company": company, "is_group": 0, "root_type": "Expense"}, "name"
        )
    if not doc.write_off_cost_center:
        doc.write_off_cost_center = frappe.db.get_value("Company", company, "cost_center") or frappe.db.get_value(
            "Cost Center", {"company": company, "is_group": 0}, "name"
        )

    pay_list = [p.strip() for p in str(payments or "").split(",") if p.strip()]
    if not pay_list:
        pay_list = [frappe.db.get_value("Mode of Payment", {"enabled": 1}, "name") or "Cash"]
    for m in pay_list:
        _ensure_mode_of_payment(m, company)

    if isinstance(users, str):
        raw_u = users.strip()
        if raw_u.startswith("["):
            try:
                user_list = json.loads(raw_u)
            except Exception:
                user_list = []
        else:
            user_list = [u.strip() for u in raw_u.split(",") if u.strip()]
    elif isinstance(users, (list, tuple)):
        user_list = [str(u).strip() for u in users if str(u).strip()]
    else:
        user_list = []
    valid_users = [u for u in user_list if frappe.db.exists("User", u)]

    doc.company = company
    doc.warehouse = wh
    doc.selling_price_list = pl
    doc.currency = currency or "INR"
    doc.disabled = 0 if int(active) else 1
    doc.customer = customer if (customer and frappe.db.exists("Customer", customer)) else ""
    doc.taxes_and_charges = (
        taxes_and_charges
        if (taxes_and_charges and frappe.db.exists("Sales Taxes and Charges Template", taxes_and_charges))
        else ""
    )
    doc.write_off_limit = float(write_off_limit or 0)
    doc.update_stock = 1 if int(update_stock) else 0
    doc.allow_discount_change = 1 if int(allow_discount_change) else 0
    doc.allow_rate_change = 1 if int(allow_rate_change) else 0
    doc.validate_stock_on_save = 1 if int(validate_stock_on_save) else 0
    doc.hide_unavailable_items = 1 if int(hide_unavailable_items) else 0

    doc.set("payments", [
        {"mode_of_payment": m, "default": 1 if idx == 0 else 0, "allow_in_returns": 1}
        for idx, m in enumerate(pay_list)
    ])
    doc.set("applicable_for_users", [
        {"user": u, "default": 1 if idx == 0 else 0}
        for idx, u in enumerate(valid_users)
    ])
    return pay_list, valid_users


def _serialize_pos_profile(doc):
    pay_list = [p.mode_of_payment for p in (doc.payments or []) if p.mode_of_payment]
    user_list = [u.user for u in (doc.applicable_for_users or []) if u.user]
    return {
        "name": doc.name,
        "owner": doc.owner or "",
        "owner_name": frappe.db.get_value("User", doc.owner, "full_name") or doc.owner or "—",
        "warehouse": doc.warehouse or "—",
        "priceList": doc.selling_price_list or "Standard Selling",
        "currency": doc.currency or "INR",
        "payments": ", ".join(pay_list) if pay_list else "Cash",
        "active": not bool(doc.disabled),
        "customer": doc.customer or "",
        "taxes_and_charges": doc.taxes_and_charges or "",
        "write_off_limit": float(doc.write_off_limit or 0),
        "update_stock": bool(doc.update_stock),
        "allow_discount_change": bool(doc.allow_discount_change),
        "allow_rate_change": bool(doc.allow_rate_change),
        "validate_stock_on_save": bool(doc.validate_stock_on_save),
        "hide_unavailable_items": bool(doc.hide_unavailable_items),
        "users": user_list,
    }


@frappe.whitelist()
def create_pos_profile(
    name,
    warehouse="",
    price_list="Standard Selling",
    currency="INR",
    payments="Cash",
    active=1,
    customer="",
    taxes_and_charges="",
    write_off_limit=0,
    users=None,
    update_stock=1,
    allow_discount_change=0,
    allow_rate_change=0,
    validate_stock_on_save=0,
    hide_unavailable_items=0,
):
    """Create a POS Profile in ERPNext."""
    _require_perm("can_profiles")
    company = _get_default_company()
    doc = frappe.new_doc("POS Profile")
    doc.set("__newname", name)
    _sync_pos_profile_fields(
        doc,
        company,
        warehouse=warehouse,
        price_list=price_list,
        currency=currency,
        payments=payments,
        active=active,
        customer=customer,
        taxes_and_charges=taxes_and_charges,
        write_off_limit=write_off_limit,
        users=users,
        update_stock=update_stock,
        allow_discount_change=allow_discount_change,
        allow_rate_change=allow_rate_change,
        validate_stock_on_save=validate_stock_on_save,
        hide_unavailable_items=hide_unavailable_items,
    )
    doc.insert(ignore_permissions=False)
    frappe.db.commit()
    return _serialize_pos_profile(doc)


@frappe.whitelist()
def update_pos_profile(
    name,
    warehouse="",
    price_list="Standard Selling",
    currency="INR",
    payments="Cash",
    active=1,
    customer="",
    taxes_and_charges="",
    write_off_limit=0,
    users=None,
    update_stock=1,
    allow_discount_change=0,
    allow_rate_change=0,
    validate_stock_on_save=0,
    hide_unavailable_items=0,
):
    """Update an existing POS Profile in ERPNext."""
    _require_perm("can_profiles")
    company = _get_default_company()
    doc = frappe.get_doc("POS Profile", name)
    if not int(active) and not doc.disabled:
        open_entry = frappe.db.get_value("POS Opening Entry", {"pos_profile": name, "status": "Open", "docstatus": 1}, "name")
        if open_entry:
            frappe.throw(f"Cannot disable POS Profile '{name}' while shift {open_entry} is open. Close the shift in Daily Closing first.")
    _sync_pos_profile_fields(
        doc,
        company,
        warehouse=warehouse,
        price_list=price_list,
        currency=currency,
        payments=payments,
        active=active,
        customer=customer,
        taxes_and_charges=taxes_and_charges,
        write_off_limit=write_off_limit,
        users=users,
        update_stock=update_stock,
        allow_discount_change=allow_discount_change,
        allow_rate_change=allow_rate_change,
        validate_stock_on_save=validate_stock_on_save,
        hide_unavailable_items=hide_unavailable_items,
    )
    doc.save(ignore_permissions=False)
    frappe.db.commit()
    return _serialize_pos_profile(doc)


@frappe.whitelist()
def toggle_pos_profile(name, active):
    """Enable or disable a POS Profile in ERPNext."""
    _require_perm("can_profiles")
    frappe.db.set_value("POS Profile", name, "disabled", 0 if int(active) else 1)
    return {"status": "ok"}


def _ensure_open_pos_entry(company, pos_profile):
    """Ensure an open POS Opening Entry exists for the given POS Profile."""
    if not pos_profile:
        return
    if frappe.db.count("POS Opening Entry", {"pos_profile": pos_profile, "status": "Open", "docstatus": 1}) > 0:
        return
    op = frappe.get_doc(
        {
            "doctype": "POS Opening Entry",
            "period_start_date": frappe.utils.now_datetime(),
            "company": company,
            "pos_profile": pos_profile,
            "user": frappe.session.user,
            "balance_details": [{"mode_of_payment": "Cash", "opening_amount": 0}],
        }
    )
    op.insert(ignore_permissions=True)
    op.submit()


def _ensure_mode_of_payment(mode_name, company):
    """Ensure Mode of Payment exists and has a default account for the company."""
    if not mode_name:
        return
    bank_modes = ("Card", "UPI", "Cheque", "Credit Card", "Wire Transfer", "Bank Draft")
    if not frappe.db.exists("Mode of Payment", mode_name):
        mode_type = "Cash" if mode_name == "Cash" else ("Bank" if mode_name in bank_modes else "General")
        mop = frappe.get_doc(
            {
                "doctype": "Mode of Payment",
                "mode_of_payment": mode_name,
                "enabled": 1,
                "type": mode_type,
            }
        )
        mop.insert(ignore_permissions=True)
    if company and not frappe.db.exists("Mode of Payment Account", {"parent": mode_name, "company": company}):
        default_acc = (
            frappe.db.get_value("Company", company, "default_bank_account")
            if mode_name in bank_modes
            else None
        ) or frappe.db.get_value("Company", company, "default_cash_account")
        if default_acc:
            mop = frappe.get_doc("Mode of Payment", mode_name)
            mop.append("accounts", {"company": company, "default_account": default_acc})
            mop.save(ignore_permissions=True)


@frappe.whitelist()
def create_pos_invoice(order):
    """Create and submit a POS Invoice in ERPNext."""
    if isinstance(order, str):
        order = json.loads(order)

    company = _get_default_company()
    pos_profile = (
        frappe.db.get_value(
            "POS Opening Entry",
            {"company": company, "user": frappe.session.user, "status": "Open", "docstatus": 1},
            "pos_profile",
        )
        or frappe.db.get_value("POS Profile", {"company": company, "disabled": 0}, "name")
    )
    _ensure_open_pos_entry(company, pos_profile)

    raw_payments = order.get("payments") or []
    if raw_payments:
        payments = [
            {"mode_of_payment": p.get("mode_of_payment") or "Cash", "amount": float(p.get("amount") or 0)}
            for p in raw_payments
            if float(p.get("amount") or 0) > 0
        ]
    else:
        payments = [
            {
                "mode_of_payment": order.get("pay") or "Cash",
                "amount": float(order.get("total") or 0),
            }
        ]
    for p in payments:
        _ensure_mode_of_payment(p.get("mode_of_payment"), company)

    invoice_items = []
    for item in order.get("items", []):
        row = {
            "item_code": item.get("item_code") or item.get("name"),
            "qty": float(item.get("qty", 1)),
            "rate": float(item.get("price", 0)),
        }
        if item.get("uom"):
            row["uom"] = item.get("uom")
        if item.get("discountPct"):
            row["discount_percentage"] = float(item.get("discountPct"))
        if item.get("batch_no"):
            row["batch_no"] = item.get("batch_no")
        if item.get("serial_no"):
            row["serial_no"] = item.get("serial_no")
        invoice_items.append(row)

    customer_id = order.get("customer_id") or order.get("cust")
    loyalty_pts = int(order.get("loyalty_points") or 0)
    loyalty_amt = float(order.get("loyalty_amount") or 0)
    cust_lp = frappe.db.get_value("Customer", customer_id, "loyalty_program") if customer_id else None
    lp_company = frappe.db.get_value("Loyalty Program", cust_lp, "company") if cust_lp else None
    if cust_lp and lp_company != company:
        company_lp = frappe.db.get_value("Loyalty Program", {"company": company}, "name")
        cust_lp = company_lp
    has_erp_loyalty = bool(loyalty_pts > 0 and cust_lp)

    doc_dict = {
        "doctype": "POS Invoice",
        "customer": customer_id,
        "company": company,
        "posting_date": order.get("date") or today(),
        "posting_time": nowtime(),
        "is_pos": 1,
        "items": invoice_items,
        "payments": payments,
    }
    if order.get("discountPct"):
        doc_dict["additional_discount_percentage"] = float(order.get("discountPct"))
    if loyalty_pts > 0 and loyalty_amt > 0:
        if has_erp_loyalty:
            doc_dict["loyalty_program"] = cust_lp
            doc_dict["redeem_loyalty_points"] = 1
            doc_dict["loyalty_points"] = loyalty_pts
            doc_dict["loyalty_amount"] = loyalty_amt
        else:
            doc_dict["discount_amount"] = float(doc_dict.get("discount_amount") or 0) + loyalty_amt
    if order.get("writeOff"):
        doc_dict["write_off_amount"] = float(order.get("writeOff"))
    if pos_profile:
        doc_dict["pos_profile"] = pos_profile

    cfg = {}
    raw_cfg = frappe.db.get_default("velopos_settings")
    if raw_cfg:
        try:
            cfg = json.loads(raw_cfg)
        except Exception:
            cfg = {}
    profile_tax = frappe.db.get_value("POS Profile", pos_profile, "taxes_and_charges") if pos_profile else None
    cfg_tax = cfg.get("taxTemplate")
    if cfg_tax and not frappe.db.exists("Sales Taxes and Charges Template", cfg_tax):
        cfg_tax = None
    erp_default_tax = (
        frappe.db.get_value(
            "Sales Taxes and Charges Template",
            {"company": company, "is_default": 1, "disabled": 0},
            "name",
        )
        if company and frappe.db.exists("DocType", "Sales Taxes and Charges Template")
        else None
    )
    tax_template = profile_tax or cfg_tax or erp_default_tax
    if tax_template:
        doc_dict["taxes_and_charges"] = tax_template
    if cfg.get("rounding") is False:
        doc_dict["disable_rounded_total"] = 1

    doc = frappe.get_doc(doc_dict)
    doc.set_missing_values()
    if tax_template and not doc.taxes:
        doc.taxes_and_charges = tax_template
        doc.set_taxes()
    doc.calculate_taxes_and_totals()
    if doc.loyalty_program and frappe.db.get_value("Loyalty Program", doc.loyalty_program, "company") != doc.company:
        doc.loyalty_program = cust_lp or ""
    if order.get("status") != "Draft" and doc.payments:
        target_total = float(doc.rounded_total or doc.grand_total or 0)
        if float(doc.paid_amount or 0) < target_total:
            doc.payments[0].amount = float(doc.payments[0].amount or 0) + (target_total - float(doc.paid_amount or 0))
            doc.calculate_taxes_and_totals()
    doc.insert(ignore_permissions=False)
    if order.get("status") != "Draft":
        doc.submit()
        if loyalty_pts > 0 and not has_erp_loyalty and customer_id:
            raw_redeemed = frappe.db.get_default("velopos_loyalty_redeemed")
            try:
                redeemed_map = json.loads(raw_redeemed) if raw_redeemed else {}
            except Exception:
                redeemed_map = {}
            redeemed_map[customer_id] = int(redeemed_map.get(customer_id, 0)) + loyalty_pts
            frappe.db.set_default("velopos_loyalty_redeemed", json.dumps(redeemed_map))

    erp_pts = None
    if doc.docstatus == 1 and customer_id and frappe.db.exists("DocType", "Loyalty Point Entry"):
        pts_row = frappe.db.sql(
            "SELECT COALESCE(SUM(loyalty_points), 0) FROM `tabLoyalty Point Entry` WHERE customer = %s",
            customer_id,
        )
        erp_pts = int(pts_row[0][0]) if pts_row else 0

    return {
        "status": "ok",
        "invoice": doc.name,
        "docstatus": doc.docstatus,
        "loyalty_points": erp_pts,
    }


@frappe.whitelist()
def setup_default_loyalty_program():
    """Create a default ERPNext Loyalty Program for the company and link it to Customers."""
    company = _get_default_company()
    if not company or not frappe.db.exists("DocType", "Loyalty Program"):
        return {"status": "error", "message": "Company or Loyalty Program DocType missing"}

    lp_name = frappe.db.get_value("Loyalty Program", {"company": company}, "name")
    if not lp_name:
        expense_account = frappe.db.get_value(
            "Account",
            {"company": company, "is_group": 0, "root_type": "Expense"},
            "name",
        )
        cost_center = frappe.db.get_value("Company", company, "cost_center") or frappe.db.get_value(
            "Cost Center", {"company": company, "is_group": 0}, "name"
        )
        lp_title = (
            f"VeloPOS Loyalty - {company}"
            if frappe.db.exists("Loyalty Program", "VeloPOS Loyalty")
            else "VeloPOS Loyalty"
        )
        lp = frappe.get_doc(
            {
                "doctype": "Loyalty Program",
                "loyalty_program_name": lp_title,
                "loyalty_program_type": "Single Tier Program",
                "from_date": today(),
                "company": company,
                "conversion_factor": 1.0,
                "expense_account": expense_account,
                "cost_center": cost_center,
                "collection_rules": [
                    {
                        "tier_name": "Standard",
                        "min_spent": 0,
                        "collection_factor": 10,
                    }
                ],
            }
        )
        lp.insert(ignore_permissions=True)
        lp_name = lp.name

    updated = 0
    for cu_name in frappe.get_all("Customer", filters={"disabled": 0}, pluck="name"):
        if not frappe.db.get_value("Customer", cu_name, "loyalty_program"):
            frappe.db.set_value("Customer", cu_name, "loyalty_program", lp_name)
            updated += 1
    frappe.db.commit()
    return {"status": "ok", "loyalty_program": lp_name, "customers_linked": updated}


@frappe.whitelist()
def lookup_barcode(code):
    """Resolve a scanned barcode, serial_no, batch_no, or item_code to an Item."""
    from erpnext.selling.page.point_of_sale.point_of_sale import search_for_serial_or_batch_or_barcode_number

    res = search_for_serial_or_batch_or_barcode_number(code) or {}
    item_code = res.get("item_code")
    if not item_code and frappe.db.exists("Item", {"item_code": code, "disabled": 0}):
        item_code = code
    if not item_code:
        return None
    return {
        "item_code": item_code,
        "barcode": res.get("barcode"),
        "batch_no": res.get("batch_no"),
        "serial_no": res.get("serial_no"),
    }


def _resolve_invoice_doctype(invoice_id):
    if frappe.db.exists("Sales Invoice", invoice_id):
        return "Sales Invoice"
    return "POS Invoice"


@frappe.whitelist()
def submit_pos_invoice(invoice_id):
    """Submit a Draft POS/Sales Invoice in ERPNext."""
    dt = _resolve_invoice_doctype(invoice_id)
    doc = frappe.get_doc(dt, invoice_id)
    if doc.docstatus == 0:
        doc.submit()
    return {"status": "ok", "invoice": doc.name}


@frappe.whitelist()
def cancel_pos_invoice(invoice_id):
    """Cancel a submitted POS/Sales Invoice in ERPNext."""
    _require_perm("can_cancel")
    dt = _resolve_invoice_doctype(invoice_id)
    doc = frappe.get_doc(dt, invoice_id)
    if doc.docstatus == 1:
        doc.cancel()
    return {"status": "ok", "invoice": doc.name}


@frappe.whitelist()
def create_return_invoice(invoice_id, reason=""):
    """Create and submit a Return / Credit Note POS/Sales Invoice in ERPNext."""
    _require_perm("can_returns")
    dt = _resolve_invoice_doctype(invoice_id)
    raw_cfg = frappe.db.get_default("velopos_settings")
    if raw_cfg:
        try:
            cfg = json.loads(raw_cfg)
            limit_days = int(cfg.get("returnDaysLimit") or 0)
            if limit_days > 0:
                posting_dt = frappe.db.get_value(dt, invoice_id, "posting_date")
                if posting_dt and frappe.utils.date_diff(today(), posting_dt) > limit_days:
                    frappe.throw(f"Return period expired: invoice is older than {limit_days} days")
        except frappe.ValidationError:
            raise
        except Exception:
            pass
    if dt == "Sales Invoice":
        from erpnext.accounts.doctype.sales_invoice.sales_invoice import make_sales_return
    else:
        from erpnext.accounts.doctype.pos_invoice.pos_invoice import make_sales_return

    ret_doc = make_sales_return(invoice_id)
    if reason:
        ret_doc.remarks = reason
    if dt == "POS Invoice" and getattr(ret_doc, "pos_profile", None):
        _ensure_open_pos_entry(ret_doc.company or _get_default_company(), ret_doc.pos_profile)
    ret_doc.calculate_taxes_and_totals()
    ret_total = float(ret_doc.rounded_total or ret_doc.grand_total or 0)
    ret_doc.write_off_amount = 0
    if ret_doc.get("payments"):
        for idx, p in enumerate(ret_doc.payments):
            p.amount = ret_total if idx == 0 else 0
    ret_doc.paid_amount = ret_total
    ret_doc.insert(ignore_permissions=False)
    ret_doc.submit()
    return {"status": "ok", "return_invoice": ret_doc.name}


@frappe.whitelist()
def bulk_import_items(rows):
    """Bulk import Items (with optional discount, barcode, and opening stock) from CSV rows."""
    _require_perm("can_inventory")
    if isinstance(rows, str):
        rows = json.loads(rows)

    company = _get_default_company()
    warehouse = (
        frappe.db.get_value("POS Profile", {"company": company, "disabled": 0}, "warehouse")
        or frappe.db.get_value("Warehouse", {"company": company, "is_group": 0}, "name")
    )
    default_grp = frappe.db.get_value("Item Group", {"is_group": 0}, "name") or "All Item Groups"
    default_uom = frappe.db.get_value("UOM", {"name": "Nos"}, "name") or frappe.db.get_value("UOM", {}, "name") or "Nos"

    raw_item_disc = frappe.db.get_default("velopos_item_discounts")
    try:
        item_disc_map = json.loads(raw_item_disc) if raw_item_disc else {}
    except Exception:
        item_disc_map = {}

    created, skipped, errors, stock_entries, imported_items = 0, 0, [], [], []
    for r in rows or []:
        name = str(r.get("name") or "").strip()
        if not name:
            continue
        code = str(r.get("item_code") or "").strip() or f"ITM-{frappe.generate_hash(length=5).upper()}"
        if frappe.db.exists("Item", code):
            skipped += 1
            continue

        cat = str(r.get("category") or r.get("cat") or "").strip()
        grp = cat if (cat and frappe.db.exists("Item Group", cat)) else default_grp
        uom_val = str(r.get("uom") or "").strip()
        uom = uom_val if (uom_val and frappe.db.exists("UOM", uom_val)) else default_uom
        price = max(0.0, float(r.get("price") or 0))
        disc = max(0.0, min(100.0, float(r.get("discount_pct") or r.get("discountPct") or 0)))
        stock = max(0.0, float(r.get("stock") or r.get("opening_stock") or 0))
        barcode = str(r.get("barcode") or "").strip()

        try:
            item_dict = {
                "doctype": "Item",
                "item_code": code,
                "item_name": name,
                "item_group": grp,
                "stock_uom": uom,
                "is_stock_item": 1,
                "is_sales_item": 1,
                "standard_rate": price,
            }
            if barcode:
                item_dict["barcodes"] = [{"barcode": barcode}]
            doc = frappe.get_doc(item_dict)
            doc.insert(ignore_permissions=False)
            created += 1

            if disc > 0:
                item_disc_map[doc.item_code] = disc
            if stock > 0 and warehouse:
                stock_entries.append(
                    {
                        "item_code": doc.item_code,
                        "t_warehouse": warehouse,
                        "qty": stock,
                        "basic_rate": max(1.0, price),
                    }
                )
            imported_items.append(
                {
                    "item_code": doc.item_code,
                    "name": doc.item_name,
                    "cat": grp,
                    "price": price,
                    "discountPct": disc,
                    "uom": uom,
                    "barcodes": [barcode] if barcode else [],
                    "stock": stock,
                    "reorder": 10,
                    "image": "",
                }
            )
        except Exception as e:
            errors.append(f"{code}: {e}")

    if item_disc_map:
        frappe.db.set_default("velopos_item_discounts", json.dumps(item_disc_map))

    if stock_entries and warehouse:
        try:
            se = frappe.get_doc(
                {
                    "doctype": "Stock Entry",
                    "stock_entry_type": "Material Receipt",
                    "company": company,
                    "posting_date": today(),
                    "items": stock_entries,
                }
            )
            se.insert(ignore_permissions=True)
            se.submit()
        except Exception as e:
            errors.append(f"Stock Entry: {e}")

    return {"created": created, "skipped": skipped, "errors": errors, "items": imported_items}


@frappe.whitelist()
def bulk_import_customers(rows):
    """Bulk import Customers from CSV rows."""
    if isinstance(rows, str):
        rows = json.loads(rows)

    company = _get_default_company()
    default_lp = (
        frappe.db.get_value("Loyalty Program", {"company": company}, "name")
        if company and frappe.db.exists("DocType", "Loyalty Program")
        else None
    )
    default_grp = frappe.db.get_value("Customer Group", {"is_group": 0}, "name") or "All Customer Groups"
    territory = frappe.db.get_value("Territory", {"is_group": 0}, "name") or "All Territories"

    created, skipped, errors, imported_customers = 0, 0, [], []
    for r in rows or []:
        cname = str(r.get("name") or r.get("customer_name") or "").strip()
        if not cname:
            continue
        if frappe.db.exists("Customer", {"customer_name": cname}):
            skipped += 1
            continue

        phone = str(r.get("phone") or r.get("mobile_no") or "").strip()
        grp_val = str(r.get("group") or r.get("customer_group") or "").strip()
        grp = grp_val if (grp_val and frappe.db.exists("Customer Group", grp_val)) else default_grp
        try:
            cust_dict = {
                "doctype": "Customer",
                "customer_name": cname,
                "customer_type": "Individual",
                "customer_group": grp,
                "territory": territory,
                "mobile_no": phone,
            }
            if default_lp:
                cust_dict["loyalty_program"] = default_lp
            doc = frappe.get_doc(cust_dict)
            doc.insert(ignore_permissions=False)
            created += 1
            initials = "".join([w[0] for w in cname.split()[:2]]).upper() or "C"
            imported_customers.append(
                {
                    "name": doc.customer_name,
                    "customer_id": doc.name,
                    "phone": phone or "—",
                    "group": grp,
                    "spent": 0,
                    "orders": 0,
                    "loyalty": 0,
                    "last": "—",
                    "initials": initials,
                }
            )
        except Exception as e:
            errors.append(f"{cname}: {e}")

    return {"created": created, "skipped": skipped, "errors": errors, "customers": imported_customers}


@frappe.whitelist()
def save_pos_settings(settings):
    """Persist VeloPOS settings and default company in Frappe."""
    _require_perm("can_settings")
    if isinstance(settings, str):
        settings = json.loads(settings)
    frappe.db.set_default("velopos_settings", json.dumps(settings))
    if settings.get("company") and frappe.db.exists("Company", settings.get("company")):
        frappe.defaults.set_user_default("Company", settings.get("company"))
    return {"status": "ok"}


@frappe.whitelist()
def save_role_permissions(role_permissions):
    """Persist 4-tier role permission matrix (CEO / Administrator only)."""
    pos_role, _ = _get_user_pos_role_and_perms()
    if pos_role not in ("CEO", "Administrator"):
        frappe.throw("Only CEO or Administrator can modify role permissions", frappe.PermissionError)
    if isinstance(role_permissions, str):
        role_permissions = json.loads(role_permissions)
    matrix = _get_role_permissions_matrix()
    for role, perms in (role_permissions or {}).items():
        if role in matrix and isinstance(perms, dict):
            for k in matrix[role]:
                if k in perms:
                    matrix[role][k] = bool(perms[k])
    frappe.db.set_default("velopos_role_permissions", json.dumps(matrix))
    frappe.db.commit()
    return {"status": "ok", "role_permissions": matrix}


@frappe.whitelist()
def assign_user_pos_role(user_id, pos_role):
    """Assign a VeloPOS role (CEO, Store Manager, Cashier) to an ERPNext User."""
    caller_role, _ = _get_user_pos_role_and_perms()
    if caller_role not in ("CEO", "Administrator"):
        frappe.throw("Only CEO or Administrator can assign roles", frappe.PermissionError)
    if pos_role not in ("CEO", "Administrator", "Store Manager", "Cashier"):
        frappe.throw(f"Invalid role: {pos_role}")
    if user_id == "Administrator":
        return {"status": "ok"}

    _ensure_pos_roles()
    user_doc = frappe.get_doc("User", user_id)
    managed_roles = {"CEO", "Store Manager", "Cashier", "System Manager", "Sales Manager"}
    user_doc.set("roles", [r for r in user_doc.roles if r.role not in managed_roles])
    target_frappe_role = "System Manager" if pos_role == "Administrator" else pos_role
    user_doc.append("roles", {"role": target_frappe_role})

    # Ensure required ERPNext base roles so DocType operations succeed
    existing_roles = {r.role for r in user_doc.roles}
    required_base = ["Sales User", "Accounts User"]
    if pos_role in ("CEO", "Store Manager"):
        required_base.extend(["Sales Manager", "Item Manager", "Stock User"])
    for base_role in required_base:
        if base_role not in existing_roles and frappe.db.exists("Role", base_role):
            user_doc.append("roles", {"role": base_role})

    user_doc.save(ignore_permissions=True)
    frappe.db.commit()
    return {"status": "ok", "user_id": user_id, "pos_role": pos_role}


@frappe.whitelist()
def get_shift_entries(entry_type="opening", start=0, page_length=20):
    """Fetch paginated POS Opening or Closing Entries from ERPNext."""
    company = _get_default_company()
    start = int(start or 0)
    page_length = min(100, max(1, int(page_length or 20)))
    rows = []
    if entry_type == "closing":
        if frappe.db.exists("DocType", "POS Closing Entry"):
            ce_filters = {"company": company} if company else {}
            raw_ces = frappe.get_all(
                "POS Closing Entry",
                filters=ce_filters,
                fields=["name", "pos_profile", "user", "period_end_date", "grand_total", "status", "docstatus"],
                order_by="creation desc",
                start=start,
                page_length=page_length,
            )
            for ce in raw_ces:
                rows.append(
                    {
                        "id": ce.name,
                        "profile": ce.pos_profile or "—",
                        "user": frappe.db.get_value("User", ce.user, "full_name") or ce.user or "—",
                        "end": str(ce.period_end_date)[:16] if ce.period_end_date else "—",
                        "grand_total": float(ce.grand_total or 0),
                        "status": ce.status or ("Submitted" if ce.docstatus == 1 else "Draft"),
                    }
                )
    else:
        if frappe.db.exists("DocType", "POS Opening Entry"):
            op_filters = {"company": company} if company else {}
            raw_ops = frappe.get_all(
                "POS Opening Entry",
                filters=op_filters,
                fields=["name", "pos_profile", "user", "period_start_date", "status"],
                order_by="creation desc",
                start=start,
                page_length=page_length,
            )
            for op in raw_ops:
                opening_amount = frappe.db.get_value("POS Opening Entry Detail", {"parent": op.name}, "opening_amount") or 0
                rows.append(
                    {
                        "id": op.name,
                        "profile": op.pos_profile or "—",
                        "user": frappe.db.get_value("User", op.user, "full_name") or op.user or "—",
                        "start": str(op.period_start_date)[:16] if op.period_start_date else "—",
                        "amount": float(opening_amount),
                        "status": op.status or "Open",
                    }
                )
    return {"entries": rows, "has_more": len(rows) == page_length}


@frappe.whitelist()
def create_pos_opening_entry(pos_profile="", opening_amount=0):
    """Create and submit a POS Opening Entry in ERPNext, or return existing open entry."""
    company = _get_default_company()
    profile = pos_profile or frappe.db.get_value("POS Profile", {"company": company, "disabled": 0}, "name")
    if not profile:
        frappe.throw("No active POS Profile found")

    existing_name = frappe.db.get_value(
        "POS Opening Entry",
        {"pos_profile": profile, "status": "Open", "docstatus": 1},
        "name",
    ) or frappe.db.get_value(
        "POS Opening Entry",
        {"user": frappe.session.user, "status": "Open", "docstatus": 1},
        "name",
    )
    if existing_name:
        op = frappe.get_doc("POS Opening Entry", existing_name)
        amt = frappe.db.get_value("POS Opening Entry Detail", {"parent": op.name}, "opening_amount") or 0
        return {
            "id": op.name,
            "profile": op.pos_profile,
            "user": op.user,
            "start": str(op.period_start_date)[:16],
            "amount": float(amt),
            "status": op.status or "Open",
            "already_open": True,
        }

    op = frappe.get_doc(
        {
            "doctype": "POS Opening Entry",
            "period_start_date": frappe.utils.now_datetime(),
            "company": company,
            "pos_profile": profile,
            "user": frappe.session.user,
            "balance_details": [{"mode_of_payment": "Cash", "opening_amount": float(opening_amount or 0)}],
        }
    )
    op.insert(ignore_permissions=False)
    op.submit()
    return {
        "id": op.name,
        "profile": op.pos_profile,
        "user": op.user,
        "start": str(op.period_start_date)[:16],
        "amount": float(opening_amount or 0),
        "status": op.status or "Open",
    }


@frappe.whitelist()
def create_pos_closing_entry(closing_amount=0):
    """Close the currently open POS Opening Entry in ERPNext."""
    from erpnext.accounts.doctype.pos_closing_entry.pos_closing_entry import make_closing_entry_from_opening

    company = _get_default_company()
    open_name = frappe.db.get_value(
        "POS Opening Entry",
        {"company": company, "status": "Open", "docstatus": 1},
        "name",
    )
    if not open_name:
        return {"status": "ok", "message": "No open shift found"}

    opening_doc = frappe.get_doc("POS Opening Entry", open_name)
    closing_doc = make_closing_entry_from_opening(opening_doc)
    for row in closing_doc.payment_reconciliation:
        if row.mode_of_payment == "Cash":
            row.closing_amount = float(closing_amount or 0)
    closing_doc.insert(ignore_permissions=False)
    closing_doc.submit()
    return {
        "status": "ok",
        "closing_entry": closing_doc.name,
        "entry": {
            "id": closing_doc.name,
            "profile": closing_doc.pos_profile or "—",
            "user": frappe.db.get_value("User", closing_doc.user, "full_name") or closing_doc.user or "—",
            "end": str(closing_doc.period_end_date)[:16] if closing_doc.period_end_date else "—",
            "grand_total": float(closing_doc.grand_total or 0),
            "status": closing_doc.status or "Submitted",
        },
    }


@frappe.whitelist()
def create_supplier(name, phone="", gstin="", supplier_group=""):
    if not name:
        frappe.throw("Supplier name is required")
    default_sg = frappe.db.get_single_value("Buying Settings", "supplier_group")
    if not default_sg or frappe.db.get_value("Supplier Group", default_sg, "is_group"):
        default_sg = frappe.db.get_value("Supplier Group", {"is_group": 0}, "name")
    doc_dict = {
        "doctype": "Supplier",
        "supplier_name": name,
        "supplier_group": supplier_group or default_sg,
    }
    if phone:
        doc_dict["mobile_no"] = phone
    if gstin:
        doc_dict["tax_id"] = gstin
    doc = frappe.get_doc(doc_dict)
    doc.insert(ignore_permissions=False)
    return {
        "status": "ok",
        "supplier": {
            "id": doc.name,
            "name": doc.supplier_name or doc.name,
            "contact": "",
            "phone": doc.mobile_no or "",
            "gstin": doc.tax_id or "",
            "terms": doc.supplier_group or "Standard",
            "orders": 0,
        },
    }


@frappe.whitelist()
def create_purchase_order(supplier, item_code, qty=1, rate=0):
    if not supplier or not item_code:
        frappe.throw("Supplier and Item are required")
    company = _get_default_company()
    warehouse = frappe.db.get_value("POS Profile", {"company": company, "disabled": 0}, "warehouse") or frappe.db.get_value("Warehouse", {"company": company, "is_group": 0}, "name")
    today = frappe.utils.today()
    doc = frappe.get_doc({
        "doctype": "Purchase Order",
        "supplier": supplier,
        "company": company,
        "transaction_date": today,
        "schedule_date": today,
        "items": [{
            "item_code": item_code,
            "qty": float(qty or 1),
            "rate": float(rate or 0),
            "schedule_date": today,
            **({"warehouse": warehouse} if warehouse else {}),
        }],
    })
    doc.insert(ignore_permissions=False)
    doc.submit()
    item_name = frappe.db.get_value("Item", item_code, "item_name") or item_code
    return {
        "status": "ok",
        "po": {
            "id": doc.name,
            "date": str(doc.transaction_date),
            "supplier": doc.supplier,
            "item_code": item_code,
            "item_name": item_name,
            "qty": float(qty or 1),
            "unit_cost": float(rate or 0),
            "total": float(doc.grand_total or 0),
            "status": "Pending",
        },
    }


@frappe.whitelist()
def receive_purchase_order(po_name):
    if not po_name:
        frappe.throw("Purchase Order name is required")
    from erpnext.buying.doctype.purchase_order.purchase_order import make_purchase_receipt
    pr = make_purchase_receipt(po_name)
    pr.insert(ignore_permissions=False)
    pr.submit()
    return {"status": "ok", "purchase_receipt": pr.name}


@frappe.whitelist()
def save_coupon_code(code, discount_type="flat", value=0, min_spend=0, coupon_type="Promotional", customer="", valid_upto=""):
    code = str(code or "").strip().upper()
    if not code:
        frappe.throw("Coupon code is required")
    company = _get_default_company()
    pr_name = f"VeloPOS-{code}"
    if not frappe.db.exists("Pricing Rule", pr_name):
        pr = frappe.get_doc({
            "doctype": "Pricing Rule",
            "title": pr_name,
            "apply_on": "Transaction",
            "price_or_product_discount": "Price",
            "selling": 1,
            "company": company,
            "min_amt": float(min_spend or 0),
            "rate_or_discount": "Discount Percentage" if discount_type == "pct" else "Discount Amount",
            "discount_percentage": float(value or 0) if discount_type == "pct" else 0,
            "discount_amount": float(value or 0) if discount_type != "pct" else 0,
            "coupon_code_based": 1,
        })
        pr.insert(ignore_permissions=False)
        pr_name = pr.name
    if not frappe.db.exists("Coupon Code", {"coupon_code": code}):
        cp_dict = {
            "doctype": "Coupon Code",
            "coupon_name": code,
            "coupon_code": code,
            "coupon_type": coupon_type or "Promotional",
            "pricing_rule": pr_name,
        }
        if customer and frappe.db.exists("Customer", customer):
            cp_dict["customer"] = customer
        if valid_upto:
            cp_dict["valid_upto"] = valid_upto
        cp = frappe.get_doc(cp_dict)
        cp.insert(ignore_permissions=False)
    return {
        "status": "ok",
        "coupon": {
            "code": code,
            "type": discount_type,
            "value": float(value or 0),
            "minSpend": float(min_spend or 0),
            "active": True,
            "uses": 0,
        },
    }


@frappe.whitelist()
def toggle_coupon_code(code, active=1):
    code = str(code or "").strip().upper()
    pr_name = frappe.db.get_value("Coupon Code", {"coupon_code": code}, "pricing_rule")
    if pr_name and frappe.db.exists("Pricing Rule", pr_name):
        frappe.db.set_value("Pricing Rule", pr_name, "disable", 0 if int(active) else 1)
    return {"status": "ok"}
