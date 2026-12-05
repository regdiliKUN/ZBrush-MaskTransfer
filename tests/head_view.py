"""把导出的头部 OBJ 画成正面图（点云加法线明暗）。用法: python head_view.py a.obj [b.obj ...] 输出.png [x0 x1 y0 y1]"""
import sys
import numpy as np
from PIL import Image, ImageDraw


def load(p):
    v, f, c = [], [], []
    for l in open(p, errors="replace"):
        if l.startswith("v "):
            v.append([float(x) for x in l.split()[1:4]])
        elif l.startswith("f "):
            t = [int(x.split("/")[0]) - 1 for x in l.split()[1:]]
            f.append(t if len(t) == 4 else t + [t[-1]])
        elif l.startswith("#MRGB "):
            x = l[6:].strip()
            c += [x[i:i + 8] for i in range(0, len(x), 8)]
    c = np.array([[int(x[i:i + 2], 16) for i in (0, 2, 4, 6)] for x in c]) if c else None
    return np.array(v), np.array(f), c


def view(v, f, c, box, size=700, front=1):
    n = np.zeros_like(v)
    a = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]])
    a = np.where(np.abs(a).sum(1, keepdims=True) > 0, a, np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]]))
    cen = v[f].mean(1)
    l = np.linalg.norm(a, axis=1, keepdims=True); l[l == 0] = 1
    a = a / l
    if (a * (cen - v.mean(0))).sum() < 0:
        a = -a
    keep = a[:, 2] * front > 0
    x0, x1, y0, y1 = box
    k = size / max(x1 - x0, y1 - y0)
    im = Image.new("RGB", (int((x1 - x0) * k), int((y1 - y0) * k)), (20, 20, 20))
    d = ImageDraw.Draw(im)
    idx = np.where(keep)[0]
    idx = idx[np.argsort(cen[idx, 2] * front)]
    for i in idx:
        p = v[f[i]]
        if p[:, 0].max() < x0 or p[:, 0].min() > x1 or p[:, 1].max() < y0 or p[:, 1].min() > y1:
            continue
        s = 0.25 + 0.75 * abs(a[i, 2]) * (0.75 + 0.25 * a[i, 1])
        col = np.array([200, 200, 200]) if c is None else c[f[i], 1:].mean(0)
        if c is not None:
            col = col * (0.35 + 0.65 * c[f[i], 0].mean() / 255)     # 遮罩画暗
        d.polygon([((q[0] - x0) * k, (y1 - q[1]) * k) for q in p], fill=tuple(int(min(255, t * s)) for t in col))
    return im


if __name__ == "__main__":
    args = sys.argv[1:]
    objs = [a for a in args if a.endswith(".obj")]
    out = [a for a in args if a.endswith(".png")][0]
    box = [float(a) for a in args[args.index(out) + 1:]]
    ims = []
    for o in objs:
        v, f, c = load(o)
        print(o.split("/")[-1], len(v), "pts", v.min(0).round(3), v.max(0).round(3))
        b = box or [v[:, 0].min(), v[:, 0].max(), v[:, 1].min(), v[:, 1].max()]
        ims.append(view(v, f, c, b))
    w = sum(i.size[0] for i in ims) + 10 * (len(ims) - 1)
    im = Image.new("RGB", (w, max(i.size[1] for i in ims)), (255, 255, 255))
    x = 0
    for i in ims:
        im.paste(i, (x, 0)); x += i.size[0] + 10
    im.save(out)
