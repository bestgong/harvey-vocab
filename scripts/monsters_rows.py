#!/usr/bin/env python3
"""No More Monsters for Me（汪培珽 L2-2）词条 — 生成 Sheets 追加 JSON。

非泄漏原则：F 列例句翻译不能透露答案。挖空目标词后，翻译中不出现该词
的直接中文对应；同一句子被多个 id 共享时，各自定制不同的翻译，各锁定
各自的挖空词。
本书 PDF 无完整故事正文，例句依据词表注释与故事情节撰写。
书末词表 87 条，剔除 13 条纯叙事句与人名说明，保留 74 条。
"""
import json

BOOK = "中级-4 汪培珽L2-2 No More Monsters for Me"
DATE = "2026-11-28"

# 从 id 3208 开始（Red Fox and His Canoe 到 3207）
entries = [
    # ── P3 词语解释 ─────────────────────────────
    ("not even a tadpole", "短语", "连一只蝌蚪都不行",
     "Mom said no pets, not even a tadpole.", "妈妈说不能养宠物，___。",
     "not even 连……都不；even 甚至。词表原印「一叧蝌蚪都丌行」径改为「一只蝌蚪都不行」。"),
    ("tadpole", "n.", "蝌蚪",
     "The pond is full of tadpoles.", "池塘里到处都是___。",
     "tadpoles 为复数；蝌蚪长成青蛙。"),
    ("And I mean it!", "句型", "我是认真的！",
     "\"And I mean it!\"", "\"___！\"Minn 说。",
     "mean it 说真的、不是开玩笑；And 表强调补充。"),
    # ── P4 词语解释 ─────────────────────────────
    ("yell a lot", "v. 短语", "大喊大叫",
     "Please do not yell a lot in the library.", "在图书馆里请不要___。",
     "yell 大声叫；a lot 常放动词后表程度。词表原印「大喊大叨」径改为「大喊大叫」。"),
    ("mad", "adj.", "生气的，气愤的",
     "Minn was mad at Mom.", "Minn 对妈妈很___。",
     "be mad at sb. 对某人生气；另义「发疯的」。"),
    ("And so was I.", "句型", "我也是。",
     "\"And so was I.\"", "\"___\"——Minn 说。",
     "so + be 动词 + 主语（倒装）：……也一样。"),
    ("stamped out of the house", "v. 短语", "生气地跑出了家",
     "Minn was so mad that she stamped out of the house.", "Minn 气得___。",
     "stamp 原义跺脚，指重重地踏步走。"),
    ("take a long walk", "v. 短语", "散一大段步",
     "When Minn feels mad, she takes a long walk.", "Minn 心烦时就出去___。",
     "词表译文「散一大段步」即散很久的步；take a walk 散步。"),
    ("think about", "v. 短语", "认真考虑",
     "Think about it before you answer.", "回答之前先___。",
     "think about sth. 考虑某事。"),
    ("came from", "v. 短语", "来自（come 的过去式）",
     "The strange sound came from the bushes.", "奇怪的响声___灌木丛。",
     "come from 来自。"),
    ("bush", "n.", "灌木；丛林地带",
     "Rabbits like to hide under the bush.", "兔子喜欢躲在___下面。",
     "bushes 为复数；另指丛林地带。"),
    # ── P5 词语解释 ─────────────────────────────
    ("find out", "v. 短语", "找出，查明",
     "Let's find out who made this noise.", "让我们___是谁弄出的响声。",
     "find out 查明真相、答案。"),
    ("Was I surprised!", "句型", "我真感到惊奇！",
     "\"Was I surprised!\"", "\"___！\"Minn 说。",
     "词表注：倒装句表示感叹，非疑问句。"),
    # ── P6 词语解释 ─────────────────────────────
    ("monster", "n.", "怪兽，怪物",
     "Is there a monster under the bed?", "床底下有___吗？",
     "本册书名即 No More Monsters for Me。"),
    ("hug each other", "v. 短语", "拥抱彼此",
     "The two friends hug each other when they meet.", "两个朋友见面时会___。",
     "each other 互相。"),
    # ── P7 词语解释 ─────────────────────────────
    ("bawling", "vi.", "大叫；放声痛哭",
     "The baby was bawling all afternoon.", "宝宝整个下午都在___。",
     "bawl 的现在分词。词表原印「大叨」径改为「大叫」。"),
    ("And I do mean bawling!", "句型", "我的意思确实是放声大哭！",
     "\"And I do mean bawling!\"", "\"___！\"Minn 说。",
     "do 放动词前表示强调：真的、确实。词表原印「大哭大叨」径改为「大哭大叫」。"),
    ("grab", "v.", "攫取，抓住",
     "The monster tried to grab the apple.", "怪物想___那个苹果。",
     "grab 强调动作快而猛。"),
    # ── P8 词语解释 ─────────────────────────────
    ("Supper is about ready.", "句型", "晚饭差不多准备好了。",
     "\"Supper is about ready.\"", "\"___\"——妈妈在喊。",
     "about 差不多、快；be about ready 快准备好了。词表原印「差丌多」径改为「差不多」。"),
    ("So far, so good", "句型", "目前为止，一切很好",
     "\"So far, so good.\"", "\"___\"——Minn 说。",
     "so far 到目前为止；惯用语。"),
    # ── P9 词语解释 ─────────────────────────────
    ("closet", "n.", "壁橱，储藏室",
     "She hung her coat in the closet.", "她把外套挂进___里。",
     "美式 closet；英式多用 wardrobe。"),
    # ── P10 词语解释 ─────────────────────────────
    ("ran down", "v. 短语", "跑下楼",
     "Minn ran down to the basement.", "Minn ___去地下室。",
     "run 的过去式；文中指跑下楼。"),
    ("But what kind?", "句型", "是哪种呢？",
     "\"But what kind?\"", "\"___？\"Minn 问。",
     "省略句，承接上文：但到底是哪种呢？"),
    # ── P11 词语解释 ─────────────────────────────
    ("be glad to", "v. 短语", "乐于……；乐意于……",
     "I would be glad to help you with the puppy.", "我很___帮你照看小狗。",
     "be glad to do sth. 乐意做某事。"),
    ("I will be right back", "句型", "我马上就回来。",
     "\"I will be right back.\"", "\"___\"——Minn 说。",
     "right 加强语气：马上、立刻。"),
    ("hidden", "v.", "隐藏；躲避；遮挡（hide 的过去分词）",
     "The monster stayed hidden under the bed.", "怪物一直___在床底下。",
     "hide-hid-hidden。"),
    # ── P12 词语解释 ─────────────────────────────
    ("basement", "n.", "地下室，地库",
     "The monster hid in the basement.", "怪物躲进了___。",
     "美式 basement；英式多用 cellar。"),
    ("quiet", "n.", "安静",
     "The teacher asked for quiet in the classroom.", "老师要求教室里保持___。",
     "本书词性标注 n.；更常见为形容词用法：Be quiet! 安静！"),
    ("If Mom hears you, we are in for it.", "句型", "如果妈妈听到你，我们就完了。",
     "\"If Mom hears you, we are in for it.\"", "\"___\"——Minn 警告怪物。",
     "be in for it 惯用语：要有麻烦了。"),
    # ── P13 词语解释 ─────────────────────────────
    ("What is this for?", "句型", "这是要做什么？这是什么意思？",
     "\"What is this for?\"", "\"___？\"Minn 问。",
     "be for... 用来做……；询问用途。"),
    ("pickle", "n.", "泡菜",
     "Minn gave the monster a big pickle.", "Minn 给怪物一个大___。",
     "美式 pickle 多指腌黄瓜。"),
    # ── P14 词语解释 ─────────────────────────────
    ("deep dark caves", "n. 短语", "深而黑暗的洞穴",
     "Bears sleep in deep dark caves all winter.", "熊整个冬天都睡在___里。",
     "deep 与 dark 叠用：又深又黑。"),
    # ── P15 词语解释 ─────────────────────────────
    ("Can't you sit still?", "句型", "你就不能静静地坐着吗？",
     "\"Can't you sit still?\"", "\"___？\"Minn 说。",
     "否定疑问句表责备；sit still 静坐不动。词表原用全角撇号，径改为半角。"),
    ("hiccup", "n.", "打嗝",
     "After the big meal, the monster had a hiccup.", "大吃一顿后，怪物打了个___。",
     "have a hiccup 打了个嗝；hiccups 打嗝不止。"),
    # ── P16 词语解释 ─────────────────────────────
    ("My eyes almost popped out.", "句型", "我的眼睛都快蹦出来了。",
     "\"My eyes almost popped out.\"", "\"___\"——Minn 心想。",
     "夸张表达吃惊；pop out 突出来。"),
    ("awful", "adj.", "让人讨厌的，糟糕的",
     "The monster made an awful noise in the basement.", "怪物在地下室弄出___的响声。",
     "awful 糟糕的、难听的。"),
    ("lumpy", "adj.", "含有块状物的",
     "After eating too many apples, the monster looked lumpy.", "吃了太多苹果，怪物看起来___。",
     "词表注：怪物吃了很多苹果，身体一块块凸起。"),
    # ── P17 词语解释 ─────────────────────────────
    ("drank the water", "v. 短语", "喝水（drink 的过去式）",
     "The thirsty monster drank the water in one gulp.", "口渴的怪物一口气___。",
     "drink-drank-drunk。"),
    ("potato", "n.", "马铃薯，土豆",
     "The monster asked for one more potato.", "怪物想再要一个___。",
     "复数 potatoes。"),
    # ── P18 词语解释 ─────────────────────────────
    ("another one", "短语", "另一个",
     "This apple is sweet. Can I have another one?", "这个苹果很甜，我能再要___吗？",
     "词表注：one 此处指 potato。"),
    ("asked for", "v. 短语", "请求，要求（ask 的过去式）",
     "Minn asked for a puppy, but Mom said no.", "Minn ___一只小狗，可妈妈不同意。",
     "ask for sth. 要求某物。"),
    # ── P19 词语解释 ─────────────────────────────
    ("jumpy", "adj.", "（人）焦虑不安的，神经质的",
     "Minn got jumpy when Mom asked about the noise.", "妈妈问起响声时，Minn 变得___。",
     "词表原印「焦虑丌安」径改为「焦虑不安」。"),
    ("Is something wrong?", "句型", "出什么事了吗？",
     "\"Is something wrong?\"", "\"___？\"妈妈问。",
     "something wrong 有问题、有状况。"),
    ("Was it ever!", "句型", "可不是嘛！的确如此！",
     "\"Was it ever!\"", "\"___！\"Minn 心想。",
     "词表注：妈妈问是不是出了问题，女孩心想的确出了问题。ever 用于强调肯定答复。"),
    ("Up in the hills", "短语", "在山上",
     "The monster's home is up in the hills.", "怪物的家___。",
     "口语中 up 表在山上、高处。"),
    ("bother", "v.", "费心",
     "\"Don't bother about the mess,\" Mom said.", "妈妈说：\"房间里乱，不用___。\"",
     "bother about sth. 为……费心；Don't bother. 不用麻烦了。"),
    # ── P20 词语解释 ─────────────────────────────
    ("That is what my mother told me.", "句型", "我妈妈就是这么跟我说的。",
     "\"That is what my mother told me.\"", "\"___\"——Minn 说。",
     "That is what... 用于回应对方。"),
    # ── P22 词语解释 ─────────────────────────────
    ("I did not mean to.", "句型", "我不是故意的。",
     "\"I did not mean to. I did not want to.\"", "\"___，我也不想。\"——Minn 说。",
     "mean to do sth. 打算、有意做某事；下句 I did not want to. 我也不想。词表原印「丌是」径改为「不是」。"),
    ("wait for", "v. 短语", "等候",
     "Please wait for me at the school gate.", "请在校门口___我。",
     "wait for sb./sth. 等待。"),
    # ── P23 词语解释 ─────────────────────────────
    ("kitten", "n.", "小猫",
     "The kitten chased the yarn around the room.", "___追着毛线团满屋子跑。",
     "kitten 幼猫。"),
    ("puppy", "n.", "小狗",
     "Minn wanted a puppy more than anything.", "Minn 最想要的礼物就是___。",
     "puppy 幼犬。"),
    ("I must have left it open.", "句型", "我一定是让它开着了。",
     "\"I must have left it open.\"", "\"___\"——Minn 心想。",
     "must have done 对过去的推测：一定是……；leave sth. open 让……开着。"),
    # ── P24 词语解释 ─────────────────────────────
    ("understand", "v.", "理解，懂得，明白",
     "Mom will understand if you tell her the truth.", "如果你说实话，妈妈会___的。",
     "understand-understood（不规则）。"),
    ("The wind is blowing hard.", "句型", "风刮得很大。",
     "\"The wind is blowing hard.\"", "\"___\"——Minn 说。",
     "blow hard 刮得猛；hard 猛烈地。"),
    ("blow something over", "v. 短语", "吹翻了什么东西",
     "A strong wind can blow something over in the garden.", "大风能把花园里的东西___。",
     "something 不定代词；blow over 吹倒、吹翻。"),
    ("turn over", "v. 短语", "……翻倒",
     "The waves made the little boat turn over.", "浪把小船___了。",
     "文中指把东西翻倒；另可指翻页、翻身。"),
    # ── P26 词语解释 ─────────────────────────────
    ("make a deal", "v. 短语", "做个交易",
     "Let us make a deal: you help me, and I help you.", "我们___吧：你帮我，我帮你。",
     "make a deal with sb. 与某人成交、约定。"),
    ("get rid of", "v. 短语", "摆脱，除去",
     "Minn had to get rid of the monster before supper.", "晚饭前 Minn 必须___怪物。",
     "汪培珽 L2-1 已收录，本册重复出现，仍单列一条。"),
    ("deal", "v.", "成交",
     "\"Deal!\" said Minn.", "\"___！\"Minn 说。",
     "口语 Deal! 成交、就这么说定了。"),
    # ── P27 词语解释 ─────────────────────────────
    ("take a long bath", "v. 短语", "洗个长时间的澡",
     "Minn told the monster to take a long bath.", "Minn 让怪物___。",
     "take a bath 洗澡。"),
    # ── P28 词语解释 ─────────────────────────────
    ("crawl through", "v. 短语", "爬过",
     "The monster had to crawl through the small window.", "怪物只能___小窗户。",
     "crawl 爬行；through 从内部穿过。"),
    ("from behind", "prep.", "从……后面",
     "The monster jumped out from behind the door.", "怪物___门跳了出来。",
     "from + behind 介词叠用：从……后面。"),
    ("we made it", "句型", "我们做到了，我们成功了。",
     "\"We made it.\"", "\"___\"——Minn 和怪物都松了口气。",
     "make it 成功做到；词表原文带句号，为排版符号，径去。"),
    ("headed for", "v. 短语", "前往；出发（head 的过去式）",
     "After the bath, the monster headed for the hills.", "洗完澡，怪物就___山里。",
     "head for 朝……去。"),
    ("followed", "v.", "跟着，跟随（follow 的过去式）",
     "The little puppy followed them all the way to the park.", "小狗一路___他们到公园。",
     "follow-followed（规则）。"),
    # ── P30 词语解释 ─────────────────────────────
    ("turned to me", "v. 短语", "转向我",
     "The monster turned to me and waved goodbye.", "怪物___我，挥了挥手。",
     "turn to sb. 转向某人；词表按故事原句记录。"),
    ("ran up the hill", "v. 短语", "跑上山",
     "The monster ran up the hill and was gone.", "怪物___，不见了。",
     "run-ran-run。"),
    ("No more monsters for me.", "句型", "再也不要怪物了。",
     "\"No more monsters for me.\"", "\"___\"——这是 Minn 学到的教训。",
     "no more ... for me 对我来说不要再有……；本册书名句。词表原印「丌要」径改为「不要」。"),
    ("I ran all the way home.", "句型", "我一路跑回家。",
     "\"I ran all the way home.\"", "\"___\"——Minn 气喘吁吁地说。",
     "all the way 一路、自始至终。"),
    # ── P31 词语解释 ─────────────────────────────
    ("Where have you been?", "句型", "你去哪儿了?",
     "\"Where have you been?\"", "\"___？\"妈妈问。",
     "现在完成时 have been (to)。"),
    ("That is what you told me to do.", "句型", "这是你叫我做的。",
     "\"That is what you told me to do.\"", "\"___\"——Minn 回答。",
     "tell sb. to do sth. 叫某人做某事。词表原印「叨我」径改为「叫我」。"),
    ("in a funny way", "短语", "以一种奇怪的方式",
     "Mom looked at Minn in a funny way.", "妈妈___看着 Minn。",
     "词表注：指妈妈用一种奇怪的眼神看着女孩。"),
    # ── P32 词语解释 ─────────────────────────────
    ("kept our deal", "v. 短语", "遵守我们的承诺（keep 的过去式和过去分词）",
     "The monster kept our deal and never came back.", "怪物___，再也没回来。",
     "keep a deal 守约；keep kept kept。"),
    # ── P33 词语解释 ─────────────────────────────
    ("And so are you.", "句型", "你也是。",
     "\"And so are you.\"", "\"___\"——Minn 说。",
     "同 And so was I.，时态不同。"),
]

assert len(entries) == 74, f"expected 74 entries, got {len(entries)}"

start_id = 3208
rows = []
for i, (word, pos, meaning, ex, ex_zh, note) in enumerate(entries):
    rows.append([str(start_id + i), word, pos, meaning, ex, ex_zh, note, BOOK, "未掌握", "0", DATE])

print(f"共 {len(rows)} 条；id 范围: {rows[0][0]} - {rows[-1][0]}")
with open("/home/user/workspace/harvey-vocab/scripts/monsters_rows.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)
print("已写入 monsters_rows.json")
