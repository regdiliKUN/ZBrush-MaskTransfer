"""真人头测试。 make: 给导出的原头加上只开放嘴唇的遮罩 -> in/head_src.obj；check: 核对投射结果并出图。
用法: python head_case.py make 结果目录 | check 结果目录 输出.png"""
import os, sys
import numpy as np
from head_view import load, view
HERE = os.path.dirname(os.path.abspath(__file__))


def lips(v):
    return ((v[:, 0] / 0.1) ** 2 + ((v[:, 1] + 0.087) / 0.046) ** 2 < 1) & (v[:, 2] > 0.2)


d = sys.argv[2]
if sys.argv[1] == "make":
    v, _, _ = load(d + "/G_s0.obj")
    m = lips(v)
    print("open points", m.sum(), "of", len(v))
    k = 0
    with open(HERE + "/in/head_src.obj", "w", newline="\n") as out:
        for l in open(d + "/G_s0.obj", errors="replace"):
            if l.startswith("#MRGB "):
                x = l[6:].strip()
                vals = [x[i:i + 8] for i in range(0, len(x), 8)]
                l = "#MRGB " + "".join(("ff" if m[k + i] else "00") + c[2:] for i, c in enumerate(vals)) + "\n"
                k += len(vals)
            out.write(l)
else:
    from scipy.spatial import cKDTree
    sv, sf, sc = load(d + "/G_s0.obj"); v0, f0, c0 = load(d + "/G_t0.obj"); v1, f1, c1 = load(d + "/G_t1.obj"); v3, f3, c3 = load(d + "/G_t3paint.obj")
    s1v, _, s1c = load(d + "/G_s1.obj")
    print("源 %d 点，目标 %d 点" % (len(sv), len(v0)))
    print("源 顶点/颜色/遮罩不变:", np.array_equal(sv, s1v), np.array_equal(sc, s1c))
    print("目标 顶点/面/颜色不变:", np.array_equal(v0, v1), np.array_equal(f0, f1), np.array_equal(c0[:, 1:], c1[:, 1:]))
    smask = sc[:, 0] < 128
    t = cKDTree(sv)
    _, i = t.query(v1)
    want = smask[i]
    # 离源遮罩边界不到约 1 个源网格边长的点不计
    db = cKDTree(sv[~smask]).query(v1)[0]; dm = cKDTree(sv[smask]).query(v1)[0]
    far = np.maximum(db, dm) > 0.012
    got = c1[:, 0] < 128
    bad = far & (got != want)
    print("目标遮罩：开放 %d 点；离边界较远的 %d 点里不符 %d 个" % ((~got).sum(), far.sum(), bad.sum()))
    if bad.any():
        print("  不符位置范围", v1[bad].min(0).round(3), v1[bad].max(0).round(3), "其中应遮未遮", (bad & want).sum())
    ch = (c1[:, 1:] != c3[:, 1:]).any(1)
    print("仅颜色投射：改色 %d 点，其中被遮住却改色 %d 个" % (ch.sum(), (ch & got).sum()))
    box = [-0.4, 0.4, -0.35, 0.35]
    ims = [view(sv, sf, sc, box), view(v1, f1, c1, box), view(v3, f3, np.c_[np.full(len(c3), 255), c3[:, 1:]], box)]
    from PIL import Image
    im = Image.new("RGB", (sum(x.size[0] for x in ims) + 20, ims[0].size[1]), (255, 255, 255))
    x = 0
    for q in ims:
        im.paste(q, (x, 0)); x += q.size[0] + 10
    im.save(sys.argv[3])
