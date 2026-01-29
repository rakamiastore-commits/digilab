[app]
title = MaktabaDigital
package.name = maktabadigital
package.domain = org.example

source.dir = .
source.include_exts = py,kv,db,md,png,jpg,jpeg,txt
version = 0.1

requirements = python3,kivy,sqlite3,reportlab,plyer

orientation = portrait
fullscreen = 0

android.permissions = WRITE_EXTERNAL_STORAGE,READ_EXTERNAL_STORAGE
# For Android 13+ you might need to adjust permissions for files/sharing.

[buildozer]
log_level = 2
warn_on_root = 1
