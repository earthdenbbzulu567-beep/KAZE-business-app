"""
phase10_legal_update.py — Final legal version update + backend cleanup.

1. Writes LICENCE 6.0.0 and TERMS_OF_SERVICE 6.0.0
2. Bumps LEGAL_VERSION in app.py
3. Fixes DB pool teardown (unkeyed connection error)
4. Improves billing portal error handling with support email fallback
"""
import re, shutil, sys
from pathlib import Path
from datetime import datetime

LICENCE = Path("LICENCE")
TERMS = Path("TERMS_OF_SERVICE")
APP = Path("app.py")

for f in (LICENCE, TERMS, APP):
    if not f.exists():
        sys.exit("FAIL: missing " + str(f))

ts = datetime.now().strftime("%Y%m%d_%H%M%S")

# ─────────────────────────────────────────
# LICENCE 6.0.0
# ─────────────────────────────────────────
LICENCE_TEXT = """==============================================================================
KAZE TRADERS BUSINESS MANAGER
COPYRIGHT NOTICE, END USER LICENCE AGREEMENT, TERMS OF SERVICE,
FEATURE CONDITIONS, BREACH PENALTIES, AND TERMINATION
==============================================================================

Product:              KAZE Traders Business Manager ("KAZE", "the App")
Legal version:        6.0.0
Brand:                KAZE Traders
Rightful owner:       Ephraim Zulu
Licensor:             Ephraim Zulu, rightful owner of KAZE Traders ("we")
Year:                 2026
Controlling file:     LICENCE

COPYRIGHT (C) 2026 EPHRAIM ZULU AND KAZE TRADERS. ALL RIGHTS RESERVED.

By creating an account, ticking acceptance, signing in, hosting, paying,
starting a trial, or using any feature, you agree to this document.
The App records that acceptance (version and time) against your login.

This is not personal legal, tax, or investment advice.

==============================================================================
PART A -- COPYRIGHT, LICENCE, SHARES
==============================================================================

A1. Ephraim Zulu owns KAZE Traders and the Software (source, templates,
    design, KAZE sounds, docs, this file, names, package names, bundled
    fonts, and futuristic UI layer). Third-party libraries keep their
    own licences. Your typed shop data remains yours.

A2. You receive a limited, personal, non-exclusive, non-transferable,
    revocable permission to use unlocked features for your own shop
    records. You do not buy the Software, copyright, or shares.

A3. You may not sell, rent, white-label, or relicense the App; remove
    notices; claim authorship; scrape or attack a hosted copy; bypass
    package, trial, mode, or payment locks; use a payment method you
    have no right to use; or present KAZE as certified accounting,
    tax, or legal software.

A4. Shares: Ephraim Zulu may grant a percentage of KAZE Traders shares
    to whoever he chooses, only if he judges it benefits the company.
    He alone decides whether it is worth it. A grant needs a separate
    signed writing. Using, subscribing to, or paying for the App is
    not a share purchase.

==============================================================================
PART B -- ACCOUNTS, TEAM, DATA, SIGN-IN
==============================================================================

B1. Keep login details accurate and passwords secret. You are
    responsible for Staff you invite.

B2. OAuth sign-in (Google, Microsoft, Yahoo, X) and two-factor
    authentication (TOTP with backup codes) are optional. Turning
    them on does not reduce your responsibility for what happens
    under your login.

B3. Modes only hide modules. Settings, currency, and keys are your
    operational choices.

B4. Keep your own backups. Clear data cannot be undone in-app.

B5. The App will refuse use of the desk until you accept this legal
    version. A later version may require acceptance again.

B6. Data processors we use to run the App:
      - Stripe (card payments, subscription billing, customer portal)
      - PayPal (payments)
      - Flutterwave (payments, African markets)
      - Google, Microsoft, Yahoo, X (optional OAuth sign-in)
      - Your chosen SMTP mail provider (transactional email)
      - Your chosen cloud host (application server and database)
    Passwords are hashed. Full card numbers are not stored in KAZE.
    We do not sell your shop data.

==============================================================================
PART C -- FEATURES (CONDITIONS)
==============================================================================

All shipped features are covered: dashboard; income and expenses;
stock (including bulk, import, low-stock, valuation, price list);
sales (including auto-sale, aged sales, invoice, receipt); counter /
till; customers and statements; services and sessions; book-keeping
papers (quotation through payslip and later paper types); account
tracking books (cash book through cash-flow statement and later
books); standalone cash book; banking; investments; shop listings
and orders; market value; purchase orders; suppliers; recurring
items; budgets; reports; statistics and CSV / Excel / PDF export;
tax estimate; SWOT; business plan; tasks; notes; calendar;
reminders; calculator; day close; documents; shortcuts; tutorial;
payments history; packages; team; search; notifications; activity;
backup export / import; theme and sound cues; health and job URLs;
optional OAuth sign-in (Google, Microsoft, Yahoo, X); optional
two-factor authentication (TOTP + backup codes); unified
dark/light theme system with user-selectable accent colour; and the
futuristic UI layer (static/css/kaze-futuristic.css) which adds
glass surfaces, ambient gradients, and entrance animations that
respect the OS "reduce motion" setting.

Conditions for every feature:
  - lawful shop records only;
  - locked modules stay locked without an active paid subscription
    or an active trial;
  - papers and totals are working records, not certified filings
    unless you confirm the law of your country;
  - wrong entries make wrong reports -- that is your responsibility.

Markdown: notes and legal pages may use simple markdown. Raw HTML is
escaped. You are responsible for the words you save.

==============================================================================
PART D -- PACKAGES, TRIAL, BILLING
==============================================================================

D1. Five tiers, priced in US Dollars (USD) per year. The subscription
    is annual and auto-renews unless cancelled:

      Tier                Annual USD
      ------------------  -----------
      New user            $0
      Entrepreneur        $10
      Businessman         $25
      CEO                 $50
      Founder's premium   $100

    The ZMW equivalent shown anywhere in the App is indicative only.
    The amount actually charged is the USD amount above, converted at
    the payment provider's rate on the charge date, or the local
    currency displayed on the Stripe checkout page.

D2. Legacy tier names (New user +, Entrepreneur +, Businessman pro,
    Starter, Pro, Enterprise, Premium) are automatically mapped to
    the five tiers above. Existing subscribers keep the tier they
    paid for; new sign-ups see only the five tiers.

D3. A paid tier activates only after Stripe, PayPal, or Flutterwave
    confirms the payment, or a bank transfer is marked paid. Opening
    the checkout page is not a payment.

D4. One trial per shop. Trial length is 14 to 18 days, defaulting to
    14 days when no specific length is requested. An active trial
    grants CEO-tier access. Unused trial days are not paid out,
    converted to cash, or credited against a later payment.

D5. Renewal: an active subscription renews automatically each year
    on the billing anniversary, unless you cancel before that
    anniversary. Cancellation is described in Part E.

D6. Grace period: if a renewal payment fails (card declined, bank
    reject, insufficient funds), the App enters a 3-day grace period.
    You keep your paid tier during grace. After grace ends, the desk
    drops to New user (free) and paid features lock until payment
    succeeds.

D7. Price changes: we may change the annual price for new
    subscriptions at any time. Existing subscriptions renew at
    their original price unless we give you at least 30 days'
    notice of the new price before the renewal date.

==============================================================================
PART E -- PAYMENT, CANCELLATION, REFUNDS
==============================================================================

E1. Only the Account Owner may pay. Provider and bank fees are
    yours. The charge must be made with a payment method you are
    authorised to use.

E2. Cancellation: you cancel an active subscription through the
    Stripe Customer Portal, opened from Settings -> Packages ->
    Manage Subscription inside the App. The Stripe Portal is the
    authoritative place to cancel, update a card, download receipts,
    or change your billing email. Stripe sends you a cancellation
    receipt by email. If the portal cannot be opened (Stripe outage,
    network error, or misconfiguration), the App will display a
    message asking you to email the support address shown on the
    Packages page. A cancellation is not effective until Stripe
    confirms it; opening the portal is not a cancellation.

E3. Cancelling stops future renewals. It does not refund the
    current paid period. Access continues until the end of that
    period.

E4. Refunds: we do not routinely refund a period already paid for
    and used. Change of mind is not a refund ground. If you believe
    a charge was wrong, contact us before starting a chargeback.

E5. Chargebacks: a chargeback after using unlocked modules may
    relock the package, suspend the login, and count as a breach
    under Part F. The amount of the chargeback plus provider fees
    becomes a debt owed to us.

==============================================================================
PART F -- SPECIFIC BREACH PENALTIES
==============================================================================

These penalties apply in addition to any remedy the law allows.
They are intended as a clear price for breach, not as a permission
to breach if you "pay the fine".

F1. Schedule

    Breach                              Automated / immediate result     Further penalty we will pursue
    ----------------------------------  -------------------------------  --------------------------------
    Using the App without accepting     Access blocked until you         Account may be closed if you
    this legal version                  accept                           refuse
    ----------------------------------  -------------------------------  --------------------------------
    Setting or forcing a paid tier      Action refused; attempt logged   Liquidated sum equal to one
    without completed payment           as a licence breach              year of that tier's list price
    ----------------------------------  -------------------------------  --------------------------------
    Chargeback after using unlocked     Tier relocked; login may         Tier price for the disputed
    modules                             be suspended                     period + provider fees as a debt
    ----------------------------------  -------------------------------  --------------------------------
    Copying, reselling, white-labelling Immediate termination            Damages not less than USD 100000
    or relicensing the Software                                          (Founder's premium) plus all
                                                                         proven extra loss and legal costs
    ----------------------------------  -------------------------------  --------------------------------
    Removing copyright or owner names   Termination and takedown         Same floor as copying, plus
                                                                         correction of public copies
                                                                         offender will be charged for 
                                                                         plargarism and pay a heavy fine.
    ----------------------------------  -------------------------------  --------------------------------
    Attacking the host, scraping other  Immediate ban; keys revoked      Report to the host and, where
    shops, or breaking into data                                         the law allows, the police
    ----------------------------------  -------------------------------  --------------------------------
    Using a card or wallet without      Unlock reversed; login banned    Report as fraud; recovery of
    authority                                                            the taken amount
    ----------------------------------  -------------------------------  --------------------------------
    Sharing an Owner login as a public  Warning, then suspension         Termination if it continues
    password
    ----------------------------------  -------------------------------  --------------------------------
    False papers or tax filings made    Feature may be limited           You bear the fine from any
    from App figures                                                     authority; we are not your filer

F2. Liquidated amounts
    Where the table names a USD floor, you agree that amount is a
    reasonable pre-estimate of harm to Ephraim Zulu and KAZE Traders
    for that class of breach (lost control of the product, support
    time, and enforcement). A court may award more if actual loss is
    higher.

F3. No set-off
    Paying a penalty does not buy you the right to keep breaching
    and does not transfer copyright or shares.

==============================================================================
PART G -- TERMINATION
==============================================================================

G1. You may end your use at any time. Cancel auto-renewal first,
    then export your shop data. Ending use does not create a refund
    for a period already paid, and does not create a share right.

G2. Automatic termination
    This licence ends at once, without extra notice, if you:
      (a) copy, sell, or relicense the Software without a signed grant;
      (b) bypass payment, trial, or mode locks after a recorded warning
          or logged breach;
      (c) attack the service or another shop;
      (d) refuse this legal version after it is shown to you;
      (e) use a payment method without authority.

G3. Termination on notice
    We may end or suspend the licence if you seriously or repeatedly
    break any other clause, including unpaid chargebacks.

G4. After termination
      (a) permission to use the Software ends;
      (b) paid modules relock;
      (c) you must stop using the Software and, after a written demand
          following a copyright breach, delete copies you control;
      (d) you may keep exports of your own shop data;
      (e) Parts A, F, G, H, and the liability limits still apply;
      (f) money already validly paid is not refunded because of your
          breach.

G5. Survival
    Copyright, share policy, payment debts, penalty schedule,
    termination effects, and liability limits survive termination.

==============================================================================
PART H -- ENFORCEMENT: SUE, CHARGE, PROSECUTE
==============================================================================

H1. Notice
    Ephraim Zulu and KAZE Traders will sue, charge, and -- where the
    criminal law of the relevant country allows -- prosecute anyone
    who violates this licence or the Terms of Service.

H2. What that includes
      (a) civil claims for injunctions (orders to stop and to take
          copies down);
      (b) civil claims for damages, liquidated amounts in Part F,
          provider fees, and legal costs;
      (c) reports to payment providers, hosts, app stores, and
          repositories;
      (d) criminal complaints for fraud, unauthorised access, or
          copyright offences where those offences exist.

H3. No waiver
    A delay in suing is not permission to continue. A settlement with
    one person does not bind Ephraim Zulu as to anyone else.

H4. Who may enforce
    Only Ephraim Zulu and KAZE Traders (or a lawyer they appoint)
    enforce this file. A shop user cannot use this file to sue another
    shop user except about that user's own shop data.

==============================================================================
PART I -- LIABILITY, PRIVACY, CHANGES
==============================================================================

I1. THE APP IS PROVIDED "AS IS". No warranty of uptime or correct totals.

I2. To the fullest extent the law allows, Ephraim Zulu and KAZE Traders
    are not liable for lost profits, lost data, or wrong filings.
    Where a cap must apply, it is the subscription fees you paid in
    the twelve months before the claim, or zero if you paid none --
    except that this cap does not limit our claim against you for
    your breach.

I3. Data processing. We do not sell your shop data. We share only
    what is needed to run the App:
      - Stripe, PayPal, Flutterwave: email, name, amount, and any
        billing details you give them. Card numbers are handled by
        the provider, never stored in KAZE.
      - Google, Microsoft, Yahoo, X: your provider user id, email,
        and display name, if you choose OAuth sign-in.
      - Your SMTP mail provider: email addresses you send to,
        subject line, and message body.
      - Your cloud host: the whole database, to the extent the host
        operator can technically access the server.
    Passwords are hashed. Session cookies are HttpOnly and
    SameSite=Lax. A permanent SECRET_KEY is required for any
    production deployment; the App refuses to boot in production
    without one.

I4. This file may be updated with the App. A new legal version can
    require a fresh tick. Continued use after a reasonable chance to
    read it means you accept it.

I5. If one clause fails, the rest stands.

==============================================================================
PART J -- CONTACT LINE
==============================================================================

Product:          KAZE Traders Business Manager
Brand:            KAZE Traders
Rightful owner:   Ephraim Zulu
Copyright:        (C) 2026 Ephraim Zulu and KAZE Traders. All rights reserved.
Legal version:    6.0.0
Companion file:   TERMS_OF_SERVICE (this LICENCE controls if they differ)

By ticking acceptance or using the App you confirm you have read
Parts A to K, including the penalty table and the termination clauses.

==============================================================================
PART K -- PHASE MAINTENANCE NOTES (non-waiving)
==============================================================================

K1. Legal version 6.0.0 (2026-12-07). Companion TERMS_OF_SERVICE
    matches. This version replaces the previous 8-tier ZMW model with
    the current 5-tier USD annual subscription model actually shipped
    in the App.

K2. Product maintenance through Phase 9 includes: removal of broken
    feature links and dead development scripts; session and secret-key
    hardening; removal of fabricated analytics placeholder data;
    structured application logging; correction of the on-disk legal
    file names; extraction of static CSS into static/css/kaze-app.css;
    versioned schema migrations; move of auth routes into
    auth_bp.py; the unified dark/light theme with user-selectable
    accent colour; the futuristic UI layer; and sidebar modes
    (PC, Tablet, Mobile, Auto) with working drawer toggle.

K3. These notes do not reduce the rights of Ephraim Zulu or KAZE Traders,
    do not grant extra rights to users, and do not waive any penalty or
    termination clause in Parts A to J.

K4. Acceptance of legal version 6.0.0 is acceptance of Parts A to K.
"""

# ─────────────────────────────────────────
# TERMS_OF_SERVICE 6.0.0
# ─────────────────────────────────────────
TERMS_TEXT = """==============================================================================
KAZE TRADERS BUSINESS MANAGER -- TERMS OF SERVICE
==============================================================================

Legal version:     6.0.0
Companion to LICENCE version 6.0.0. If they differ, LICENCE controls.

Brand:           KAZE Traders
Rightful owner:  Ephraim Zulu
Copyright:       (C) 2026 Ephraim Zulu and KAZE Traders. All rights reserved.

1. You accept these terms by ticking the box, signing in, paying,
   starting a trial, or using any feature. The App stores the legal
   version and the time you accepted.

2. Ephraim Zulu owns KAZE Traders and the Software. You own the shop
   data you type. We do not sell your shop data.

3. Locked features stay locked until an active paid subscription or
   an active trial. Wrong entries make wrong reports. Notes may use
   simple markdown. Raw HTML is escaped.

4. Prices (USD per year, annual subscription, auto-renews unless
   cancelled):
     New user            $0
     Entrepreneur        $10
     Businessman         $25
     CEO                 $50
     Founder's premium   $100

   Legacy tier names (New user +, Entrepreneur +, Businessman pro,
   Starter, Pro, Enterprise, Premium) map to the five tiers above.
   The ZMW amount shown anywhere in the App is indicative and
   converted at the provider's rate on the charge date.

5. Trial
   One trial per shop. Trial length is 14 to 18 days, defaulting to
   14 days. An active trial grants CEO-tier access. Unused trial
   days are not paid out or credited.

6. Cancellation and renewal
   - Cancellation happens through the Stripe Customer Portal,
     opened from Settings -> Packages -> Manage Subscription.
   - Opening the portal is not a cancellation. A cancellation is
     effective when Stripe confirms it.
   - Cancelling stops future renewals. It does not refund the
     current paid period. Access continues until the end of that
     period.
   - If the portal cannot be opened, the App shows a message asking
     you to email the support address shown on the Packages page.
   - If a renewal payment fails, the App enters a 3-day grace
     period. You keep your tier during grace. After grace ends, the
     desk drops to New user (free) and paid modules lock until
     payment succeeds.
   - We may change list prices for new subscriptions at any time.
     Existing subscriptions renew at their original price unless we
     give you at least 30 days' notice of a new price.

7. Refunds
   - We do not routinely refund a period already paid for and used.
     Change of mind is not a refund ground.
   - If you believe a charge was wrong, contact us before starting a
     chargeback.
   - A chargeback after using unlocked modules relocks the package,
     may suspend the login, and counts as a breach (see LICENCE Part F).

8. Breach penalties (summary)
   - No acceptance: desk blocked.
   - Unpaid tier force: refused, logged, debt equal to one year of
     that tier's list price.
   - Chargeback after use: relock + tier price for the disputed
     period + provider fees as a debt.
   - Copy / resell / strip copyright: termination + damages not less
     than USD 10000 plus extra proven loss and costs.
   - Attack or fraud: ban and report to host and authorities.

9. Termination
   The licence ends at once if you copy the Software, bypass locks
   after a logged breach, attack the service, refuse this version,
   or pay with a method you have no right to use. After that you
   must stop using the Software. Shop-data exports remain yours.
   Breach does not create a refund.

10. Enforcement
    Ephraim Zulu and KAZE Traders will sue, charge, and -- where the
    law allows -- prosecute anyone who violates the licence or these
    terms.

11. Shares
    Shares stay in Ephraim Zulu's discretion. Using, subscribing to,
    or paying for the App is not buying shares.

12. Data processors
    We use:
      - Stripe, PayPal, Flutterwave -- payments and subscription
        billing. Card numbers are handled by the provider, never
        stored in KAZE.
      - Google, Microsoft, Yahoo, X -- optional OAuth sign-in. Only
        the provider user id, email, and display name are used.
      - Your SMTP mail provider -- transactional email.
      - Your cloud host -- application server and database.
    Passwords are hashed. Session cookies are HttpOnly and
    SameSite=Lax. We do not sell your shop data.

13. Optional features
    OAuth sign-in and two-factor authentication (TOTP with backup
    codes) are optional. Turning them on does not reduce your
    responsibility for what happens under your login.

Full text: LICENCE.
"""

# ─────────────────────────────────────────
# WRITE THE LEGAL FILES
# ─────────────────────────────────────────
shutil.copy2(LICENCE, LICENCE.with_name("LICENCE.bak." + ts))
LICENCE.write_text(LICENCE_TEXT, encoding="utf-8")
print("WROTE LICENCE (6.0.0)")

shutil.copy2(TERMS, TERMS.with_name("TERMS_OF_SERVICE.bak." + ts))
TERMS.write_text(TERMS_TEXT, encoding="utf-8")
print("WROTE TERMS_OF_SERVICE (6.0.0)")

# ─────────────────────────────────────────
# PATCH app.py
# ─────────────────────────────────────────
app = APP.read_text(encoding="utf-8")
orig = app

# 1. Bump LEGAL_VERSION
if "LEGAL_VERSION = '5.1.0'" in app:
    app = app.replace("LEGAL_VERSION = '5.1.0'", "LEGAL_VERSION = '6.0.0'", 1)
    print("BUMPED LEGAL_VERSION 5.1.0 -> 6.0.0")
elif "LEGAL_VERSION = '6.0.0'" in app:
    print("LEGAL_VERSION already 6.0.0")
else:
    print("WARN: could not find LEGAL_VERSION = '5.1.0'")

# 2. Fix _return_db pool tracking
old_teardown = '''    try:
        if _exc:
            raw.rollback()
    except Exception:
            logger.exception("Caught silent exception")
    pool = _get_pool()
    if pool:
        try:
            pool.putconn(raw)
            return
        except Exception:
                logger.exception("Caught silent exception")
    try:
        raw.close()
    except Exception:
            logger.exception("Caught silent exception")'''

new_teardown = '''    from_pool = getattr(g, '_kaze_from_pool', False)
    g._kaze_from_pool = False
    try:
        if _exc:
            raw.rollback()
    except Exception:
        logger.exception("rollback failed")
    if from_pool:
        pool = _get_pool()
        if pool:
            try:
                pool.putconn(raw)
                return
            except Exception as exc:
                logger.warning("putconn failed, closing: %s", exc)
    try:
        raw.close()
    except Exception:
        logger.exception("close failed")'''

if old_teardown in app:
    app = app.replace(old_teardown, new_teardown, 1)
    print("FIXED _return_db (respects g._kaze_from_pool)")
else:
    print("WARN: could not find teardown pattern to fix")

# 3. Improve portal error handling
old_portal = """    session, err = subscriptions.create_portal_session(settings, customer_id, return_url)
    if err:
        flash('Could not open the billing portal: ' + err, 'danger')
        return redirect(url_for('plans'))
    return redirect(session.url, code=303)"""

new_portal = """    session, err = subscriptions.create_portal_session(settings, customer_id, return_url)
    if err:
        support = (os.environ.get('KAZE_SUPPORT_EMAIL') or '').strip()
        if support:
            flash(
                'Could not open the billing portal ({}). '
                'To cancel or update billing, email {} with your username.'.format(err, support),
                'danger'
            )
        else:
            flash(
                'Could not open the billing portal ({}). '
                'To cancel or update billing, contact the app owner via the Notify email in Settings.'.format(err),
                'danger'
            )
        return redirect(url_for('plans'))
    return redirect(session.url, code=303)"""

if old_portal in app:
    app = app.replace(old_portal, new_portal, 1)
    print("IMPROVED plans_manage portal error handling (support email fallback)")
else:
    print("WARN: could not find portal error block")

if app != orig:
    shutil.copy2(APP, APP.with_name("app.py.bak." + ts))
    APP.write_text(app, encoding="utf-8")
    print("WROTE app.py")

print()
print("DONE. Legal files and app.py updated.")
print()
print("Next steps:")
print("  1. python -c \"import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('SYNTAX OK')\"")
print("  2. Restart Flask")
print("  3. Log out and log back in -- you will be forced to accept v6.0.0")
print("  4. Set KAZE_SUPPORT_EMAIL env var when you create the address")
