#!/usr/bin/env python3
"""The Enormous Turnip（第二套图书馆 L3-11）词条 — 生成 Sheets 追加 JSON。

非泄漏原则：F 列例句翻译不能透露答案。挖空目标词后，翻译中不出现该词
的直接中文对应；同一句子被多个 id 共享时，各自定制不同的翻译，各锁定
各自的挖空词。
"""
import json

BOOK = "中级-3 第二套图书馆L3-11 The Enormous Turnip"
DATE = "2026-11-02"

INTRO = "This story has a farmer, his wife, their son Jack, a dog, a cat, a bird and an enormous turnip."

# 从 id 2992 开始（Today I Will Fly! 到 2991）
entries = [
    # ── P25 词表 ─────────────────────────────
    ("enormous", "adj.", "巨大的，极大的",
     INTRO, "这个故事里有农夫、农妇、他们的儿子杰克、一条狗、一只猫、一只鸟和一个___萝卜。",
     "L3-8 学过 enormous（不同书的独立词条）；huge 同义。"),
    ("turnip", "n.", "萝卜",
     "One morning, the farmer went to his field. He wanted a turnip.", "一天早上，农夫来到田里。他想要一个___。",
     "turnip soup 萝卜汤。"),
    ("one morning", "短语", "一天早上",
     "One morning, the farmer went to his field. He wanted a turnip.", "___，农夫来到田里。他想要一个萝卜。",
     "one + 时间：某个……（one day 有一天）。"),
    ("huge", "adj.", "庞大的，极大的",
     "\"It's huge!\"", "\"它___！\"",
     "huge-huger-hugest。"),
    ("pick this one", "v. 短语", "选这个",
     "\"I'll pick this one,\" thought the farmer.", "\"我要___，\"农夫想。",
     "pick 挑选；this one 这个。"),
    ("tug at", "v. 短语", "使劲拔，使劲拉（过去式：tugged）",
     "The farmer tugged and tugged at the turnip.", "农夫对着萝卜___。",
     "tug 用力拉；tugged 双写 g。"),
    ("puffing and panting", "短语", "气喘吁吁",
     "The farmer's wife saw the farmer puffing and panting.", "农妇看见农夫___。",
     "puff 喘气 + pant 气喘；进行时形式。"),
    ("hug", "v.", "抱住（过去式：hugged）",
     "She hugged the farmer.", "她___农夫。",
     "hug 拥抱；hugged 双写 g。"),
    ("grab", "v.", "抓住（过去式：grabbed）",
     "He grabbed the turnip leaves.", "他___萝卜缨子。",
     "grab 抓取；grabbed 双写 b。"),
    ("tug and tug", "v. 短语", "拔呀拔（过去式：tugged）",
     "They both tugged and tugged.", "他们俩___。",
     "动词叠用表反复：tugged and tugged。"),
    ("hold", "v.", "抓住（过去式：held）",
     "Jack held his mother's skirt.", "杰克___妈妈的裙子。",
     "hold-held-held（不规则）。"),
    ("red in the face", "短语", "脸涨得通红",
     "And they tugged and tugged until they were red in the face.", "他们拔呀拔，拔得___。",
     "red in the face 因用力而涨红脸。"),
    ("race into the field", "v. 短语", "跑到田地里",
     "He raced into the field.", "他___。",
     "race 跑、赛跑；raced 加 ed。"),
    ("try again", "v. 短语", "再来一次",
     "\"Let's try again,\" said the farmer.", "\"我们___，\"农夫说。",
     "try-try again 重来一次。"),
    ("as hard as they could", "短语", "尽他们最大的努力",
     "They all tugged and tugged as hard as they could.", "他们全都拔呀拔，___。",
     "as hard as sb. can/could 尽最大力气。"),
    ("arrive", "v.", "到来",
     "No one saw the cat arrive.", "没有人看见猫___。",
     "arrive at/in 到达；see sb. do sth. 看见某人做某事。"),
    ("rip", "v.", "撕裂（过去式：ripped）",
     "The dog ripped Jack's shirt.", "狗___杰克的衬衫。",
     "ripped 双写 p；rip apart 撕碎。"),
    ("tear", "v.", "撕碎（过去式：tore）",
     "Jack tore his mother's skirt.", "杰克___妈妈的裙子。",
     "tear-tore-torn（不规则）；另义 n. 眼泪。"),
    ("let go of", "v. 短语", "松手放开",
     "She let go of the farmer.", "她把农夫___了。",
     "let go of sb./sth. 放开……。"),
    ("fall over", "v. 短语", "跌倒，摔倒（过去式：fell）",
     "And they all fell over.", "他们全都___。",
     "fall-fell-fallen（不规则，L3-7 学过 fell on）。"),

    # ── P26 词表 ─────────────────────────────
    ("brush off", "v. 短语", "刷去",
     "The farmer brushed the dirt off his clothes.", "农夫把衣服上的土___。",
     "brush 刷；brush off 掸掉、刷掉。"),
    ("try once more", "v. 短语", "再试一遍",
     "\"Let's try once more,\" he said.", "\"我们___，\"他说。",
     "once more = one more time 再一次。"),
    ("just then", "短语", "就在那时",
     "Just then, a bird flew past.", "___，一只鸟飞了过去。",
     "just 正；then 那时。"),
    ("peck", "v.", "啄（过去式：pecked）",
     "The bird pecked the cat's tail.", "小鸟___猫的尾巴。",
     "pecked 双写 k；啄食。"),
    ("some more", "短语", "再来一些，再多一点",
     "They tugged and tugged and tugged some more.", "他们拔呀拔，又___。",
     "some more 再来一点。"),
    ("begin to move", "v. 短语", "开始动了（过去式：began）",
     "Slowly, slowly, very, very slowly, the turnip began to move.", "慢慢地，非常非常慢地，萝卜___。",
     "begin-began-begun（不规则）；begin to do sth.。"),
    ("pop out of the ground", "v. 短语", "从地下冒出来（过去式：popped）",
     "At last, the turnip popped out of the ground.", "最后，萝卜___。",
     "pop 突然出现；popped 双写 p。"),
    ("time for bed", "短语", "该睡觉了",
     "\"Time for bed,\" he said, yawning.", "\"___，\"他打着哈欠说。",
     "It's time for + 名词：到……的时间了。"),
    ("yawn", "v.", "打哈欠（现在分词：yawning）",
     "\"Time for bed,\" he said, yawning.", "\"该睡觉了，\"他说着，___。",
     "yawning 打着哈欠。"),
    ("chop up", "v. 短语", "砍成小块，切碎",
     "In the morning, Jack helped his mother chop up the turnip.", "第二天早上，杰克帮妈妈把萝卜___。",
     "chop 砍；chopped 双写 p。"),
    ("for lunch", "短语", "吃午饭（晚餐）",
     "They ate turnip soup for lunch…", "他们___喝萝卜汤……",
     "词表原形为 for lunch（supper），for supper 吃晚餐同理。"),
    ("every day for a month", "短语", "一个月来每天都这样",
     "…every day for a month.", "……___。",
     "for + 时间段：持续……。"),
    ("carrot", "n.", "胡萝卜",
     "\"Next year I'm growing carrots,\" said the farmer.", "\"明年我要种___了，\"农夫说。",
     "carrot stick 胡萝卜条（L3-10 stick 词条提过）。"),
]

assert len(entries) == 33, f"expected 33 entries, got {len(entries)}"

start_id = 2992
rows = []
for i, (word, pos, meaning, ex, ex_zh, note) in enumerate(entries):
    rows.append([str(start_id + i), word, pos, meaning, ex, ex_zh, note, BOOK, "未掌握", "0", DATE])

print(f"共 {len(rows)} 条；id 范围: {rows[0][0]} - {rows[-1][0]}")
with open("/home/user/workspace/harvey-vocab/scripts/turnip_rows.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)
print("已写入 turnip_rows.json")
