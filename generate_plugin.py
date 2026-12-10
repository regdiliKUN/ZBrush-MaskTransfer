"""由 zscript/MaskTransfer_body.txt 生成 ZBrush 遮罩投射插件。

用法:
  python generate_plugin.py          -> build/{zh,en}/{2022,2025}/MaskTransfer.txt
  python generate_plugin.py --test   -> 另外生成 build/test/...（多一组自检按钮，只给虚拟机用）
"""
import os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
VERSION = "1.0.3"
DIST = "0.1"
# 一次成功投射在目标撤消历史里占的步数，以及失败回滚要跨过的步数（ESTEPS1：投射后没有遮罩或全遮住；ESTEPS2：核对没通过）（实测，见 tests/）
USTEPS = "18"
ESTEPS1 = "7"
ESTEPS2 = "18"

TEXT = {
    "zh": {
        "pal": "遮罩投射",
        "b_src": "设为源", "h_src": "先选中带遮罩的模型，再点这里，把它记为遮罩来源。",
        "b_run": "投射遮罩", "h_run": "先选中接收遮罩的模型，再点这里。源的遮罩按表面位置转过来，替换它原来的遮罩。",
        "b_inv": "反转结果", "h_inv": "默认关：源上遮住的地方，目标上也遮住。打开后结果取反。",
        "b_dist": "Dist", "h_dist": "投射距离。两个模型离得越远要调得越大；太大可能投到对面或旁边的表面。",
        "b_undo": "恢复投射前遮罩", "h_undo": "回到最近一次投射之前。只有投射后没做过别的操作时才能用。",
        "b_help": "怎么用", "h_help": "显示使用说明。",
        "l_src0": "源：未设置", "l_tgt0": "目标：投射时选中的模型", "l_src": "源：", "l_tgt": "目标：",
        "h_lsrc": "当前的遮罩来源。", "h_ltgt": "最近一次接收遮罩的模型。",
        "m_srcset": "已设为源：",
        "m_nosrc": "还没有设置源。先选中带遮罩的模型，点「设为源」。",
        "m_gone": "找不到源（可能已删除、改名，或换了工具）。请重新点「设为源」。源：",
        "m_same": "源和目标是同一个模型。请先选中接收遮罩的模型，再点「投射遮罩」。",
        "m_nomask": "源上没有遮罩，或者整个模型都被遮住了。请先在源上画好遮罩。没有改动任何模型。",
        "m_nolayer": "不能新建临时图层，没有改动任何模型。请确认两个模型都是 PolyMesh 3D，再试一次。",
        "m_empty": "投射后目标上没有遮罩：可能两个模型不贴合、Dist 太小，或源的面朝里。目标已恢复原样。",
        "m_full": "投射后整个目标都被遮住：源上开放的区域没有投到目标。请检查位置或 Dist。目标已恢复原样。",
        "m_check": "生成的遮罩没有通过核对，目标已恢复原样。请把模型和操作步骤反馈给作者。",
        "m_nomesh": "当前选中的不是 PolyMesh 3D 模型。请先把模型放到画布并进入 Edit。",
        "m_histcut": "ZBrush 为了省内存删掉了一部分撤消历史，不能自动恢复，以免退到错误的状态。需要的话请用 Ctrl+Z 一步步退回。",
        "m_lost": "生成的遮罩没有通过核对，目标的颜色和网格没有变，但旧遮罩没能自动恢复（ZBrush 删掉了部分撤消历史）。请用 Ctrl+Z 退回。",
        "m_laymask": "目标自己的图层里存有遮罩，投射结果会被它盖掉，所以没有改动。可以复制一份目标，在副本上 Bake All 合并图层后再投射。",
        "m_rec": "源或目标正在录制图层（REC）。请先关掉图层录制，再投射。没有改动任何模型。",
        "m_many": "SubTool 超过 512 个，暂不支持。",
        "m_done1": "完成。源：", "m_done2": "  →  目标：",
        "m_undone": "已恢复投射前的遮罩：",
        "m_noundo": "没有可恢复的投射。请先选中刚才接收遮罩的模型。",
        "m_later": "投射之后又做过别的操作，为避免一起撤掉，没有自动恢复。需要的话请用 Ctrl+Z 或顶部的撤消历史退回。",
        "m_help1": "1. 选中带遮罩的模型，点「设为源」。",
        "m_help2": "2. 选中接收遮罩的模型，点「投射遮罩」。目标的颜色、网格和细分级别都不变。结果不对时，先调 Dist 再投一次。",
    },
    "en": {
        "pal": "Mask Transfer",
        "b_src": "Set Source", "h_src": "Select the model that has the mask, then click here.",
        "b_run": "Transfer Mask", "h_run": "Select the model that should get the mask, then click here. Its old mask is replaced.",
        "b_inv": "Invert Result", "h_inv": "Off: masked on the source stays masked on the target. On: the result is inverted.",
        "b_dist": "Dist", "h_dist": "Projection distance. Raise it when the models are further apart; too high can reach other surfaces.",
        "b_undo": "Restore Old Mask", "h_undo": "Goes back to before the last transfer. Only while nothing else was done since.",
        "b_help": "How To Use", "h_help": "Shows the instructions.",
        "l_src0": "Source = not set", "l_tgt0": "Target = the selected model", "l_src": "Source = ", "l_tgt": "Target = ",
        "h_lsrc": "The current mask source.", "h_ltgt": "The model that received the last mask.",
        "m_srcset": "Source set: ",
        "m_nosrc": "No source yet. Select the model that has the mask and click Set Source.",
        "m_gone": "The source was not found (deleted, renamed, or another tool is active). Click Set Source again. Source: ",
        "m_same": "Source and target are the same model. Select the model that should get the mask first.",
        "m_nomask": "The source has no mask, or is masked completely. Paint a mask on it first. Nothing was changed.",
        "m_nolayer": "A temporary layer could not be created; nothing was changed. Both models must be PolyMesh 3D.",
        "m_empty": "Nothing got masked: the models may not line up, Dist may be too small, or the source faces point inwards. The target is back as it was.",
        "m_full": "The whole target got masked: the open area of the source did not reach it. Check position and Dist. The target is back as it was.",
        "m_check": "The new mask did not pass the check. The target is back as it was. Please report the model and steps.",
        "m_nomesh": "The selected SubTool is not a PolyMesh 3D in Edit mode.",
        "m_histcut": "ZBrush dropped part of the undo history to save memory, so nothing was restored. Use Ctrl+Z step by step instead.",
        "m_lost": "The new mask failed the check. Colours and mesh are unchanged, but the old mask could not be restored (part of the undo history was dropped). Use Ctrl+Z.",
        "m_laymask": "A layer of the target contains a mask that would override the result, so nothing was changed. Duplicate the target, press Bake All on the copy and transfer to that.",
        "m_rec": "A layer of the source or target is in record mode (REC). Turn recording off first. Nothing was changed.",
        "m_many": "More than 512 SubTools are not supported.",
        "m_done1": "Done. Source: ", "m_done2": "  to  target: ",
        "m_undone": "Old mask restored on ",
        "m_noundo": "Nothing to restore. Select the model that received the last mask first.",
        "m_later": "Other steps followed the transfer, so nothing was undone. Use Ctrl+Z or the undo history instead.",
        "m_help1": "1. Select the model that has the mask and click Set Source.",
        "m_help2": "2. Select the model that should get the mask and click Transfer Mask. Colours, mesh and subdivision levels stay as they are.",
    },
    "ja": {
        "pal": "マスク転写",
        "b_src": "ソースに設定", "h_src": "マスクのあるモデルを選んでからここを押すと、マスクの転写元として記録します。",
        "b_run": "マスク転写", "h_run": "マスクを受け取るモデルを選んでから押します。ソースのマスクを表面位置で写し、元のマスクを置き換えます。",
        "b_inv": "結果を反転", "h_inv": "オフ：ソースでマスクされた所はターゲットでもマスク。オンで結果を反転。",
        "b_dist": "Dist", "h_dist": "投影距離。モデル同士が離れているほど大きく。大きすぎると反対側や隣の面に届きます。",
        "b_undo": "転写前のマスクに戻す", "h_undo": "直前の転写の前に戻します。転写後に他の操作をしていない時だけ使えます。",
        "b_help": "使い方", "h_help": "使い方を表示します。",
        "l_src0": "ソース＝未設定", "l_tgt0": "ターゲット＝転写時に選択中のモデル", "l_src": "ソース＝", "l_tgt": "ターゲット＝",
        "h_lsrc": "現在のマスク転写元。", "h_ltgt": "直前にマスクを受け取ったモデル。",
        "m_srcset": "ソースに設定しました：",
        "m_nosrc": "ソースが未設定です。マスクのあるモデルを選び「ソースに設定」を押してください。",
        "m_gone": "ソースが見つかりません（削除・改名・ツール切替）。もう一度「ソースに設定」を押してください。ソース：",
        "m_same": "ソースとターゲットが同じモデルです。先にマスクを受け取るモデルを選んでください。",
        "m_nomask": "ソースにマスクがないか、全体がマスクされています。先にソースにマスクを描いてください。変更なし。",
        "m_nolayer": "一時レイヤーを作れませんでした。変更なし。両方とも PolyMesh 3D か確認してください。",
        "m_empty": "転写後マスクが空：位置ずれ、Dist が小さい、またはソースの面が内向きです。ターゲットは元に戻しました。",
        "m_full": "転写後ターゲット全体がマスク：ソースの空き部分が届いていません。位置か Dist を確認。元に戻しました。",
        "m_check": "生成したマスクが検証を通らず、ターゲットは元に戻しました。モデルと手順を作者に報告してください。",
        "m_nomesh": "選択中のサブツールが PolyMesh 3D ではありません。キャンバスに置いて Edit にしてください。",
        "m_histcut": "ZBrush がメモリ節約のためアンドゥ履歴の一部を削除したので自動復元しません。Ctrl+Z で戻してください。",
        "m_lost": "マスクが検証を通りません。色とメッシュは不変ですが旧マスクは戻せません（履歴削除）。Ctrl+Z で戻して。",
        "m_laymask": "ターゲットのレイヤーにマスクがあり結果を上書きするため変更なし。複製して Bake All 後に転写して。",
        "m_rec": "ソースかターゲットのレイヤーが録画中（REC）です。録画をオフにしてから転写してください。変更なし。",
        "m_many": "サブツールが 512 個を超える場合は未対応です。",
        "m_done1": "完了。ソース：", "m_done2": "  →  ターゲット：",
        "m_undone": "転写前のマスクに戻しました：",
        "m_noundo": "戻せる転写がありません。直前にマスクを受け取ったモデルを選んでください。",
        "m_later": "転写後に別の操作があるため自動では戻しません。Ctrl+Z か上部のアンドゥ履歴で戻してください。",
        "m_help1": "1. マスクのあるモデルを選び「ソースに設定」を押す。",
        "m_help2": "2. 受け取るモデルを選び「マスク転写」を押す。色・メッシュ・サブディビジョンは不変。ずれたら Dist を調整。",
    },
}


def strmerge_chain(var, text):
    """把中文拆成 UTF-8 字节用 StrFromAsc 拼出来（直接写中文会乱码），每个 StrMerge 不超过 10 段。"""
    bs = list(text.encode("utf-8"))
    assert len(bs) < 250, (var, len(bs), text)
    lines = ["[VarSet,%s,[StrMerge,%s]]" % (var, ",".join("[StrFromAsc,%d]" % c for c in bs[:10]))]
    for i in range(10, len(bs), 9):
        lines.append("[VarSet,%s,[StrMerge,#%s,%s]]" % (var, var, ",".join("[StrFromAsc,%d]" % c for c in bs[i:i + 9])))
    return lines


def set_text(var, text):
    if text.isascii():
        assert len(text) < 250 and '"' not in text, var
        return ['[VarSet,%s,"%s"]' % (var, text)]
    return strmerge_chain(var, text)


def build(lang, ver, test=False):
    read = lambda n: open(os.path.join(HERE, "zscript", n), encoding="ascii").read().replace("\r\n", "\n")
    t = read("MaskTransfer_body.txt").replace("__TEST__", read("MaskTransfer_test.txt") if test else "")
    # 测试版在 //@dbg 处导出中间结果（QDBG=1 时），正式版删掉这些行
    dbg = lambda m: '[If,QDBG,[VarSet,QF,"d_%s"][RoutineCall,QExp]]' % m[1] + chr(10) if test else ""
    t = re.sub(r"^ *//@dbg (\w+)\n", dbg, t, flags=re.M)
    if test:
        t = '[VarDef,QDBG,0][VarDef,QF,""][VarDef,QC,""][VarDef,QA,0]' + chr(10) + t
    t = t.replace("__DIST__", DIST).replace("__USTEPS__", USTEPS).replace("__ESTEPS1__", ESTEPS1).replace("__ESTEPS2__", ESTEPS2).replace("__VERSION__", VERSION).replace("__LANG__", lang)
    # "ZPlugin:__pal__:__x__" -> path variable, "__x__" -> text variable
    t = t.replace('"ZPlugin:__pal__"', "#MXP_PAL")
    paths = sorted(set(re.findall(r'"ZPlugin:__pal__:__(\w+?)__"', t)))
    t = re.sub(r'"ZPlugin:__pal__:__(\w+?)__"', lambda m: "#MXP_" + m.group(1).upper(), t)
    t = re.sub(r'"__(\w+?)__"', lambda m: "#MXT_" + m.group(1).upper(), t)
    head = ["// GENERATED by generate_plugin.py (pure ASCII; Chinese text is built with StrFromAsc at load time)", "[IConfig,%s]" % ver]
    T = TEXT[lang]
    for k in T:      # 按钮名里有半角冒号会被当成路径分隔符（2026 会崩溃）
        assert k[:2] not in ("b_", "l_", "pa") or ":" not in T[k], "colon in button name: " + T[k]
    for k, v in T.items():
        head.append('[VarDef,MXT_%s,""]' % k.upper())
        head += set_text("MXT_" + k.upper(), v)
    head += ['[VarDef,MXP_PAL,""]', '[VarSet,MXP_PAL,[StrMerge,"ZPlugin:",#MXT_PAL]]']
    for k in paths:
        head.append('[VarDef,MXP_%s,""]' % k.upper())
        head.append('[VarSet,MXP_%s,[StrMerge,"ZPlugin:",#MXT_PAL,":",#MXT_%s]]' % (k.upper(), k.upper()))
    t = "\n".join(head) + "\n" + t
    for v in set(re.findall(r"#(MX[TP]_\w+)", t)):
        assert "[VarDef,%s," % v in t, "no text for " + v
    t.encode("ascii")
    check(t)
    return t


def check(t):
    """ZScript 静默编译失败的几个常见原因，生成时就拦住。"""
    code = "\n".join(l for l in t.split("\n") if not l.strip().startswith("//"))
    for s in re.findall(r'"([^"]*)"', code):
        assert len(s.encode("utf-8")) <= 250, "string too long: " + s
        assert "[" not in s and "]" not in s, "bracket in string: " + s
    assert not re.search(r"__\w+__", code), re.search(r"__\w+__", code).group()
    plain = re.sub(r'"[^"]*"', '""', code)
    assert plain.count("[") == plain.count("]"), "unbalanced brackets"
    assert plain.count("(") == plain.count(")"), "unbalanced parentheses"
    variables = {v.lower() for v in re.findall(r"\[VarDef,(\w+)", code)}
    routines = {r.lower() for r in re.findall(r"\[RoutineDef,(\w+)", code)}
    assert not variables & routines, "variable/routine name clash: %s" % (variables & routines)
    for r in re.findall(r"\[RoutineCall,(\w+)", code):
        assert r.lower() in routines, "unknown routine " + r
    for v in re.findall(r"\[VarSet,(\w+)", code):
        assert v.lower() in variables, "undefined variable " + v
    for m in re.finditer(r"\[StrMerge,", plain):      # at most 10 parts
        depth, n, i = 1, 1, m.end()
        while depth:
            c = plain[i]
            depth += (c == "[") - (c == "]")
            n += c == "," and depth == 1
            i += 1
        assert n <= 10, "StrMerge with %d parts" % n


def write(name, text):
    d = os.path.join(HERE, "build", name)
    os.makedirs(d, exist_ok=True)
    p = os.path.join(d, "MaskTransfer.txt")
    open(p, "w", encoding="ascii", newline="\r\n").write(text)
    print("build/%s/MaskTransfer.txt  %d bytes" % (name, os.path.getsize(p)))


if __name__ == "__main__":
    for lang in ("zh", "en", "ja"):
        for ver in ("2022", "2025"):          # 2022 版给 2022/2024 用，2025 版给 2025/2026 用
            write("%s/%s" % (lang, ver), build(lang, ver))
            if "--test" in sys.argv:
                write("test/%s/%s" % (lang, ver), build(lang, ver, True))
