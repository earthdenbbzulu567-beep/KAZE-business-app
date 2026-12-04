"""
KAZE schema migrations (Phase 7)
================================
Ordered, versioned schema setup. Baseline is the historical init_db SQL
(CREATE/ALTER IF NOT EXISTS). Future schema changes should be added as
new apply_vN functions and registered in MIGRATIONS.

The meta table kaze_schema_meta records the highest applied version so
boot can skip work that is already done on healthy databases.
"""

from __future__ import annotations

import logging

logger = logging.getLogger("kaze.migrations")

# Target version after all migrations in this file have run.
TARGET_VERSION = 1


def _ensure_meta(cur):
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS kaze_schema_meta (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            version INTEGER NOT NULL DEFAULT 0,
            updated_at TEXT DEFAULT ''
        )
        """
    )
    cur.execute("SELECT version FROM kaze_schema_meta WHERE id = 1")
    row = cur.fetchone()
    if not row:
        cur.execute(
            "INSERT INTO kaze_schema_meta (id, version, updated_at) VALUES (1, 0, '')"
        )
        return 0
    try:
        return int(row["version"] if isinstance(row, dict) else row[0])
    except Exception:
        return 0


def _set_version(cur, version: int):
    from datetime import datetime

    cur.execute(
        "UPDATE kaze_schema_meta SET version=%s, updated_at=%s WHERE id=1",
        (version, datetime.now().strftime("%Y-%m-%d %H:%M:%S")),
    )


def apply_v1_baseline(cur):
    """Historical schema: tables + ALTERs (idempotent IF NOT EXISTS)."""
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    ''')
    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS role TEXT DEFAULT 'owner'")
    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS owner_id INTEGER REFERENCES users(id)")
    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS terms_accepted INTEGER DEFAULT 0")
    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS terms_version TEXT DEFAULT ''")
    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS terms_accepted_at TEXT DEFAULT ''")
    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS oauth_provider TEXT DEFAULT ''")
    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS oauth_id TEXT DEFAULT ''")
    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS totp_secret TEXT DEFAULT ''")
    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS totp_enabled INTEGER DEFAULT 0")
    cur.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS totp_backup TEXT DEFAULT ''")
    cur.execute('''
        CREATE TABLE IF NOT EXISTS income (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            source TEXT NOT NULL,
            amount REAL NOT NULL,
            date TEXT NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS expenses (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            name TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS documents (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            doc_type TEXT NOT NULL,
            title TEXT NOT NULL,
            client TEXT NOT NULL,
            amount REAL,
            date TEXT NOT NULL,
            notes TEXT
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS cash_books (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            entry_type TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT NOT NULL,
            amount REAL NOT NULL,
            date TEXT NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS stock (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            product_name TEXT NOT NULL,
            quantity REAL NOT NULL,
            cost_price REAL NOT NULL,
            selling_price REAL NOT NULL,
            unit TEXT
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS customers (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            name TEXT NOT NULL,
            email TEXT,
            phone TEXT,
            address TEXT,
            notes TEXT
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            stock_id INTEGER NOT NULL REFERENCES stock(id),
            quantity_sold REAL NOT NULL,
            selling_price_at_time REAL NOT NULL,
            total_amount REAL NOT NULL,
            profit REAL NOT NULL,
            sale_date TEXT NOT NULL,
            customer_name TEXT,
            customer_email TEXT,
            customer_id INTEGER REFERENCES customers(id)
        )
    ''')
    cur.execute("ALTER TABLE sales ADD COLUMN IF NOT EXISTS customer_id INTEGER REFERENCES customers(id)")
    cur.execute('''
        CREATE TABLE IF NOT EXISTS settings (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL UNIQUE REFERENCES users(id),
            low_stock_threshold REAL DEFAULT 10,
            email_notifications INTEGER DEFAULT 1,
            notify_email TEXT,
            theme TEXT DEFAULT 'dark',
            font_family TEXT DEFAULT 'Inter',
            font_size TEXT DEFAULT 'medium',
            default_chart_type TEXT DEFAULT 'line',
            animations_enabled INTEGER DEFAULT 1,
            show_low_stock_widget INTEGER DEFAULT 1,
            show_sales_trend INTEGER DEFAULT 1,
            about_text TEXT DEFAULT '',
            currency_code TEXT DEFAULT 'USD',
            currency_symbol TEXT DEFAULT '$',
            tax_rate REAL DEFAULT 0,
            business_name TEXT DEFAULT '',
            monthly_revenue_goal REAL DEFAULT 0,
            tutorial_completed INTEGER DEFAULT 0
        )
    ''')
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS currency_code TEXT DEFAULT 'USD'")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS currency_symbol TEXT DEFAULT '$'")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS tax_rate REAL DEFAULT 0")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS business_name TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS monthly_revenue_goal REAL DEFAULT 0")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS tutorial_completed INTEGER DEFAULT 0")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS accent_color TEXT DEFAULT '#2ecc71'")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS density TEXT DEFAULT 'comfortable'")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS items_per_page INTEGER DEFAULT 25")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS date_format TEXT DEFAULT 'YYYY-MM-DD'")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS show_clock INTEGER DEFAULT 1")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS rounded_ui INTEGER DEFAULT 1")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS high_contrast INTEGER DEFAULT 0")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS invoice_prefix TEXT DEFAULT 'INV'")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS business_phone TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS business_address TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS fiscal_year_start INTEGER DEFAULT 1")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS number_decimals INTEGER DEFAULT 2")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS sidebar_collapsed INTEGER DEFAULT 0")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS app_mode TEXT DEFAULT 'full'")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS enabled_modules TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS ui_device TEXT DEFAULT 'auto'")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS stripe_secret_key TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS stripe_publishable_key TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS stripe_webhook_secret TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS plan_tier TEXT DEFAULT 'ceo'")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS plan_paid_rank INTEGER DEFAULT 0")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS plan_started_at TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS plan_expires_at TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS grace_expires_at TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS stripe_subscription_id TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS stripe_customer_id TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS subscription_status TEXT DEFAULT 'none'")
    # One-time migration: grandfathered users keep their highest paid tier forever.
    cur.execute('''
        UPDATE settings
        SET plan_paid_rank = CASE plan_tier
            WHEN 'founder' THEN 4
            WHEN 'ceo' THEN 3
            WHEN 'businessman_pro' THEN 3
            WHEN 'businessman' THEN 2
            WHEN 'entrepreneur_plus' THEN 2
            WHEN 'entrepreneur' THEN 1
            WHEN 'new_user_plus' THEN 1
            ELSE 0
        END
        WHERE plan_paid_rank = 0
          AND plan_tier IS NOT NULL
          AND plan_tier != ''
          AND plan_tier != 'new_user'
    ''')
    # Collapse legacy tier names into the new 5-tier set.
    cur.execute('''
        UPDATE settings
        SET plan_tier = CASE plan_tier
            WHEN 'new_user_plus' THEN 'entrepreneur'
            WHEN 'entrepreneur_plus' THEN 'businessman'
            WHEN 'businessman_pro' THEN 'ceo'
            ELSE plan_tier
        END
        WHERE plan_tier IN ('new_user_plus', 'entrepreneur_plus', 'businessman_pro')
    ''')
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS package_prices TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS flutterwave_public_key TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS flutterwave_secret_key TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS flutterwave_webhook_hash TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS paypal_client_id TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS paypal_secret TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS paypal_mode TEXT DEFAULT 'sandbox'")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS bank_name TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS bank_account_name TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS bank_account_number TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS bank_branch TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS alpha_vantage_key TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS trial_started INTEGER DEFAULT 0")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS trial_ends TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS trial_days INTEGER DEFAULT 0")

    cur.execute('''
        CREATE TABLE IF NOT EXISTS stripe_payments (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            kind TEXT NOT NULL,
            record_id INTEGER DEFAULT 0,
            amount REAL NOT NULL DEFAULT 0,
            currency TEXT DEFAULT 'USD',
            status TEXT NOT NULL DEFAULT 'pending',
            checkout_id TEXT DEFAULT '',
            payment_intent TEXT DEFAULT '',
            title TEXT DEFAULT '',
            created_date TEXT NOT NULL,
            paid_date TEXT DEFAULT ''
        )
    ''')

    cur.execute("ALTER TABLE stripe_payments ADD COLUMN IF NOT EXISTS provider TEXT DEFAULT 'stripe'")
    cur.execute('CREATE INDEX IF NOT EXISTS idx_stripe_user ON stripe_payments (user_id)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_stripe_checkout ON stripe_payments (checkout_id)')

    # User activity log (for tracking logins)
    cur.execute('''
        CREATE TABLE IF NOT EXISTS user_activity (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            username TEXT NOT NULL,
            login_time TEXT NOT NULL,
            ip_address TEXT
        )
    ''')
    # SWOT
    cur.execute('''
        CREATE TABLE IF NOT EXISTS swot_analyses (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            title TEXT NOT NULL,
            strengths TEXT,
            weaknesses TEXT,
            opportunities TEXT,
            threats TEXT,
            created_date TEXT NOT NULL
        )
    ''')
    # Business plan
    cur.execute('''
        CREATE TABLE IF NOT EXISTS business_plans (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL UNIQUE REFERENCES users(id),
            business_name TEXT DEFAULT '',
            mission TEXT DEFAULT '',
            products_services TEXT DEFAULT '',
            target_market TEXT DEFAULT '',
            marketing_strategy TEXT DEFAULT '',
            operations_plan TEXT DEFAULT '',
            financial_plan TEXT DEFAULT '',
            goals TEXT DEFAULT '',
            updated_date TEXT
        )
    ''')
    # Recurring
    cur.execute('''
        CREATE TABLE IF NOT EXISTS recurring_items (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            item_type TEXT NOT NULL,
            name TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT DEFAULT '',
            client TEXT DEFAULT '',
            frequency TEXT NOT NULL DEFAULT 'monthly',
            next_run_date TEXT NOT NULL,
            active INTEGER DEFAULT 1,
            created_date TEXT NOT NULL
        )
    ''')
    # Suppliers
    cur.execute('''
        CREATE TABLE IF NOT EXISTS suppliers (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            name TEXT NOT NULL,
            email TEXT DEFAULT '',
            phone TEXT DEFAULT '',
            address TEXT DEFAULT '',
            notes TEXT DEFAULT ''
        )
    ''')
    # Purchase orders
    cur.execute('''
        CREATE TABLE IF NOT EXISTS purchase_orders (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            supplier_id INTEGER REFERENCES suppliers(id),
            item_description TEXT NOT NULL,
            quantity REAL NOT NULL,
            unit_cost REAL NOT NULL,
            total_cost REAL NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending',
            order_date TEXT NOT NULL,
            expected_date TEXT DEFAULT '',
            stock_id INTEGER REFERENCES stock(id)
        )
    ''')
    # Budgets
    cur.execute('''
        CREATE TABLE IF NOT EXISTS budgets (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            category TEXT NOT NULL,
            monthly_limit REAL NOT NULL,
            created_date TEXT NOT NULL,
            UNIQUE(user_id, category)
        )
    ''')
    # Notifications
    cur.execute('''
        CREATE TABLE IF NOT EXISTS notifications (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            message TEXT NOT NULL,
            category TEXT DEFAULT 'info',
            is_read INTEGER DEFAULT 0,
            created_date TEXT NOT NULL
        )
    ''')
    # ─── NEW: Activities table ───
    cur.execute('''
        CREATE TABLE IF NOT EXISTS activities (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            username TEXT NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            title TEXT NOT NULL,
            notes TEXT DEFAULT '',
            priority TEXT NOT NULL DEFAULT 'medium',
            due_date TEXT DEFAULT '',
            done INTEGER DEFAULT 0,
            created_date TEXT NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS notes (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            title TEXT NOT NULL,
            body TEXT DEFAULT '',
            created_date TEXT NOT NULL,
            updated_date TEXT NOT NULL
        )
    ''')

    cur.execute('''
        CREATE TABLE IF NOT EXISTS bookkeeping_docs (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            kind TEXT NOT NULL,
            title TEXT NOT NULL,
            party TEXT DEFAULT '',
            reference TEXT DEFAULT '',
            doc_date TEXT NOT NULL,
            amount REAL DEFAULT 0,
            status TEXT DEFAULT 'draft',
            notes TEXT DEFAULT '',
            line_items TEXT DEFAULT '',
            created_date TEXT NOT NULL
        )
    ''')
    cur.execute("ALTER TABLE stock ADD COLUMN IF NOT EXISTS sku TEXT DEFAULT ''")
    cur.execute("ALTER TABLE stock ADD COLUMN IF NOT EXISTS category TEXT DEFAULT ''")
    cur.execute("ALTER TABLE sales ADD COLUMN IF NOT EXISTS discount REAL DEFAULT 0")
    cur.execute("ALTER TABLE sales ADD COLUMN IF NOT EXISTS sale_notes TEXT DEFAULT ''")
    cur.execute("ALTER TABLE sales ADD COLUMN IF NOT EXISTS payment_method TEXT DEFAULT 'cash'")
    cur.execute("""
        CREATE TABLE IF NOT EXISTS day_closes (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            close_date TEXT NOT NULL,
            opening_float REAL DEFAULT 0,
            counted_cash REAL DEFAULT 0,
            expected_cash REAL DEFAULT 0,
            cash_sales REAL DEFAULT 0,
            other_sales REAL DEFAULT 0,
            cash_in REAL DEFAULT 0,
            cash_out REAL DEFAULT 0,
            variance REAL DEFAULT 0,
            notes TEXT DEFAULT '',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, close_date)
        )
    """)
    cur.execute('''
        CREATE TABLE IF NOT EXISTS journal_entries (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            book TEXT NOT NULL,
            entry_date TEXT NOT NULL,
            reference TEXT DEFAULT '',
            account TEXT NOT NULL,
            particulars TEXT DEFAULT '',
            debit REAL DEFAULT 0,
            credit REAL DEFAULT 0,
            created_date TEXT NOT NULL
        )
    ''')

    cur.execute('''
        CREATE TABLE IF NOT EXISTS services (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            name TEXT NOT NULL,
            category TEXT NOT NULL DEFAULT 'Other',
            description TEXT DEFAULT '',
            duration_minutes INTEGER DEFAULT 60,
            price REAL NOT NULL DEFAULT 0,
            active INTEGER DEFAULT 1,
            created_date TEXT NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS service_sessions (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            service_id INTEGER REFERENCES services(id),
            customer_id INTEGER REFERENCES customers(id),
            customer_name TEXT DEFAULT '',
            session_date TEXT NOT NULL,
            session_time TEXT DEFAULT '',
            duration_minutes INTEGER DEFAULT 60,
            price REAL NOT NULL DEFAULT 0,
            status TEXT NOT NULL DEFAULT 'booked',
            payment_method TEXT DEFAULT 'cash',
            notes TEXT DEFAULT '',
            income_id INTEGER,
            stripe_checkout_id TEXT DEFAULT '',
            created_date TEXT NOT NULL
        )
    ''')

    cur.execute('''
        CREATE TABLE IF NOT EXISTS bank_accounts (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            name TEXT NOT NULL,
            bank_name TEXT DEFAULT '',
            account_no TEXT DEFAULT '',
            account_type TEXT DEFAULT 'Current',
            opening_balance REAL DEFAULT 0,
            notes TEXT DEFAULT '',
            created_date TEXT NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS bank_transactions (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            account_id INTEGER REFERENCES bank_accounts(id),
            tx_date TEXT NOT NULL,
            kind TEXT NOT NULL DEFAULT 'in',
            amount REAL NOT NULL DEFAULT 0,
            counterparty TEXT DEFAULT '',
            reference TEXT DEFAULT '',
            category TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            linked_cashbook_id INTEGER
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS investments (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            name TEXT NOT NULL,
            asset_type TEXT DEFAULT 'Other',
            quantity REAL DEFAULT 1,
            unit_cost REAL DEFAULT 0,
            current_price REAL DEFAULT 0,
            bought_date TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            created_date TEXT NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS shop_listings (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            title TEXT NOT NULL,
            kind TEXT DEFAULT 'Custom',
            source_id INTEGER DEFAULT 0,
            price REAL DEFAULT 0,
            published INTEGER DEFAULT 1,
            description TEXT DEFAULT '',
            created_date TEXT NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS shop_orders (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            listing_id INTEGER REFERENCES shop_listings(id),
            buyer TEXT DEFAULT '',
            qty REAL DEFAULT 1,
            amount REAL DEFAULT 0,
            status TEXT DEFAULT 'pending',
            order_date TEXT NOT NULL,
            notes TEXT DEFAULT '',
            created_date TEXT NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS market_channels (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            name TEXT NOT NULL,
            kind TEXT DEFAULT 'Other',
            monthly_revenue REAL DEFAULT 0,
            notes TEXT DEFAULT '',
            created_date TEXT NOT NULL
        )
    ''')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS market_valuations (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            as_of TEXT NOT NULL,
            method TEXT DEFAULT 'blended',
            multiple REAL DEFAULT 0,
            revenue_base REAL DEFAULT 0,
            asset_base REAL DEFAULT 0,
            estimated_value REAL DEFAULT 0,
            notes TEXT DEFAULT '',
            created_date TEXT NOT NULL
        )
    ''')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_bank_acct_user ON bank_accounts (user_id)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_bank_tx_user ON bank_transactions (user_id, tx_date)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_invest_user ON investments (user_id)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_shop_list_user ON shop_listings (user_id)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_shop_ord_user ON shop_orders (user_id)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_market_ch_user ON market_channels (user_id)')
    cur.execute("ALTER TABLE investments ADD COLUMN IF NOT EXISTS ticker TEXT DEFAULT ''")
    cur.execute("ALTER TABLE shop_orders ADD COLUMN IF NOT EXISTS flutterwave_tx_ref TEXT DEFAULT ''")
    cur.execute("ALTER TABLE shop_orders ADD COLUMN IF NOT EXISTS flutterwave_tx_id TEXT DEFAULT ''")

    cur.execute('CREATE INDEX IF NOT EXISTS idx_services_user ON services (user_id)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_sessions_user_date ON service_sessions (user_id, session_date)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_sales_user_date ON sales (user_id, sale_date)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_expenses_user_date ON expenses (user_id, date)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_income_user_date ON income (user_id, date)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_cash_user ON cash_books (user_id)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_stock_user ON stock (user_id)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_customers_user ON customers (user_id)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_activities_user ON activities (user_id, created_at DESC)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_notifications_unread ON notifications (user_id, is_read)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_journal_user_book ON journal_entries (user_id, book)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_bookdocs_user ON bookkeeping_docs (user_id)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_settings_user ON settings (user_id)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_recurring_due ON recurring_items (user_id, active, next_run_date)')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_users_id ON users (id)')
    cur.execute("ALTER TABLE service_sessions ADD COLUMN IF NOT EXISTS stripe_checkout_id TEXT DEFAULT ''")
    cur.execute("ALTER TABLE bookkeeping_docs ADD COLUMN IF NOT EXISTS stripe_checkout_id TEXT DEFAULT ''")
    cur.execute("ALTER TABLE sales ADD COLUMN IF NOT EXISTS stripe_checkout_id TEXT DEFAULT ''")
    cur.execute("ALTER TABLE purchase_orders ADD COLUMN IF NOT EXISTS received_date TEXT DEFAULT ''")
    cur.execute("ALTER TABLE bank_transactions ADD COLUMN IF NOT EXISTS reconciled INTEGER DEFAULT 0")
    cur.execute("ALTER TABLE bank_transactions ADD COLUMN IF NOT EXISTS reconciled_date TEXT DEFAULT ''")
    cur.execute("ALTER TABLE tasks ADD COLUMN IF NOT EXISTS blocker_note TEXT DEFAULT ''")
    cur.execute("ALTER TABLE bookkeeping_docs ADD COLUMN IF NOT EXISTS approval_status TEXT DEFAULT 'none'")
    cur.execute("ALTER TABLE bookkeeping_docs ADD COLUMN IF NOT EXISTS approval_notes TEXT DEFAULT ''")
    cur.execute("ALTER TABLE bookkeeping_docs ADD COLUMN IF NOT EXISTS approved_by TEXT DEFAULT ''")
    cur.execute("ALTER TABLE bookkeeping_docs ADD COLUMN IF NOT EXISTS approved_at TEXT DEFAULT ''")
    cur.execute('''
        CREATE TABLE IF NOT EXISTS settings_audit (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            field_name TEXT NOT NULL,
            old_value TEXT DEFAULT '',
            new_value TEXT DEFAULT '',
            changed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_settings_audit_user ON settings_audit (user_id, changed_at DESC)')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS whatsapp_templates (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            body TEXT NOT NULL,
            created_date TEXT NOT NULL,
            updated_date TEXT NOT NULL
        )
    ''')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_whatsapp_templates_user ON whatsapp_templates (user_id)')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS whatsapp_messages (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            customer_id INTEGER,
            phone TEXT NOT NULL,
            body TEXT DEFAULT '',
            sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_whatsapp_messages_user ON whatsapp_messages (user_id, sent_at DESC)')
    cur.execute('''
        CREATE TABLE IF NOT EXISTS score_snapshots (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            snapshot_date TEXT NOT NULL,
            overall_score INTEGER NOT NULL,
            trend_score INTEGER DEFAULT 0,
            margin_score INTEGER DEFAULT 0,
            stock_score INTEGER DEFAULT 0,
            cash_score INTEGER DEFAULT 0,
            retention_score INTEGER DEFAULT 0,
            UNIQUE(user_id, snapshot_date)
        )
    ''')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_score_snapshots_user ON score_snapshots (user_id, snapshot_date DESC)')

    # bookkeeping_doc_versions + trigger (auto-snapshot every mutation)
    cur.execute('''
        CREATE TABLE IF NOT EXISTS bookkeeping_doc_versions (
            id SERIAL PRIMARY KEY,
            user_id INTEGER NOT NULL,
            doc_id INTEGER NOT NULL,
            version_number INTEGER NOT NULL,
            kind TEXT DEFAULT '',
            title TEXT DEFAULT '',
            party TEXT DEFAULT '',
            reference TEXT DEFAULT '',
            doc_date TEXT DEFAULT '',
            amount REAL DEFAULT 0,
            status TEXT DEFAULT '',
            approval_status TEXT DEFAULT 'none',
            approval_notes TEXT DEFAULT '',
            notes TEXT DEFAULT '',
            line_items TEXT DEFAULT '',
            snapshot_reason TEXT DEFAULT '',
            snapshot_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    cur.execute('CREATE INDEX IF NOT EXISTS idx_bdv_user_doc ON bookkeeping_doc_versions (user_id, doc_id, version_number DESC)')
    cur.execute("ALTER TABLE stripe_payments ADD COLUMN IF NOT EXISTS stripe_fee REAL DEFAULT 0")
    cur.execute("ALTER TABLE stripe_payments ADD COLUMN IF NOT EXISTS stripe_net REAL DEFAULT 0")
    cur.execute("ALTER TABLE stripe_payments ADD COLUMN IF NOT EXISTS stripe_fee_currency TEXT DEFAULT ''")
    cur.execute("ALTER TABLE stripe_payments ADD COLUMN IF NOT EXISTS stripe_fee_fetched_at TEXT DEFAULT ''")
    cur.execute("ALTER TABLE stripe_payments ADD COLUMN IF NOT EXISTS invoice_id TEXT DEFAULT ''")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS developer_mode_enabled INTEGER DEFAULT 0")
    cur.execute("ALTER TABLE settings ADD COLUMN IF NOT EXISTS developer_mode_enabled INTEGER DEFAULT 0")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_stripe_invoice ON stripe_payments (user_id, invoice_id)")
    cur.execute('''
        CREATE OR REPLACE FUNCTION kaze_snapshot_bookkeeping_doc() RETURNS TRIGGER AS $$
        DECLARE
            v_user_id INTEGER;
            v_doc_id INTEGER;
            v_next_version INTEGER;
            v_reason TEXT;
        BEGIN
            IF TG_OP = 'DELETE' THEN
                v_user_id := OLD.user_id;
                v_doc_id := OLD.id;
                v_reason := 'deleted';
                INSERT INTO bookkeeping_doc_versions (
                    user_id, doc_id, version_number, kind, title, party, reference,
                    doc_date, amount, status, approval_status, approval_notes,
                    notes, line_items, snapshot_reason
                ) VALUES (
                    v_user_id, v_doc_id, 0,
                    COALESCE(OLD.kind, ''), COALESCE(OLD.title, ''), COALESCE(OLD.party, ''),
                    COALESCE(OLD.reference, ''), COALESCE(OLD.doc_date, ''),
                    COALESCE(OLD.amount, 0), COALESCE(OLD.status, ''),
                    COALESCE(OLD.approval_status, 'none'), COALESCE(OLD.approval_notes, ''),
                    COALESCE(OLD.notes, ''), COALESCE(OLD.line_items, ''), v_reason
                );
                RETURN OLD;
            ELSE
                v_user_id := NEW.user_id;
                v_doc_id := NEW.id;
                v_reason := LOWER(TG_OP);
                SELECT COALESCE(MAX(version_number), 0) + 1 INTO v_next_version
                FROM bookkeeping_doc_versions
                WHERE user_id = v_user_id AND doc_id = v_doc_id
                  AND snapshot_reason != 'deleted';
                INSERT INTO bookkeeping_doc_versions (
                    user_id, doc_id, version_number, kind, title, party, reference,
                    doc_date, amount, status, approval_status, approval_notes,
                    notes, line_items, snapshot_reason
                ) VALUES (
                    v_user_id, v_doc_id, v_next_version,
                    COALESCE(NEW.kind, ''), COALESCE(NEW.title, ''), COALESCE(NEW.party, ''),
                    COALESCE(NEW.reference, ''), COALESCE(NEW.doc_date, ''),
                    COALESCE(NEW.amount, 0), COALESCE(NEW.status, ''),
                    COALESCE(NEW.approval_status, 'none'), COALESCE(NEW.approval_notes, ''),
                    COALESCE(NEW.notes, ''), COALESCE(NEW.line_items, ''), v_reason
                );
                RETURN NEW;
            END IF;
        END;
        $$ LANGUAGE plpgsql
    ''')
    cur.execute('DROP TRIGGER IF EXISTS trg_kaze_snapshot_bookkeeping ON bookkeeping_docs')
    cur.execute('''
        CREATE TRIGGER trg_kaze_snapshot_bookkeeping
        AFTER INSERT OR UPDATE OR DELETE ON bookkeeping_docs
        FOR EACH ROW EXECUTE FUNCTION kaze_snapshot_bookkeeping_doc()
    ''')




MIGRATIONS = [
    (1, apply_v1_baseline),
]


def run(get_db):
    """
    Apply pending migrations.
    get_db: callable returning a psycopg2 connection (RealDictCursor ok).
    Returns the schema version after running.
    """
    conn = get_db()
    cur = conn.cursor()
    try:
        current = _ensure_meta(cur)
        conn.commit()
        for version, fn in MIGRATIONS:
            if current >= version:
                continue
            logger.info("Applying schema migration v%s …", version)
            fn(cur)
            _set_version(cur, version)
            conn.commit()
            current = version
            logger.info("Schema migration v%s applied", version)
        return current
    except Exception:
        try:
            conn.rollback()
        except Exception:
            pass
        raise
    finally:
        try:
            cur.close()
        except Exception:
            pass
        try:
            conn.close()
        except Exception:
            pass


def current_version(get_db):
    conn = get_db()
    cur = conn.cursor()
    try:
        v = _ensure_meta(cur)
        conn.commit()
        return v
    finally:
        try:
            cur.close()
            conn.close()
        except Exception:
            pass
