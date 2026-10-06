# -*- coding: utf-8 -*-
"""PH-39 — THÍ NGHIỆM một lần biên dịch: đèn 2.1 (chép v26 2:36) đọc những dạng địa chỉ nào thì DIAScreen nhận.

Mỗi biến thể là một đèn ở toạ độ riêng trên màn thử 92 của bản OTL30A-T-PH39.dpa (bản sao v26, không ghi v26).
Biên dịch xong đọc bảng Output: dòng 'Element address input error' nằm ngay SAU dòng phần tử bị lỗi.

    python thi_nghiem_ph39.py dung      dựng bản thí nghiệm + ghi ph39_bien-the.json
    python thi_nghiem_ph39.py doc <output.txt>   đối chiếu Output đã lưu với bảng biến thể
"""
import json
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')
HERE = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, 'F:/Project/113_HMI/1_HMI_noVR_AI/_script')
import ui_kit_v28 as K  # noqa: E402

BAN = HERE + '/../OTL30A-T-PH39.dpa'
BANG = HERE + '/ph39_bien-the.json'
T = '92'
# (mã, ReadVar, MemLen, ReadMemType hoặc None = giữ, dự đoán)
BT = [
    ('V0', '{Link2}1@W40015', 1, None, 'nhận — đèn word như v26 (mốc đầu)'),
    ('V1', '{Link2}1@B13', 0, None, 'nhận — coil của link, kiểu bit'),
    ('V2', '{Link2}1@B13', 1, None, 'LỖI — coil nhưng kiểu word (lần dịch 1)'),
    ('V3', '{Link2}1@W40015.1', 0, None, 'LỖI — link Modbus Slave không có bit-trong-word (lần dịch 3)'),
    ('V4', '$995.0', 0, None, 'nhận — bit của ô nhớ trong như ví dụ Delta'),
    ('V5', '$995', 1, None, 'nhận — word ô nhớ trong'),
    ('V6', '{Link2}1@W40015', 0, None, '? — word nhưng kiểu bit'),
    ('V7', '{Link2}1@B13', 0, 1, 'nhận — như V1, ReadMemType = 1 (xem khoá này có nghĩa không)'),
    ('V8', '$995', 0, None, '? — word ô nhớ trong nhưng kiểu bit'),
    ('V9', '{Link2}1@W40015', 1, None, 'nhận — mốc cuối'),
]


def dung():
    k = K.Kit28()
    k.op('clone_screen', sid='23', new_id=T, name_en='PH39', name_vi='PH39')
    for j in reversed(range(k.n(T))):
        k.op('delete_element', sid=T, index=j)
    bang = []
    for n, (ma, dc, ml, mt, du_doan) in enumerate(BT):
        x, y = 20 + 100 * n, 40 + 30 * (n % 2)
        i = k.op('copy_element', sid='2', index=k.idx('2', 36), to_screen=T, x=x, y=y)['to']['index']
        props = {'ReadVar': dc, 'MemLen': ml}
        if mt is not None:
            props['ReadMemType'] = mt
        k.op('set_prop', sid=T, index=i, props=props)
        bang.append({'ma': ma, 'xy': [x, y], 'ReadVar': dc, 'MemLen': ml, 'ReadMemType': mt, 'du_doan': du_doan})
        print('%s (%d, %d) %-22s MemLen=%s ReadMemType=%s — %s' % (ma, x, y, dc, ml, mt, du_doan))
    out, h = k.save(BAN)
    json.dump({'file': out, 'sha256_16': h, 'man': T, 'bien_the': bang}, open(BANG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('da dung', os.path.basename(out), h)


def doc(p):
    bang = json.load(open(BANG, encoding='utf-8'))
    tat_ca = open(p, encoding='utf-8', errors='replace').read().splitlines()
    dong = [d.strip().lstrip('>').strip() for d in tat_ca]
    # dia_loi_bien_dich.py in mỗi dòng khớp thành NHÓM 4 dòng liền nhau của bảng Output (dòng khớp + 3 dòng sau):
    # dòng ngay sau dòng phần tử chỉ đúng trong nhóm BẮT ĐẦU bằng chính phần tử đó.
    dau = next(i for i, d in enumerate(tat_ca) if 'dong khop' in d) + 1
    cuoi = next((i for i in range(dau, len(tat_ca)) if not tat_ca[i].lstrip().startswith('>')), len(tat_ca))
    nhom = [dong[i:i + 4] for i in range(dau, cuoi, 4)]
    kq = {}
    for b in bang['bien_the']:
        moc = 'Multistate Indicator (%d, %d)' % tuple(b['xy'])
        g = [n for n in nhom if n and n[0] == moc]
        if not g:
            kq[b['ma']] = 'KHÔNG THẤY DÒNG PHẦN TỬ'
            continue
        sau = g[0][1] if len(g[0]) > 1 else ''
        kq[b['ma']] = 'LỖI: ' + sau if re.search(r'(?i)error', sau) else 'nhận'
    for b in bang['bien_the']:
        print('%s %-22s MemLen=%s ReadMemType=%-4s -> %-40s | dự đoán: %s' % (b['ma'], b['ReadVar'], b['MemLen'], b['ReadMemType'], kq[b['ma']], b['du_doan']))
    tong = [d for d in dong if re.search(r'Find \d+ error', d)]
    print('tong:', tong[:2])
    bang['ket_qua'] = kq
    json.dump(bang, open(BANG, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'doc':
        doc(sys.argv[2])
    else:
        dung()
