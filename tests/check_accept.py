"""逐位核对 accept.py 取回的结果。用法: python check_accept.py 结果目录"""
import math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from make_meshes import lips

D = sys.argv[1]
bad = []


def load(name):
    v, f, c = [], [], []
    for l in open(os.path.join(D, name + ".obj"), errors="replace"):
        if l.startswith("v "):
            v.append(l)
        elif l[:2] in ("f ", "g "):
            f.append(l)
        elif l.startswith("#MRGB "):
            x = l[6:].strip()
            c += [x[i:i + 8] for i in range(0, len(x), 8)]
    return v, f, c


def ok(name, cond, note=""):
    print("  %s %s %s" % ("OK  " if cond else "FAIL", name, note))
    if not cond:
        bad.append(name)


def rgb(c): return [x[2:] for x in c]
def msk(c): return [x[:2] for x in c]


def pts(v):
    out = []
    for l in v:
        p = [float(x) for x in l.split()[1:4]]
        n = math.sqrt(sum(x * x for x in p)) or 1
        out.append([x / n for x in p])
    return out


def edge(p):
    return min(abs(p[2] - .55), abs(p[1] + .55), abs(p[1] + .15), abs(abs(p[0]) - .6))


def same(a, b, label, mask=True):
    va, fa, ca = load(a); vb, fb, cb = load(b)
    ok(label + " 顶点逐位不变", va == vb, "%d 点" % len(va))
    ok(label + " 面和多边形组不变", fa == fb)
    ok(label + " 颜色逐位不变", rgb(ca) == rgb(cb), "" if ca else "(没有 PolyPaint)")
    if mask:
        ok(label + " 遮罩逐位不变", msk(ca) == msk(cb))


def transferred(case, invert=False, suffix="_t1"):
    v, _, c = load(case + suffix)
    if not c:
        return None
    good = wrong = 0
    for p, m in zip(pts(v), msk(c)):
        if edge(p) < .06:
            continue
        want_masked = (not lips(p)) != invert
        if (int(m, 16) < 128) == want_masked:
            good += 1
        else:
            wrong += 1
    ok(case + " 遮罩位置正确", wrong == 0 and good > 1000, "对 %d 错 %d" % (good, wrong))


log = open(os.path.join(D, "log.txt"), "rb").read().replace(b"\0", b"").decode("utf-8", "replace")
err = {}
for m in re.finditer(r"^(\w+) (run|undo) err=(\d+)", log, re.M):
    err.setdefault((m[1], m[2]), []).append(int(m[3]))
print("错误码:", err)
want = {("Z", "run"): [1], ("A", "run"): [0, 0], ("A", "undo"): [0, 12], ("E2", "run"): [2], ("E3", "run"): [3],
        ("N", "run"): [4], ("M", "run"): [4], ("B", "run"): [0], ("C", "run"): [0], ("C", "undo"): [0],
        ("D", "run"): [0], ("I", "run"): [0], ("L", "run"): [0], ("K", "run"): [14], ("H", "run"): [0], ("R", "run"): [13], ("P", "run"): [0], ("F", "run"): [6]}
for k, w in want.items():
    ok("%s %s 返回码 %s" % (k + (w,)), err.get(k) == w, "" if err.get(k) == w else "实际 %s" % err.get(k))
ok("模型名里的冒号已处理", re.findall(r"^colon (.*)$", log, re.M) == ["_a_b__c_", "_", "head"])
# UI / scene state identical before and after
for case in "ANMBCDILKHRPF":
    b = re.search(r"^%s state before (.*?)(?=^%s run)" % (case, case), log, re.M | re.S)
    a = re.search(r"^%s state after (.*?)(?=^\w+ (?:run|undo|state)|^DONE|\Z)" % case, log, re.M | re.S)
    ok(case + " 场景和界面设置还原", bool(a and b) and a[1].split() == b[1].split(),
       "" if a and b and a[1].split() == b[1].split() else "\n     前 %s\n     后 %s" % (b and b[1].split("\n"), a and a[1].split("\n")))
for case in "ABCDILPHNMKRF":
    same(case + "_s0", case + "_s1", case + " 源")
    same(case + "_t0", case + "_t1", case + " 目标", mask=case in "NMKRF")
for case in "ABCLH":
    transferred(case)
transferred("I", True)
# P: the far half is out of reach and must stay open
v, _, c = load("P_t1")
g = w = 0
for p, m in zip(pts(v), msk(c)):
    if abs(p[2] + .2) < .1 or (p[2] > -.2 and edge(p) < .06):
        continue
    if (int(m, 16) < 128) == (p[2] > -.2 and not lips(p)):
        g += 1
    else:
        w += 1
ok("P 投不到的后半边保持开放", w == 0, "对 %d 错 %d" % (g, w))
transferred("D", suffix="_t5on")
same("A_t0", "A_t2undo", "A 恢复投射前")
same("C_t0", "C_t2undo", "C 恢复投射前")
# colour-only projection from the source after the transfer
v, _, a = load("A_t1"); _, _, b = load("A_t3paint")
lip = lipg = out = ch = 0
for p, x, y in zip(pts(v), rgb(a), rgb(b)):
    if edge(p) < .06:
        continue
    d = max(abs(int(x[i:i + 2], 16) - int(y[i:i + 2], 16)) for i in (0, 2, 4))
    if lips(p):
        lip += 1
        lipg += max(abs(int(y[i:i + 2], 16) - int("30c040"[i:i + 2], 16)) for i in (0, 2, 4)) <= 6
    else:
        out += 1
        ch += d > 0
ok("A 仅颜色投射只改嘴唇", lip == lipg and ch == 0, "嘴唇上色 %d/%d，嘴唇外变化 %d/%d" % (lipg, lip, ch, out))
print("结论: " + ("全部通过" if not bad else "%d 项未通过: %s" % (len(bad), "；".join(bad))))
