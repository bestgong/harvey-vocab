#!/usr/bin/env python3
"""The Dinosaur Who Lost His Roar（第二套图书馆 L3-13）词条 — 生成 Sheets 追加 JSON。

非泄漏原则：F 列例句翻译不能透露答案。挖空目标词后，翻译中不出现该词
的直接中文对应；同一句子被多个 id 共享时，各自定制不同的翻译，各锁定
各自的挖空词。
"""
import json

BOOK = "中级-3 第二套图书馆L3-13 The Dinosaur Who Lost His Roar"
DATE = "2026-11-14"

INTRO = "This is a story about five dinosaurs - Sid, Spike, Ross, Ollie and Rex."
SCARE = "But, most of all, Sid liked scaring other dinosaurs."
ROAR = "He had the loudest roar of all."
BERRIES = "Splat! Spike got covered in squashy berries."
STOMP = "Sid just grinned and stomped on his way."
RED = "Sid went red in the face and tiptoed away."
EITHER = "He didn't like having a sore throat either."
RANOFF = "He ran off and didn't look back."

# 从 id 3066 开始（The Mouse's Wedding 到 3065）
entries = [
    # ── P26 词表 ─────────────────────────────
    ("dinosaur", "n.", "恐龙",
     INTRO, "这是一个关于五只___的故事——西德、斯派克、罗斯、奥利和雷克斯。",
     "T-rex 霸王龙；dinosaur 恐龙。"),
    ("in the middle of", "短语", "在……中间",
     "Sid lived in the middle of a big forest.", "西德住在一片大森林的___。",
     "in the middle of the road 在路中间。"),
    ("like doing sth.", "v. 短语", "喜欢做某事（经常性的）",
     "like doing sth.", "___——表示经常性的爱好。",
     "sth. = something 某事；like to do sth. 喜欢做某事（具体某次）。"),
    ("crash through", "v. 短语", "冲撞，穿越（现在分词：crashing）",
     "He liked crashing through bushes.", "他喜欢___灌木丛。",
     "crash 碰撞。"),
    ("bush", "n.", "灌木丛（复数：bushes）",
     "He liked crashing through bushes.", "他喜欢冲撞___。",
     "以 s/x/z/ch/sh 结尾加 es。"),
    ("splash in the river", "v. 短语", "在河里戏水",
     "He liked splashing in the river.", "他喜欢___。",
     "splash 溅、泼（L3-10 学过 splash）。"),
    ("most of all", "短语", "最重要的是",
     SCARE, "但是___，西德最喜欢吓唬其他恐龙。",
     "most of all 最重要的是。"),
    ("scare", "v.", "吓唬（现在分词：scaring）",
     SCARE, "但最重要的是，西德最喜欢___其他恐龙。",
     "scared 害怕的；scarecrow 稻草人。"),
    ("the loudest roar", "n. 短语", "最响亮的吼声",
     ROAR, "他有所有恐龙中___。",
     "loud-louder-loudest；roar 吼叫（L3-8 学过）。"),
    ("of all", "短语", "在所有……当中",
     ROAR, "他拥有___恐龙中最响亮的吼声。",
     "the best of all 最好的（L3-10 学过）。"),
    ("go for a walk", "v. 短语", "散步（过去式：went）",
     "One day, Sid went for a walk.", "有一天，西德去___。",
     "go for a swim 去游泳。"),
    ("berry", "n.", "浆果，莓",
     "Spike was picking berries.", "斯派克正在摘___。",
     "berry-berries（变 y 为 ies）；strawberry 草莓。"),
    ("creep up", "v. 短语", "悄悄逼近（过去式：crept）",
     "Sid crept up behind Spike, and gave a ROAR!", "西德___斯派克身后，大吼一声！",
     "creep-crept-crept（不规则，L3-9 学过 creep up）。"),
    ("get covered in", "v. 短语", "被覆盖起来",
     BERRIES, "啪叽！斯派克___熟透的浆果。",
     "get + 过去分词：被……；词表附图说明：Spike 被熟透的浆果撒了一身。"),
    ("squashy", "v.", "熟透的；容易压坏的",
     BERRIES, "啪叽！斯派克浑身沾满了___浆果。",
     "词表标注 v.，实为形容词 adj.。"),
    ("grin", "v.", "咧着嘴笑（过去式：grinned）",
     STOMP, "西德只是___，迈着大步走了。",
     "grinned 双写 n；grin from ear to ear 笑得合不拢嘴。"),
    ("stomp", "v.", "迈着重重的脚步走（过去式：stomped）",
     STOMP, "西德只是咧嘴一笑，___走了。",
     "stomped 双写 p；重踩着走。"),
    ("fall into the water", "v. 短语", "掉进水里（过去式：fell）",
     "Splash! Ross fell into the water.", "扑通！罗斯___。",
     "fall-fell-fallen（不规则，L3-11 学过 fall over）。"),
    ("collect", "v.", "收集，采集",
     "Ollie was collecting eggs for her dinner.", "奥利正在为晚餐___蛋。",
     "collect stamps 集邮；collection n. 收藏品。"),

    # ── P27 词表 ─────────────────────────────
    ("fried egg", "n. 短语", "煎蛋；荷包蛋",
     "\"I'll have fried eggs tonight.\"", "今晚我要吃___。",
     "fried 油煎的；fried eggs 复数。"),
    ("everywhere", "adv.", "到处",
     "Crack! Eggs went everywhere.", "咔嚓！鸡蛋___。",
     "here and there 到处（近似）。"),
    ("throat hurt", "n. 短语", "喉咙疼痛",
     "When Sid got home, his throat hurt.", "西德回到家时，___。",
     "throat 喉咙；hurt-hurt-hurt（不变）。"),
    ("any more", "短语", "不再",
     "\"You can't scare me any more!\"", "你___也吓不着我了！",
     "not ... any more 不再（L3-8 学过 I don't want it any more.）。"),
    ("go red in the face", "v. 短语", "脸红了（过去式：went）",
     RED, "西德___，偷偷溜走了。",
     "go red 变红；L3-11 学过 red in the face。"),
    ("tiptoe away", "v. 短语", "偷偷摸摸地走，灰溜溜地走了（过去式：tiptoed）",
     RED, "西德脸红了，___。",
     "tiptoe 踮着脚尖；on tiptoe 踮着脚。"),
    ("run all the way home", "v. 短语", "一路跑回家（过去式：ran）",
     "Sid went red and ran all the way home.", "西德红了脸，___。",
     "all the way 一路（L3-7 学过 all the way home）。"),
    ("laugh at", "v. 短语", "嘲笑",
     "Sid didn't like being laughed at.", "西德不喜欢被人___。",
     "laugh at sb. 嘲笑某人；smile at 对……微笑（L3-12 学过）。"),
    ("a sore throat", "n. 短语", "咽喉痛",
     EITHER, "他也不喜欢___。",
     "sore 疼痛的；have a sore throat 喉咙痛。"),
    ("either", "adv.", "也（不）",
     EITHER, "他不喜欢咽喉痛___。",
     "否定句中「也不」用 either；肯定句用 too。"),
    ("spoonful", "n.", "一匙，一勺（的量）",
     "So he ate a spoonful of honey, drank some warm water and went to bed.", "于是他吃了一___蜂蜜，喝了些温水就上床睡觉了。",
     "a spoonful of 一勺……；-ful 后缀表「满……的量」。"),
    ("say sorry for", "v. 短语", "对……说对不起",
     "\"I'll say sorry for scaring them,\" he thought.", "\"我要为吓唬他们___，\"他想。",
     "say sorry to sb. 向某人道歉。"),
    ("odd", "adj.", "奇怪的，反常的",
     "\"That's odd.\"", "\"有点___。\"",
     "odd 奇怪的；另义 奇数的。"),
    ("strange", "adj.", "奇怪的，不寻常的",
     "\"That's strange.\"", "\"真___。\"",
     "stranger 陌生人；strange-ly adv.。"),
    ("footprint", "n.", "脚印，足迹",
     "Sid saw some footprints.", "西德看见一些___。",
     "foot 脚 + print 印痕。"),
    ("lead to", "v. 短语", "通向（过去式：led）",
     "The footprints led to…", "脚印___……",
     "lead-led-led（不规则）。"),
    ("find out", "v. 短语", "发现，查明，看出",
     "There was only one way to find out.", "只有一个办法可以___。",
     "find out + 真相；find 找到。"),
    ("terrify", "v.", "使害怕，使恐惧（过去分词：terrified）",
     "Rex was terrified.", "雷克斯___。",
     "be terrified 吓坏了；terrifying 可怕的。"),
    ("run off", "v. 短语", "逃跑",
     RANOFF, "他___，头也不回。",
     "run-ran-run（不规则）；run off = run away。"),
    ("look back", "v. 短语", "回头看",
     RANOFF, "他逃跑了，没有___。",
     "look back on 回顾。"),
    ("cheers for", "v. 短语", "为……欢呼，喝彩",
     "\"Three cheers for Sid!\" cried the others.", "\"为西德___三声！\"其他恐龙喊道。",
     "cheer 欢呼；Three cheers for ... 为……三呼万岁。"),
    ("mighty", "adj.", "强大的，（动作）用力的，需用力的",
     "His mighty roar saved us from that dinosaur.", "他___的吼声把我们从那只恐龙手里救了出来。",
     "mighty 威力强大的；might n. 力量。"),
]

assert len(entries) == 41, f"expected 41 entries, got {len(entries)}"

start_id = 3066
rows = []
for i, (word, pos, meaning, ex, ex_zh, note) in enumerate(entries):
    rows.append([str(start_id + i), word, pos, meaning, ex, ex_zh, note, BOOK, "未掌握", "0", DATE])

print(f"共 {len(rows)} 条；id 范围: {rows[0][0]} - {rows[-1][0]}")
with open("/home/user/workspace/harvey-vocab/scripts/dino_rows.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)
print("已写入 dino_rows.json")
