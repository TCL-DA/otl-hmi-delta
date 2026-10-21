# -*- coding: utf-8 -*-
"""21/10/2026 — vá HMI ĐỜI CMS của máy khách (M06 anh Hiếu, Ba Lan LvS, 30 kg cacao 010626) đi cùng firmware v3.14.0:
  1. Nút Xoá hồ sơ (màn 8): macro FILL($M100, 0, 30) luôn xoá TÊN hồ sơ 01 dù đang chọn ô khác -> xoá tên đúng ô W40016
     (cùng cách ui_sua_soat.xoa_ho_so của bản v28; tên ô n ở $M100 + 30·(n−1) như SubMacro 11).
  2. Cảnh báo mã 48–50, 413–421 (số 276–287) còn thiếu ở HMI Ba Lan / 010626 -> chép nguyên 12 nhóm khoá từ HMI M06 (091026,
     bản đã dựng từ chính HMI Ba Lan + 12 dòng). Đã có thì bỏ qua.
  3. --model-ws: bản THỬ cho panel bàn thử DOP-110WS (ModelName 268505088) — KHÔNG giao khách.
    python va_hmi_khach_2110.py <vào.dpa> <ra.dpa> [--model-ws]"""
import re
import sys

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_writer as W  # noqa: E402
import dpa_macro_compiler as MC  # noqa: E402
import t_alarm_macro as TM  # noqa: E402

HMI_M06 = 'F:/Project/113_HMI/2_HMI-110CS_30kg_M06-anh-Hieu/NAP-CAI-NAY_M06-anh-Hieu_30kg_HMI-110CS_v3.13.1_091026.dpa'
CB_MOI = range(276, 288)
MODEL_WS = '268505088'
XOA_CU = 'FILL($M100, 0, 30)'


def _khoi(ini, ten):
    for a, b, n in W.sections(ini):
        if n == ten:
            return a, b
    raise SystemExit('không thấy mục [%s]' % ten)


def _macro_sau(ini, sid, i):
    """Macro Sau-bấm của phần tử (chuỗi rỗng nếu không có)."""
    if (W.getk(bytes(W.elements_of(ini, sid)[i][0]), 'AfterExecMacroLen') or '0') == '0':
        return ''
    mb = TM._find_block(ini, sid, i, 'AfterExecMacro')
    return MC.decompile(ini[mb['body_a']:mb['body_a'] + mb['n']])


def xoa_ho_so(ini):
    ds = [i for i in range(len(W.elements_of(ini, '8'))) if XOA_CU in _macro_sau(ini, '8', i)]
    if len(ds) != 1:
        raise SystemExit('màn 8: thấy %d nút Xoá có %s (mong 1)' % (len(ds), XOA_CU))
    cu = _macro_sau(ini, '8', ds[0])
    chuoi = []
    for n in range(1, 31):
        chuoi.append('%s {Link2}1@W40016 == %d' % ('IF' if n == 1 else 'ELSEIF', n))
        chuoi.append('\tFILL($M%d, 0, 30)' % (100 + 30 * (n - 1)))
    chuoi += ['ENDIF', 'FILL($M1000, 0, 30)']
    moi = cu.replace(XOA_CU, '\n'.join(chuoi), 1)
    ini, _ = TM.op_macro_write(ini, moi, sid='8', index=ds[0], kind='AfterExecMacro')
    return ini


def nhom_canh_bao(blk, no):
    """(đầu, cuối) của đoạn khoá thuộc cảnh báo số no trong khối [Alarm] (từ AlarmEnable<no> tới trước AlarmEnable<no+1>)."""
    a = blk.find(b'\r\nAlarmEnable%03d=' % no)
    if a < 0:
        return None
    b = blk.find(b'\r\nAlarmEnable%03d=' % (no + 1), a + 1)
    if b < 0:
        m = re.search(rb'\r\nAlarmGroup0%03d=[^\r]*' % no, blk[a:])
        b = a + m.end()
    return a, b


def them_canh_bao(ini):
    a, b = _khoi(ini, 'Alarm')
    blk = bytes(ini[a:b])
    if nhom_canh_bao(blk, CB_MOI[0]):
        return ini, 0
    _h, mau = W.decode(HMI_M06)
    ma, mb_ = _khoi(mau, 'Alarm')
    nguon = bytes(mau[ma:mb_])
    doan = b''.join(nguon[x:y] for x, y in (nhom_canh_bao(nguon, n) for n in CB_MOI))
    cuoi = nhom_canh_bao(blk, CB_MOI[0] - 1)
    if not cuoi:
        raise SystemExit('HMI đích không có cảnh báo số %d — khác khuôn bảng cảnh báo CMS' % (CB_MOI[0] - 1))
    blk = blk[:cuoi[1]] + doan + blk[cuoi[1]:]
    return ini[:a] + blk + ini[b:], len(CB_MOI)


def lam(vao, ra, model_ws=False):
    head, ini = W.decode(vao)
    ini = xoa_ho_so(ini)
    ini, n_cb = them_canh_bao(ini)
    if model_ws:
        ini = re.sub(rb'(\r\nModelName=)\d+', lambda m: m.group(1) + MODEL_WS.encode(), ini, count=1)
    W.save(ra, head, ini, src=vao)
    v = W.validate(ra)
    return {'ra': ra, 'canh_bao_them': n_cb, 'model_ws': model_ws, 'validate': v.get('ok') if isinstance(v, dict) else v}


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    print(lam(sys.argv[1], sys.argv[2], '--model-ws' in sys.argv))
