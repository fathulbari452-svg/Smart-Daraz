import csv
import re
from datetime import datetime
from statistics import median

# 1. Load Raw Dataset
with open('Daraz_Sales_Data.csv', mode='r', encoding='utf-8-sig') as f:
    reader = csv.DictReader(f)
    raw_rows = list(reader)

print("--- STARTING DATA CLEANING ---")
print(f"Initial Row Count: {len(raw_rows)}")

date_formats = [
    '%Y-%m-%d', '%d/%m/%Y', '%m-%d-%Y', '%Y/%m/%d',
    '%B %d, %Y', '%d %b %Y', '%m/%d/%Y', '%d-%m-%Y'
]

def parse_date(d_str):
    d_str = d_str.strip().strip('"')
    for fmt in date_formats:
        try:
            return datetime.strptime(d_str, fmt)
        except ValueError:
            continue
    return None

def clean_price(val):
    if not val:
        return None
    s = re.sub(r'[Rs,\s]', '', str(val), flags=re.IGNORECASE)
    try:
        return float(s)
    except ValueError:
        return None

cat_map = {
    'electronic': 'Electronics', 'electronics': 'Electronics',
    'cloths': 'Clothing', 'clothing': 'Clothing',
    'beauty': 'Beauty', 'beauty & care': 'Beauty',
    'grocery': 'Grocery', 'groceries': 'Grocery',
    'accesories': 'Accessories', 'accessories': 'Accessories'
}

city_map = {
    'karachi': 'Karachi', 'karachii': 'Karachi', 'khi': 'Karachi',
    'lahore': 'Lahore', 'lahor': 'Lahore', 'lhr': 'Lahore',
    'islamabad': 'Islamabad', 'islamabd': 'Islamabad', 'isb': 'Islamabad',
    'rawalpindi': 'Rawalpindi', 'rawalpndi': 'Rawalpindi', 'pindi': 'Rawalpindi',
    'faisalabad': 'Faisalabad', 'faislabad': 'Faisalabad',
    'multan': 'Multan', 'multaan': 'Multan'
}

branch_to_city = {
    'Karachi Clifton': 'Karachi', 'Lahore Gulberg': 'Lahore',
    'Islamabad F-7': 'Islamabad', 'Rawalpindi Saddar': 'Rawalpindi',
    'Faisalabad D-Ground': 'Faisalabad', 'Multan Cantt': 'Multan'
}

pay_map = {
    'cash': 'Cash', 'card': 'Card', 'credit card': 'Card', 'debit card': 'Card',
    'bank transfer': 'Bank Transfer', 'bank trf': 'Bank Transfer',
    'digital wallet': 'Digital Wallet', 'easypaisa': 'Digital Wallet', 'jazzcash': 'Digital Wallet'
}

status_map = {
    'completed': 'Completed', 'complete': 'Completed', 'delivered': 'Completed',
    'cancelled': 'Cancelled', 'canceled': 'Cancelled',
    'returned': 'Returned', 'return': 'Returned',
    'pending': 'Pending'
}

prod_costs, prod_cats, pair_stocks = {}, {}, {}

for r in raw_rows:
    pid = (r.get('Product ID') or '').strip()
    uc = clean_price(r.get('Unit Cost'))
    if pid and uc is not None:
        prod_costs.setdefault(pid, []).append(uc)
    cat = cat_map.get((r.get('Product Category') or '').strip().lower())
    if pid and cat:
        prod_cats[pid] = cat
    br = (r.get('Branch') or '').strip()
    st = (r.get('Available Stock') or '').strip()
    if pid and br and st.isdigit():
        pair_stocks.setdefault((pid, br), []).append(int(st))

prod_median_cost = {k: median(v) for k, v in prod_costs.items()}
pair_median_stock = {k: int(median(v)) for k, v in pair_stocks.items()}

seen_orders = set()
cleaned_rows = []
valid_qtys = []

for r in raw_rows:
    oid = (r.get('Order ID') or '').strip()
    if not oid or oid in seen_orders:
        continue
    dt = parse_date(r.get('Order Date') or '')
    if not dt:
        continue
    seen_orders.add(oid)

    pid = (r.get('Product ID') or '').strip()
    pname = (r.get('Product Name') or '').strip()
    pcat = cat_map.get((r.get('Product Category') or '').strip().lower()) or prod_cats.get(pid, 'General')
    branch = (r.get('Branch') or '').strip()
    city = city_map.get((r.get('City') or '').strip().lower()) or branch_to_city.get(branch, 'Unknown')

    try:
        qty = abs(int(float((r.get('Quantity Sold') or '0').strip())))
    except ValueError:
        qty = 0
    if qty == 0 or qty > 20:
        qty = None
    else:
        valid_qtys.append(qty)

    uc = clean_price(r.get('Unit Cost')) or prod_median_cost.get(pid, 0.0)
    sp = clean_price(r.get('Selling Price')) or 0.0

    try:
        disc = float((r.get('Discount Percentage') or '0').strip())
    except ValueError:
        disc = 0.0
    if disc < 0:
        disc = 0.0
    elif 0 < disc < 1:
        disc = round(disc * 100, 2)
    elif disc > 100:
        disc = round(disc / 10.0, 2)

    pay = pay_map.get((r.get('Payment Method') or '').strip().lower(), 'Cash')
    status = status_map.get((r.get('Order Status') or '').strip().lower(), 'Completed')
    cid = (r.get('Customer ID') or '').strip() or 'C-UNKNOWN'
    cname = ((r.get('Customer Name') or '').strip() or 'Walk-in Customer').title()
    sp_person = (r.get('Salesperson') or '').strip() or 'Unassigned'

    st_raw = (r.get('Available Stock') or '').strip()
    stock = int(st_raw) if st_raw.isdigit() else pair_median_stock.get((pid, branch), 0)
    rl_raw = (r.get('Reorder Level') or '').strip()
    reorder = int(rl_raw) if rl_raw.isdigit() else 15

    cleaned_rows.append({
        'Order ID': oid, 'Order Date': dt.strftime('%Y-%m-%d'),
        'Customer ID': cid, 'Customer Name': cname,
        'Product ID': pid, 'Product Name': pname, 'Product Category': pcat,
        'Branch': branch, 'City': city, 'Quantity Sold': qty,
        'Unit Cost': uc, 'Selling Price': sp, 'Discount Percentage': disc,
        'Payment Method': pay, 'Order Status': status, 'Salesperson': sp_person,
        'Available Stock': stock, 'Reorder Level': reorder, '_dt': dt
    })

med_qty = int(median(valid_qtys)) if valid_qtys else 2
inventory_map = {}

for row in cleaned_rows:
    if row['Quantity Sold'] is None:
        row['Quantity Sold'] = med_qty
    q = row['Quantity Sold']
    sp = row['Selling Price']
    uc = row['Unit Cost']
    disc = row['Discount Percentage']

    gross_sales = round(q * sp, 2)
    disc_amt = round(gross_sales * (disc / 100.0), 2)
    net_rev = round(gross_sales - disc_amt, 2)
    tot_cost = round(q * uc, 2)
    gross_profit = round(net_rev - tot_cost, 2)
    margin = round((gross_profit / net_rev) * 100, 2) if net_rev > 0 else 0.0

    dt = row.pop('_dt')
    row['Gross Sales'] = gross_sales
    row['Discount Amount'] = disc_amt
    row['Net Revenue'] = net_rev
    row['Total Cost'] = tot_cost
    row['Gross Profit'] = gross_profit
    row['Profit Margin'] = margin
    row['Order Month'] = dt.strftime('%b %Y')
    row['Order Year'] = dt.year
    row['Order Quarter'] = f"Q{(dt.month - 1) // 3 + 1}"

    key = (row['Product ID'], row['Product Name'], row['Product Category'], row['Branch'], row['City'])
    st = row['Available Stock']
    rl = row['Reorder Level']
    inv_val = round(st * uc, 2)
    st_status = 'Out of Stock' if st == 0 else ('Low Stock' if st <= rl else 'In Stock')
    inventory_map[key] = {
        'Product ID': row['Product ID'], 'Product Name': row['Product Name'],
        'Product Category': row['Product Category'], 'Branch': row['Branch'],
        'City': row['City'], 'Unit Cost': uc, 'Selling Price': sp,
        'Available Stock': st, 'Reorder Level': rl,
        'Inventory Value': inv_val, 'Stock Status': st_status
    }

with open('cleaned_sales_data.csv', mode='w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=list(cleaned_rows[0].keys()))
    writer.writeheader()
    writer.writerows(cleaned_rows)

inv_rows = list(inventory_map.values())
with open('inventory_summary.csv', mode='w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=list(inv_rows[0].keys()))
    writer.writeheader()
    writer.writerows(inv_rows)

print(f"Duplicates Removed: {len(raw_rows) - len(cleaned_rows)} rows")
print(f"Final Cleaned Sales Rows: {len(cleaned_rows)}")
print(f"Unique Inventory Pairs (Product + Branch): {len(inv_rows)}")
print("SUCCESS! Files Saved: 'cleaned_sales_data.csv' & 'inventory_summary.csv'")
