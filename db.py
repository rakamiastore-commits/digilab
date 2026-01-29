# -*- coding: utf-8 -*-
import sqlite3
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
DB_FILE = APP_DIR / "maktaba.db"

SCHEMA = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS users (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  username      TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  full_name     TEXT NOT NULL,
  role          TEXT NOT NULL CHECK (role IN ('ADMIN','CASHIER')),
  is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0,1)),
  created_at    TEXT NOT NULL DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS bill_categories (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  name          TEXT NOT NULL UNIQUE,
  default_price REAL NOT NULL CHECK (default_price >= 0),
  is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0,1))
);

CREATE TABLE IF NOT EXISTS bill_payments (
  id                INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at        TEXT NOT NULL DEFAULT (datetime('now')),
  user_id           INTEGER NOT NULL,
  category_id       INTEGER NOT NULL,
  bill_ref          TEXT,
  contact_number    TEXT,
  bill_amount       REAL NOT NULL CHECK (bill_amount >= 0),
  commission_amount REAL NOT NULL CHECK (commission_amount >= 0),
  customer_total    REAL NOT NULL CHECK (customer_total >= 0),
  payment_type      TEXT NOT NULL CHECK (payment_type IN ('CASH','CREDIT')),
  notes             TEXT,
  FOREIGN KEY (user_id)     REFERENCES users(id),
  FOREIGN KEY (category_id) REFERENCES bill_categories(id)
);

CREATE TABLE IF NOT EXISTS services (
  id            INTEGER PRIMARY KEY AUTOINCREMENT,
  name          TEXT NOT NULL UNIQUE,
  default_price REAL NOT NULL DEFAULT 0 CHECK (default_price >= 0),
  is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0,1))
);

CREATE TABLE IF NOT EXISTS service_transactions (
  id             INTEGER PRIMARY KEY AUTOINCREMENT,
  created_at     TEXT NOT NULL DEFAULT (datetime('now')),
  user_id        INTEGER NOT NULL,
  service_id     INTEGER NOT NULL,
  contact_number TEXT,
  service_price  REAL NOT NULL CHECK (service_price >= 0),
  payment_type   TEXT NOT NULL CHECK (payment_type IN ('CASH','CREDIT')),
  notes          TEXT,
  FOREIGN KEY (user_id)    REFERENCES users(id),
  FOREIGN KEY (service_id) REFERENCES services(id)
);

CREATE INDEX IF NOT EXISTS idx_bill_contact ON bill_payments(contact_number);
CREATE INDEX IF NOT EXISTS idx_service_contact ON service_transactions(contact_number);
"""

def connect():
    con = sqlite3.connect(DB_FILE)
    con.row_factory = sqlite3.Row
    return con

def init_db(seed_fn):
    con = connect()
    con.executescript(SCHEMA)
    con.commit()
    seed_fn(con)
    con.commit()
    con.close()
