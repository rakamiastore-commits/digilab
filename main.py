# -*- coding: utf-8 -*-
import os
from pathlib import Path
from datetime import datetime, date
import re
import tempfile

from kivy.app import App
from kivy.lang import Builder
from kivy.properties import StringProperty, DictProperty, ListProperty, NumericProperty
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.popup import Popup
from kivy.uix.label import Label
from kivy.uix.boxlayout import BoxLayout
from kivy.clock import Clock

try:
    from plyer import filechooser
    from plyer import share
    from plyer import notification
    from plyer import utils as plyer_utils
    from plyer import facades
    from plyer import filechooser
    from plyer import filechooser
    from plyer import filechooser
except Exception:
    share = None
    notification = None

from db import connect, init_db
from auth import hash_password, verify_password
from receipts import build_bill_receipt_pdf, build_service_receipt_pdf, SHOP_NAME
from reports import day_bounds, month_bounds

KV = """
#:kivy 2.2.0

<PrimaryButton@Button>:
    size_hint_y: None
    height: "44dp"

<HeaderLabel@Label>:
    font_size: "20sp"
    bold: True
    size_hint_y: None
    height: "48dp"

<LoginScreen>:
    name: "login"
    BoxLayout:
        orientation: "vertical"
        padding: "16dp"
        spacing: "10dp"
        HeaderLabel:
            text: app.shop_name
        Label:
            text: "تسجيل الدخول"
            size_hint_y: None
            height: "28dp"
        TextInput:
            id: username
            hint_text: "اسم المستخدم"
            multiline: False
            write_tab: False
        TextInput:
            id: password
            hint_text: "كلمة المرور"
            password: True
            multiline: False
            write_tab: False
        Label:
            id: err
            text: ""
            color: (1,0,0,1)
            size_hint_y: None
            height: "22dp"
        PrimaryButton:
            text: "دخول"
            on_release: root.do_login(username.text, password.text)
        Label:
            text: "افتراضي: admin/admin123  |  cashier/cashier123"
            font_size: "12sp"

<MainScreen>:
    name: "main"
    BoxLayout:
        orientation: "vertical"
        padding: "10dp"
        spacing: "8dp"
        BoxLayout:
            size_hint_y: None
            height: "48dp"
            Label:
                text: app.shop_name
                bold: True
                font_size: "18sp"
            Label:
                text: root.user_label
                halign: "right"
            PrimaryButton:
                text: "خروج"
                size_hint_x: None
                width: "90dp"
                on_release: root.logout()
        TabbedPanel:
            do_default_tab: False

            TabbedPanelItem:
                text: "فاتورة"
                BoxLayout:
                    orientation: "vertical"
                    spacing: "8dp"

                    GridLayout:
                        cols: 2
                        spacing: "6dp"
                        size_hint_y: None
                        height: self.minimum_height

                        Label:
                            text: "الفئة"
                        Spinner:
                            id: cat
                            text: root.cat_default
                            values: root.cat_names
                            on_text: root.on_cat_selected(self.text)

                        Label:
                            text: "رقم الفاتورة/مرجع"
                        TextInput:
                            id: bill_ref
                            multiline: False

                        Label:
                            text: "رقم التواصل"
                        TextInput:
                            id: contact
                            multiline: False
                            input_filter: root.digits_filter

                        Label:
                            text: "قيمة الفاتورة"
                        TextInput:
                            id: amount
                            multiline: False
                            input_filter: "float"
                            text: root.amount_text

                        Label:
                            text: "العمولة"
                        TextInput:
                            id: comm
                            multiline: False
                            input_filter: "float"
                            on_text: root.update_total(amount.text, self.text)

                        Label:
                            text: "الإجمالي"
                        Label:
                            text: root.total_text

                        Label:
                            text: "طريقة الدفع"
                        BoxLayout:
                            size_hint_y: None
                            height: "40dp"
                            ToggleButton:
                                id: cash
                                text: "نقداً"
                                group: "payb"
                                state: "down"
                            ToggleButton:
                                id: credit
                                text: "آجل"
                                group: "payb"

                        Label:
                            text: "ملاحظات"
                        TextInput:
                            id: notes
                            multiline: False

                    BoxLayout:
                        size_hint_y: None
                        height: "50dp"
                        spacing: "8dp"
                        PrimaryButton:
                            text: "حفظ"
                            on_release: root.save_bill(cat.text, bill_ref.text, contact.text, amount.text, comm.text, cash.state, notes.text, add_another=False)
                        PrimaryButton:
                            text: "حفظ + أخرى"
                            on_release: root.save_bill(cat.text, bill_ref.text, contact.text, amount.text, comm.text, cash.state, notes.text, add_another=True)

            TabbedPanelItem:
                text: "خدمة"
                BoxLayout:
                    orientation: "vertical"
                    spacing: "8dp"

                    GridLayout:
                        cols: 2
                        spacing: "6dp"
                        size_hint_y: None
                        height: self.minimum_height

                        Label:
                            text: "الخدمة"
                        Spinner:
                            id: svc
                            text: root.svc_default
                            values: root.svc_names
                            on_text: root.on_svc_selected(self.text)

                        Label:
                            text: "رقم التواصل"
                        TextInput:
                            id: s_contact
                            multiline: False
                            input_filter: root.digits_filter

                        Label:
                            text: "كلفة الخدمة"
                        TextInput:
                            id: s_price
                            multiline: False
                            input_filter: "float"
                            text: root.svc_price_text

                        Label:
                            text: "طريقة الدفع"
                        BoxLayout:
                            size_hint_y: None
                            height: "40dp"
                            ToggleButton:
                                id: s_cash
                                text: "نقداً"
                                group: "pays"
                                state: "down"
                            ToggleButton:
                                id: s_credit
                                text: "آجل"
                                group: "pays"

                        Label:
                            text: "ملاحظات"
                        TextInput:
                            id: s_notes
                            multiline: False

                    BoxLayout:
                        size_hint_y: None
                        height: "50dp"
                        spacing: "8dp"
                        PrimaryButton:
                            text: "حفظ"
                            on_release: root.save_service(svc.text, s_contact.text, s_price.text, s_cash.state, s_notes.text, add_another=False)
                        PrimaryButton:
                            text: "حفظ + أخرى"
                            on_release: root.save_service(svc.text, s_contact.text, s_price.text, s_cash.state, s_notes.text, add_another=True)

            TabbedPanelItem:
                text: "اليوم"
                BoxLayout:
                    orientation: "vertical"
                    spacing: "8dp"
                    GridLayout:
                        cols: 2
                        size_hint_y: None
                        height: "44dp"
                        spacing: "6dp"
                        TextInput:
                            id: search
                            hint_text: "بحث برقم التواصل"
                            multiline: False
                            input_filter: root.digits_filter
                            on_text: root.load_today(search.text)
                        PrimaryButton:
                            text: "تحديث"
                            on_release: root.load_today(search.text)

                    Label:
                        text: "فواتير اليوم"
                        size_hint_y: None
                        height: "24dp"
                        bold: True
                    RecycleView:
                        id: bills_rv
                        viewclass: "RVLabel"
                        RecycleBoxLayout:
                            default_size: None, dp(32)
                            default_size_hint: 1, None
                            size_hint_y: None
                            height: self.minimum_height
                            orientation: "vertical"

                    Label:
                        text: "خدمات اليوم"
                        size_hint_y: None
                        height: "24dp"
                        bold: True
                    RecycleView:
                        id: svcs_rv
                        viewclass: "RVLabel"
                        RecycleBoxLayout:
                            default_size: None, dp(32)
                            default_size_hint: 1, None
                            size_hint_y: None
                            height: self.minimum_height
                            orientation: "vertical"

                    Label:
                        text: "اضغط مطولاً على سطر لعرض التفاصيل والطباعة (في النسخة القادمة يمكن إضافة قائمة سياقية)."
                        font_size: "12sp"
                        size_hint_y: None
                        height: "36dp"

            TabbedPanelItem:
                text: "تقارير"
                BoxLayout:
                    orientation: "vertical"
                    spacing: "8dp"
                    GridLayout:
                        cols: 2
                        size_hint_y: None
                        height: "44dp"
                        spacing: "6dp"
                        TextInput:
                            id: rep_day
                            hint_text: "تاريخ يومي YYYY-MM-DD"
                            multiline: False
                            text: root.today_str
                        PrimaryButton:
                            text: "تقرير يومي"
                            on_release: root.show_daily(rep_day.text)

                        TextInput:
                            id: rep_month
                            hint_text: "شهر YYYY-MM"
                            multiline: False
                            text: root.month_str
                        PrimaryButton:
                            text: "تقرير شهري"
                            on_release: root.show_monthly(rep_month.text)

                    ScrollView:
                        do_scroll_x: False
                        Label:
                            id: rep_text
                            text: root.report_text
                            font_size: "13sp"
                            size_hint_y: None
                            text_size: self.width, None
                            height: self.texture_size[1] + dp(20)

            TabbedPanelItem:
                text: "إدارة"
                BoxLayout:
                    orientation: "vertical"
                    spacing: "8dp"
                    Label:
                        text: "هذه تبويب الإدارة يظهر فقط للمدير في النسخة الحالية."
                        size_hint_y: None
                        height: "28dp"
                    BoxLayout:
                        size_hint_y: None
                        height: "44dp"
                        spacing: "6dp"
                        PrimaryButton:
                            text: "تحديث أسعار الفئات"
                            on_release: root.admin_popup_categories()
                        PrimaryButton:
                            text: "إدارة المستخدمين"
                            on_release: root.admin_popup_users()
"""

class RVLabel(Label):
    pass

def normalize_phone(s: str) -> str:
    if not s:
        return ""
    s = s.strip()
    s = re.sub(r"[^\d+]", "", s)
    return s

def fmt_money(x):
    try:
        return f"{float(x):.2f}".rstrip("0").rstrip(".")
    except Exception:
        return str(x)

def seed(con):
    cur = con.cursor()
    cur.execute("SELECT COUNT(*) AS c FROM users")
    if cur.fetchone()["c"] == 0:
        cur.execute("INSERT INTO users (username,password_hash,full_name,role) VALUES (?,?,?,?)",
                    ("admin", hash_password("admin123"), "المدير", "ADMIN"))
        cur.execute("INSERT INTO users (username,password_hash,full_name,role) VALUES (?,?,?,?)",
                    ("cashier", hash_password("cashier123"), "موظف", "CASHIER"))

    cats = [("١ ميغا",18),("٢ ميغا",24),("٤ ميغا",38),("٨ ميغا",58)]
    for n,p in cats:
        cur.execute("INSERT OR IGNORE INTO bill_categories (name, default_price) VALUES (?,?)", (n,p))

    services = ["فواتير هاتف","شحن رصيد","شحن جملة سددلي","جوازات سفر","برمجة راوتر","فواتير كهرباء","فواتير ماء","أخرى"]
    for s in services:
        cur.execute("INSERT OR IGNORE INTO services (name, default_price) VALUES (?,0)", (s,))
    con.commit()

class LoginScreen(Screen):
    def do_login(self, username, password):
        self.ids.err.text = ""
        username = (username or "").strip()
        if not username or not password:
            self.ids.err.text = "أدخل اسم المستخدم وكلمة المرور."
            return
        con = connect()
        cur = con.cursor()
        cur.execute("SELECT * FROM users WHERE username=? AND is_active=1", (username,))
        row = cur.fetchone()
        con.close()
        if not row or not verify_password(password, row["password_hash"]):
            self.ids.err.text = "بيانات الدخول غير صحيحة."
            return
        app = App.get_running_app()
        app.user = dict(row)
        app.sm.current = "main"
        app.sm.get_screen("main").on_enter()

class MainScreen(Screen):
    user = DictProperty({})
    user_label = StringProperty("")
    cat_names = ListProperty([])
    svc_names = ListProperty([])
    cat_default = StringProperty("")
    svc_default = StringProperty("")
    amount_text = StringProperty("")
    total_text = StringProperty("0")
    svc_price_text = StringProperty("0")
    report_text = StringProperty("")
    today_str = StringProperty(date.today().isoformat())
    month_str = StringProperty(date.today().strftime("%Y-%m"))

    def digits_filter(self, substring, from_undo=False):
        # allow digits and plus
        ok = "".join([c for c in substring if c.isdigit() or c == "+"])
        return ok

    def on_enter(self, *args):
        app = App.get_running_app()
        self.user = app.user or {}
        role = self.user.get("role","")
        self.user_label = f"{self.user.get('full_name','')} ({role})"
        self.load_categories()
        self.load_services()
        self.load_today("")
        # Hide admin tab if not admin (simple)
        # (TabbedPanelItem exists in kv; we just warn if not admin when opened)
        if role != "ADMIN":
            # Put simple note; actual hiding requires rebuilding panel; skip for simplicity
            pass

    def logout(self):
        App.get_running_app().sm.current = "login"

    def load_categories(self):
        con = connect()
        cur = con.cursor()
        cur.execute("SELECT * FROM bill_categories WHERE is_active=1 ORDER BY id")
        rows = [dict(r) for r in cur.fetchall()]
        con.close()
        self._cats = rows
        self.cat_names = [r["name"] for r in rows]
        if rows:
            self.cat_default = rows[0]["name"]
            self.amount_text = fmt_money(rows[0]["default_price"])
            self.update_total(self.amount_text, "0")

    def load_services(self):
        con = connect()
        cur = con.cursor()
        cur.execute("SELECT * FROM services WHERE is_active=1 ORDER BY id")
        rows = [dict(r) for r in cur.fetchall()]
        con.close()
        self._svcs = rows
        self.svc_names = [r["name"] for r in rows]
        if rows:
            self.svc_default = rows[0]["name"]
            self.svc_price_text = fmt_money(rows[0]["default_price"])

    def on_cat_selected(self, cat_name):
        for c in getattr(self, "_cats", []):
            if c["name"] == cat_name:
                self.amount_text = fmt_money(c["default_price"])
                self.update_total(self.amount_text, "0")
                break

    def on_svc_selected(self, svc_name):
        for s in getattr(self, "_svcs", []):
            if s["name"] == svc_name:
                self.svc_price_text = fmt_money(s["default_price"])
                break

    def update_total(self, amount_text, comm_text):
        try:
            amt = float(amount_text or 0)
        except:
            amt = 0.0
        try:
            com = float(comm_text or 0)
        except:
            com = 0.0
        self.total_text = fmt_money(max(0.0, amt + com))

    def save_bill(self, cat_name, bill_ref, contact, amount, comm, cash_state, notes, add_another=False):
        cat_id = None
        for c in getattr(self, "_cats", []):
            if c["name"] == cat_name:
                cat_id = c["id"]
                break
        if cat_id is None:
            self._popup("خطأ", "اختر فئة صحيحة.")
            return
        contact = normalize_phone(contact)
        try:
            amt = float(amount)
            com = float(comm or 0)
        except:
            self._popup("خطأ", "أدخل القيمة والعمولة بشكل صحيح.")
            return
        if amt < 0 or com < 0:
            self._popup("خطأ", "لا يمكن إدخال قيم سالبة.")
            return
        pay_type = "CASH" if cash_state == "down" else "CREDIT"
        total = amt + com

        con = connect()
        cur = con.cursor()
        cur.execute("""
            INSERT INTO bill_payments (user_id, category_id, bill_ref, contact_number,
                                      bill_amount, commission_amount, customer_total,
                                      payment_type, notes)
            VALUES (?,?,?,?,?,?,?,?,?)
        """, (self.user["id"], cat_id, bill_ref.strip(), contact, amt, com, total, pay_type, (notes or "").strip()))
        bid = cur.lastrowid
        con.commit()
        con.close()

        self._popup("تم", f"تم حفظ الفاتورة رقم {bid}.")
        self.load_today("")
        # PDF + share option
        self._bill_pdf_and_share(bid)

        if add_another:
            self.ids.bill_ref.text = ""
            self.ids.contact.text = ""
            self.ids.comm.text = ""
            self.ids.notes.text = ""
            self.ids.contact.focus = True

    def save_service(self, svc_name, contact, price, cash_state, notes, add_another=False):
        svc_id = None
        for s in getattr(self, "_svcs", []):
            if s["name"] == svc_name:
                svc_id = s["id"]
                break
        if svc_id is None:
            self._popup("خطأ", "اختر خدمة صحيحة.")
            return
        contact = normalize_phone(contact)
        try:
            p = float(price)
        except:
            self._popup("خطأ", "أدخل كلفة الخدمة بشكل صحيح.")
            return
        if p < 0:
            self._popup("خطأ", "لا يمكن إدخال قيمة سالبة.")
            return
        pay_type = "CASH" if cash_state == "down" else "CREDIT"

        con = connect()
        cur = con.cursor()
        cur.execute("""
            INSERT INTO service_transactions (user_id, service_id, contact_number,
                                             service_price, payment_type, notes)
            VALUES (?,?,?,?,?,?)
        """, (self.user["id"], svc_id, contact, p, pay_type, (notes or "").strip()))
        sid = cur.lastrowid
        con.commit()
        con.close()

        self._popup("تم", f"تم حفظ الخدمة رقم {sid}.")
        self.load_today("")
        self._service_pdf_and_share(sid)

        if add_another:
            self.ids.s_contact.text = ""
            self.ids.s_notes.text = ""
            self.ids.s_contact.focus = True

    def load_today(self, q):
        q = normalize_phone(q)
        start, end = day_bounds(date.today())
        con = connect()
        cur = con.cursor()

        # bills
        sql = """
        SELECT bp.id, bp.created_at, bc.name AS category_name, bp.contact_number,
               bp.customer_total, bp.payment_type
        FROM bill_payments bp
        JOIN bill_categories bc ON bc.id = bp.category_id
        WHERE bp.created_at BETWEEN ? AND ?
        """
        params = [start, end]
        if q:
            sql += " AND bp.contact_number LIKE ?"
            params.append(f"%{q}%")
        sql += " ORDER BY bp.id DESC LIMIT 60"
        cur.execute(sql, params)
        bills = cur.fetchall()

        # services
        sql2 = """
        SELECT st.id, st.created_at, s.name AS service_name, st.contact_number,
               st.service_price, st.payment_type
        FROM service_transactions st
        JOIN services s ON s.id = st.service_id
        WHERE st.created_at BETWEEN ? AND ?
        """
        params2 = [start, end]
        if q:
            sql2 += " AND st.contact_number LIKE ?"
            params2.append(f"%{q}%")
        sql2 += " ORDER BY st.id DESC LIMIT 60"
        cur.execute(sql2, params2)
        svcs = cur.fetchall()

        con.close()

        bills_data = []
        for r in bills:
            pay = "نقد" if r["payment_type"]=="CASH" else "آجل"
            bills_data.append({"text": f"#{r['id']} | {r['created_at'][-8:]} | {r['category_name']} | {r['contact_number'] or ''} | إجمالي {fmt_money(r['customer_total'])} | {pay}"})
        svcs_data = []
        for r in svcs:
            pay = "نقد" if r["payment_type"]=="CASH" else "آجل"
            svcs_data.append({"text": f"#{r['id']} | {r['created_at'][-8:]} | {r['service_name']} | {r['contact_number'] or ''} | {fmt_money(r['service_price'])} | {pay}"})

        self.ids.bills_rv.data = bills_data
        self.ids.svcs_rv.data = svcs_data

    def show_daily(self, day_str):
        try:
            d = datetime.strptime(day_str.strip(), "%Y-%m-%d").date()
        except:
            self._popup("خطأ", "صيغة التاريخ غير صحيحة.")
            return
        start, end = day_bounds(d)
        self.report_text = self._build_report(start, end, f"تقرير يومي - {d.isoformat()}")

    def show_monthly(self, month_str):
        try:
            y, m = month_str.strip().split("-")
            y, m = int(y), int(m)
            start, end = month_bounds(y, m)
        except:
            self._popup("خطأ", "صيغة الشهر غير صحيحة.")
            return
        self.report_text = self._build_report(start, end, f"تقرير شهري - {y:04d}-{m:02d}")

    def _build_report(self, start, end, title):
        con = connect()
        cur = con.cursor()
        cur.execute("""
        SELECT COUNT(*) AS cnt, COALESCE(SUM(bill_amount),0) AS sum_amount,
               COALESCE(SUM(commission_amount),0) AS sum_comm
        FROM bill_payments WHERE created_at BETWEEN ? AND ?
        """, (start,end))
        b = cur.fetchone()
        cur.execute("""
        SELECT COUNT(*) AS cnt, COALESCE(SUM(service_price),0) AS sum_price
        FROM service_transactions WHERE created_at BETWEEN ? AND ?
        """, (start,end))
        s = cur.fetchone()

        cur.execute("""
        SELECT payment_type, COUNT(*) AS cnt, COALESCE(SUM(commission_amount),0) AS profit
        FROM bill_payments WHERE created_at BETWEEN ? AND ? GROUP BY payment_type
        """, (start,end))
        bills_split = {r["payment_type"]: r for r in cur.fetchall()}
        cur.execute("""
        SELECT payment_type, COUNT(*) AS cnt, COALESCE(SUM(service_price),0) AS income
        FROM service_transactions WHERE created_at BETWEEN ? AND ? GROUP BY payment_type
        """, (start,end))
        svc_split = {r["payment_type"]: r for r in cur.fetchall()}

        con.close()

        def split_line(label, dct, key, field):
            r = dct.get(key)
            if not r:
                return f"{label}: 0 | 0"
            return f"{label}: {r['cnt']} | {fmt_money(r[field])}"

        total = float(b["sum_comm"]) + float(s["sum_price"])
        lines = []
        lines.append(f"{SHOP_NAME}")
        lines.append("="*34)
        lines.append(title)
        lines.append(f"من {start} إلى {end}")
        lines.append("")
        lines.append(f"الفواتير: {b['cnt']} | أرباح العمولات: {fmt_money(b['sum_comm'])}")
        lines.append(f"الخدمات: {s['cnt']} | دخل الخدمات: {fmt_money(s['sum_price'])}")
        lines.append(f"إجمالي دخل المحل: {fmt_money(total)}")
        lines.append("")
        lines.append("فواتير - نقد/آجل")
        lines.append(split_line("نقداً", bills_split, "CASH", "profit"))
        lines.append(split_line("آجل", bills_split, "CREDIT", "profit"))
        lines.append("")
        lines.append("خدمات - نقد/آجل")
        lines.append(split_line("نقداً", svc_split, "CASH", "income"))
        lines.append(split_line("آجل", svc_split, "CREDIT", "income"))
        return "\n".join(lines)

    def _bill_pdf_and_share(self, bill_id: int):
        con = connect()
        cur = con.cursor()
        cur.execute("""
        SELECT bp.id, bp.created_at, u.full_name, bc.name AS category_name,
               bp.bill_ref, bp.contact_number, bp.bill_amount, bp.commission_amount,
               bp.customer_total, bp.payment_type, bp.notes
        FROM bill_payments bp
        JOIN users u ON u.id = bp.user_id
        JOIN bill_categories bc ON bc.id = bp.category_id
        WHERE bp.id=?
        """, (bill_id,))
        row = cur.fetchone()
        con.close()
        if not row:
            return
        out = Path(tempfile.gettempdir()) / f"bill_{bill_id}.pdf"
        build_bill_receipt_pdf(out, dict(row))
        self._popup_pdf_actions(out)

    def _service_pdf_and_share(self, sid: int):
        con = connect()
        cur = con.cursor()
        cur.execute("""
        SELECT st.id, st.created_at, u.full_name, s.name AS service_name,
               st.contact_number, st.service_price, st.payment_type, st.notes
        FROM service_transactions st
        JOIN users u ON u.id = st.user_id
        JOIN services s ON s.id = st.service_id
        WHERE st.id=?
        """, (sid,))
        row = cur.fetchone()
        con.close()
        if not row:
            return
        out = Path(tempfile.gettempdir()) / f"service_{sid}.pdf"
        build_service_receipt_pdf(out, dict(row))
        self._popup_pdf_actions(out)

    def _popup_pdf_actions(self, pdf_path: Path):
        box = BoxLayout(orientation="vertical", padding=10, spacing=8)
        box.add_widget(Label(text=f"تم توليد PDF:\n{pdf_path}", halign="center"))
        btns = BoxLayout(size_hint_y=None, height="44dp", spacing=8)
        from kivy.uix.button import Button
        btn_open = Button(text="فتح")
        btn_share = Button(text="مشاركة")
        btn_close = Button(text="إغلاق")
        btns.add_widget(btn_open)
        btns.add_widget(btn_share)
        btns.add_widget(btn_close)
        box.add_widget(btns)
        pop = Popup(title="PDF", content=box, size_hint=(0.9, 0.4))

        def do_open(*_):
            # على أندرويد غالباً يفتح عبر Intent (plyer ليس مضموناً في كل الأجهزة)
            try:
                os.system(f'xdg-open "{pdf_path}"')
            except Exception:
                pass

        def do_share(*_):
            if share:
                try:
                    share.share(filepath=str(pdf_path), title="مشاركة إيصال")
                except Exception:
                    self._popup("تنبيه", "تعذر المشاركة على هذا الجهاز.")
            else:
                self._popup("تنبيه", "ميزة المشاركة غير متاحة في بيئتك الحالية.")

        btn_open.bind(on_release=lambda *_: do_open())
        btn_share.bind(on_release=lambda *_: do_share())
        btn_close.bind(on_release=lambda *_: pop.dismiss())
        pop.open()

    def admin_popup_categories(self):
        if self.user.get("role") != "ADMIN":
            self._popup("تنبيه", "هذه الميزة للمدير فقط.")
            return
        con = connect()
        cur = con.cursor()
        cur.execute("SELECT id, name, default_price FROM bill_categories ORDER BY id")
        rows = [dict(r) for r in cur.fetchall()]
        con.close()

        box = BoxLayout(orientation="vertical", padding=10, spacing=6)
        box.add_widget(Label(text="تعديل السعر الافتراضي: أدخل رقم بجانب الفئة ثم حفظ."))

        from kivy.uix.gridlayout import GridLayout
        from kivy.uix.textinput import TextInput
        grid = GridLayout(cols=2, spacing=6, size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        inputs = {}
        for r in rows:
            grid.add_widget(Label(text=r["name"]))
            ti = TextInput(text=fmt_money(r["default_price"]), multiline=False, input_filter="float")
            inputs[r["id"]] = ti
            grid.add_widget(ti)
        box.add_widget(grid)

        from kivy.uix.button import Button
        btns = BoxLayout(size_hint_y=None, height="44dp", spacing=8)
        btn_save = Button(text="حفظ")
        btn_close = Button(text="إغلاق")
        btns.add_widget(btn_save); btns.add_widget(btn_close)
        box.add_widget(btns)

        pop = Popup(title="أسعار الفئات", content=box, size_hint=(0.95, 0.8))

        def do_save(*_):
            con = connect()
            cur = con.cursor()
            for cid, ti in inputs.items():
                try:
                    p = float(ti.text or 0)
                except:
                    p = 0.0
                cur.execute("UPDATE bill_categories SET default_price=? WHERE id=?", (p, cid))
            con.commit(); con.close()
            self.load_categories()
            pop.dismiss()
            self._popup("تم", "تم حفظ الأسعار.")

        btn_save.bind(on_release=do_save)
        btn_close.bind(on_release=lambda *_: pop.dismiss())
        pop.open()

    def admin_popup_users(self):
        if self.user.get("role") != "ADMIN":
            self._popup("تنبيه", "هذه الميزة للمدير فقط.")
            return
        # simple: add user
        from kivy.uix.textinput import TextInput
        from kivy.uix.spinner import Spinner
        from kivy.uix.button import Button
        box = BoxLayout(orientation="vertical", padding=10, spacing=6)
        box.add_widget(Label(text="إضافة مستخدم جديد (أو تحديث كلمة المرور لنفس الـ username)."))

        u = TextInput(hint_text="username", multiline=False)
        n = TextInput(hint_text="الاسم", multiline=False)
        p = TextInput(hint_text="كلمة المرور", multiline=False, password=True)
        r = Spinner(text="CASHIER", values=["ADMIN","CASHIER"])
        box.add_widget(u); box.add_widget(n); box.add_widget(p); box.add_widget(r)

        btns = BoxLayout(size_hint_y=None, height="44dp", spacing=8)
        btn_save = Button(text="حفظ")
        btn_close = Button(text="إغلاق")
        btns.add_widget(btn_save); btns.add_widget(btn_close)
        box.add_widget(btns)

        pop = Popup(title="المستخدمون", content=box, size_hint=(0.9, 0.7))

        def do_save(*_):
            username = u.text.strip()
            if not username or not p.text:
                self._popup("خطأ", "أدخل username وكلمة المرور.")
                return
            fullname = n.text.strip() or username
            con = connect(); cur = con.cursor()
            cur.execute("""
            INSERT INTO users (username,password_hash,full_name,role,is_active)
            VALUES (?,?,?,?,1)
            ON CONFLICT(username) DO UPDATE SET
              password_hash=excluded.password_hash,
              full_name=excluded.full_name,
              role=excluded.role,
              is_active=1
            """, (username, hash_password(p.text), fullname, r.text))
            con.commit(); con.close()
            pop.dismiss()
            self._popup("تم", "تم حفظ المستخدم.")

        btn_save.bind(on_release=do_save)
        btn_close.bind(on_release=lambda *_: pop.dismiss())
        pop.open()

    def _popup(self, title, msg):
        Popup(title=title, content=Label(text=msg), size_hint=(0.85, 0.35)).open()

class MaktabaApp(App):
    shop_name = SHOP_NAME
    user = DictProperty({})

    def build(self):
        init_db(seed)
        Builder.load_string(KV)
        self.sm = ScreenManager()
        self.sm.add_widget(LoginScreen())
        self.sm.add_widget(MainScreen())
        return self.sm

if __name__ == "__main__":
    MaktabaApp().run()
