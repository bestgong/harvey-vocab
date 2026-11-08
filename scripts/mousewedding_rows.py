#!/usr/bin/env python3
"""The Mouse's Wedding（第二套图书馆 L3-12）词条 — 生成 Sheets 追加 JSON。

非泄漏原则：F 列例句翻译不能透露答案。挖空目标词后，翻译中不出现该词
的直接中文对应；同一句子被多个 id 共享时，各自定制不同的翻译，各锁定
各自的挖空词。
"""
import json

BOOK = "中级-3 第二套图书馆L3-12 The Mouse's Wedding"
DATE = "2026-11-08"

INTRO = "This story is about Father Mouse, Mother Mouse, Miss Mouse, the sun, a cloud, the wind, a wall and a handsome young mouse."
SUN = "\"We must find you the best, most powerful husband in the world!\""
WIND = "The wind soon rose and blew the cloud away."
CASE = "\"In that case,\" said Father Mouse, \"will you marry my daughter?\""

# 从 id 3025 开始（The Enormous Turnip 到 3024）
entries = [
    # ── P26 词表 ─────────────────────────────
    ("handsome", "adj.", "（男子）英俊的，帅气的",
     INTRO, "这个故事讲的是鼠爸爸、鼠妈妈、鼠小姐、太阳、云、风、一堵墙和一位___年轻老鼠。",
     "handsome 通常形容男性；beautiful 多形容女性。"),
    ("once there was…", "句型", "从前……",
     "Once there was a family of mice- Father Mouse, Mother Mouse and little Miss Mouse.", "___老鼠一家人——鼠爸爸、鼠妈妈和小小的鼠小姐。",
     "Once upon a time 同义（L3-9 学过）。"),
    ("mice", "n.", "老鼠（mouse 的复数）",
     "Once there was a family of mice- Father Mouse, Mother Mouse and little Miss Mouse.", "从前有一窝___——鼠爸爸、鼠妈妈和小小的鼠小姐。",
     "mouse 复数为不规则 mice。"),
    ("and then one day", "短语", "终于有一天",
     "And then one day Miss Mouse wasn't so little anymore.", "___，鼠小姐不再那么小了。",
     "and then 接着。"),
    ("Goodness me!", "int.", "我的天啊！",
     "\"Goodness me!\" said Father Mouse.", "\"___！\"鼠爸爸说。",
     "感叹词，表惊讶；= My goodness!"),
    ("get married", "v. 短语", "结婚（过去式：got）",
     "\"It's time you got married.\"", "你该___了。",
     "get-got-got（不规则）；married 为形容词。"),
    ("go on a journey", "v. 短语", "去旅行（现在分词：going）",
     "\"We're going on a journey.\"", "我们要___了。",
     "go on a trip/journey 去旅行。"),
    ("powerful", "adj.", "强大的",
     SUN, "我们必须给你找世界上最好的、最___的丈夫！",
     "power 力量 → powerful；反义 powerless。"),
    ("husband", "n.", "丈夫",
     SUN, "我们必须给你找世界上最好的、最强大的___！",
     "husband and wife 夫妻。"),
    ("in the world", "短语", "在这世界上，天下",
     SUN, "我们必须给你找___最好的、最强大的丈夫！",
     "in the world 用于最高级后强调。"),
    ("Who could that be?", "句型", "会是谁呢？",
     "\"Who could that be?\" asked Miss Mouse.", "\"___？\"鼠小姐问。",
     "could 表推测。"),
    ("for a moment", "短语", "片刻，一会儿",
     "Father Mouse thought for a moment.", "鼠爸爸思考了___。",
     "moment 瞬间；wait a moment 等一下。"),
    ("mountain", "n.", "山，高山",
     "The mouse family climbed a high mountain.", "老鼠一家爬上了一座高___。",
     "mountain top 山顶；Mount Fuji 富士山。"),
    ("Are we nearly there yet?", "句型", "我们快到了吗？",
     "\"Are we nearly there yet?\"", "\"___？\"",
     "nearly 几乎；旅途中的常用问句。"),
    ("anyone else", "短语", "其他人",
     "\"You are more powerful than anyone else in the world…\"", "你比___都要强大……",
     "else 其他的；someone else 别人。"),
    ("I don't think so.", "句型", "我不这么认为。",
     "\"Oh no, I don't think so.\"", "\"哦不，___。\"",
     "词表原印「丌」，径改为「不」；I think so 我认为是这样。"),
    ("block", "v.", "阻挡，拦截",
     "\"He can cover my face, and block all my light and warmth.", "他能遮住我的脸，___我所有的光和温暖。",
     "block 另义 n. 一块、街区。"),
    ("warmth", "n.", "温暖",
     "\"He can cover my face, and block all my light and warmth.", "他能遮住我的脸，阻挡我所有的光和___。",
     "warm 温暖的 → warmth 名词。"),
    ("there's nothing I can do.", "句型", "我什么也做不了。",
     "\"There's nothing I can do.\"", "\"___。\"",
     "词表原印「丌」，径改为「不」。"),
    ("talk to", "v. 短语", "与……谈话",
     "\"Well, then, we must talk to the cloud,\" said Father Mouse.", "那我们得___云了。",
     "词表原印「不……谈话」，径改为「与……谈话」。"),
    ("go a little way down the mountain", "v. 短语", "往山下走了一段路（go 的过去式 went）",
     "The mouse family went a little way down the mountain and slept until morning.", "老鼠一家___，一直睡到天亮。",
     "go-went-gone（不规则）。"),

    # ── P27 词表 ─────────────────────────────
    ("mountain top", "n. 短语", "山顶",
     "When they woke up, there was the cloud resting on the mountain top.", "他们醒来时，云正停在___上。",
     "top 顶、顶部。"),
    ("rest on", "v. 短语", "靠在，停留在（现在分词：resting）",
     "When they woke up, there was the cloud resting on the mountain top.", "他们醒来时，云正___山顶上。",
     "rest 休息；rest on 停在……上。"),
    ("push around", "v. 短语", "摆布；把……推来推去",
     "\"He can push me around, this way and that way.", "他可以___，一会儿这边一会儿那边。",
     "push 推；around 四处。"),
    ("crumb", "n.", "面包屑",
     "Mother Mouse gave everyone some crumbs for breakfast, and the mice waited.", "鼠妈妈给了大家一些___当早餐，老鼠们等着。",
     "词表原印「面包」，应为「面包屑」，径改；crumbs 复数。"),
    ("the wind soon rise", "句型", "很快起风了（过去式：rose）",
     WIND, "___，把云吹走了。",
     "rise-rose-risen（不规则）；原形 the wind soon rises。"),
    ("blow away", "v. 短语", "吹走；驱散（过去式：blew）",
     WIND, "很快起风了，把云___了。",
     "blow-blew-blown（不规则，L3-10 学过）。"),
    ("Up here I can blow where I like.", "句型", "在这里，我想在哪吹就在哪吹。",
     "\"Up here I can blow where I like.\"", "\"___，\"风说。",
     "up here 在这里（高处）；where I like 我喜欢的地方。"),
    ("set off", "v. 短语", "出发；动身",
     "The mouse family set off down the mountain.", "老鼠一家___下山。",
     "set off for 出发前往……；词表原印双分号「；；」径改。"),
    ("after a while", "短语", "过了一会儿",
     "After a while, they came to a high wall.", "___，他们来到了一堵高墙前。",
     "a while 一会儿；wait a while 等一会儿。"),
    ("nibbling me to dust", "v. 短语", "把我啃成灰（现在分词：nibbling）",
     "\"but I can feel a little mouse, nibbling me to dust.", "可我能感觉到一只小老鼠在___。",
     "nibble 一点点啃；dust 灰尘。"),
    ("smile at", "v. 短语", "对……微笑",
     "Miss Mouse smiled at him.", "鼠小姐对他___。",
     "smile 微笑；laugh at 嘲笑（注意区分）。"),
    ("quickly", "adv.", "快速地；很快",
     "\"You're more powerful than the wall,\" said Miss Mouse quickly.", "\"你比墙还要强大，\"鼠小姐___地说。",
     "quick 快的 → quickly；slowly 反义。"),
    ("add", "v.", "补充说，继续说",
     "\"…who is more powerful than the wind,\" added Mother Mouse.", "\"……他比风还要强大，\"鼠妈妈___。",
     "add 加、补充；addition n.。"),
    ("finish", "v.", "说完",
     "\"…who is more powerful than the sun!\" finished Miss Mouse.", "\"……他比太阳还要强大！\"鼠小姐___。",
     "finish 完成另一义 finish homework。"),
    ("suppose", "v.", "推断，料想",
     "\"Then I suppose I am.\"", "\"那么我___是的。\"",
     "be supposed to 应该做……。"),
    ("in that case", "短语", "既然那样",
     CASE, "\"___，\"鼠爸爸说，\"你愿意娶我女儿吗？\"",
     "case 情况；in that case 既然如此。"),
    ("marry", "v.", "娶，结婚",
     CASE, "\"既然那样，\"鼠爸爸说，\"你愿意___我女儿吗？\"",
     "marry sb. 娶/嫁给某人；get married 结婚。"),
    ("daughter", "n.", "女儿",
     CASE, "\"既然那样，\"鼠爸爸说，\"你愿意娶我的___吗？\"",
     "son 儿子；daughter-in-law 儿媳。"),
    ("I'd love to.", "句型", "我很乐意。",
     "\"I'd love to.\"", "\"___！\"英俊的年轻老鼠说。",
     "I'd love to = I would love to；故事原文以感叹号结尾，此处按词条形式用句号。"),
    ("next to the wall", "短语", "紧挨着墙",
     "So the mice were married next to the wall.", "就这样，老鼠们___举行了婚礼。",
     "next to 紧挨着、在……旁边。"),
]

assert len(entries) == 41, f"expected 41 entries, got {len(entries)}"

start_id = 3025
rows = []
for i, (word, pos, meaning, ex, ex_zh, note) in enumerate(entries):
    rows.append([str(start_id + i), word, pos, meaning, ex, ex_zh, note, BOOK, "未掌握", "0", DATE])

print(f"共 {len(rows)} 条；id 范围: {rows[0][0]} - {rows[-1][0]}")
with open("/home/user/workspace/harvey-vocab/scripts/mousewedding_rows.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)
print("已写入 mousewedding_rows.json")
