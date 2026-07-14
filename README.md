# ShopBillingSystem

A simple shop billing system using Python and MongoDB.

## Features
- Create bills for customers with multiple items
- Automatically calculate line totals and grand total
- Store bills in MongoDB

## Install
```bash
python -m pip install -r requirements.txt
```

## Usage
```bash
python -m shop_billing_system \
  --customer "Alice" \
  --item "Apple:2:10" \
  --item "Bread:1:15.5"
```

MongoDB defaults:
- URI: `mongodb://localhost:27017/`
- Database: `shop_billing`
- Collection: `bills`

You can override these with:
- `--mongo-uri`
- `--db-name`
- `--collection`
