export function printReceipt(order, settings = {}, cashierName = 'Cashier') {
  const c = settings.currency || '₹'
  const taxRate = Number(settings.taxRate || 0)
  const company = settings.company || 'VeloPOS'

  const items = order.items || []
  const sub = items.reduce(
    (s, i) => s + Number(i.price || 0) * (1 - Number(i.discountPct || 0) / 100) * Number(i.qty || 1),
    0
  )
  const orderDisc = (sub * Number(order.discountPct || 0)) / 100
  const promoAmt = Number(order.promoDiscount || 0)
  const couponAmt = Number(order.couponDiscount || 0)
  const taxable = Math.max(0, sub - orderDisc - promoAmt - couponAmt)
  const tax = (taxable * taxRate) / 100
  const loyaltyAmt = Number(order.loyalty_amount || 0)
  const giftCardAmt = Number(order.giftCardAmount || 0)
  const walletAmt = Number(order.walletAmount || 0)
  const rawNet = Math.max(0, taxable + tax - loyaltyAmt - giftCardAmt - walletAmt)
  const total = order.total !== undefined ? Number(order.total) : settings.rounding ? Math.round(rawNet) : rawNet
  const roundingAdj = Number((total - rawNet).toFixed(2))

  const rowsHtml = items
    .map((i) => {
      const unit = Number(i.price || 0) * (1 - Number(i.discountPct || 0) / 100)
      const lineTotal = unit * Number(i.qty || 1)
      return `
        <tr>
          <td>
            <div style="font-weight:600">${escapeHtml(i.name || i.item_code)}</div>
            <div style="font-size:10px;color:#555">${c}${unit.toFixed(2)} × ${i.qty}${i.discountPct ? ` (-${i.discountPct}%)` : ''}</div>
          </td>
          <td style="text-align:right;font-weight:600;vertical-align:top">${c}${lineTotal.toFixed(2)}</td>
        </tr>`
    })
    .join('')

  const payRows = Array.isArray(order.payments) && order.payments.length
    ? order.payments
        .map((p) => `<div class="row"><span>Paid (${escapeHtml(p.mode_of_payment)})</span><span>${c}${Number(p.amount || 0).toFixed(2)}</span></div>`)
        .join('')
    : `<div class="row"><span>Payment (${escapeHtml(order.pay || 'Cash')})</span><span>${c}${total.toFixed(2)}</span></div>`

  const html = `<!doctype html>
<html>
<head>
  <meta charset="utf-8" />
  <title>Receipt ${escapeHtml(order.id || '')}</title>
  <style>
    @page { margin: 6mm; }
    body { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; width: 290px; margin: 0 auto; color: #111; font-size: 12px; }
    h2 { margin: 0 0 2px; font-size: 16px; text-align: center; }
    .sub { text-align: center; font-size: 11px; color: #555; margin-bottom: 10px; }
    .hr { border-top: 1px dashed #999; margin: 8px 0; }
    .row { display: flex; justify-content: space-between; margin: 3px 0; }
    table { width: 100%; border-collapse: collapse; }
    td { padding: 4px 0; }
    .tot { font-size: 14px; font-weight: 700; }
    .foot { text-align: center; margin-top: 12px; font-size: 11px; color: #555; }
  </style>
</head>
<body>
  <h2>${escapeHtml(company)}</h2>
  <div class="sub">POS Tax Invoice</div>
  <div class="hr"></div>
  <div class="row"><span>Invoice:</span><span><b>${escapeHtml(order.id || 'DRAFT')}</b></span></div>
  <div class="row"><span>Date:</span><span>${escapeHtml(order.date || '')} ${escapeHtml(order.time || '')}</span></div>
  <div class="row"><span>Customer:</span><span>${escapeHtml(order.cust || 'Walk-in')}</span></div>
  <div class="row"><span>Cashier:</span><span>${escapeHtml(cashierName)}</span></div>
  <div class="hr"></div>
  <table><tbody>${rowsHtml}</tbody></table>
  <div class="hr"></div>
  <div class="row"><span>Subtotal</span><span>${c}${sub.toFixed(2)}</span></div>
  ${orderDisc > 0 ? `<div class="row"><span>Discount (${order.discountPct}%)</span><span>-${c}${orderDisc.toFixed(2)}</span></div>` : ''}
  ${promoAmt > 0 ? `<div class="row"><span>Combo / Auto-Promo</span><span>-${c}${promoAmt.toFixed(2)}</span></div>` : ''}
  ${couponAmt > 0 ? `<div class="row"><span>Coupon${order.couponCode ? ` (${escapeHtml(order.couponCode)})` : ''}</span><span>-${c}${couponAmt.toFixed(2)}</span></div>` : ''}
  <div class="row"><span>Tax (${taxRate}%)</span><span>${c}${tax.toFixed(2)}</span></div>
  ${loyaltyAmt > 0 ? `<div class="row"><span>Loyalty (${order.loyalty_points} pts)</span><span>-${c}${loyaltyAmt.toFixed(2)}</span></div>` : ''}
  ${giftCardAmt > 0 ? `<div class="row"><span>Gift Card${order.giftCardCode ? ` (${escapeHtml(order.giftCardCode)})` : ''}</span><span>-${c}${giftCardAmt.toFixed(2)}</span></div>` : ''}
  ${walletAmt > 0 ? `<div class="row"><span>Store Wallet</span><span>-${c}${walletAmt.toFixed(2)}</span></div>` : ''}
  ${Math.abs(roundingAdj) >= 0.01 ? `<div class="row"><span>Rounding</span><span>${roundingAdj > 0 ? '+' : '-'}${c}${Math.abs(roundingAdj).toFixed(2)}</span></div>` : ''}
  <div class="row tot"><span>Total</span><span>${c}${total.toFixed(2)}</span></div>
  <div class="hr"></div>
  ${payRows}
  <div class="foot">Thank you for shopping with us!</div>
</body>
</html>`

  const win = window.open('', '_blank', 'width=360,height=640')
  if (!win) return false
  win.document.open()
  win.document.write(html)
  win.document.close()
  win.focus()
  win.print()
  return true
}

function escapeHtml(str) {
  return String(str ?? '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
}
