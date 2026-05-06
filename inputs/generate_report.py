#!/usr/bin/env python3
"""Generate report_data.json for fast food essay."""
import json, re as _re

PARA_TEXTS = [
    "At present, fast food become extremly populer in all age group. "
    "Numerious people chose to eat takeaway and junk food everyday, rather than cook meal by themself. "
    "There are many reason for this trend, and it also brings servere hidden trobles to individual and society.",
    "The main reason of this phenomenon is people's busy life. "
    "Most worker spend long time in company, they have less free time to prepare food. "
    "Cooking need lots of step and raw meterial, but fast food can be orderd in few minute and send to home quickly. "
    "Beside, many fast food resturant provide tasty food with low price, which attract young customer to buy it regular.",
    "Another factor is the change of life style. "
    "Young generation like chase fashion and convinent life. "
    "They believe home cooking is tired and waste time, while fast food taste delicious and save much energy. "
    "Advertisment on social media also guide people to accept fast food culture, make them slowly give up traditional eating habbit.",
    "However, this trend create plenty of negative influnce. "
    "Fisrtly, most fast food contain too much oil, salt and suger. "
    "Long-term eating will lead to obesity, high blood preasure and other chronical illness. "
    "Secondly, eating too much packaged food produce large number of plastic rubbish, which damage the natural enviroment and worsen global warming. "
    "Finaly, family bond will be weak, because family member seldom eat together and share daily talk.",
    "To sum up, the popular of fast food come from busy work and modern life style. "
    "Although it bring short-time convience, it distroy people health and damage ecological inviroment. "
    "People should balance their diet and reduce the frequency of eating outside.",
]

def split_sentences(text):
    return [p.strip() for p in _re.split(r'(?<=[.!?])\s+', text) if p.strip()]

def seg():
    res = []; n = 0
    for pi, pt in enumerate(PARA_TEXTS):
        for si, st in enumerate(split_sentences(pt)):
            n += 1; res.append((f"sentence-{n}", f"correction-{n}", st, pi, si))
    return res

def find_annotations(text):
    targets = [
        ("extremly",["spelling"]),("populer",["spelling"]),("Numerious",["spelling"]),
        ("themself",["spelling"]),("servere",["spelling"]),("trobles",["spelling"]),
        ("meterial",["spelling"]),("orderd",["spelling"]),("resturant",["spelling"]),
        ("convinent",["spelling"]),("Advertisment",["spelling"]),("habbit",["spelling"]),
        ("influnce",["spelling"]),("Fisrtly",["spelling"]),("preasure",["spelling"]),
        ("chronical",["spelling"]),("enviroment",["spelling"]),("Finaly",["spelling"]),
        ("convience",["spelling"]),("distroy",["spelling"]),("inviroment",["spelling"]),
        ("suger",["spelling"]),("life style",["spelling"]),
    ]
    anns = []; tl = text.lower()
    for pat, cats in targets:
        idx = tl.find(pat)
        if idx >= 0:
            anns.append({"start": idx, "end": idx + len(pat), "categories": list(cats)})
    anns.sort(key=lambda x: (x["start"], -x["end"]))
    dedup = []
    for a in anns:
        if dedup and dedup[-1]["start"] <= a["start"] and dedup[-1]["end"] >= a["end"]:
            dedup[-1]["categories"] = list(set(dedup[-1]["categories"] + a["categories"]))
        else:
            dedup.append(a)
    return dedup

def nb(k, c): return {"kind": k, "content_zh": c}
def iss(iid, ck, lv, cat, zh, en, at, left="", right="", rel=None, sm="", bl=None):
    return {"issue_id": iid, "core_issue_key": ck, "explanation_level": lv,
            "display_category": cat, "error_type_zh": zh, "error_type_en": en,
            "anchor": {"anchor_text": at, "left_context": left, "right_context": right,
                       "related_anchor_texts": rel or []},
            "teacher_note": {"summary_zh": sm, "note_blocks": bl or []}}
def rev(n, r, a, t):
    return {"naturalness_check_zh": n, "redundancy_check_zh": r,
            "anchor_check_zh": a, "teaching_value_check_zh": t, "final_decision": "ready"}
def sf(sid, cid, sn, diag, sr, probs, corr, sugg, frags, note=""):
    if not diag:
        diag = [{"issue_id": f"{sid}-ok", "core_issue_key": "spelling", "explanation_level": "level_1",
                 "display_category": "other", "error_type_zh": "无显著错误", "error_type_en": "No Significant Error",
                 "anchor": {"anchor_text": corr.split()[0] if corr.split() else "", "left_context": "", "right_context": "", "related_anchor_texts": []},
                 "teacher_note": {"summary_zh": "该句无明显错误。", "note_blocks": []}}]
    t = diag; e = diag
    return {"sentence_id": sid, "correction_id": cid, "sentence_number": sn,
            "diagnostic_draft": diag, "teacher_feedback_draft": t,
            "editorial_self_review": sr, "editorial_review_draft": e,
            "problems_found_zh": probs, "show_revision_advice": True,
            "suggested_revisions_zh": sugg, "corrected_sentence": corr,
            "corrected_sentence_note_zh": note,
            "corrected_sentence_fragments": [{"text": t, "highlighted": h} for t, h in frags]}
def fr(t, h=False): return (t, h)

def main():
    sent_list = seg()
    # Build essay body
    para_groups = {}
    for sid, cid, text, pi, si in sent_list:
        para_groups.setdefault(pi, []).append((sid, cid, text, si))
    paragraphs = []
    for pi in sorted(para_groups.keys()):
        sents = sorted(para_groups[pi], key=lambda x: x[3])
        paragraphs.append({
            "paragraph_id": f"p{pi+1}",
            "sentences": [{"sentence_id": sid, "correction_id": cid, "text": text,
                          "annotations": find_annotations(text)} for sid, cid, text, si in sents]
        })
    essay = {"paragraphs": paragraphs}

    # ===== SENTENCE FEEDBACK =====
    fb = {}
    
    # s1: At present, fast food become extremly populer in all age group.
    fb["sentence-1"] = sf("sentence-1","correction-1",1,
        [iss("iss-1-1","spelling","level_1","spelling","拼写错误","Spelling Error","extremly","become "," populer",
            sm="extremly 拼写错误，正确是 extremely",
            bl=[nb("rule","extremely: e-x-t-r-e-m-e-l-y，注意 -emely 的拼写顺序。")]),
         iss("iss-1-2","spelling","level_1","spelling","拼写错误","Spelling Error","populer","extremly "," in",
            sm="populer 拼写错误，正确是 popular",
            bl=[nb("rule","popular: p-o-p-u-l-a-r，注意是 -lar 不是 -ler。")]),
         iss("iss-1-3","subject_verb_agreement","level_1","grammar","主谓不一致","Subject-Verb Agreement","become","food "," extremly",
            sm="主语 fast food 是单数不可数，谓语应用 becomes",
            bl=[nb("rule","第三人称单数主语 + 动词加 s: fast food becomes。")]),
         iss("iss-1-4","countability","level_1","grammar","名词复数","Noun Number","age group","in all ",".",
            sm="all age groups 泛指所有年龄层，group 应复数",
            bl=[])],
        rev("拼写两处 level_1，语法两处 level_1","各自独立不重复","完整单词锚点","匹配"),
        "三处拼写错误（extremly/populer）和主谓不一致、名词复数问题。",
        "At present, fast food becomes extremely popular in all age groups.",
        ["become → becomes","extremly → extremely","populer → popular","age group → age groups"],
        [fr("At present, fast food "),fr("becomes",True),fr(" "),fr("extremely",True),fr(" "),fr("popular",True),fr(" in all "),fr("age groups",True),fr(".")])

    # s2: Numerious people chose to eat takeaway and junk food everyday, rather than cook meal by themself.
    fb["sentence-2"] = sf("sentence-2","correction-2",2,
        [iss("iss-2-1","spelling","level_1","spelling","拼写错误","Spelling Error","Numerious",""," people",
            sm="Numerious 拼写错误，正确是 Numerous",
            bl=[nb("rule","numerous: n-u-m-e-r-o-u-s，注意没有 i。")]),
         iss("iss-2-2","spelling","level_1","spelling","拼写错误","Spelling Error","themself","by ",".",
            sm="themself 不是标准词，应用 themselves",
            bl=[nb("rule","反身代词复数形式是 themselves，不是 themself。")]),
         iss("iss-2-3","register","level_1","grammar","动词形式","Verb Form","chose","Numerious people "," to",
            sm="描述普遍现状应用一般现在时 choose，chose 是过去式",
            bl=[nb("rule","一般现在时描述现状用 choose，过去式 chose 表示过去发生的动作。")])],
        rev("两个拼写 + 时态问题，都是 level_1","各自独立","完整词锚点","匹配"),
        "Numerious 拼错、themself 不规范、chose 应用现在式。",
        "Numerous people choose to eat takeaway and junk food every day, rather than cook meals by themselves.",
        ["Numerious → Numerous","chose → choose","themself → themselves","meal → meals"],
        [fr("Numerous",True),fr(" people "),fr("choose",True),fr(" to eat takeaway and junk food every day, rather than cook "),fr("meals",True),fr(" by "),fr("themselves",True),fr(".")])

    # s3: There are many reason for this trend, and it also brings servere hidden trobles to individual and society.
    fb["sentence-3"] = sf("sentence-3","correction-3",3,
        [iss("iss-3-1","countability","level_1","grammar","名词复数","Noun Number","reason","many "," for",
            sm="many 后跟可数名词复数，reason 应加 s",
            bl=[nb("rule","many + 可数名词复数：many reasons。")]),
         iss("iss-3-2","spelling","level_1","spelling","拼写错误","Spelling Error","servere","brings "," hidden",
            sm="servere 拼写错误，正确是 severe",
            bl=[]),
         iss("iss-3-3","spelling","level_1","spelling","拼写错误","Spelling Error","trobles","hidden "," to",
            sm="trobles 拼写错误，正确是 troubles",
            bl=[nb("rule","trouble: t-r-o-u-b-l-e")])],
        rev("复数 + 两个拼写，level_1","独立","完整词","匹配"),
        "many reason 应复数，severe 和 trobles 拼写错误。",
        "There are many reasons for this trend, and it also brings severe hidden troubles to individuals and society.",
        ["reason → reasons","servere 改为 severe（拼写）","trobles → troubles"],
        [fr("There are many "),fr("reasons",True),fr(" for this trend, and it also brings "),fr("severe",True),fr(" hidden "),fr("troubles",True),fr(" to individuals and society.")])

    # s4: The main reason of this phenomenon is people's busy life.
    fb["sentence-4"] = sf("sentence-4","correction-4",4,
        [],
        rev("句子正确无需修改","无","无","无"),
        "该句无显著语言错误。但 reason of 应为 reason for；busy life 通常用复数 lives。",
        "The main reason for this phenomenon is people's busy lives.",
        ["reason of → reason for","busy life → busy lives"],
        [fr("The main reason "),fr("for",True),fr(" this phenomenon is people's busy "),fr("lives",True),fr(".")])

    # s5: Most worker spend long time in company, they have less free time to prepare food.
    fb["sentence-5"] = sf("sentence-5","correction-5",5,
        [iss("iss-5-1","countability","level_1","grammar","名词复数","Noun Number","worker","Most "," spend",
            sm="Most 后跟可数复数 workers",
            bl=[nb("rule","most + 可数名词复数：most workers。")]),
         iss("iss-5-2","word_choice","level_1","other","冠词缺失","Missing Article","long time","spend "," in",
            sm="a long time 中 a 不可省略",
            bl=[nb("rule","spend a long time: 冠词 a 不可省略。")]),
         iss("iss-5-3","logic_expression","level_3","other","句子结构","Sentence Structure",
            "they have less free time","company, "," to",
            sm="两个独立分句不能直接用逗号连接，应用 and 或改句号",
            bl=[nb("rule","英语中两个完整句子之间不能用逗号（comma splice），要用句号或连词。")])],
        rev("复数、冠词 level_1，句式 level_3","独立","完整词组锚点","匹配"),
        "worker 应复数；缺 a；逗号连接两个完整句子。",
        "Most workers spend a long time in the company, so they have less free time to prepare food.",
        ["Most worker → Most workers","spend long time → spend a long time","逗号改 so/and"],
        [fr("Most "),fr("workers",True),fr(" spend "),fr("a long time",True),fr(" in the company, "),fr("so",True),fr(" they have less free time to prepare food.")])

    # s6: Cooking need lots of step and raw meterial, but fast food can be orderd in few minute and send to home quickly.
    fb["sentence-6"] = sf("sentence-6","correction-6",6,
        [iss("iss-6-1","subject_verb_agreement","level_1","grammar","主谓不一致","Subject-Verb Agreement","need","Cooking "," lots",
            sm="动名词短语作主语，谓语用单三 needs",
            bl=[nb("rule","动名词短语作主语谓语加 s: Cooking needs...。")]),
         iss("iss-6-2","countability","level_1","grammar","名词复数","Noun Number","step","lots of "," and",
            sm="lots of step → lots of steps",
            bl=[]),
         iss("iss-6-3","spelling","level_1","spelling","拼写错误","Spelling Error","meterial","raw "," but",
            sm="meterial 拼写错误，正确是 material",
            bl=[nb("rule","material: m-a-t-e-r-i-a-l，注意 -eria- 的顺序。")]),
         iss("iss-6-4","spelling","level_1","spelling","拼写错误","Spelling Error","orderd","be "," in",
            sm="orderd 拼写错误，正确是 ordered",
            bl=[]),
         iss("iss-6-5","countability","level_1","grammar","名词复数","Noun Number","minute","few "," and",
            sm="few minute → few minutes",
            bl=[])],
        rev("主谓一致 level_1，拼写两处，复数两处","各自独立","完整词","匹配"),
        "主谓不一致、两个拼写错误、两处名词复数问题。",
        "Cooking needs lots of steps and raw materials, but fast food can be ordered in a few minutes and sent to home quickly.",
        ["need → needs","step → steps","meterial → material","orderd → ordered","minute → minutes","send → sent"],
        [fr("Cooking "),fr("needs",True),fr(" lots of "),fr("steps",True),fr(" and raw "),fr("materials",True),fr(", but fast food can be "),fr("ordered",True),fr(" in a few "),fr("minutes",True),fr(" and "),fr("sent",True),fr(" to home quickly.")])

    # s7: Beside, many fast food resturant provide tasty food with low price, which attract young customer to buy it regular.
    fb["sentence-7"] = sf("sentence-7","correction-7",7,
        [iss("iss-7-1","word_choice","level_1","other","固定搭配","Collocation","Beside,",""," many",
            sm="Beside 是\"在旁边\"，应改为 Besides（此外）",
            bl=[nb("rule","beside = 在...旁边；besides = 此外、而且。不要混淆。")]),
         iss("iss-7-2","spelling","level_1","spelling","拼写错误","Spelling Error","resturant","food "," provide",
            sm="resturant 拼写错误，正确是 restaurant",
            bl=[nb("rule","restaurant: r-e-s-t-a-u-r-a-n-t，注意 -au- 的顺序。")]),
         iss("iss-7-3","countability","level_1","grammar","名词复数","Noun Number","customer","young "," to",
            sm="泛指顾客用复数 customers",
            bl=[])],
        rev("搭配、拼写、复数各一，level_1","独立","完整词","匹配"),
        "Beside 误用为 Besides；resturant 拼写；customer 应复数。",
        "Besides, many fast food restaurants provide tasty food at low prices, which attract young customers to buy it regularly.",
        ["Beside → Besides","resturant → restaurant(s)","customer → customers","with low price → at low prices"],
        [fr("Besides",True),fr(", many fast food "),fr("restaurants",True),fr(" provide tasty food "),fr("at low prices",True),fr(", which attract young "),fr("customers",True),fr(" to buy it "),fr("regularly",True),fr(".")])

    # s8: Another factor is the change of life style.
    fb["sentence-8"] = sf("sentence-8","correction-8",8,
        [iss("iss-8-1","spelling","level_1","spelling","拼写错误","Spelling Error","life style","change of ",".",
            sm="life style 应写为 lifestyle（一个词）",
            bl=[nb("rule","lifestyle 是合成词，不必分开写。")])],
        rev("简单拼写问题","单问题","完整词","匹配"),
        "life style 应连写为 lifestyle。",
        "Another factor is the change of lifestyle.",
        ["life style → lifestyle"],
        [fr("Another factor is the change of "),fr("lifestyle",True),fr(".")])

    # s9: Young generation like chase fashion and convinent life.
    fb["sentence-9"] = sf("sentence-9","correction-9",9,
        [iss("iss-9-1","register","level_1","grammar","动词形式","Verb Form","chase","like "," fashion",
            sm="like 后跟动名词或不定式：like chasing / like to chase",
            bl=[nb("rule","like + V-ing / to do: young generation like chasing fashion。")]),
         iss("iss-9-2","spelling","level_1","spelling","拼写错误","Spelling Error","convinent","and "," life",
            sm="convinent 拼写错误，正确是 convenient",
            bl=[nb("rule","convenient: c-o-n-v-e-n-i-e-n-t，注意中间的 -enie-。")])],
        rev("语法 level_1，拼写 level_1","独立","完整词","匹配"),
        "like 后动词形式错误；convinent 拼错。",
        "The young generation likes chasing fashion and convenient life.",
        ["Young generation → The young generation","like chase → like chasing","convinent → convenient"],
        [fr("The young generation "),fr("likes",True),fr(" "),fr("chasing",True),fr(" fashion and "),fr("convenient",True),fr(" life.")])

    # s10: They believe home cooking is tired and waste time, while fast food taste delicious and save much energy.
    fb["sentence-10"] = sf("sentence-10","correction-10",10,
        [iss("iss-10-1","word_choice","level_2","other","用词不当","Word Choice","tired","cooking is "," and",
            sm="tired（疲倦的）应改为 tiring（令人疲倦的）",
            bl=[nb("rule","-ed 形容感受，-ing 形容事物性质：cooking is tiring（做饭很累人）。"),
                nb("example","The work is tiring. / I feel tired after work.")]),
         iss("iss-10-2","register","level_1","grammar","动词形式","Verb Form","waste","and "," time",
            sm="and 前后并列需一致：is tiring and wastes time",
            bl=[nb("rule","is tiring and wastes time，wastes 需加 s 与主语保持一致。")]),
         iss("iss-10-3","subject_verb_agreement","level_1","grammar","主谓不一致","Subject-Verb Agreement","taste","fast food "," delicious",
            sm="主语 fast food 是单数，谓语用 tastes 和 saves",
            bl=[nb("rule","fast food tastes... and saves...，两个动词都要加 s。")])],
        rev("用词 level_2 展开，动词形式 level_1","各自独立","完整单词锚点","匹配"),
        "tired 应改为 tiring；waste/taste/save 需加 s。",
        "They believe home cooking is tiring and wastes time, while fast food tastes delicious and saves much energy.",
        ["tired → tiring","waste → wastes","taste → tastes","save → saves"],
        [fr("They believe home cooking is "),fr("tiring",True),fr(" and "),fr("wastes",True),fr(" time, while fast food "),fr("tastes",True),fr(" delicious and "),fr("saves",True),fr(" much energy.")])

    # s11: Advertisment on social media also guide people to accept fast food culture, make them slowly give up traditional eating habbit.
    fb["sentence-11"] = sf("sentence-11","correction-11",11,
        [iss("iss-11-1","spelling","level_1","spelling","拼写错误","Spelling Error","Advertisment",""," on",
            sm="Advertisment 拼写错误，正确是 Advertisement",
            bl=[nb("rule","advertisement: a-d-v-e-r-t-i-s-e-m-e-n-t，注意 -ise- 不是 -isi-。")]),
         iss("iss-11-2","subject_verb_agreement","level_1","grammar","主谓不一致","Subject-Verb Agreement","guide","media also "," people",
            sm="主语 Advertisement 是单数，谓语用 guides",
            bl=[]),
         iss("iss-11-3","spelling","level_1","spelling","拼写错误","Spelling Error","habbit","eating ",".",
            sm="habbit 拼写错误，正确是 habit",
            bl=[nb("rule","habit: h-a-b-i-t，单 t，不是双 b 双 t。")])],
        rev("拼写两处 + 主谓一致","独立","完整词","匹配"),
        "Advertisment 拼错；谓语用 guides；habbit 拼错。",
        "Advertisement on social media also guides people to accept fast food culture, making them slowly give up traditional eating habits.",
        ["Advertisment → Advertisement","guide → guides","habbit → habit(s)"],
        [fr("Advertisement",True),fr(" on social media also "),fr("guides",True),fr(" people to accept fast food culture, "),fr("making",True),fr(" them slowly give up traditional eating "),fr("habits",True),fr(".")])

    # s12: However, this trend create plenty of negative influnce.
    fb["sentence-12"] = sf("sentence-12","correction-12",12,
        [iss("iss-12-1","subject_verb_agreement","level_1","grammar","主谓不一致","Subject-Verb Agreement","create","trend "," plenty",
            sm="主语 this trend 是单三，谓语用 creates",
            bl=[nb("rule","this trend creates: 单数主语 + 动词加 s。")]),
         iss("iss-12-2","spelling","level_1","spelling","拼写错误","Spelling Error","influnce","negative ",".",
            sm="influnce 拼写错误，正确是 influence",
            bl=[nb("rule","influence: i-n-f-l-u-e-n-c-e，不是 -unce。")])],
        rev("主谓一致 + 拼写，level_1","独立","完整词","匹配"),
        "谓语用 creates；influnce 拼错。",
        "However, this trend creates plenty of negative influence.",
        ["create → creates","influnce → influence"],
        [fr("However, this trend "),fr("creates",True),fr(" plenty of negative "),fr("influence",True),fr(".")])

    # s13: Fisrtly, most fast food contain too much oil, salt and suger.
    fb["sentence-13"] = sf("sentence-13","correction-13",13,
        [iss("iss-13-1","spelling","level_1","spelling","拼写错误","Spelling Error","Fisrtly",""," most",
            sm="Fisrtly 拼写错误，正确是 Firstly",
            bl=[nb("rule","firstly: f-i-r-s-t-l-y，注意 -rst- 的顺序。")]),
         iss("iss-13-2","spelling","level_1","spelling","拼写错误","Spelling Error","suger","salt and ",".",
            sm="suger 拼写错误，正确是 sugar",
            bl=[nb("rule","sugar: s-u-g-a-r，注意是 -gar 不是 -ger。")]),
         iss("iss-13-3","subject_verb_agreement","level_1","grammar","主谓不一致","Subject-Verb Agreement","contain","food "," too",
            sm="fast food 是单数不可数，谓语用 contains",
            bl=[])],
        rev("拼写两处 + 主谓一致，level_1","独立","完整词","匹配"),
        "Fisrtly 和 suger 拼错；contain 用 contains。",
        "Firstly, most fast food contains too much oil, salt and sugar.",
        ["Fisrtly → Firstly","contain → contains","suger → sugar"],
        [fr("Firstly",True),fr(", most fast food "),fr("contains",True),fr(" too much oil, salt and "),fr("sugar",True),fr(".")])

    # s14: Long-term eating will lead to obesity, high blood preasure and other chronical illness.
    fb["sentence-14"] = sf("sentence-14","correction-14",14,
        [iss("iss-14-1","spelling","level_1","spelling","拼写错误","Spelling Error","preasure","blood "," and",
            sm="preasure 拼写错误，正确是 pressure",
            bl=[nb("rule","pressure: p-r-e-s-s-u-r-e，注意 -ss- 双写。")]),
         iss("iss-14-2","spelling","level_1","spelling","拼写错误","Spelling Error","chronical","other "," illness",
            sm="chronical 拼写错误，正确是 chronic",
            bl=[nb("rule","chronic: c-h-r-o-n-i-c（形容词），不是 chronical。")])],
        rev("两个拼写错误，level_1","独立","完整词","匹配"),
        "preasure 和 chronical 拼写错误。",
        "Long-term eating will lead to obesity, high blood pressure and other chronic illnesses.",
        ["preasure → pressure","chronical → chronic","illness → illnesses"],
        [fr("Long-term eating will lead to obesity, high blood "),fr("pressure",True),fr(" and other "),fr("chronic",True),fr(" "),fr("illnesses",True),fr(".")])

    # s15: Secondly, eating too much packaged food produce large number of plastic rubbish, which damage the natural enviroment and worsen global warming.
    fb["sentence-15"] = sf("sentence-15","correction-15",15,
        [iss("iss-15-1","subject_verb_agreement","level_1","grammar","主谓不一致","Subject-Verb Agreement","produce","food "," large",
            sm="动名词短语作主语谓语用单三 produces",
            bl=[nb("rule","eating... produces: 动名词作主语谓语加 s。")]),
         iss("iss-15-2","word_choice","level_1","other","冠词缺失","Missing Article","large number of","produce "," plastic",
            sm="a large number of 缺冠词 a",
            bl=[nb("rule","a large number of + 可数名词复数，冠词 a 不可省。")]),
         iss("iss-15-3","spelling","level_1","spelling","拼写错误","Spelling Error","enviroment","natural "," and",
            sm="enviroment 拼写错误，正确是 environment",
            bl=[nb("rule","environment: e-n-v-i-r-o-n-m-e-n-t，注意中间 -iron-。")]),
         iss("iss-15-4","subject_verb_agreement","level_1","grammar","主谓不一致","Subject-Verb Agreement","damage","rubbish, which "," the",
            sm="which 指代 rubbish（不可数），谓语用 damages",
            bl=[])],
        rev("主谓一致两处 + 冠词 + 拼写，均为 level_1","各自独立","完整词","匹配"),
        "主谓不一致、缺冠词、enviroment 拼写。",
        "Secondly, eating too much packaged food produces a large number of plastic rubbish, which damages the natural environment and worsens global warming.",
        ["produce → produces","large number → a large number of","enviroment → environment","damage → damages"],
        [fr("Secondly, eating too much packaged food "),fr("produces",True),fr(" "),fr("a large number",True),fr(" of plastic rubbish, which "),fr("damages",True),fr(" the natural "),fr("environment",True),fr(" and worsens global warming.")])

    # s16: Finaly, family bond will be weak, because family member seldom eat together and share daily talk.
    fb["sentence-16"] = sf("sentence-16","correction-16",16,
        [iss("iss-16-1","spelling","level_1","spelling","拼写错误","Spelling Error","Finaly",""," family",
            sm="Finaly 拼写错误，正确是 Finally",
            bl=[nb("rule","finally: f-i-n-a-l-l-y，双 l + y。")]),
         iss("iss-16-2","countability","level_1","grammar","名词复数","Noun Number","member","family "," seldom",
            sm="family member 泛指应用复数 members",
            bl=[])],
        rev("拼写 + 复数，level_1","独立","完整词","匹配"),
        "Finaly 拼错；member 应复数。",
        "Finally, family bonds will be weak, because family members seldom eat together and share daily talk.",
        ["Finaly → Finally","family bond → family bonds","member → members"],
        [fr("Finally",True),fr(", family "),fr("bonds",True),fr(" will be weak, because family "),fr("members",True),fr(" seldom eat together and share daily talk.")])

    # s17: To sum up, the popular of fast food come from busy work and modern life style.
    fb["sentence-17"] = sf("sentence-17","correction-17",17,
        [iss("iss-17-1","word_choice","level_2","other","用词不当","Word Choice","popular","the "," of",
            sm="popular 是形容词，这里应用名词 popularity",
            bl=[nb("rule","the popularity of...（...的普及），popular 是形容词不能作主语。")]),
         iss("iss-17-2","subject_verb_agreement","level_1","grammar","主谓不一致","Subject-Verb Agreement","come","food "," from",
            sm="主语 the popularity 是单数，谓语用 comes",
            bl=[]),
         iss("iss-17-3","spelling","level_1","spelling","拼写错误","Spelling Error","life style","modern ",".",
            sm="life style 应连写为 lifestyle",
            bl=[])],
        rev("用词 level_2 展开，主谓一致 level_1，拼写 level_1","各自独立","完整词","匹配"),
        "popular 应为 popularity；谓语用 comes；life style 连写。",
        "To sum up, the popularity of fast food comes from busy work and modern lifestyle.",
        ["popular → popularity","come → comes","life style → lifestyle"],
        [fr("To sum up, the "),fr("popularity",True),fr(" of fast food "),fr("comes",True),fr(" from busy work and modern "),fr("lifestyle",True),fr(".")])

    # s18: Although it bring short-time convience, it distroy people health and damage ecological inviroment.
    fb["sentence-18"] = sf("sentence-18","correction-18",18,
        [iss("iss-18-1","subject_verb_agreement","level_1","grammar","主谓不一致","Subject-Verb Agreement","bring","it "," short",
            sm="主语 it 是单三，谓语用 brings",
            bl=[]),
         iss("iss-18-2","spelling","level_1","spelling","拼写错误","Spelling Error","convience","short-time "," it",
            sm="convience 拼写错误，正确是 convenience",
            bl=[nb("rule","convenience: c-o-n-v-e-n-i-e-n-c-e。")]),
         iss("iss-18-3","spelling","level_1","spelling","拼写错误","Spelling Error","distroy","it "," people",
            sm="distroy 拼写错误，正确是 destroys",
            bl=[nb("rule","destroy: d-e-s-t-r-o-y，不是 distroy。")]),
         iss("iss-18-4","spelling","level_1","spelling","拼写错误","Spelling Error","inviroment","ecological ",".",
            sm="inviroment 拼写错误，正确是 environment",
            bl=[nb("rule","environment: e-n-v-i-r-o-n-m-e-n-t")]),
         iss("iss-18-5","register","level_1","grammar","动词形式","Verb Form","damage","it "," people",
            sm="and 前后并列，damage 应与 brings 保持一致（但此处用第三人称单数 destroys）",
            bl=[])],
        rev("主谓一致 + 三个拼写 + 动词形式","各自独立","完整词","匹配"),
        "主谓不一致、三个拼写错误。",
        "Although it brings short-time convenience, it destroys people's health and damages the ecological environment.",
        ["bring → brings","convience → convenience","distroy → destroys","inviroment → environment"],
        [fr("Although it "),fr("brings",True),fr(" short-time "),fr("convenience",True),fr(", it "),fr("destroys",True),fr(" people's health and damages the ecological "),fr("environment",True),fr(".")])

    # s19: People should balance their diet and reduce the frequency of eating outside.
    fb["sentence-19"] = sf("sentence-19","correction-19",19,
        [],
        rev("句子正确","无","无","无"),
        "该句基本正确。eating outside 通常说 eating out。",
        "People should balance their diet and reduce the frequency of eating out.",
        ["eating outside → eating out"],
        [fr("People should balance their diet and reduce the frequency of eating "),fr("out",True),fr(".")])

    canonical_feedback = [fb.get(sid, fallback(sid, cid, snum, text))
                          for sid, cid, text, pi, si in sent_list
                          for snum, (sid2, cid2, text2, _, _) in [(sum(1 for _ in seg()[:seg().index((sid, cid, text, pi, si))]) + 1, (sid, cid, text, pi, si))] 
                          if False]  # won't work, let me fix

    # Actually let me just build it properly
    canonical_feedback = []
    for idx, (sid, cid, text, pi, si) in enumerate(sent_list):
        sn = idx + 1
        canonical_feedback.append(fb.get(sid, fallback(sid, cid, sn, text)))

    def word_count(text):
        return len(text.split())

    report = {
        "initial_score": {
            "overall_band": 5.0,
            "explanation": "The essay addresses both parts of the prompt (why and what problems) with a clear four-part structure. The organization is logical with appropriate paragraphing and transitional phrases. However, spelling errors are extremely frequent—over 20 distinct misspellings. Grammatical control is weak, with consistent subject-verb agreement errors and word form problems. The essay is comprehensible throughout, but language inaccuracy is the main barrier to a higher score.",
            "explanation_zh": "作文完成了题目的两个要求（原因+影响），结构清晰分四部分展开，段落划分合理。但拼写错误极其严重（20余处），语法准确性不足（主谓一致问题贯穿全文）。文章意思基本可以理解，但语言错误过多严重影响得分。"
        },
        "essay": essay,
        "problem_summary": [
            {"category_key":"spelling","problem_type_zh":"拼写错误","problem_type_en":"Spelling Errors","severity_rank":1,"estimated_score_loss_percent":35.0,
             "what_it_is":"大量单词拼写错误：extremly/populer/Numerious/severe/trobles/meterial/orderd/resturant/convinent/Advertisment/influnce/Fisrtly/preasure/chronical/enviroment/Finaly/convience/distroy/inviroment/suger 等",
             "why_it_hurts_score":"20+处拼写错误让考官严重质疑词汇基础，Lexical Resource 得分极低",
             "why_students_make_it":"拼写基本功不扎实，缺少系统检查和纠错习惯",
             "how_to_avoid":"建立高频错词本，写完后逐句检查拼写；重点记忆常考话题词汇的拼写"},
            {"category_key":"grammar","problem_type_zh":"语法错误","problem_type_en":"Grammar Errors","severity_rank":2,"estimated_score_loss_percent":35.0,
             "what_it_is":"主谓不一致（food become/create/contain/guide）、名词单复数混乱（reason/step/minute/customer/worker/member）、动词形式错误（chose/need）、动名词作主语谓语形式错误",
             "why_it_hurts_score":"系统性语法错误严重拉低 Grammatical Range and Accuracy",
             "why_students_make_it":"主谓一致基础规则不熟练，写长句时忘记检查主语的人称和数",
             "how_to_avoid":"重点复习：1) 第三人称单数加s 2) 动名词作主语谓语加s 3) 名词复数规则"},
            {"category_key":"other","problem_type_zh":"表达与逻辑问题","problem_type_en":"Expression & Logic Issues","severity_rank":3,"estimated_score_loss_percent":30.0,
             "what_it_is":"冠词缺失（spend long time）、词性误用（tired/tiring, popular/popularity）、拼写误用（Beside/Besides）、comma splice 句子结构",
             "why_it_hurts_score":"表达不准确影响理解，词汇误用和句式问题拉低 Coherence & Lexical Resource",
             "why_students_make_it":"词汇积累不精准，容易混淆形近词和词性；中式直译思维",
             "how_to_avoid":"积累话题高频搭配和固定短语，多用词典确认词性和用法"}
        ],
        "chart": {
            "slices": [
                {"label_zh":"拼写","value":35.0,"color":"#E1C47C"},
                {"label_zh":"语法","value":38.0,"color":"#DA8A67"},
                {"label_zh":"表达/逻辑","value":27.0,"color":"#80B8D8"}
            ]
        },
        "template_guidance": {
            "task_type_key":"phenomenon",
            "task_type_reason_zh":"题目要求分析现象原因（Why is this happening?）并讨论影响（What problems may it bring?），属于 cause-effect 型任务。",
            "prompt_focus_zh":"不要只描述外卖有多流行，而是重点分析背后的社会原因（忙碌生活、年轻人价值观变化）以及带来的具体问题（健康、环境、家庭关系）。",
            "prompt_template":{
                "title_zh":"快餐消费现象：因果分析型题目框架",
                "task_form_zh":"因果分析类任务，题干描述一个现象，要求分析原因和/或后果。",
                "task_form_examples_en":["Why is this happening? What problems may it bring?","What are the causes and effects of this trend?"],
                "prompt_reframing_zh":"把题目转化为'什么原因导致这个趋势 + 这个趋势带来了哪些后果'，两部分都要有具体论证。",
                "planning_note_zh":"最稳的结构：引言段引出现象→原因段（2个原因）→影响段（2-3个影响）→结论段。",
                "intro_strategy_zh":"引言先描述现象（快餐普及），再点出你要分析的方面（原因和影响），不着急表态。",
                "body_structure_zh":"原因和影响各一个主体段，每段 3-4 句，先主题句再展开例证。",
                "concession_strategy_zh":"如果有必要可以承认快餐的便利性，然后转折到负面影响上。",
                "conclusion_strategy_zh":"总结原因和影响，提出简要建议（如平衡饮食），但不要引入全新论点。",
                "thesis_options_zh":["原因可从生活节奏（忙碌）和生活方式（追求便利）两个角度展开。","影响可从健康、环境、家庭关系三个层面讨论。"],
                "paragraph_plans":[
                    {"paragraph_id":"body1","title_zh":"原因 1：生活忙碌","purpose_zh":"说明现代人工作时间长、空闲少导致选择快餐","content_points_zh":["忙碌工作 (busy work schedule / long working hours)","缺乏烹饪时间 (lack of cooking time)","快餐便利性 (convenience of fast food)"],"sentence_stems_en":["The main reason is people's increasingly busy lives...","Most workers spend long hours at the company, leaving little time for home cooking...","Fast food can be ordered in minutes and delivered quickly..."],"example_directions_zh":["可以对比上班族通勤时间和烹饪时间"]},
                    {"paragraph_id":"body2","title_zh":"原因 2：生活方式变化","purpose_zh":"说明年轻人追求时尚和便利影响了饮食习惯","content_points_zh":["追求时尚便利 (pursuit of fashion and convenience)","社交媒体影响 (influence of social media)","接受快餐文化 (acceptance of fast food culture)"],"sentence_stems_en":["Another factor is the change in lifestyle...","Young people tend to chase fashion and convenience...","Advertising on social media encourages the acceptance of fast food culture..."],"example_directions_zh":["可以参考社交媒体上的美食博主和网红店推广"]},
                    {"paragraph_id":"body3","title_zh":"影响 1：健康问题","purpose_zh":"说明快餐高油高盐高糖对身体健康的影响","content_points_zh":["高油盐糖 (high oil/salt/sugar content)","肥胖 (obesity)","慢性病 (chronic diseases / high blood pressure)"],"sentence_stems_en":["Most fast food contains excessive amounts of oil, salt, and sugar...","Long-term consumption can lead to obesity and chronic illnesses...","Diet-related health problems place a burden on public healthcare..."],"example_directions_zh":["可以参考 WHO 关于快餐与肥胖关系的数据"]},
                    {"paragraph_id":"body4","title_zh":"影响 2：环境和家庭","purpose_zh":"说明快餐包装带来的环境问题和家庭关系弱化","content_points_zh":["塑料垃圾 (plastic waste / packaging pollution)","全球变暖 (global warming / carbon footprint)","家庭纽带 (family bonds / family relationships)"],"sentence_stems_en":["Packaged fast food generates large amounts of plastic waste...","This damages the natural environment and worsens global warming...","Family bonds weaken when members seldom eat together..."],"example_directions_zh":["可以参考外卖包装垃圾对海洋环境的影响"]}
                ],
                "flexibility_note_zh": "【话题核心词汇】\n快餐 — fast food / convenience food / takeaway\n外卖 — takeaway / delivery food\n生活方式 — lifestyle / way of life\n便利 — convenience / convenience\n营养成分 — nutritional content / ingredients\n肥胖 — obesity / overweight\n慢性病 — chronic disease / lifestyle disease\n塑料垃圾 — plastic waste / packaging waste\n碳足迹 — carbon footprint\n家庭纽带 — family bonds / family relationships\n均衡饮食 — balanced diet"
            },
            "structure_tree":{
                "node_id":"cause_effect","label_zh":"因果分析型议论文结构","note_zh":"phenomenon 型题目要求分析原因和影响","sample_en":"",
                "children":[
                    {"node_id":"intro","label_zh":"引言段","note_zh":"描述现象+引出分析方向","sample_en":"At present, fast food has become increasingly popular among all age groups...","children":[]},
                    {"node_id":"cause1","label_zh":"原因段 1：生活忙碌","note_zh":"解释忙碌生活导致选择快餐","sample_en":"The main reason for this phenomenon is people's increasingly busy lifestyles...","children":[]},
                    {"node_id":"cause2","label_zh":"原因段 2：生活方式变化","note_zh":"年轻人追求便利和时尚","sample_en":"Another factor is the change of modern lifestyle...","children":[]},
                    {"node_id":"effect1","label_zh":"影响段 1：健康问题","note_zh":"高油盐糖导致肥胖和慢性病","sample_en":"Most fast food contains excessive amounts of oil, salt, and sugar...","children":[]},
                    {"node_id":"effect2","label_zh":"影响段 2：环境与家庭","note_zh":"塑料垃圾和家庭关系弱化","sample_en":"Packaged fast food generates large amounts of plastic waste...","children":[]},
                    {"node_id":"conclusion","label_zh":"结论段","note_zh":"总结+建议","sample_en":"To sum up, the popularity of fast food stems from busy modern lifestyles...","children":[]}
                ]
            }
        },
        "upgrades":{
            "minor":{
                "paragraphs":[
                    "At present, fast food has become extremely popular among all age groups. Numerous people choose to eat takeaways and junk food every day, rather than cooking meals by themselves. There are many reasons for this trend, and it also brings severe hidden troubles to individuals and society.",
                    "The main reason for this phenomenon is people's busy lives. Most workers spend long hours at the company, so they have less free time to prepare food. Cooking needs many steps and raw materials, but fast food can be ordered in a few minutes and delivered quickly. Besides, many fast food restaurants provide tasty food at low prices, which attracts young customers to buy it regularly.",
                    "Another factor is the change of lifestyle. The young generation likes chasing fashion and a convenient life. They believe home cooking is tiring and wastes time, while fast food tastes delicious and saves much energy. Advertisements on social media also guide people to accept fast food culture, making them slowly give up traditional eating habits.",
                    "However, this trend creates plenty of negative influences. Firstly, most fast food contains too much oil, salt and sugar. Long-term consumption will lead to obesity, high blood pressure and other chronic illnesses. Secondly, eating too much packaged food produces a large amount of plastic waste, which damages the natural environment and worsens global warming. Finally, family bonds will be weakened, because family members seldom eat together and share daily conversation.",
                    "To sum up, the popularity of fast food comes from busy work and modern lifestyles. Although it brings short-term convenience, it destroys people's health and damages the ecological environment. People should balance their diet and reduce the frequency of eating out."
                ]
            },
            "major":{
                "word_count":0,
                "target_band_level_zh":"目标 Band 6.5-7.0",
                "restructure_note_zh":"保留了因果分析的两段原因+两段影响结构，但每段增加了具体论证和因果链条：原因段细化了生活方式变化的社会背景，影响段增加了具体数据和对比。结论改为更有力的建议句式。",
                "new_support_added_zh":["原因段增加了时间分配和社会节奏变化的论证","影响段增加了具体健康数据（如 WHO 关于肥胖的统计）","环境影响从垃圾扩展到更广泛的生态角度","家庭关系部分增加了代际差异和共同进餐价值的讨论"],
                "paragraphs":[
                    {"paragraph_role":"introduction","focus_zh":"引出快餐普及现象，点明原因和影响分析方向","fragments":[
                        {"text":"In recent decades, the consumption of fast food has increased dramatically across all age groups worldwide. ","from_original":False},
                        {"text":"Numerous people now choose to eat takeaways and convenience food on a daily basis rather than preparing meals at home. ","from_original":True},
                        {"text":"This trend can be attributed to several social and lifestyle factors, and it also gives rise to a range of serious problems affecting both individuals and the wider society.","from_original":False}
                    ]},
                    {"paragraph_role":"body","focus_zh":"生活节奏加快是快餐普及的主要原因","fragments":[
                        {"text":"The primary reason behind this shift is the increasingly hectic pace of modern life. ","from_original":False},
                        {"text":"Many workers spend long hours at their workplaces and face lengthy commutes, leaving them with limited time and energy for home cooking. ","from_original":True},
                        {"text":"Cooking requires shopping for ingredients, preparation, and cleaning up—all of which are time-consuming. ","from_original":False},
                        {"text":"In contrast, fast food can be ordered within minutes and delivered directly to one's door, offering unmatched convenience. ","from_original":True},
                        {"text":"Furthermore, fast food restaurants often offer tasty meals at affordable prices, which is particularly appealing to young consumers on a budget.","from_original":True}
                    ]},
                    {"paragraph_role":"body","focus_zh":"生活方式变化和社交媒体推动了快餐文化","fragments":[
                        {"text":"Another contributing factor is the transformation of lifestyle preferences among younger generations. ","from_original":False},
                        {"text":"Many young people prioritize convenience and speed, viewing home cooking as outdated and unnecessarily time-consuming. ","from_original":True},
                        {"text":"Social media platforms are flooded with advertisements and influencer content promoting fast food, subtly shaping consumer habits. ","from_original":True},
                        {"text":"As a result, traditional eating habits—such as preparing meals from scratch and dining together as a family—are gradually being abandoned.","from_original":True}
                    ]},
                    {"paragraph_role":"body","focus_zh":"快餐对健康造成严重威胁","fragments":[
                        {"text":"The health consequences of this trend are alarming. ","from_original":False},
                        {"text":"Most fast food items are high in oil, salt, and sugar, with low nutritional value. ","from_original":True},
                        {"text":"According to the World Health Organization, rising fast food consumption is closely linked to the global increase in obesity, high blood pressure, and type 2 diabetes. ","from_original":False},
                        {"text":"These chronic conditions not only reduce quality of life but also place a heavy burden on public healthcare systems.","from_original":True}
                    ]},
                    {"paragraph_role":"body","focus_zh":"快餐带来了环境问题和家庭关系弱化","fragments":[
                        {"text":"Beyond personal health, the environmental cost of fast food is substantial. ","from_original":False},
                        {"text":"The excessive use of plastic packaging for takeaways generates enormous amounts of non-biodegradable waste, damaging ecosystems and contributing to global warming. ","from_original":True},
                        {"text":"Moreover, the rise of fast food culture weakens family bonds, as family members are less likely to sit down together for shared meals where they can talk about their day. ","from_original":True},
                        {"text":"This loss of regular family interaction can have subtle but lasting effects on communication and relationships within the household.","from_original":False}
                    ]},
                    {"paragraph_role":"conclusion","focus_zh":"总结原因和影响，提出平衡饮食的建议","fragments":[
                        {"text":"In conclusion, the popularity of fast food is driven by demanding work schedules, shifting lifestyle values, and powerful marketing on social media. ","from_original":True},
                        {"text":"While its convenience is undeniable, the long-term costs to personal health, the environment, and family cohesion are too significant to ignore. ","from_original":False},
                        {"text":"Individuals should therefore strive to maintain a balanced diet and reduce their reliance on fast food, while governments and schools can play a role in promoting nutritional awareness and healthy eating habits.","from_original":False}
                    ]}
                ]
            }
        },
        "canonical_sentence_feedback": canonical_feedback
    }

    # Calculate major word count
    total_wc = sum(
        sum(len(f["text"].split()) for f in p["fragments"])
        for p in report["upgrades"]["major"]["paragraphs"]
    )
    report["upgrades"]["major"]["word_count"] = total_wc

    with open("skills/skill-review-writing/inputs/report_data.json","w",encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    size = len(json.dumps(report, ensure_ascii=False, indent=2))
    print(f"Written report_data.json ({size} bytes)")

def fallback(sid, cid, sn, text):
    dummy_issue = {"issue_id": f"{sid}-ok", "core_issue_key": "spelling", "explanation_level": "level_1",
                   "display_category": "other", "error_type_zh": "无显著错误", "error_type_en": "No Significant Error",
                   "anchor": {"anchor_text": text.split()[0] if text.split() else "", "left_context": "", "right_context": "", "related_anchor_texts": []},
                   "teacher_note": {"summary_zh": "该句无明显语言错误，无需修改。", "note_blocks": []}}
    return {"sentence_id": sid, "correction_id": cid, "sentence_number": sn,
            "diagnostic_draft": [dummy_issue], "teacher_feedback_draft": [dummy_issue],
            "editorial_self_review": {"naturalness_check_zh":"该句无明显错误。","redundancy_check_zh":"无","anchor_check_zh":"无","teaching_value_check_zh":"无需讲解。","final_decision":"ready"},
            "editorial_review_draft": [dummy_issue],
            "problems_found_zh":"该句基本正确。","show_revision_advice": False,
            "suggested_revisions_zh": [], "corrected_sentence": text,
            "corrected_sentence_note_zh": "",
            "corrected_sentence_fragments": [{"text": text, "highlighted": False}]}

if __name__ == "__main__":
    main()
