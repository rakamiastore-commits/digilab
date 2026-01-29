# -*- coding: utf-8 -*-
from datetime import datetime, date
import calendar

def day_bounds(d: date):
    start = datetime(d.year, d.month, d.day, 0, 0, 0).strftime("%Y-%m-%d %H:%M:%S")
    end = datetime(d.year, d.month, d.day, 23, 59, 59).strftime("%Y-%m-%d %H:%M:%S")
    return start, end

def month_bounds(year: int, month: int):
    last_day = calendar.monthrange(year, month)[1]
    start = datetime(year, month, 1, 0, 0, 0).strftime("%Y-%m-%d %H:%M:%S")
    end = datetime(year, month, last_day, 23, 59, 59).strftime("%Y-%m-%d %H:%M:%S")
    return start, end
