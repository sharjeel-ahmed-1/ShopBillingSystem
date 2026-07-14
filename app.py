from flask import Flask, render_template, request, redirect, url_for, session
from pymongo import MongoClient
import certifi
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'supersecretkey123'

# MongoDB Connection
uri = "mongodb+srv://sharjeelahmed121234_db_user:LYOM3uG7sOYZaUxe@cluster0.bcsfrua.mongodb.net/?retryWrites=true&w=majority"
client = MongoClient(uri, tlsCAFile=certifi.where())
db = client['ShopDatabase']
inv_col = db['Inventory']
sales_col = db['SalesRecord']

@app.route('/')
def home():
    if 'cart' not in session: session['cart'] = []
    return render_template('billing.html', cart=session.get('cart', []))

@app.route('/add-to-cart', methods=['POST'])
def add_to_cart():
    session['cart'].append({
        'name': request.form.get('name'), 
        'qty': int(request.form.get('qty')), 
        'sell_price': float(request.form.get('sell_price'))
    })
    session.modified = True
    return redirect(url_for('home'))

@app.route('/finalize-bill')
def finalize():
    cart = session.get('cart', [])
    if not cart:
        return "Cart is empty! <a href='/'>Go Back</a>"
        
    total_bill = 0
    total_profit = 0
    
    for i in cart:
        item = inv_col.find_one({"name": i['name']})
        cost = item.get('cost', 0) if item else 0
        total_bill += (i['sell_price'] * i['qty'])
        total_profit += ((i['sell_price'] - cost) * i['qty'])
        
        if item:
            inv_col.update_one({"name": i['name']}, {"$inc": {"stock": -i['qty'], "sold": i['qty']}})
    
    sales_col.insert_one({"total": total_bill, "profit": total_profit, "items": cart, "date": datetime.now()})
    session['cart'] = []
    return f"<h3>Bill Finalized! Total: {total_bill}</h3><a href='/'>New Sale</a>"

@app.route('/inventory')
def inventory():
    return render_template('inventory.html', inv=list(inv_col.find()))

@app.route('/delete-item/<name>')
def delete_item(name):
    inv_col.delete_one({"name": name})
    return redirect(url_for('inventory'))

@app.route('/add-stock', methods=['POST'])
def add_stock():
    inv_col.update_one(
        {"name": request.form.get('name')}, 
        {"$set": {"cost": float(request.form.get('cost'))}, "$inc": {"stock": int(request.form.get('qty'))}}, 
        upsert=True
    )
    return redirect(url_for('inventory'))

@app.route('/history')
def history():
    return render_template('history.html', sales=list(sales_col.find().sort("date", -1)))

@app.route('/dashboard')
def dashboard():
    sales = list(sales_col.find())
    total_profit = sum(s.get('profit', 0) for s in sales)
    return render_template('dashboard.html', total_profit=total_profit)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)