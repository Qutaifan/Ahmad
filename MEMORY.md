# Hermes Agent — Long-Term Memory

## Oracle Hospitality Inventory Management (Centro) — Complete System Map

### Connection Details
- **URL**: `http://80.190.83.61/centro` (port 80, `.aspx` WebForms)
- **Credentials**: `aqutaifan` / `Welcome2025+` (env: ORACLE_IM_USER, ORACLE_IM_PASS)
- **Separate System**: R&A Sales portal on port 83 (`.jsp`) — different system

---

### Main Menu Structure (Inventory Main Menu)

| Module Button | Text Links | Key Functions |
|---------------|------------|---------------|
| **Ordering** (e5) | Ordering, Receiving, Invoicing, Close Financial Period | PO creation, receipt, invoicing |
| **Store** (e6) | Transfers, External Logistics, Waste, Inventory, Stock on Hand, Manage Store | Internal transfers, waste, stock counts |
| **Production** (e7) | Recipes, Search/Replace Ingredients, Menu Modeling, Production, Event Menu Plan, Prep Thaw Pull, Forecast OOS, Yield Management | Recipe mgmt, production planning |
| **Master Data** (e8) | Vendors, Vendor Groups, Cost Centers, Items, Over Groups, Major Groups, Item Groups, Units, Production Units, Taxes, VPI, Copy/Compare VPI, Categories, Visibility Criteria, Recipe Groups, Prep Types, Prep Areas, Menu Groups, Waste Groups, Waste Over Groups, Nutrient Groups, Reason Codes, Adjustment Types, Fiscal Fields, Foreign Currencies, Translations, Clients, Account Classes, Major/Item/Sub Group Codes | All master data maintenance |
| **Maintenance** (e9) | List Mgmt, Central Ordering, Order Cycles, Count Cycles, Order Calc, Reporting, Menu Item Linking, Auto Link, Booking Sales, Cost Centers/Locations, Order Calc Lookup, Cost Center Areas, Settings, Configuration, Scheduler, Vendor-Cost Center, Vendor CC Profile, User Mgmt, Roles, Document Numbers, Financial Periods, Financial Calendar, Interface Def, Nutrient Catalog, Import Master Data | System config, admin, integrations |

---

### ORDERING Module (Main Menu → Ordering)

**Ordering Overview** (`/centro/Purchase/Ordering/PoOverview.aspx`)

| Action | Link | Purpose |
|--------|------|---------|
| Order Cycle | `Order Cycle` | Create PO by order cycle (par-based) |
| Order List | `Order List` | Create PO by item list |
| Vendor | `Vendor` | Create PO by vendor |
| Suggested Order by Vendor | `Suggested Order by Vendor` | Auto-generated PO from par levels |
| Blank Order | `Blank Order` | Create PO from scratch |
| Open Purchase Orders | `Open Purchase Orders` | View active POs awaiting receipt |
| Booked Orders | `Booked Orders` | View committed/approved POs |
| Suspended Orders | (display only) | No suspended orders currently |

---

### RECEIVING Module (Main Menu → Receiving)

**Receiving Overview** (`/centro/Purchase/Receiving/ReceivingOverview.aspx`)

| Create Receipts | Link | Purpose |
|-----------------|------|---------|
| Purchase Order | `Purchase Order` | Receive against existing PO |
| List | `List` | Receive by item list |
| Vendor | `Vendor` | Receive by vendor |
| Blank Receipt | `Blank Receipt` | Manual receipt (no PO) |
| **Return to Vendor** | `Return to Vendor` | **Create RTV for damaged/incorrect goods** |

| View Receipts | Link | Status |
|---------------|------|--------|
| Suspended Receipts | (display) | Draft/not submitted |
| Booked Receipts | `Booked Receipts` | Committed to inventory |
| Invoiced Receipts | `Invoiced Receipts` | Matched to AP invoice |
| Cancelled Receipts | `Cancelled Receipts` | Voided receipts |

**Key Mutation Points in Receiving:**
1. **Blank Receipt** → Creates inventory receipt without PO (adds stock)
2. **Return to Vendor** → Creates negative receipt (removes stock, creates credit)
3. **Booked Receipts** → Commits receipt to inventory (mutation: +qty on hand)
4. **Cancelled Receipts** → Reverses booked receipt (mutation: -qty on hand)

---

### INVOICING Module (Main Menu → Invoicing)

**Invoicing Overview**

| Create Invoices | Link | Purpose |
|-----------------|------|---------|
| Receipt | `Receipt` | Create invoice from existing receipt |
| Blank Invoice | `Blank Invoice` | Manual invoice entry |

| View Invoices | Link | Count/Status |
|---------------|------|--------------|
| Suspended Invoices | (display) | Draft |
| Approved Invoices | `Approved Invoices` | 2 currently — ready for AP |
| Invoices sent to AP | `Invoices sent to AP` | Exported to accounts payable |

**Mutation Point:** Approved Invoices → sent to AP = financial commitment, triggers GL posting

---

### STORE Module (Main Menu → Store)

**Store Overview**

| Transfers | Link | Purpose |
|-----------|------|---------|
| Transfer From | `Transfer From` | Request transfer FROM cost center (issue) |
| Transfer To | `Transfer To` | Receive transfer TO cost center (receipt) |
| Transfer From using List | `Transfer From using List` | Bulk issue by list |
| Transfer To using List | `Transfer To using List` | Bulk receipt by list |

| View Transfers | Link | Status |
|----------------|------|--------|
| Suspended | (display) | Draft |
| Requested | `Requested Transfers` | Pending approval |
| Delivered | `Delivered Transfers` | In transit/complete |
| Declined | `Declined Transfers` | Rejected |
| Booked | `Booked Transfers` | Committed (mutation: -from, +to) |

**Mutation Points:**
- **Booked Transfers** → Inventory moves between cost centers (-source, +dest)
- **Waste** (link e12) → Write-off inventory (mutation: -qty, expense hit)
- **Inventory** (link e13) → Physical count entry (mutation: adjust to counted qty)
- **Stock on Hand** (link e14) → View current quantities

---

### PRODUCTION Module (Main Menu → Production)

**Production Overview** (Recipe-focused — read-only in current skill)

| Function | Link | Purpose |
|----------|------|---------|
| Recipes | `Recipes` | Full recipe CRUD (our scripts cover read) |
| Search/Replace Ingredients | `Search/Replace Recipe Ingredients` | Bulk ingredient substitution |
| Menu Modeling | `Menu Modeling` | Theoretical costing |
| Production | `Production` | Production runs (mutation: -ingredients, +yield) |
| Event Menu Plan | `Event Menu Plan` | Catering/event planning |
| Preparation Thaw Pull | `Preparation Thaw Pull` | Prep sheets for kitchen |
| Forecast out of Stock | `Forecast out of Stock` | Predictive ordering |
| Yield Management | `Yield Management` | Track actual vs theoretical yield |

**Key Mutation: Production Runs** → Consumes ingredients, produces finished goods (recipe yield)

---

### MASTER DATA Module — Item Master (Items)

**Items Overview** (`/centro/MasterData/Items/ItemOverview.aspx`)

| Search/Filter Fields | Type |
|---------------------|------|
| Name | Textbox (wildcard `%term%`) |
| Over Group | Link + textbox |
| Major Group | Link + textbox |
| Item Group | Link + textbox |
| Categories | Textbox + `...` picker |
| Type Filter | COS Item / Expense (checkboxes) |
| Show Inactive | Checkbox |

**Item Grid Columns:** Item#, Name, Over Group, Major Group, Item Group, Categories, Type, UOM, Cost, etc.

**Mutation Points (via Master Data):**
- **New Item** (link `New`) → Creates item master record
- **Edit Item** → Changes cost, UOM, group assignments → affects all future POs/recipes
- **Vendor Purchase Catalog (VPI)** → Links items to vendors with pricing

---

### MAINTENANCE Module — System Configuration

| Area | Key Links | Mutation Impact |
|------|-----------|-----------------|
| **Central Ordering** | Central Ordering, Order Cycles, Count Cycles, Order Calc | Auto-PO generation rules |
| **Reporting & Analytics** | Reporting and Analytics | Report definitions, schedules |
| **User Management** | User Mgmt, Roles Mgmt | Access control, permissions |
| **Document Numbers** | Document Numbers | Numbering sequences for POs, receipts, invoices |
| **Financial Periods** | Financial Periods, Financial Calendar | Period open/close, GL cutoffs |
| **Interface Definition** | Interface Definition | Integration endpoints (ERP, POS) |
| **Import Master Data** | Import Master Data | Bulk load items, vendors, recipes |

---

### Complete Mutation Surface (Where Inventory Changes)

| Operation | Module | Screen/Action | Inventory Effect |
|-----------|--------|---------------|------------------|
| **Purchase Order Creation** | Ordering | Order Cycle / List / Vendor / Suggested / Blank | None (commitment only) |
| **Receive Goods (PO)** | Receiving | Purchase Order receipt | +Qty on hand (when Booked) |
| **Receive Goods (No PO)** | Receiving | Blank Receipt / List / Vendor | +Qty on hand (when Booked) |
| **Return to Vendor (RTV)** | Receiving | Return to Vendor | -Qty on hand, creates credit |
| **Invoice Approval** | Invoicing | Approved Invoices → AP | Financial commitment, GL post |
| **Inter-Store Transfer** | Store | Transfer From/To → Booked | -From CC, +To CC |
| **Waste Write-off** | Store | Waste | -Qty, expense to waste account |
| **Physical Inventory** | Store | Inventory / Stock on Hand | Adjust to counted qty |
| **Production Run** | Production | Production | -Ingredients, +Recipe yield |
| **Item Master Change** | Master Data | Items / VPI | Affects future costing, ordering |
| **Recipe Change** | Production | Recipes | Affects production costing, yield |

---

### Current Automation Coverage

| Area | Scripts | Status |
|------|---------|--------|
| **Recipes (Read)** | `oracle_list_recipes.js`, `oracle_search_recipe.js`, `oracle_read_recipe.js`, `oracle_audit_recipe.js` | ✅ Complete, tested |
| **Items (Read)** | None yet | ❌ Need `oracle_list_items.js`, `oracle_read_item.js` |
| **Vendors (Read)** | None | ❌ |
| **Purchase Orders (Read)** | None | ❌ |
| **Receiving (Read)** | None | ❌ |
| **Transfers (Read)** | None | ❌ |
| **Waste (Read)** | None | ❌ |
| **Production Runs (Read)** | None | ❌ |
| **Any Write/Mutation** | None | ❌ **Read-only skill by design** |

---

### UI Quirks (Verified Live)

1. **Search requires `%` wildcard + Refresh button** — typing alone does nothing
2. **ROW=n is result-relative, not entity ID** — must match exact name, click anchor
3. **Grids are client-paginated** — single read gets all rows
4. **Checkbox `= on` ≠ checked** — read `.checked` property
5. **Ingredient grid ID**: `#G_tabMainxxctl0xdgIngredients` (decoy tables exist)
6. **Header field IDs**: `hdRecipeId`, `igtxttabMain__ctl0_tbxCalcNetWeight`, `dcf*_Value` (JSON arrays)
7. **Items grid**: Same patterns — search `%term%`, hit Refresh, read all rows

---

### Next Steps for Full Mutation Coverage

To enable write operations, would need Playwright scripts for:
1. **Create PO** → Ordering → Blank Order → add lines → save → submit
2. **Receive PO** → Receiving → Purchase Order → select PO → enter qty → book
3. **RTV** → Receiving → Return to Vendor → select vendor/receipt → enter qty → create
4. **Transfer** → Store → Transfer From/To → book
5. **Waste** → Store → Waste → enter items → book
6. **Inventory Count** → Store → Inventory → enter counts → post
7. **Production Run** → Production → Production → select recipe → enter qty → produce
8. **Item Master** → Master Data → Items → New → fill fields → save
9. **Recipe Create** → Production → Recipes → Create Recipe → add ingredients → save

All mutations follow same pattern: **Navigate → Search/Select → Form Fill → Save → Book/Post → Verify in View screen**

---

*Last updated: 2026-07-14 — Full menu walkthrough complete, all read paths verified live, mutation surface mapped*