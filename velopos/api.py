import base64
import json
import frappe
from frappe.utils import nowtime, today


def _get_default_company():
    return (
        frappe.defaults.get_user_default("Company")
        or frappe.db.get_single_value("Global Defaults", "default_company")
        or frappe.db.get_value("Company", {}, "name")
        or ""
    )


def _ensure_demo_data(company):
    """If ERPNext has no sales items, customers, or POS profiles, seed real ERPNext records."""
    if not company:
        return

    if frappe.db.exists("DocType", "Item") and frappe.db.count("Item", {"disabled": 0, "is_sales_item": 1}) == 0:
        demo_groups = ["Beverages", "Snacks", "Electronics", "Dairy", "Bakery"]
        for grp in demo_groups:
            if not frappe.db.exists("Item Group", grp):
                try:
                    frappe.get_doc({"doctype": "Item Group", "item_group_name": grp, "is_group": 0}).insert(ignore_permissions=True)
                except Exception:
                    pass

        uom = frappe.db.get_value("UOM", {"name": "Nos"}, "name") or frappe.db.get_value("UOM", {}, "name") or "Nos"
        demo_items = [
            ("BEV-001", "Mineral Water", "Beverages", 20),
            ("BEV-002", "Cold Coffee", "Beverages", 80),
            ("BEV-003", "Orange Juice", "Beverages", 60),
            ("SNK-001", "Classic Chips", "Snacks", 40),
            ("SNK-002", "Butter Biscuits", "Snacks", 25),
            ("ELC-001", "USB-C Cable", "Electronics", 299),
            ("ELC-002", "Wired Earphones", "Electronics", 499),
            ("DRY-001", "Fresh Milk 500ml", "Dairy", 35),
            ("DRY-002", "Salted Butter", "Dairy", 55),
            ("BAK-001", "Sourdough Loaf", "Bakery", 110),
        ]
        for code, name, grp, rate in demo_items:
            if not frappe.db.exists("Item", code):
                try:
                    frappe.get_doc(
                        {
                            "doctype": "Item",
                            "item_code": code,
                            "item_name": name,
                            "item_group": grp if frappe.db.exists("Item Group", grp) else "All Item Groups",
                            "stock_uom": uom,
                            "is_stock_item": 1,
                            "is_sales_item": 1,
                            "standard_rate": rate,
                        }
                    ).insert(ignore_permissions=True)
                except Exception:
                    pass

    if frappe.db.exists("DocType", "Customer") and frappe.db.count("Customer", {"disabled": 0}) == 0:
        cust_group = frappe.db.get_value("Customer Group", {"is_group": 0}, "name") or "All Customer Groups"
        territory = frappe.db.get_value("Territory", {"is_group": 0}, "name") or "All Territories"
        demo_customers = [
            ("Walk-in Customer", ""),
            ("Priya Sharma", "98400 11234"),
            ("Ravi Kumar", "90000 55678"),
            ("Meena Pillai", "91234 00987"),
            ("Anjali Nair", "99887 76655"),
        ]
        for cname, phone in demo_customers:
            if not frappe.db.exists("Customer", {"customer_name": cname}):
                try:
                    frappe.get_doc(
                        {
                            "doctype": "Customer",
                            "customer_name": cname,
                            "customer_type": "Individual",
                            "customer_group": cust_group,
                            "territory": territory,
                            "mobile_no": phone,
                        }
                    ).insert(ignore_permissions=True)
                except Exception:
                    pass

    if frappe.db.exists("DocType", "POS Profile") and frappe.db.count("POS Profile") == 0:
        warehouse = frappe.db.get_value("Warehouse", {"company": company, "is_group": 0}, "name")
        price_list = frappe.db.get_value("Price List", {"selling": 1, "enabled": 1}, "name") or "Standard Selling"
        write_off_acct = frappe.db.get_value("Company", company, "write_off_account") or frappe.db.get_value(
            "Account", {"company": company, "is_group": 0, "root_type": "Expense"}, "name"
        )
        cost_center = frappe.db.get_value("Company", company, "cost_center") or frappe.db.get_value(
            "Cost Center", {"company": company, "is_group": 0}, "name"
        )
        mode_of_payment = frappe.db.get_value("Mode of Payment", {"name": "Cash"}, "name") or frappe.db.get_value("Mode of Payment", {"enabled": 1}, "name") or "Cash"
        currency = frappe.db.get_value("Company", company, "default_currency") or "INR"
        if warehouse and write_off_acct and cost_center:
            try:
                frappe.get_doc(
                    {
                        "doctype": "POS Profile",
                        "__newname": f"{company} - Main POS",
                        "company": company,
                        "warehouse": warehouse,
                        "selling_price_list": price_list,
                        "currency": currency,
                        "write_off_account": write_off_acct,
                        "write_off_cost_center": cost_center,
                        "payments": [{"mode_of_payment": mode_of_payment, "default": 1}],
                    }
                ).insert(ignore_permissions=True)
            except Exception as e:
                frappe.log_error(str(e), "VeloPOS Seed POS Profile")

    frappe.db.commit()


@frappe.whitelist()
def seed_demo_data():
    """Seed sample Items, Customers, POS Profile, opening stock, and sample POS Invoices into ERPNext."""
    company = _get_default_company()
    if not company:
        return {"status": "error", "message": "No Company found in ERPNext"}

    _ensure_demo_data(company)

    # Add opening stock if Bin is empty
    warehouse = frappe.db.get_value("Warehouse", {"company": company, "is_group": 0}, "name")
    if warehouse and frappe.db.count("Bin", {"actual_qty": [">", 0]}) == 0:
        stock_items = [
            ("BEV-001", 120, 20),
            ("BEV-002", 45, 80),
            ("BEV-003", 30, 60),
            ("SNK-001", 85, 40),
            ("SNK-002", 200, 25),
            ("ELC-001", 5, 299),
            ("ELC-002", 3, 499),
            ("DRY-001", 60, 35),
            ("DRY-002", 12, 55),
            ("BAK-001", 18, 110),
        ]
        entries = []
        for code, qty, rate in stock_items:
            if frappe.db.exists("Item", code):
                entries.append({"item_code": code, "t_warehouse": warehouse, "qty": qty, "basic_rate": rate})
        if entries:
            try:
                se = frappe.get_doc(
                    {
                        "doctype": "Stock Entry",
                        "stock_entry_type": "Material Receipt",
                        "company": company,
                        "posting_date": today(),
                        "items": entries,
                    }
                )
                se.insert(ignore_permissions=True)
                se.submit()
            except Exception:
                pass

    # Create an open POS Opening Entry if none is open
    errors = []
    pos_profile = frappe.db.get_value("POS Profile", {"company": company, "disabled": 0}, "name")
    if pos_profile and frappe.db.count("POS Opening Entry", {"pos_profile": pos_profile, "status": "Open", "docstatus": 1}) == 0:
        try:
            op = frappe.get_doc(
                {
                    "doctype": "POS Opening Entry",
                    "period_start_date": frappe.utils.now_datetime(),
                    "company": company,
                    "pos_profile": pos_profile,
                    "user": frappe.session.user,
                    "balance_details": [{"mode_of_payment": "Cash", "opening_amount": 2500}],
                }
            )
            op.insert(ignore_permissions=True)
            op.submit()
        except Exception as e:
            errors.append(f"Opening Entry: {e}")

    # Ensure POS Settings uses POS Invoice
    if frappe.db.exists("DocType", "POS Settings"):
        if frappe.db.get_single_value("POS Settings", "invoice_type") != "POS Invoice":
            frappe.db.set_single_value("POS Settings", "invoice_type", "POS Invoice")

    # Create a couple of sample POS Invoices if none exist
    if pos_profile and frappe.db.count("POS Invoice") == 0:
        sample_invs = [
            ("Walk-in Customer", "Cash", [("BEV-002", 2, 80), ("SNK-001", 1, 40)]),
            ("Priya Sharma", "Cash", [("ELC-002", 1, 499), ("ELC-001", 1, 299)]),
            ("Ravi Kumar", "Cash", [("BEV-001", 5, 20), ("SNK-002", 3, 25)]),
        ]
        for cust_name, pay_mode, lines in sample_invs:
            cust_id = frappe.db.get_value("Customer", {"customer_name": cust_name}, "name") or frappe.db.get_value("Customer", {}, "name")
            if not cust_id:
                continue
            total = sum(q * r for _, q, r in lines)
            try:
                inv = frappe.get_doc(
                    {
                        "doctype": "POS Invoice",
                        "customer": cust_id,
                        "company": company,
                        "pos_profile": pos_profile,
                        "posting_date": today(),
                        "posting_time": nowtime(),
                        "is_pos": 1,
                        "items": [{"item_code": c, "qty": q, "rate": r} for c, q, r in lines],
                        "payments": [{"mode_of_payment": pay_mode, "amount": total}],
                    }
                )
                inv.set_missing_values()
                inv.insert(ignore_permissions=True)
                inv.submit()
            except Exception as e:
                errors.append(str(e))

    frappe.db.commit()
    return {
        "status": "ok",
        "company": company,
        "invoice_doctype": "POS Invoice",
        "items": frappe.db.count("Item", {"disabled": 0, "is_sales_item": 1}),
        "customers": frappe.db.count("Customer", {"disabled": 0}),
        "profiles": frappe.db.count("POS Profile"),
        "invoices": frappe.db.count("POS Invoice"),
        "stock_bins": frappe.db.count("Bin", {"actual_qty": [">", 0]}),
        "errors": errors,
    }


@frappe.whitelist()
def get_pos_bootstrap():
    """Return live ERPNext items, customers, POS invoices, POS profiles, settings, and users."""
    user_id = frappe.session.user
    full_name = frappe.db.get_value("User", user_id, "full_name") or user_id
    initials = "".join([w[0] for w in full_name.split()[:2]]).upper() or "U"

    company = _get_default_company()
    _ensure_demo_data(company)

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
    tax_templates = (
        frappe.get_all("Sales Taxes and Charges Template", filters={"disabled": 0}, pluck="name", order_by="name asc")
        if frappe.db.exists("DocType", "Sales Taxes and Charges Template")
        else []
    )
    currencies = (
        frappe.get_all("Currency", filters={"enabled": 1}, fields=["name", "symbol", "currency_name"], order_by="name asc", limit_page_length=30)
        if frappe.db.exists("DocType", "Currency")
        else []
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

    items = []
    if frappe.db.exists("DocType", "Item"):
        raw_items = frappe.get_all(
            "Item",
            filters={"disabled": 0, "is_sales_item": 1},
            fields=["name", "item_code", "item_name", "item_group", "standard_rate", "image"],
            order_by="item_name asc",
            limit_page_length=200,
        )
        bin_rows = frappe.get_all("Bin", fields=["item_code", "actual_qty"], limit_page_length=1000)
        stock_map = {}
        for b in bin_rows:
            stock_map[b.item_code] = stock_map.get(b.item_code, 0) + float(b.actual_qty or 0)

        for idx, it in enumerate(raw_items, start=1):
            stock_qty = stock_map.get(it.item_code, 0)
            items.append(
                {
                    "id": idx,
                    "item_code": it.item_code,
                    "name": it.item_name or it.name,
                    "cat": it.item_group or "General",
                    "price": float(it.standard_rate or 0),
                    "stock": float(stock_qty),
                    "reorder": 10,
                    "image": it.image or "",
                }
            )

    customers = []
    if frappe.db.exists("DocType", "Customer"):
        raw_custs = frappe.get_all(
            "Customer",
            filters={"disabled": 0},
            fields=["name", "customer_name", "customer_group", "mobile_no"],
            order_by="customer_name asc",
            limit_page_length=100,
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
            customers.append(
                {
                    "name": cname,
                    "customer_id": cu.name,
                    "phone": cu.mobile_no or "—",
                    "group": cu.customer_group or "Retail",
                    "spent": float(stat.get("spent") or 0),
                    "orders": int(stat.get("cnt") or 0),
                    "loyalty": int(float(stat.get("spent") or 0) // 25),
                    "last": str(stat.get("last_dt") or "—"),
                    "initials": c_initials,
                }
            )

    profiles = []
    if frappe.db.exists("DocType", "POS Profile"):
        raw_profiles = frappe.get_all(
            "POS Profile",
            fields=["name", "warehouse", "selling_price_list", "currency", "disabled"],
            limit_page_length=50,
        )
        for pr in raw_profiles:
            pay_rows = frappe.get_all(
                "POS Payment Method",
                filters={"parent": pr.name},
                pluck="mode_of_payment",
            )
            profiles.append(
                {
                    "name": pr.name,
                    "warehouse": pr.warehouse or "—",
                    "priceList": pr.selling_price_list or "Standard Selling",
                    "currency": pr.currency or currency,
                    "payments": ", ".join(pay_rows) if pay_rows else "Cash",
                    "active": not bool(pr.disabled),
                }
            )

    invoices = []
    if frappe.db.exists("DocType", "POS Invoice"):
        raw_invs = frappe.get_all(
            "POS Invoice",
            fields=["name", "customer", "customer_name", "posting_date", "posting_time", "status", "is_return", "grand_total", "docstatus"],
            order_by="creation desc",
            limit_page_length=100,
        )
        for inv in raw_invs:
            inv_items = frappe.get_all(
                "POS Invoice Item",
                filters={"parent": inv.name},
                fields=["item_code", "item_name", "qty", "rate"],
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
                        {"name": i.item_name or i.item_code, "item_code": i.item_code, "qty": abs(float(i.qty)), "price": float(i.rate)}
                        for i in inv_items
                    ],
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
                    "user": op.user,
                    "start": str(op.period_start_date)[:16] if op.period_start_date else "",
                    "amount": float(opening_amount),
                    "status": op.status or "Open",
                }
            )

    return {
        "user": {"name": full_name, "role": user_id, "initials": initials},
        "cashiers": cashiers,
        "company": company,
        "companies": companies,
        "customer_groups": customer_groups,
        "item_groups": item_groups,
        "tax_templates": tax_templates,
        "currencies": currencies,
        "currency": currency_symbol,
        "settings": saved_settings,
        "items": items,
        "customers": customers,
        "profiles": profiles,
        "invoices": invoices,
        "opening_entries": opening_entries,
    }


@frappe.whitelist()
def create_customer(name, phone="", group="Retail"):
    """Create a Customer in ERPNext."""
    cust_group = group if frappe.db.exists("Customer Group", group) else (
        frappe.db.get_value("Customer Group", {"is_group": 0}, "name") or "All Customer Groups"
    )
    territory = frappe.db.get_value("Territory", {"is_group": 0}, "name") or "All Territories"
    doc = frappe.get_doc(
        {
            "doctype": "Customer",
            "customer_name": name,
            "customer_type": "Individual",
            "customer_group": cust_group,
            "territory": territory,
            "mobile_no": phone,
        }
    )
    doc.insert(ignore_permissions=False)
    return {"name": doc.customer_name, "customer_id": doc.name, "phone": phone or "—", "group": cust_group}


@frappe.whitelist()
def create_item(name, item_code="", cat="General", price=0, stock=0, image=""):
    """Create an Item in ERPNext and optionally attach an uploaded image."""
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

    return {
        "item_code": doc.item_code,
        "name": doc.item_name,
        "cat": grp,
        "price": float(price or 0),
        "stock": float(stock or 0),
        "image": saved_image_url,
    }


@frappe.whitelist()
def create_pos_profile(name, warehouse="", price_list="Standard Selling", currency="INR", payments="Cash", active=1):
    """Create a POS Profile in ERPNext."""
    company = _get_default_company()
    wh = warehouse if frappe.db.exists("Warehouse", warehouse) else frappe.db.get_value(
        "Warehouse", {"company": company, "is_group": 0}, "name"
    )
    pl = price_list if frappe.db.exists("Price List", price_list) else (
        frappe.db.get_value("Price List", {"selling": 1, "enabled": 1}, "name") or "Standard Selling"
    )
    write_off_acct = frappe.db.get_value("Company", company, "write_off_account") or frappe.db.get_value(
        "Account", {"company": company, "is_group": 0, "root_type": "Expense"}, "name"
    )
    cost_center = frappe.db.get_value("Company", company, "cost_center") or frappe.db.get_value(
        "Cost Center", {"company": company, "is_group": 0}, "name"
    )
    pay_list = [p.strip() for p in str(payments).split(",") if p.strip() and frappe.db.exists("Mode of Payment", p.strip())]
    if not pay_list:
        pay_list = [frappe.db.get_value("Mode of Payment", {"enabled": 1}, "name") or "Cash"]

    doc = frappe.get_doc(
        {
            "doctype": "POS Profile",
            "__newname": name,
            "company": company,
            "warehouse": wh,
            "selling_price_list": pl,
            "currency": currency,
            "disabled": 0 if int(active) else 1,
            "write_off_account": write_off_acct,
            "write_off_cost_center": cost_center,
            "payments": [{"mode_of_payment": m, "default": 1 if idx == 0 else 0} for idx, m in enumerate(pay_list)],
        }
    )
    doc.insert(ignore_permissions=False)
    return {"name": doc.name, "warehouse": wh or "—", "priceList": pl, "currency": currency, "payments": ", ".join(pay_list), "active": bool(int(active))}


@frappe.whitelist()
def toggle_pos_profile(name, active):
    """Enable or disable a POS Profile in ERPNext."""
    frappe.db.set_value("POS Profile", name, "disabled", 0 if int(active) else 1)
    return {"status": "ok"}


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

    if pos_profile and frappe.db.count(
        "POS Opening Entry",
        {"pos_profile": pos_profile, "user": frappe.session.user, "status": "Open", "docstatus": 1},
    ) == 0:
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

    doc_dict = {
        "doctype": "POS Invoice",
        "customer": order.get("customer_id") or order.get("cust"),
        "company": company,
        "posting_date": order.get("date") or today(),
        "posting_time": nowtime(),
        "is_pos": 1,
        "items": [
            {
                "item_code": item.get("item_code") or item.get("name"),
                "qty": item.get("qty", 1),
                "rate": item.get("price", 0),
            }
            for item in order.get("items", [])
        ],
        "payments": [
            {
                "mode_of_payment": order.get("pay") or "Cash",
                "amount": order.get("total", 0),
            }
        ],
    }
    if pos_profile:
        doc_dict["pos_profile"] = pos_profile

    doc = frappe.get_doc(doc_dict)
    doc.set_missing_values()
    doc.insert(ignore_permissions=False)
    doc.submit()

    return {
        "status": "ok",
        "invoice": doc.name,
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
    dt = _resolve_invoice_doctype(invoice_id)
    doc = frappe.get_doc(dt, invoice_id)
    if doc.docstatus == 1:
        doc.cancel()
    return {"status": "ok", "invoice": doc.name}


@frappe.whitelist()
def create_return_invoice(invoice_id, reason=""):
    """Create and submit a Return / Credit Note POS/Sales Invoice in ERPNext."""
    dt = _resolve_invoice_doctype(invoice_id)
    if dt == "Sales Invoice":
        from erpnext.accounts.doctype.sales_invoice.sales_invoice import make_sales_return
    else:
        from erpnext.accounts.doctype.pos_invoice.pos_invoice import make_sales_return

    ret_doc = make_sales_return(invoice_id)
    if reason:
        ret_doc.remarks = reason
    ret_doc.insert(ignore_permissions=False)
    ret_doc.submit()
    return {"status": "ok", "return_invoice": ret_doc.name}


@frappe.whitelist()
def save_pos_settings(settings):
    """Persist VeloPOS settings and default company in Frappe."""
    if isinstance(settings, str):
        settings = json.loads(settings)
    frappe.db.set_default("velopos_settings", json.dumps(settings))
    if settings.get("company") and frappe.db.exists("Company", settings.get("company")):
        frappe.defaults.set_user_default("Company", settings.get("company"))
    return {"status": "ok"}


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
    from erpnext.accounts.doctype.pos_opening_entry.pos_opening_entry import make_closing_entry_from_opening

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
    return {"status": "ok", "closing_entry": closing_doc.name}
