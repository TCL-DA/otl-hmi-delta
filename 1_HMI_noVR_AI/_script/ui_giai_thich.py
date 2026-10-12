# -*- coding: utf-8 -*-
"""Z42 (10/10/2026 tối) — MÀN GIẢI THÍCH các thông số cài đặt.
Chủ máy: "làm thêm vài màn hình giải thích các thông số cài đặt nhé, nhớ là dùng skill UI/UX promax".
Bốn trang Thông số (5 Mở cửa / bù gas · 24 Nạp / khói / tách đá · 25 Điều khiển / đầu đốt · 30 Cân và hút liệu) mỗi trang có thêm
nút "Giải thích" ở hàng đầu -> mở MÀN GIẢI THÍCH riêng (32..35): cùng lưới thẻ, cùng thứ tự, cùng tên thông số với trang nguồn;
mỗi thẻ nói thông số ĐIỀU KHIỂN GÌ và đặt cao / thấp thì SAO. Nội dung soạn từ firmware (Program.h, RoR_Control.h,
AnalogConfig.h) + .claude/skills/rang-ca-phe/references/registers-M.md — không ghi trị mặc định (mỗi máy một khác).

Soát ui-ux-pro-max (luật -> chỗ áp):
  · progressive-disclosure   trang thông số giữ gọn (ô nhập + dải cho phép); lời giải thích dài nằm ở màn riêng, một chạm là tới
  · consistency              thẻ giải thích nằm ĐÚNG VỊ TRÍ của thông số trên trang nguồn (trái -> phải, trên -> dưới), cùng tên
  · back-behavior / escape-routes   nút 'Quay lại' về đúng trang vừa rời; 'Vận hành' vẫn ở góc trái như mọi màn cài đặt
  · nav-label-icon           nút Giải thích có icon dấu hỏi khối đặc + nhãn chữ (không icon trơ)
  · readable-font-size / line-length-control   chữ thân 16 px, 36..40 ký tự / dòng, tối đa 4 dòng / thẻ (trang 3 × 3)
  · color-accessible-pairs   chữ thân ink-2 #474D55 trên thẻ trắng 8,6 : 1 · tiêu đề ink 16,9 : 1
  · truncation-strategy      chữ dài thì NGẮT DÒNG ở dấu cách (kit tự ngắt); không vừa thẻ là DỪNG dựng, không cắt cụt
  · touch-target-size / touch-spacing   nút 84 × 70, khe 14 px tới nút bên cạnh (VDI 3850: 15 mm / 3 mm)
  · weight-hierarchy         tên thông số 16 đậm + vạch đỏ OTL 4 × 18, lời giải thích 16 thường
Chuẩn máy thắng chuẩn web: không dùng tooltip / hover (màn cảm ứng găng tay), không cuộn (Delta không cuộn chữ) -> chia 4 màn.

Kỹ thuật: màn giải thích = bản chép màn 24 (cùng hàng đầu, tấm nền đáy), xoá phần thân, dựng thẻ mới. Dock màn phông 26 thêm
CLOSESUBSCREEN cho 4 màn mới (bấm Hồ sơ / Cảnh báo lúc màn giải thích đang mở thì nó đóng theo)."""
import sys

import theme_otl as T
import ui_kit_v28 as K
import ui_otl_style as OS
import ui_tai_khoan as TK
from ui_kit_v28 import W

sys.path.insert(0, 'F:/Project/112_Quanly/mcp-dpa')
import dpa_macro_compiler as MC  # noqa: E402
import t_alarm_macro as TM  # noqa: E402

MAN_MAU = '24'
MAN_PHONG = '26'
COT = (8, 349, 690)
RONG = 326
HANG = {3: ((86, 218), (228, 360), (370, 502)),          # 3 hàng: đúng lưới thẻ của trang 24 / 25
        2: ((86, 276), (286, 502)),                      # hàng 2 của trang 5 mang tên hai dòng + lời dài hơn
        1: ((86, 262),)}
CO_TIEU_DE = 22                                            # cỡ chữ tiêu đề màn (bước font Noto đã đặt)

# (tên EN, tên VI) của thẻ PHẢI trùng tên thông số trên trang nguồn ('|' = xuống dòng) — dung() đối chiếu, lệch là dừng.
TRANG = [
    {'nguon': '5', 'moi': '32', 'ten': 'Guide doors gas', 'ten_vi': 'Giai thich cua bu gas', 'hang': 2,
     'tieu_de': ('Guide · Doors, gas offset', 'Giải thích · Mở cửa, bù gas'),
     'the': [
         ('Charge door open duration (s)', 'Thời gian mở cửa nạp (s)',
          'How long the charge door stays open while the beans fall into the drum; then it closes by itself. Too short: beans are '
          'left in the hopper. Too long: heat escapes through the open door.',
          'Thời gian cửa nạp mở để hạt rơi vào lồng, hết giờ cửa tự đóng. Quá ngắn: hạt còn sót trên phễu. Quá dài: nhiệt thoát '
          'qua cửa đang mở.'),
         ('Drum door open duration (s)', 'Thời gian mở cửa trống (s)',
          'How long the drum door stays open at drop so that all beans fall into the cooling tray; then it closes by itself. '
          'Too short: beans stay in the drum and burn into the next batch.',
          'Thời gian cửa trống mở khi xả để hạt rơi hết xuống khay làm nguội, hết giờ cửa tự đóng. Quá ngắn: hạt còn sót trong '
          'lồng, cháy lẫn sang mẻ sau.'),
         ('Cooling tray discharge duration (s)', 'Thời gian mở cửa xả khay (s)',
          'How long the cooling tray door stays open to push the cooled beans out; then it closes by itself. Set it long enough '
          'for the mixer to empty the whole tray.',
          'Thời gian cửa khay làm nguội mở để đẩy hạt đã nguội ra ngoài, hết giờ cửa tự đóng. Đặt đủ dài để tay đảo gạt hết hạt '
          'khỏi khay.'),
         ('Auto gas correction limit|before DE (%)', 'Trần bù gas tự động|trước DE (%)',
          'AUTO roast only. When BT drifts away from the saved profile, the machine adds or removes gas step by step. This is '
          'the largest correction allowed before DE (yellow). Higher: follows the curve more closely, but gas swings more.',
          'Chỉ dùng khi rang AUTO. Khi BT lệch khỏi hồ sơ mẫu, máy tự cộng / trừ gas từng bậc. Đây là mức bù lớn nhất được phép '
          'trước DE (chuyển vàng). Đặt cao: bám đường mẫu sát hơn nhưng gas dao động nhiều hơn.'),
         ('Auto gas correction limit|DE to FCs (%)', 'Trần bù gas tự động|từ DE tới FCs (%)',
          'Largest gas correction allowed from DE (yellow) to FCs (first crack). Raise it if the roast keeps lagging behind the '
          'profile in this phase; lower it if gas keeps swinging up and down.',
          'Mức bù gas lớn nhất được phép từ DE (chuyển vàng) tới FCs (nổ lần 1). Tăng nếu mẻ rang cứ chậm hơn hồ sơ mẫu ở đoạn '
          'này; giảm nếu gas lên xuống liên tục.'),
         ('Auto gas correction limit|after FCs (%)', 'Trần bù gas tự động|sau FCs (%)',
          'Largest gas correction allowed after FCs, during development. The machine corrects in 5 % steps. A large value lets '
          'gas jump late in the roast; keep it low for a steady finish.',
          'Mức bù gas lớn nhất được phép sau FCs, trong giai đoạn phát triển. Máy bù theo bậc 5 %. Đặt lớn thì gas có thể nhảy '
          'mạnh cuối mẻ; đặt thấp để đoạn cuối ổn định.'),
     ]},
    {'nguon': '24', 'moi': '33', 'ten': 'Guide charge destoner', 'ten_vi': 'Giai thich nap khoi tach da', 'hang': 3,
     'tieu_de': ('Guide · Charge, destoner', 'Giải thích · Nạp, khói, tách đá'),
     'the': [
         ('Charge temperature tolerance (°C)', 'Dung sai nhiệt độ nạp (°C)',
          'Auto charge: the charge door opens when BT is within ± this value of the charge temperature. Larger: charges '
          'sooner, less exact.',
          'Nạp tự động: cửa nạp mở khi BT nằm trong ± giá trị này quanh nhiệt độ nạp. Đặt lớn: nạp sớm hơn, kém chính xác hơn.'),
         ('Gas while heating to charge (%)', 'Gas khi gia nhiệt chờ nạp (%)',
          'Gas level used while the drum heats back up to the charge temperature. Higher: shorter wait between batches, but '
          'easier to overshoot.',
          'Mức gas dùng khi lồng nóng trở lại tới nhiệt độ nạp. Đặt cao: chờ giữa hai mẻ ngắn hơn nhưng dễ vọt quá nhiệt nạp.'),
         ('Gas restart temperature drop (°C)', 'Độ giảm nhiệt để bật lại gas (°C)',
          'After Start, gas stays off until BT has fallen this far below the charge temperature. Then the burner lights again '
          'and heats up to charge.',
          'Sau khi bấm Bắt đầu, gas tắt cho tới khi BT xuống thấp hơn nhiệt độ nạp đúng mức này. Khi đó bếp bật lại và gia '
          'nhiệt tới nhiệt nạp.'),
         ('Afterburner on temperature (°C)', 'Nhiệt độ bật đốt khói (°C)',
          'During a roast the afterburner switches on by itself when BT reaches this temperature. Lower: smoke is burnt '
          'earlier, more gas is used.',
          'Trong mẻ rang, buồng đốt khói tự bật khi BT đạt nhiệt độ này. Đặt thấp: đốt khói sớm hơn, tốn gas hơn.'),
         ('Afterburner run-on after drop (s)', 'Đốt khói chạy thêm sau khi xả (s)',
          'After drop the afterburner keeps running this long to burn the remaining smoke, then switches off. 0 = it switches '
          'off right at drop.',
          'Sau khi xả, buồng đốt khói chạy thêm đúng thời gian này để đốt hết khói còn lại rồi tự tắt. 0 = tắt ngay lúc xả.'),
         ('Early cooling offset (°C)', 'Độ lệch bật làm nguội sớm (°C)',
          'The cooling fan and mixer start this many °C before the drop temperature, so the tray already moves air when the '
          'beans arrive. 0 = off.',
          'Quạt làm nguội và tay đảo bật trước nhiệt độ xả đúng mức này, để khay đã có gió khi hạt rơi xuống. 0 = không bật sớm.'),
         ('Destoner run time (s)', 'Thời gian chạy tách đá (s)',
          'How long the destoner runs in the cooling sequence; then it stops by itself. 0 = the destoner does not start by '
          'itself.',
          'Thời gian máy tách đá chạy trong chuỗi làm nguội, hết giờ tự dừng. 0 = máy tách đá không tự chạy.'),
         ('Destoner lead time (s)', 'Bật tách đá trước khi hết giờ (s)',
          'The destoner starts this many seconds before the cooling time ends, so it runs at full speed when the tray door '
          'opens.',
          'Máy tách đá bật trước khi hết giờ làm nguội đúng số giây này, để đã chạy đủ tốc độ khi cửa khay mở.'),
         ('Maximum gas limit (%)', 'Trần gas (%)',
          'Scales the gas valve: a 100 % gas command opens the valve only to this level. In AUTO roast the limit saved with '
          'the profile applies if it is lower.',
          'Co thang van gas: lệnh gas 100 % chỉ mở van tới mức này. Khi rang AUTO, máy dùng trần lưu trong hồ sơ nếu trần đó '
          'thấp hơn.'),
     ]},
    {'nguon': '25', 'moi': '34', 'ten': 'Guide controller burner', 'ten_vi': 'Giai thich dieu khien dau dot', 'hang': 3,
     'tieu_de': ('Guide · Controller, burner', 'Giải thích · Điều khiển, đầu đốt'),
     'the': [
         ('BT / ET read register', 'Thanh ghi đọc BT / ET',
          'Modbus register the board reads from the BT and ET temperature controllers. Factory setting: change it only when '
          'the controller model changes.',
          'Thanh ghi Modbus mà board đọc từ hai đồng hồ nhiệt BT và ET. Cài đặt gốc của nhà máy: chỉ đổi khi thay loại đồng hồ '
          'khác.'),
         ('BT controller setpoint (°C)', 'Giá trị đặt đồng hồ BT (°C)',
          'Setpoint (SV) the board writes into the BT temperature controller and reports to the PC software.',
          'Giá trị đặt (SV) mà board ghi vào đồng hồ nhiệt BT và gửi lên phần mềm máy tính.'),
         ('BT setpoint register', 'Thanh ghi giá trị đặt BT',
          'Modbus register of the BT controller that receives the setpoint. Factory setting: change it only with the '
          'controller manual at hand.',
          'Thanh ghi Modbus của đồng hồ BT nhận giá trị đặt. Cài đặt gốc: chỉ đổi khi có tài liệu của đồng hồ trong tay.'),
         ('PC Modbus slave ID', 'Địa chỉ Modbus của PC',
          'Address of this machine on the PC link (Artisan, OTL Roast Lab). It must be the same as in the PC software.',
          'Địa chỉ của máy trên đường nối máy tính (Artisan, OTL Roast Lab). Phải trùng với cài đặt trong phần mềm.'),
         ('PC Modbus baud rate', 'Tốc độ Modbus của PC (baud)',
          'Speed of the PC link. It must be the same as in the PC software. No data on the PC after a change: restart the '
          'machine.',
          'Tốc độ đường nối máy tính. Phải trùng với cài đặt trong phần mềm. Đổi xong mà máy tính không có số liệu: tắt bật lại '
          'máy.'),
         ('Auto batch repeat count', 'Số mẻ lặp tự động',
          'AUTO roast with auto loader: number of batches roasted in a row. It counts down after every batch; at 1 the '
          'machine stops after the drop.',
          'Rang AUTO có hút liệu tự động: số mẻ rang liên tiếp. Xong mỗi mẻ giảm 1; còn 1 thì máy dừng sau khi xả.'),
         ('Auto gas off at drop / stop', 'Tự tắt gas khi xả / dừng',
          'On: the burner switches off at drop and when the program stops. Off: the flame stays on to keep the drum hot for '
          'the next batch.',
          'Bật: bếp tự tắt khi xả và khi dừng chương trình. Tắt: giữ lửa để lồng còn nóng cho mẻ sau.'),
         ('Premix burner', 'Đầu đốt premix',
          'On for a premix burner: the roast does not wait for the flame signal and gas is limited to 50 %. Set it to match '
          'the burner fitted on the machine.',
          'Bật khi máy lắp đầu đốt premix: không chờ tín hiệu lửa và gas giới hạn tối đa 50 %. Đặt đúng theo đầu đốt đang lắp '
          'trên máy.'),
         ('Vacuum pressure control', 'Điều áp hút (PID gió)',
          'On: the exhaust fan adjusts itself to hold the vacuum setpoint (Pa) on the operate screen. Off: the fan runs at '
          'the air % you set.',
          'Bật: quạt hút tự chỉnh để giữ áp hút đặt (Pa) trên màn vận hành. Tắt: quạt chạy theo % gió bạn đặt.'),
     ]},
    {'nguon': '30', 'moi': '35', 'ten': 'Guide scale loader', 'ten_vi': 'Giai thich can hut lieu', 'hang': 1,
     'tieu_de': ('Guide · Scale and loader', 'Giải thích · Cân và hút liệu'),
     'the': [
         ('Min. weight left to load (kg)', 'Còn lại tối thiểu để hút (kg)',
          'When loading reaches the target weight and the scale still shows more than this, the loader stops normally. At or '
          'below it the bin counts as nearly empty: the loader keeps blowing to clear the pipe.',
          'Khi hút đủ cân mà cân còn trên mức này, hút liệu dừng bình thường. Bằng hoặc thấp hơn thì coi như thùng gần hết: '
          'máy thổi tiếp để sạch đường ống.'),
         ('Feeder blow time (s)', 'Thời gian thổi cấp liệu (s)',
          'Longest time the loader runs after it is switched on; then it stops by itself. In auto loading, a stop by time '
          'before the weight is reached raises a loader fault. Set 0 for no time limit.',
          'Thời gian dài nhất hút liệu chạy sau khi bật, hết giờ tự dừng. Khi hút tự động, dừng do hết giờ mà chưa đủ cân sẽ '
          'báo lỗi hút liệu. 0 = không giới hạn thời gian.'),
         (None, None,
          ('The # sign', 'Dấu #'),
          ('A # in a value box means the stored value is outside the allowed range. Tap the box and enter a value inside the '
           'range shown next to it.',
           'Dấu # trong ô số nghĩa là giá trị đang lưu nằm ngoài dải cho phép. Chạm vào ô và nhập một giá trị trong dải ghi '
           'bên cạnh.')),
     ]},
]


def _hop(el):
    return tuple(int(float(W.getk(el, k) or 0)) for k in ('X', 'Y', 'Width', 'Height'))


def _kieu(el):
    return (W.getk(el, 'Type') or '') + '.' + (W.getk(el, 'SubType') or '')


def _tim(kit, sid, dk):
    kit.flush()
    return [i for i in range(kit.n(sid)) if dk(kit.el(sid, i)[0], kit.el(sid, i)[1])]


def _mot(kit, sid, dk, ten):
    ra = _tim(kit, sid, dk)
    if len(ra) != 1:
        raise K.LoiKit('Z42 màn %s: %s — thấy %d phần tử' % (sid, ten, len(ra)))
    return ra[0]


def _chu(sts, lang=0):
    return (W.getstr(sts[0], 'wTextLen%d' % lang) or '') if sts else ''


def _vach(kit, sid, x, y):
    """Vạch đỏ OTL 4 × 18 trước tên thông số (như tiêu đề thẻ màn Cài đặt — ui_otl_style.vach_tieu_de)."""
    b = kit.op('copy_element', sid='2', index=kit.idx('2', '9'), to_screen=sid, x=x, y=y, props={'Width': 4, 'Height': 18})['to']['index']
    kit.op('set_prop', sid=sid, index=b, props={'RoundRadius': 2, 'RoundRadiusLTVar': 2, 'RoundRadiusRTVar': 2,
                                                'RoundRadiusLBVar': 2, 'RoundRadiusRBVar': 2, 'antialiasing': 1})
    OS._to(kit, sid, b, T.DO, T.DO)
    return b


SVG_DAU_HOI = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" '
               'stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/>'
               '<path d="M9.09 9a3 3 0 0 1 5.83 1c0 2-3 3-3 3"/><path d="M12 17h.01"/></svg>')   # lucide circle-help (ISC)


def _ve_nut_giai_thich(w, h):
    """Mặt nút đầu màn CÙNG KIỂU các nút bên cạnh (System / Back / Next — ui_parts_v28.o_dieu_huong): ô trắng viền line-ctrl,
    icon NÉT 2 px cỡ 28 ở trên (icon-style-consistent: cả hàng một kiểu nét, không chen icon khối đặc)."""
    import ui_parts_v28 as P
    sys.path.insert(0, K.TK + '/icons')
    import ve_icon
    from PIL import Image

    def ve(d, S):
        P._khung(d, S, w, h, 'card', 'line-ctrl', 1, P.BO['nut'])
        ic = ve_icon.ve(SVG_DAU_HOI, 28, K.mau('ink')).resize((28 * S, 28 * S), Image.LANCZOS)
        d._image.paste(ic, (int((w - 28) / 2.0 * S), 8 * S), ic)
    return ve


def _ten_man(kit, sid_dich):
    """GoToScreenName mà các nút sẵn có đang dùng cho màn sid_dich."""
    for s in map(str, W.screen_ids(kit.ini)):
        for el, _ in W.elements_of(kit.ini, s):
            el = bytes(el)
            if W.getk(el, 'GoToScreenID') == str(sid_dich) and (W.getk(el, 'GoToScreenName') or '') not in ('', 'None'):
                return W.getk(el, 'GoToScreenName')
    return 'Screen_%s' % sid_dich


def _doi_chieu_ten(kit, tr):
    """Tên thẻ giải thích phải trùng tên thông số đang có trên trang nguồn (đổi tên một bên là dừng dựng)."""
    kit.flush()
    co = set()
    for el, sts in W.elements_of(kit.ini, tr['nguon']):
        el, sts = bytes(el), [bytes(s) for s in sts]
        if _kieu(el) == '10.6' and sts and W.getk(sts[0], 'FontBold') == '1':
            co.add((_chu(sts, 0).replace('\r\n', '|'), _chu(sts, 1).replace('\r\n', '|')))
    thieu = [(en, vi) for en, vi, _b0, _b1 in tr['the'] if en and (en, vi) not in co]
    if thieu:
        raise K.LoiKit('Z42 trang %s: tên thông số trên màn giải thích không còn khớp trang nguồn: %r' % (tr['nguon'], thieu))


def man_giai_thich(kit, tr):
    sid, src = tr['moi'], tr['nguon']
    if sid in map(str, W.screen_ids(kit.ini)):
        raise K.LoiKit('Z42: màn %s đã có' % sid)
    _doi_chieu_ten(kit, tr)
    kit.op('clone_screen', sid=MAN_MAU, new_id=int(sid), name_en=tr['ten'], name_vi=tr['ten_vi'])
    kit.flush()
    giu = {}
    for i in range(kit.n(sid)):
        el, sts = kit.el(sid, i)
        h, ty = _hop(el), _kieu(el)
        if ty == '10.2' and h == (0, 0, 1024, 514):
            giu['nen'] = i
        elif h[1] < 50 and h[0] >= 730:
            giu.setdefault('dai', []).append(i)                         # dải trạng thái (nền + viên chế độ + huy hiệu)
        elif ty == '1.10' and W.getk(el, 'GoToScreenID') == '2' and h == (8, 8, 86, 70):
            giu['ve'] = i
        elif ty == '10.6' and h == (10, 51, 82, 20):
            giu['ve_nhan'] = i
        elif ty == '1.10' and h == (564, 8, 70, 70):
            giu['lai'] = i
        elif ty == '10.6' and h == (566, 51, 66, 20):
            giu['lai_nhan'] = i
        elif ty == '10.6' and h == (106, 8, 346, 70):
            giu['tieu_de'] = i
    thieu = [k_ for k_ in ('nen', 'dai', 've', 've_nhan', 'lai', 'lai_nhan', 'tieu_de') if k_ not in giu]
    if thieu:
        raise K.LoiKit('Z42: màn mẫu %s thiếu %r' % (MAN_MAU, thieu))
    de = set(giu['dai']) | {giu[k_] for k_ in giu if k_ != 'dai'}
    pid = {k_: kit.pid(sid, giu[k_]) for k_ in giu if k_ != 'dai'}
    for i in sorted(set(range(kit.n(sid))) - de, reverse=True):
        kit.op('delete_element', sid=sid, index=i)
    kit.flush()
    ix = {k_: kit.idx(sid, p) for k_, p in pid.items()}
    # hàng đầu: 'Quay lại' về đúng trang nguồn (ô phải cùng), tiêu đề một dòng
    kit.hop(sid, ix['lai'], (648, 8, 718, 78))
    kit.op('set_prop', sid=sid, index=ix['lai'], props={'GoToScreenID': src, 'GoToScreenName': _ten_man(kit, src)})
    TK._mo_ta(kit, sid, ix['lai'], ('Back to settings page %s' % src, 'Ve trang thong so %s' % src))
    kit.hop(sid, ix['lai_nhan'], (650, 51, 716, 71))
    kit.text(sid, ix['lai_nhan'], en='Back', vi='Quay lại')
    kit.hop(sid, ix['tieu_de'], (106, 8, 634, 78))
    for t in tr['tieu_de']:
        if K.rong_chu(t, CO_TIEU_DE, 1, 0, 'chay', True) > 634 - 106 - 6:
            raise K.LoiKit('Z42: tiêu đề %r không vừa một dòng' % t)
    kit.text(sid, ix['tieu_de'], en=tr['tieu_de'][0], vi=tr['tieu_de'][1])
    # thẻ: mẫu hình 10.2 = tấm nền của chính màn (mẫu v26 2:20 không còn ở R0 — như ui_zoom.nen_day_man_phu)
    # chữ: mẫu chữ tĩnh = nhãn 'Quay lại' của chính màn (mẫu v26 2:27 cũng không còn) -> chữ tĩnh THẬT, không ẩn / hiện theo bit
    cu = {k_: K.MAU_THE.get(k_) for k_ in ('khoi', 'chu')}
    K.MAU_THE['khoi'] = (sid, kit.pid(sid, ix['nen']))
    K.MAU_THE['chu'] = (sid, kit.pid(sid, ix['lai_nhan']))
    try:
        hang = HANG[tr['hang']]
        for k_, the in enumerate(tr['the']):
            x = COT[k_ % 3]
            y0, y1 = hang[k_ // 3]
            if the[0] is None:                                           # thẻ ghi chú chung (không ứng với một thông số)
                (en, vi), (b_en, b_vi) = the[2], the[3]
            else:
                en, vi, b_en, b_vi = the
            en, vi = en.replace('|', '\r\n'), vi.replace('|', '\r\n')
            dong = max(en.count('\r\n'), vi.count('\r\n')) + 1
            kit.khoi(sid, (x, y0, x + RONG, y1), 'card', 'line-card', vai='the-giai-thich')
            # Z43 (11/10/2026): BỎ vạch đỏ 4 × 18 trước tên thông số — chủ máy cấm vạch màu trang trí; chữ dời về lề thẻ 12
            cao_td = dong * K.buoc_dong(16)
            kit.them_chu(sid, (x + 12, y0 + 8, x + RONG - 12, y0 + 8 + cao_td), en, vi, 'nhan-dam', 'ink', 'tl' if dong > 1 else 'l',
                         nen='card')
            kit.them_chu(sid, (x + 12, y0 + 12 + cao_td, x + RONG - 12, y1 - 6), b_en, b_vi, 'nhan', 'ink-2', 'tl', nen='card')
    finally:
        K.MAU_THE.update(cu)
    kit.flush()
    return len(tr['the'])


def nut_giai_thich(kit, tr):
    """Nút 'Giải thích' 84 × 70 trên hàng đầu trang nguồn, ngay trước nút đầu tiên của hàng (khe 14 px); tiêu đề thu hẹp,
    dài quá thì xuống hai dòng sau dấu '·'."""
    sid = tr['nguon']
    kit.flush()
    nut = [i for i in range(kit.n(sid)) if _kieu(kit.el(sid, i)[0]) == '1.10' and _hop(kit.el(sid, i)[0])[1] == 8
           and W.getk(kit.el(sid, i)[0], 'GoToScreenID') != '2']
    if not nut:
        raise K.LoiKit('Z42 màn %s: không thấy nút đầu màn để làm mẫu' % sid)
    x_dau = min(_hop(kit.el(sid, i)[0])[0] for i in nut)                 # mép trái của nút đầu tiên (System 466 / Settings 634)
    mau = [i for i in nut if _hop(kit.el(sid, i)[0])[2:] == (84, 70)] or nut
    x0 = x_dau - 14 - 84
    i_td = _mot(kit, sid, lambda e, s: _kieu(e) == '10.6' and _hop(e)[:2] == (106, 8) and _hop(e)[3] == 70, 'tiêu đề')
    rong = x0 - 14 - 106
    el, sts = kit.el(sid, i_td)
    moi = []
    for lang in (0, 1):
        t = _chu(sts, lang)
        if K.rong_chu(t, CO_TIEU_DE, 1, 0, 'chay', True) > rong - 6:
            if ' · ' not in t:
                raise K.LoiKit('Z42 màn %s: tiêu đề %r không vừa %d px và không có dấu · để ngắt' % (sid, t, rong))
            t = t.replace(' · ', ' ·\r\n', 1)
            if max(K.rong_chu(d, CO_TIEU_DE, 1, 0, 'chay', True) for d in t.split('\r\n')) > rong - 6:
                raise K.LoiKit('Z42 màn %s: tiêu đề %r hai dòng vẫn không vừa %d px' % (sid, t, rong))
        moi.append(t)
    kit.hop(sid, i_td, (106, 8, 106 + rong, 78))
    kit.text(sid, i_td, en=moi[0], vi=moi[1])
    i = kit.op('copy_element', sid=sid, index=mau[0], to_screen=sid, x=x0, y=8,
               props={'Width': 84, 'Height': 70, 'GoToScreenID': tr['moi'], 'GoToScreenName': tr['ten']})['to']['index']
    kit.dat_anh(sid, i, kit.mat_anh('dau-giai-thich_84x70', 84, 70, _ve_nut_giai_thich(84, 70), nen='page'))
    TK._mo_ta(kit, sid, i, ('Open guide', 'Mo giai thich'))
    i_nhan = _tim(kit, sid, lambda e, s_: _kieu(e) == '10.6' and _hop(e)[1] == 51 and _hop(e)[3] == 20)[0]   # nhãn nút sẵn có làm mẫu
    cu = K.MAU_THE.get('chu')
    K.MAU_THE['chu'] = (sid, kit.pid(sid, i_nhan))
    try:
        kit.them_chu(sid, (x0 + 2, 51, x0 + 82, 71), 'Guide', 'Giải thích', 'nhan', 'ink', 'c', mot_dong=True, nen='page')
    finally:
        K.MAU_THE['chu'] = cu
    kit.flush()
    return x0


def dong_theo_dock(kit):
    """Ba ô điều hướng của dock màn phông 26 (Cài đặt / Hồ sơ / Cảnh báo): Before Execute thêm CLOSESUBSCREEN cho 4 màn giải
    thích — bấm lúc màn giải thích đang mở thì nó đóng theo như mọi màn cài đặt khác."""
    them = ''.join('CLOSESUBSCREEN %s\n' % tr['moi'] for tr in TRANG)
    n = 0
    for x in (8, 108, 208):
        kit.flush()
        i = _mot(kit, MAN_PHONG, lambda e, s, x=x: W.getk(e, 'Type') == '1' and _hop(e) == (x, 522, 86, 70), 'ô điều hướng x=%d' % x)
        ini = bytes(kit.ini)
        mb = TM._find_block(ini, MAN_PHONG, i, 'BeforeExecMacro')
        cu = MC.decompile(ini[mb['body_a']:mb['body_a'] + mb['n']])
        if 'CLOSESUBSCREEN 24' not in cu:
            raise K.LoiKit('Z42 phông: Before Execute của ô x=%d khác mẫu:\n%s' % (x, cu))
        kit.ini, _ = TM.op_macro_write(kit.ini, cu.rstrip('\n') + '\n' + them, sid=MAN_PHONG, index=i, kind='BeforeExecMacro')
        kit.flush()
        n += 1
    return n


def den_cai_dat(kit):
    """nav-state-active: ô Cài đặt của thanh dưới phải SÁNG cả khi đang ở màn giải thích (soi HMIApp LO52: ô tối trong khi đang
    ở nhóm Cài đặt). Khối đèn ($941 gom rồi chép sang $940 — ui_phong.den_cai_dat) thêm dải màn 32..35, chèn TRƯỚC dòng chép.
    Dùng một cặp IF lồng >= / <= (5 dòng) thay vì 4 khối == (12 dòng): macro đồng hồ đã gần trần 512 dòng."""
    ids = sorted(int(tr['moi']) for tr in TRANG)
    if ids != list(range(ids[0], ids[0] + len(ids))):
        raise K.LoiKit('Z42: số màn giải thích không liền nhau %r' % ids)
    kit.flush()
    ini = bytes(kit.ini)
    mb = TM._find_block(ini, None, None, 'ClockMacro')
    s = MC.decompile(ini[mb['body_a']:mb['body_a'] + mb['n']])
    cu = '$940 = $941\n'
    if s.count(cu) != 1:
        raise K.LoiKit('Z42 macro đồng hồ: không thấy đúng một dòng %r (%d)' % (cu, s.count(cu)))
    them = ('IF {Link2}1@W40022 >= %d\n\tIF {Link2}1@W40022 <= %d\n\t\t$941 = 1\n\tENDIF\nENDIF\n' % (ids[0], ids[-1]))
    s = s.replace(cu, them + cu)
    so_dong = s.count('\n')
    if so_dong > 505:
        raise K.LoiKit('Z42: macro đồng hồ %d dòng — sát trần 512 của Delta' % so_dong)
    kit.ini, _ = TM.op_macro_write(kit.ini, s, kind='ClockMacro')
    kit.flush()
    return so_dong


def dung(kit):
    kit.flush()
    dem = {'man': [], 'the': 0, 'nut': []}
    for tr in TRANG:
        dem['the'] += man_giai_thich(kit, tr)
        dem['man'].append(tr['moi'])
    for tr in TRANG:                                                     # sau khi mọi màn mới đã có (GoTo cần màn đích tồn tại)
        dem['nut'].append('%s@x%d' % (tr['nguon'], nut_giai_thich(kit, tr)))
    dem['dock_dong_theo'] = dong_theo_dock(kit)
    dem['macro_dong_ho_dong'] = den_cai_dat(kit)
    return dem
