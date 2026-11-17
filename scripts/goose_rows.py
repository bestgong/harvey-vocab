#!/usr/bin/env python3
"""The Goose that Laid the Golden Egg（第二套图书馆 L3-14）词条 — 生成 Sheets 追加 JSON。

非泄漏原则：F 列例句翻译不能透露答案。挖空目标词后，翻译中不出现该词
的直接中文对应；同一句子被多个 id 共享时，各自定制不同的翻译，各锁定
各自的挖空词。
"""
import json

BOOK = "中级-3 第二套图书馆L3-14 The Goose that Laid the Golden Egg"
DATE = "2026-11-17"

INTRO = "This story is about Tom, Elena, a little white goose, a goat, some hens and a goldsmith."
TRICK = "At first Tom thought it was a trick."
DRESS = "He bought a new dress for Elena."
MONEY = "Tom had never seen so much money."

# 从 id 3107 开始（The Dinosaur Who Lost His Roar 到 3106）
entries = [
    # ── P24 词表 ─────────────────────────────
    ("goldsmith", "n.", "金匠",
     INTRO, "这个故事讲的是汤姆、埃莱娜、一只小白鹅、一头山羊、几只母鸡和一个___。",
     "gold 金子 + smith 匠人；blacksmith 铁匠。"),
    ("this map shows", "句型", "这张地图显示",
     "This map shows where Tom and Elena live.", "___汤姆和埃莱娜住在哪里。",
     "show 显示；where 引导的从句。"),
    ("cottage", "n.", "小屋，村舍",
     "Tom lived in a small cottage…", "汤姆住在一间小___里……",
     "村舍小屋；cottage cheese 农家鲜奶酪。"),
    ("poor", "adj.", "贫穷的",
     "They were very poor but they had everything they needed.", "他们非常___，但需要的东西一样不缺。",
     "poor-poorer-poorest；the poor 穷人（复数概念）。"),
    ("goat", "n.", "山羊",
     "They had a goat to give them milk.", "他们养了一头___给他们产奶。",
     "goat 山羊；sheep 绵羊。"),
    ("vegetable", "n.", "蔬菜",
     "They had a garden to grow vegetables…", "他们有一个园子种___……",
     "vegetables 复数常表「各种蔬菜」。"),
    ("geese", "n.", "鹅（goose 的复数）",
     "…and they had hens and geese for fresh eggs.", "……他们还养了母鸡和___，好有新鲜的蛋。",
     "goose-geese（不规则复数，同 mouse-mice）。"),
    ("every morning", "短语", "每天早上",
     "Every morning, Tom collected the eggs.", "___，汤姆都去捡鸡蛋。",
     "every + 单数时间：every day 每天。"),
    ("in the village", "短语", "在村里",
     "He took them to sell in the village.", "他把蛋拿到___去卖。",
     "village 村庄；in the city 在城里。"),
    ("something strange", "n. 短语", "奇怪的东西",
     "One morning he found something strange.", "一天早上，他发现了___。",
     "something + 形容词后置。"),
    ("dark yellow", "n. 短语", "深黄色",
     "One of the eggs was dark yellow and very heavy.", "其中一只蛋是___，而且非常重。",
     "dark 深……；light yellow 浅黄色。"),
    ("at first", "短语", "最初",
     TRICK, "___，汤姆以为这是个恶作剧。",
     "first 首先；at first 起初（后来变了）。"),
    ("trick", "n.", "恶作剧",
     TRICK, "最初，汤姆以为这是个___。",
     "play a trick on sb. 捉弄某人（L3-2 学过）。"),
    ("steal", "v.", "偷窃，盗窃（过去式：stole）",
     "\"Look! Someone stole an egg and left a stone.\"", "\"看！有人___了一只蛋，留下一块石头。\"",
     "steal-stole-stolen（不规则）。"),
    ("amazed", "adj.", "惊奇的，惊讶的",
     "Elena was amazed. \"That's not a stone, Tom!\"", "埃莱娜___。\"汤姆，那可不是石头！\"",
     "amazed 感到惊讶的；amazing 令人惊讶的。"),
    ("solid", "adj.", "实心的，纯的",
     "It was a solid golden egg.", "那是一只___的金蛋。",
     "solid 固体、实心；solid gold 纯金。"),
    ("How much?", "句型", "多少钱？",
     "\"How much?\"", "\"___？\"",
     "问价格；How much money? 多少钱。"),
    ("so much money", "n. 短语", "这么多的钱",
     MONEY, "汤姆从来没见过___。",
     "so many + 可数复数；so much + 不可数。"),
    ("bought", "v.", "买（buy 的过去式）",
     DRESS, "他给埃莱娜___一条新连衣裙。",
     "buy-bought-bought（不规则）。"),
    ("dress", "n.", "连衣裙，套裙",
     DRESS, "他给埃莱娜买了一条新___。",
     "dress n. 连衣裙；v. 穿衣。"),
    ("it's too good for me", "句型", "这对我来说太好（太贵重）了",
     "\"Oh Tom, it's too good for me!\"", "\"哦汤姆，___！\"",
     "too + 形容词 + for sb. 对某人来说太……。"),
    ("roof", "n.", "屋顶",
     "\"And we need to fix the roof.\"", "\"而且我们得修___了。\"",
     "under one roof 在同一个屋檐下。"),

    # ── P25 词表 ─────────────────────────────
    ("right", "adj.", "正确的",
     "Maybe Elena was right.", "也许埃莱娜是___。",
     "right 另义 右边；You're right. 你说得对。"),
    ("save the money", "v. 短语", "省钱",
     "Maybe he should have saved the money.", "也许他当初应该___才对。",
     "save 另义 救（L3-13 学过 saved us）。"),
    ("spend all of it", "v. 短语", "都花光了",
     "But it was too late. He had spent all of it.", "可是太迟了，他已经___。",
     "spend-spent-spent（不规则）。"),
    ("the next morning", "短语", "第二天早上",
     "Then, the next morning, he found another golden egg.", "然后，___，他又发现了一枚金蛋。",
     "next morning 第二天早上；L3-9 学过 next week。"),
    ("clothes", "n.", "衣服，衣物，礼服",
     "He bought new clothes for himself and Elena.", "他给自己和埃莱娜买了新___。",
     "clothes 本身是复数；a piece of clothing 一件衣服。"),
    ("build", "v.", "建造，修建（过去式：built）",
     "He built a bigger and better house.", "他___了一座更大更好的房子。",
     "build-built-built（不规则）。"),
    ("servant", "n.", "仆人，佣人（复数：servants）",
     "They had a big garden and lots of servants.", "他们有了大花园和许多___。",
     "serve 服务 → servant 仆人。"),
    ("full of gold", "短语", "装满了金子",
     "\"The little white goose must be full of gold.\"", "\"这只小白鹅肚子里一定___。\"",
     "be full of 装满……（L3-9 学过 full of children）。"),
    ("creep", "v.", "悄悄地缓慢行进（过去式：crept）",
     "They crept outside.", "他们___出了门。",
     "creep-crept-crept（不规则，L3-9/13 学过）。"),
    ("kill", "v.", "杀死",
     "Elena grabbed the goose. Tom killed it.", "埃莱娜抓住鹅，汤姆___了它。",
     "kill 另义 消磨（时间）。"),
    ("cut open", "v. 短语", "剖开，切开",
     "Then they cut the goose open.", "然后他们把鹅___。",
     "cut-cut-cut（不变）；cut + 宾语 + open。"),
    ("greedy", "adj.", "贪婪的，贪心的",
     "They had been too greedy.", "他们太___了。",
     "greed 贪婪 → greedy；greedily adv.。"),
    ("never", "adv.", "永不；不会",
     "He never found another golden egg.", "他___找到过另一枚金蛋。",
     "never 从不；L3-9 学过（will never 绝不会）。"),
]

assert len(entries) == 35, f"expected 35 entries, got {len(entries)}"

start_id = 3107
rows = []
for i, (word, pos, meaning, ex, ex_zh, note) in enumerate(entries):
    rows.append([str(start_id + i), word, pos, meaning, ex, ex_zh, note, BOOK, "未掌握", "0", DATE])

print(f"共 {len(rows)} 条；id 范围: {rows[0][0]} - {rows[-1][0]}")
with open("/home/user/workspace/harvey-vocab/scripts/goose_rows.json", "w", encoding="utf-8") as f:
    json.dump(rows, f, ensure_ascii=False, indent=2)
print("已写入 goose_rows.json")
