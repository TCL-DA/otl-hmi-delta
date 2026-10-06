"""So mẻ rang ảo (log.csv của emu_server.py) với hồ sơ đích, in bảng lệch và vẽ biểu đồ.
    python so_sanh.py <log.csv> <hồ sơ N.csv> <ảnh ra.png>
"""
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402


def load_profile(p):
    txt = open(p, "rb").read().decode("latin1").replace("\r", "")
    out = {}
    for l in txt.split("\n")[2:]:
        r = l.split("\t")
        if l[:1].isdigit() and len(r) > 6 and r[1]:
            m, s = r[1].split(":")
            out[int(m) * 60 + int(s)] = (float(r[3]), float(r[6]))
    return out


def load_log(p):
    rows = []
    for l in open(p, encoding="utf-8").read().split("\n"):
        r = l.split(",")
        if len(r) > 11 and r[0][:1].isdigit():
            rows.append([float(x) if x not in ("", "None") else 0.0 for x in r[:12]])
    return rows


def main(log, prof, out):
    P, L = load_profile(prof), load_log(log)
    t0 = next(r[0] for r in L if r[7] > 0)                  # giây đầu tiên có hạt trong lồng = CHARGE
    roast = [(r[0] - t0, r[1], r[2], r[4]) for r in L if r[0] >= t0 - 60]
    end = max(P)
    print("giay   BT ao   BT ho so   lech   gas ao(DAC)   gas ho so")
    for t in list(range(0, int(roast[-1][0]) + 1, 60)):
        row = min(roast, key=lambda x: abs(x[0] - t))
        pb, pg = P[min(t, end)]
        print("%2d:%02d  %6.1f   %6.1f   %+5.1f      %5.1f        %4.0f%s" % (
            t // 60, t % 60, row[1], pb, row[1] - pb, row[3], pg, "  (hết hồ sơ)" if t > end else ""))
    fig, ax = plt.subplots(figsize=(11, 6), dpi=110)
    ax.plot([t / 60 for t in sorted(P)], [P[t][0] for t in sorted(P)], color="#1A1A1A", lw=2, label="BT hồ sơ (mẻ thật 18/04)")
    ax.plot([x[0] / 60 for x in roast], [x[1] for x in roast], color="#D32F2F", lw=2, label="BT mẻ ảo (firmware lái)")
    ax.plot([x[0] / 60 for x in roast], [x[2] for x in roast], color="#D32F2F", lw=1, ls=":", label="ET mẻ ảo")
    ax.set_xlabel("phút từ lúc nạp")
    ax.set_ylabel("°C")
    ax.set_ylim(0, 300)
    ax.grid(alpha=0.3)
    ax2 = ax.twinx()
    ax2.step([t / 60 for t in sorted(P)], [P[t][1] for t in sorted(P)], color="#6E7378", lw=1, label="gas hồ sơ %")
    ax2.step([x[0] / 60 for x in roast], [x[3] / 0.8 for x in roast], color="#E08A00", lw=1, label="gas firmware % (DAC/0,8)")
    ax2.set_ylim(0, 150)
    ax2.set_ylabel("gas %")
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="lower right", fontsize=9)
    ax.set_title("Rang thử trên mô phỏng: firmware AUTO theo hồ sơ 1.CSV — 03/10/2026")
    fig.tight_layout()
    fig.savefig(out)
    print("anh:", out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
