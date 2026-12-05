"""生成测试网格：源（UV 球，带遮罩）和目标（四边球，拓扑不同，带自己的颜色）。

遮罩约定（2025 实测）：#MRGB 每点 MMRRGGBB，MM=ff 未遮罩，MM=00 完全遮住。
源：除"嘴唇"区域外全部遮住；嘴唇 = 球面前方下部一块。
用法: python make_meshes.py 输出目录
"""
import math, os, sys


def lips(p):
    x, y, z = p
    return z > 0.55 and -0.55 < y < -0.15 and abs(x) < 0.6


def uv_sphere(nu=48, nv=32):
    v = [(0.0, 1.0, 0.0)]
    for j in range(1, nv):
        th = math.pi * j / nv
        for i in range(nu):
            ph = 2 * math.pi * i / nu
            v.append((math.sin(th) * math.sin(ph), math.cos(th), math.sin(th) * math.cos(ph)))
    v.append((0.0, -1.0, 0.0))
    f = []
    for i in range(nu):
        f.append((1, 2 + (i + 1) % nu, 2 + i))
    for j in range(nv - 2):
        a = 2 + j * nu
        b = a + nu
        for i in range(nu):
            i2 = (i + 1) % nu
            f.append((a + i, a + i2, b + i2, b + i))
    last = len(v)
    a = 2 + (nv - 2) * nu
    for i in range(nu):
        f.append((a + i, a + (i + 1) % nu, last))
    return v, [tuple(reversed(t)) for t in f]  # outward normals


def quad_sphere(n=26):
    """立方体每面 n×n 网格投影到球面（共享边上的点合并）。"""
    idx = {}
    v = []
    f = []

    def pid(p):
        k = tuple(round(c, 6) for c in p)
        if k not in idx:
            idx[k] = len(v) + 1
            l = math.sqrt(sum(c * c for c in p))
            v.append(tuple(c / l for c in p))
        return idx[k]

    faces = [((1, 0, 0), (0, 1, 0), (0, 0, 1)), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)),
             ((0, 1, 0), (0, 0, 1), (1, 0, 0)), ((0, -1, 0), (1, 0, 0), (0, 0, 1)),
             ((0, 0, 1), (1, 0, 0), (0, 1, 0)), ((0, 0, -1), (0, 1, 0), (1, 0, 0))]
    for nrm, a, b in faces:
        grid = [[pid(tuple(nrm[k] + a[k] * (2 * i / n - 1) + b[k] * (2 * j / n - 1) for k in range(3)))
                 for j in range(n + 1)] for i in range(n + 1)]
        for i in range(n):
            for j in range(n):
                f.append((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    return v, f


def write(path, v, f, vals, group=None):
    with open(path, "w", newline="\n") as fp:
        for p in v:
            fp.write("v %.6f %.6f %.6f\n" % p)
        fp.write("# The following MRGB block contains ZBrush Vertex Color (Polypaint) and masking output "
                 "as 4 hexadecimal values per vertex. The vertex color format is MMRRGGBB with up to 64 "
                 "entries per MRGB line.\n")
        for s in range(0, len(vals), 64):
            fp.write("#MRGB " + "".join(vals[s:s + 64]) + "\n")
        fp.write("# End of MRGB block \n")
        faces = [f] if group is None else [[t for t in f if group(t) == g] for g in (0, 1)]
        for n, part in enumerate(faces):
            if group is not None:
                fp.write("g part%d\n" % n)
            for t in part:
                fp.write("f " + " ".join(str(i) for i in t) + "\n")


def old_mask(p):
    """目标的旧遮罩：x 从 0.2 到 0.7 的渐变软边（ff 开放，00 遮住）。"""
    return "%02x" % round(255 * (1 - min(1, max(0, (p[0] - 0.2) / 0.5))))


if __name__ == "__main__":
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    v, f = uv_sphere()
    # 源：绿色；嘴唇以外遮住（MM=00），嘴唇开放（MM=ff）
    write(os.path.join(out, "mt_src.obj"), v, f, [("ff" if lips(p) else "00") + "30c040" for p in v])
    v, f = quad_sphere()
    # 目标：每点颜色都不同，旧遮罩是软边，两个多边形组；放大 2% 表示贴合但不重合，mt_far 放大 60% 表示投不到
    vals = [old_mask(p) + "".join("%02x" % round(127 + 120 * c) for c in p) for p in v]
    grp = lambda t: int(sum(v[i - 1][1] for i in t) > 0)
    for name, k in (("mt_tgt.obj", 1.02), ("mt_far.obj", 1.6)):
        write(os.path.join(out, name), [tuple(c * k for c in p) for p in v], f, vals, grp)
    # 只有前半球贴合，后半球（z<-0.2）离源很远
    write(os.path.join(out, "mt_part.obj"), [tuple(c * (1.02 if p[2] > -0.2 else 1.6) for c in p) for p in v], f, vals, grp)
    print(out)
