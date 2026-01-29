# -*- coding: utf-8 -*-
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from pathlib import Path

SHOP_NAME = "المكتبة الرقمية"

def _safe(s):
    return "" if s is None else str(s)

def build_bill_receipt_pdf(out_path: Path, row: dict):
    c = canvas.Canvas(str(out_path), pagesize=A4)
    width, height = A4
    y = height - 40
    c.setFont("Helvetica-Bold", 16)
    c.drawRightString(width - 40, y, SHOP_NAME)
    y -= 22
    c.setFont("Helvetica", 11)
    c.drawRightString(width - 40, y, "إيصال دفع فاتورة")
    y -= 18
    c.line(40, y, width - 40, y)
    y -= 18

    def line(label, value):
        nonlocal y
        c.setFont("Helvetica-Bold", 10)
        c.drawRightString(width - 40, y, f"{label}:")
        c.setFont("Helvetica", 10)
        c.drawRightString(width - 190, y, _safe(value))
        y -= 16

    line("رقم العملية", row["id"])
    line("التاريخ", row["created_at"])
    line("المستخدم", row["full_name"])
    line("الفئة", row["category_name"])
    line("رقم الفاتورة", row.get("bill_ref",""))
    line("رقم التواصل", row.get("contact_number",""))
    y -= 6
    c.line(40, y, width - 40, y)
    y -= 18
    line("قيمة الفاتورة", row["bill_amount"])
    line("العمولة", row["commission_amount"])
    line("الإجمالي", row["customer_total"])
    line("طريقة الدفع", "نقداً" if row["payment_type"] == "CASH" else "آجل")
    if row.get("notes"):
        y -= 6
        c.setFont("Helvetica-Bold", 10)
        c.drawRightString(width - 40, y, "ملاحظات:")
        y -= 14
        c.setFont("Helvetica", 10)
        c.drawRightString(width - 40, y, _safe(row["notes"])[:80])
        y -= 14

    y -= 10
    c.line(40, y, width - 40, y)
    y -= 24
    c.setFont("Helvetica", 10)
    c.drawCentredString(width/2, y, "شكراً لتعاملكم معنا")
    c.showPage()
    c.save()

def build_service_receipt_pdf(out_path: Path, row: dict):
    c = canvas.Canvas(str(out_path), pagesize=A4)
    width, height = A4
    y = height - 40
    c.setFont("Helvetica-Bold", 16)
    c.drawRightString(width - 40, y, SHOP_NAME)
    y -= 22
    c.setFont("Helvetica", 11)
    c.drawRightString(width - 40, y, "إيصال خدمة")
    y -= 18
    c.line(40, y, width - 40, y)
    y -= 18

    def line(label, value):
        nonlocal y
        c.setFont("Helvetica-Bold", 10)
        c.drawRightString(width - 40, y, f"{label}:")
        c.setFont("Helvetica", 10)
        c.drawRightString(width - 190, y, _safe(value))
        y -= 16

    line("رقم العملية", row["id"])
    line("التاريخ", row["created_at"])
    line("المستخدم", row["full_name"])
    line("الخدمة", row["service_name"])
    line("رقم التواصل", row.get("contact_number",""))
    y -= 6
    c.line(40, y, width - 40, y)
    y -= 18
    line("سعر الخدمة", row["service_price"])
    line("طريقة الدفع", "نقداً" if row["payment_type"] == "CASH" else "آجل")
    if row.get("notes"):
        y -= 6
        c.setFont("Helvetica-Bold", 10)
        c.drawRightString(width - 40, y, "ملاحظات:")
        y -= 14
        c.setFont("Helvetica", 10)
        c.drawRightString(width - 40, y, _safe(row["notes"])[:80])
        y -= 14

    y -= 10
    c.line(40, y, width - 40, y)
    y -= 24
    c.setFont("Helvetica", 10)
    c.drawCentredString(width/2, y, "شكراً لتعاملكم معنا")
    c.showPage()
    c.save()
