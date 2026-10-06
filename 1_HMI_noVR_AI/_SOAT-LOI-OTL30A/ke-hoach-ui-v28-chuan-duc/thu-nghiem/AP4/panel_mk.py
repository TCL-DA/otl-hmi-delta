# -*- coding: utf-8 -*-
"""Mật khẩu VNC của panel cho các script chụp / chạm (L47): đọc biến môi trường OTL_PANEL_MK — KHÔNG ghi mật khẩu thật vào repo.
Chưa đặt biến thì dùng mặc định Delta (panel chưa đổi mật khẩu). Sau khi đổi mật khẩu trong DIAScreen và nạp:
    PowerShell:  $env:OTL_PANEL_MK = '<mật khẩu mới>'      (VNC chuẩn chỉ dùng 8 ký tự đầu)"""
import os

MK = os.environ.get('OTL_PANEL_MK') or '12345678'
