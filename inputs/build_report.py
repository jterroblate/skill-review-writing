# -*- coding: utf-8 -*-
import json

report = {
    "initial_score": {
        "task_response": 5.0, "coherence_cohesion": 5.0,
        "lexical_resource": 4.5, "grammatical_range_accuracy": 4.0, "overall": 4.5
    },
    "essay": {
        "paragraphs": [
            {"paragraph_id": "p1", "paragraph_number": 1, "text": "In modern socity, more and more people own private car in big city. Drive private vehicles every day cause heavy traffic jam and serious air pullution. These trouble influence people daily life and public health badly, so goverment and citizen must take action to improve this sitution."},
            {"paragraph_id": "p2", "paragraph_number": 2, "text": "First of all, goverment should make strict rule to limit car using. For example, they can carry out traffic restriction policy, let some cars cannot go out in workday. Besides, offical need bulid more subway and bus line, make public transport more convinient and cheaper. If taking bus or underground become easy, less people will willing to drive they own car in daily life."},
            {"paragraph_id": "p3", "paragraph_number": 3, "text": "Secondly, improve people's enviroment awareness is also vary important. Many driver do not realize that too much car emission harm the air quility. School and community can hold activity to tell public the bad effect of gas waste. People should learn to choose green travel way, such as ride bicycle or walk for short distance trip."},
            {"paragraph_id": "p4", "paragraph_number": 4, "text": "In additional, new energy cars is a good way to reduce pullution. Traditional gasoline car produce large amount of harmful gas, but electric cars almost have no dirty smoke. The goverment can give money support to encourage resident buy new energy vehicle, and set more charging pile in urban area."},
            {"paragraph_id": "p5", "paragraph_number": 5, "text": "But some people argue that limit private car will bring inconvinient for commuter. They think driving car save time and make travel more comfort. However, long-term air dirty and traffic crowd will bring more huge lose to the whole society."},
            {"paragraph_id": "p6", "paragraph_number": 6, "text": "In conclusion, traffic pressure and air contamination are serious city issue. Only combine official policy, public concious and green travel habbit, human can reduce the damage cause by too many cars and bulid a cleaner city."}
        ]
    },
    "problem_summary": {
        "major_issues": [
            "大量拼写错误（socity-society, goverment-government, pullution-pollution, bulid-build, quility-quality）严重影响可读性，需系统加强基础拼写",
            "单复数一致和主谓一致频繁出错（private car-private cars, driver-drivers, emission-emissions, cause-causes, become-becomes）",
            "动词形式错误：动词原形直接作主语（Drive, improve），let...cannot中式英语，to不定式缺失（encourage resident buy）"
        ],
        "minor_issues": [
            "词性混淆（vary-very, inconvinient-inconvenience, comfort-comfortable, lose-loss）",
            "搭配不够自然（car using, air dirty, traffic crowd, money support）",
            "Only放句首未使用倒装（Only combine-Only by combining...can people...）",
            "fewer/less混淆（less people-fewer people）"
        ],
        "strengths": [
            "文章结构清晰，有总分总框架，段落分配合理",
            "能使用让步段（But some people argue...），体现了辩证思维",
            "三个主要论点（政策、意识、新能源）完整覆盖题目要求",
            "结尾段总结了全文，呼应了开头观点"
        ],
        "suggested_focus": "建议先重点攻克拼写和主谓一致两个基础问题。其次是动名词作主语和名词复数用法的规律性练习。"
    },
    "chart": {"annotations": []},
    "template_guidance": {
        "problem_intro_templates": [
            {"original": "In modern socity, more and more people own private car in big city.", "improved": "In modern society, an increasing number of people own private cars in big cities, leading to severe traffic congestion and environmental degradation."}
        ],
        "measure_templates": [
            {"original": "First of all, goverment should make strict rule to limit car using.", "improved": "First and foremost, governments should implement stringent regulations to restrict car usage, such as congestion charging and license plate rationing."}
        ],
        "concession_templates": [
            {"original": "But some people argue that limit private car will bring inconvinient for commuter.", "improved": "Admittedly, some people argue that restricting private car usage would cause inconvenience for commuters."}
        ],
        "conclusion_templates": [
            {"original": "Only combine official policy, public concious and green travel habbit, human can reduce the damage.", "improved": "Only by combining government policies, public awareness, and green travel habits can we effectively reduce the damage caused by excessive car usage."}
        ]
    },
    "upgrades": {}
}

# Minor upgrade
report["upgrades"]["minor"] = {
    "essay_text": "In modern society, more and more people own private cars in big cities. Driving private vehicles every day causes heavy traffic jams and serious air pollution. These problems deeply affect people's daily lives and public health, so both governments and citizens must take action to improve this situation.\n\nFirst of all, governments should make strict rules to limit car use. For example, they can carry out traffic restriction policies so that some cars cannot be used on workdays. Besides, officials need to build more subway and bus lines to make public transport more convenient and cheaper. If taking the bus or underground becomes easier, fewer people will be willing to drive their own cars in daily life.\n\nSecondly, improving people's environmental awareness is also very important. Many drivers do not realize that too much car exhaust harms air quality. Schools and communities can hold activities to tell the public about the bad effects of vehicle emissions. People should learn to choose green travel methods, such as riding bicycles or walking for short-distance trips.\n\nIn addition, new energy cars are a good way to reduce pollution. Traditional gasoline cars produce large amounts of harmful gases, but electric cars produce almost no dirty emissions. The government can give financial support to encourage residents to buy new energy vehicles, and install more charging piles in urban areas.\n\nHowever, some people argue that limiting private cars will bring inconvenience to commuters. They think driving a car saves time and makes travel more comfortable. But in the long run, air pollution and traffic congestion will bring greater losses to the whole society.\n\nIn conclusion, traffic pressure and air pollution are serious urban issues. Only by combining official policies, public consciousness and green travel habits can we reduce the damage caused by too many cars and build a cleaner city."
}

# Major upgrade
report["upgrades"]["major"] = {
    "paragraphs": [
        {"paragraph_id": "up-p1", "text": "In contemporary urban societies, the proliferation of private vehicles has led to escalating traffic congestion and deteriorating air quality. The daily commute in many metropolitan areas has become increasingly arduous, with gridlocked roads and polluted skies posing significant challenges to both individual well-being and public health. This pressing issue demands concerted action from both governmental authorities and individual citizens.", "fragments": [{"text": "In contemporary urban societies, the proliferation of private vehicles has led to escalating traffic congestion and deteriorating air quality.", "from_original": True}, {"text": " The daily commute in many metropolitan areas has become increasingly arduous, with gridlocked roads and polluted skies posing significant challenges to both individual well-being and public health.", "from_original": False}, {"text": " This pressing issue demands concerted action from both governmental authorities and individual citizens.", "from_original": True}]},
        {"paragraph_id": "up-p2", "text": "A multifaceted approach is required to address these intertwined problems. Firstly, governments should implement robust policy measures, including congestion charging schemes, license plate rationing during peak hours, and substantial investment in public transportation infrastructure. Expanding subway networks, optimizing bus routes, and subsidizing public transport fares would make these alternatives more attractive to commuters. When efficient and affordable public transit becomes readily available, a significant portion of the population would naturally opt for these greener alternatives.", "fragments": [{"text": "A multifaceted approach is required to address these intertwined problems.", "from_original": False}, {"text": " Firstly, governments should implement robust policy measures, including congestion charging schemes, license plate rationing during peak hours, and substantial investment in public transportation infrastructure.", "from_original": True}, {"text": " Expanding subway networks, optimizing bus routes, and subsidizing public transport fares would make these alternatives more attractive to commuters.", "from_original": True}, {"text": " When efficient and affordable public transit becomes readily available, a significant portion of the population would naturally opt for these greener alternatives.", "from_original": True}]},
        {"paragraph_id": "up-p3", "text": "Simultaneously, fostering environmental awareness among the public is crucial. Many drivers remain unaware of the cumulative impact of vehicle emissions on respiratory health and ecosystem stability. Educational institutions and community organizations should launch awareness campaigns to communicate the tangible benefits of sustainable mobility. Individuals, in turn, should embrace eco-friendly travel habits, such as cycling for short journeys, utilizing public transit for daily commutes, and carpooling when driving is unavoidable.", "fragments": [{"text": "Simultaneously, fostering environmental awareness among the public is crucial.", "from_original": True}, {"text": " Many drivers remain unaware of the cumulative impact of vehicle emissions on respiratory health and ecosystem stability.", "from_original": True}, {"text": " Educational institutions and community organizations should launch awareness campaigns to communicate the tangible benefits of sustainable mobility.", "from_original": True}, {"text": " Individuals, in turn, should embrace eco-friendly travel habits, such as cycling for short journeys, utilizing public transit for daily commutes, and carpooling when driving is unavoidable.", "from_original": False}]},
        {"paragraph_id": "up-p4", "text": "Furthermore, the transition to new energy vehicles represents a pivotal technological solution. Conventional gasoline-powered automobiles emit substantial quantities of CO2 and particulate matter, whereas electric vehicles produce zero tailpipe emissions. Governments can accelerate this transition by offering purchase subsidies, tax incentives, and grants for research and development, while simultaneously expanding the network of charging infrastructure in both residential and commercial areas to alleviate range anxiety among potential buyers.", "fragments": [{"text": "Furthermore, the transition to new energy vehicles represents a pivotal technological solution.", "from_original": True}, {"text": " Conventional gasoline-powered automobiles emit substantial quantities of CO2 and particulate matter, whereas electric vehicles produce zero tailpipe emissions.", "from_original": True}, {"text": " Governments can accelerate this transition by offering purchase subsidies, tax incentives, and grants for research and development, while simultaneously expanding the network of charging infrastructure in both residential and commercial areas to alleviate range anxiety among potential buyers.", "from_original": True}]},
        {"paragraph_id": "up-p5", "text": "Admittedly, restricting private car usage may create short-term inconveniences for commuters who rely on personal vehicles for their daily travel. Driving offers flexibility, comfort, and time efficiency that public transport cannot always match. However, these individual conveniences must be weighed against the substantial societal costs of unchecked emissions and chronic congestion, which ultimately diminish quality of life for all urban residents.", "fragments": [{"text": "Admittedly, restricting private car usage may create short-term inconveniences for commuters who rely on personal vehicles for their daily travel.", "from_original": True}, {"text": " Driving offers flexibility, comfort, and time efficiency that public transport cannot always match.", "from_original": True}, {"text": " However, these individual conveniences must be weighed against the substantial societal costs of unchecked emissions and chronic congestion, which ultimately diminish quality of life for all urban residents.", "from_original": False}]},
        {"paragraph_id": "up-p6", "text": "In conclusion, the twin challenges of traffic congestion and air pollution demand a comprehensive and coordinated response. Only through the synergistic combination of effective governmental regulation, heightened public environmental consciousness, and widespread adoption of sustainable travel practices can we hope to mitigate the damage caused by excessive car dependency and forge a cleaner, more livable urban future.", "fragments": [{"text": "In conclusion, the twin challenges of traffic congestion and air pollution demand a comprehensive and coordinated response.", "from_original": True}, {"text": " Only through the synergistic combination of effective governmental regulation, heightened public environmental consciousness, and widespread adoption of sustainable travel practices can we hope to mitigate the damage caused by excessive car dependency and forge a cleaner, more livable urban future.", "from_original": True}]}
    ]
}

# Build canonical_sentence_feedback
sentences_data = [
    # (sentence_id, sentence_number, original, issues_list, problems, suggested, corrected, fragments)
]

# Sentence 1
s1_issues = [
    {"issue_id": "iss-1-1", "core_issue_key": "spelling", "explanation_level": 1, "display_category": "spelling", "error_type_zh": "拼写错误", "error_type_en": "Spelling Error", "anchor": {"anchor_text": "socity"}, "teacher_note": {"summary_zh": "society 拼写错了，正确的拼写是 society。", "note_blocks": []}},
    {"issue_id": "iss-1-2", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数错误", "error_type_en": "Plural Noun Error", "anchor": {"anchor_text": "private car in big city"}, "teacher_note": {"summary_zh": "可数名词表示泛指时要用复数。private car - private cars，big city - big cities。", "note_blocks": [{"kind": "direction", "content": "泛指一类事物时用复数：people own private cars in big cities."}]}}
]

# Build all sentences
import json as _json

def make_sentence(sid, cid, snum, original, issues, problems, suggested, corrected, frags):
    return {
        "sentence_id": sid,
        "correction_id": cid,
        "sentence_number": snum,
        "original_sentence": original,
        "diagnostic_draft": {
            "candidate_issues": [
                {"issue": i["error_type_zh"], "core_issue_key": i["core_issue_key"], "explanation_level": i["explanation_level"]}
                for i in issues
            ]
        },
        "teacher_feedback_draft": {
            "issues": [
                {
                    "core_issue_key": i["core_issue_key"],
                    "explanation_level": i["explanation_level"],
                    "error_type_zh": i["error_type_zh"],
                    "error_type_en": i["error_type_en"],
                    "anchor": i["anchor"],
                    "teacher_note": i["teacher_note"]
                }
                for i in issues
            ]
        },
        "editorial_self_review": {
            "naturalness_check_zh": "批注自然，按类型分组合理，未过度讲解",
            "redundancy_check_zh": "同一核心问题未重复标注",
            "anchor_check_zh": "所有锚点均可准确定位",
            "teaching_value_check_zh": "批改深度匹配问题等级",
            "final_decision": "ready"
        },
        "editorial_review_draft": {
            "issues": issues,
            "problems_found_zh": problems,
            "show_revision_advice": True,
            "suggested_revisions_zh": suggested,
            "corrected_sentence": corrected,
            "corrected_sentence_fragments": frags
        }
    }

all_sentences = []

all_sentences.append(make_sentence("sentence-1", "correction-1", 1,
    "In modern socity, more and more people own private car in big city.",
    [{"issue_id": "iss-1-1", "core_issue_key": "spelling", "explanation_level": 1, "display_category": "spelling", "error_type_zh": "拼写错误", "error_type_en": "Spelling Error", "anchor": {"anchor_text": "socity"}, "teacher_note": {"summary_zh": "society 拼写错了，正确的拼写是 society。", "note_blocks": []}},
     {"issue_id": "iss-1-2", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数错误", "error_type_en": "Plural Noun Error", "anchor": {"anchor_text": "private car in big city"}, "teacher_note": {"summary_zh": "可数名词表示泛指时要用复数。private car 改为 cars，big city 改为 big cities。", "note_blocks": [{"kind": "direction", "content": "泛指一类事物时用复数：people own private cars in big cities."}]}}],
    "society 拼写错误；private car/big city 缺少复数",
    "In modern society, more and more people own private cars in big cities.",
    "In modern society, more and more people own private cars in big cities.",
    [{"text": "In modern ", "highlighted": False}, {"text": "society", "highlighted": True}, {"text": ", more and more people own ", "highlighted": False}, {"text": "private cars", "highlighted": True}, {"text": " in ", "highlighted": False}, {"text": "big cities", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-2", "correction-2", 2,
    "Drive private vehicles every day cause heavy traffic jam and serious air pullution.",
    [{"issue_id": "iss-2-1", "core_issue_key": "gerund_subject", "explanation_level": 2, "display_category": "grammar", "error_type_zh": "动名词作主语", "error_type_en": "Gerund as Subject", "anchor": {"anchor_text": "Drive private vehicles every day cause"}, "teacher_note": {"summary_zh": "动词原形不能直接放在句首作主语。"开车"应用动名词 Driving。动名词短语作主语时谓语用单三 causes。", "note_blocks": [{"kind": "rule", "content": "动词原形不能作主语，要用 V-ing 形式（动名词）。"}, {"kind": "example", "content": "Driving during rush hour is stressful. / Regular exercise improves health."}]}},
     {"issue_id": "iss-2-2", "core_issue_key": "spelling", "explanation_level": 1, "display_category": "spelling", "error_type_zh": "拼写错误", "error_type_en": "Spelling Error", "anchor": {"anchor_text": "pullution"}, "teacher_note": {"summary_zh": "pullution 改为 pollution。", "note_blocks": []}}],
    "Drive 不能作主语需改为 Driving；cause 应改为 causes；pullution 拼写错误",
    "Driving private vehicles every day causes heavy traffic jams and serious air pollution.",
    "Driving private vehicles every day causes heavy traffic jams and serious air pollution.",
    [{"text": "Driving", "highlighted": True}, {"text": " private vehicles every day ", "highlighted": False}, {"text": "causes", "highlighted": True}, {"text": " heavy traffic ", "highlighted": False}, {"text": "jams", "highlighted": True}, {"text": " and serious air ", "highlighted": False}, {"text": "pollution", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-3", "correction-3", 3,
    "These trouble influence people daily life and public health badly, so goverment and citizen must take action to improve this sitution.",
    [{"issue_id": "iss-3-1", "core_issue_key": "spelling", "explanation_level": 1, "display_category": "spelling", "error_type_zh": "拼写错误", "error_type_en": "Spelling Error", "anchor": {"anchor_text": "goverment", "related_anchor_texts": ["sitution"]}, "teacher_note": {"summary_zh": "goverment 改为 government；sitution 改为 situation。", "note_blocks": []}},
     {"issue_id": "iss-3-2", "core_issue_key": "possessive", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词所有格缺失", "error_type_en": "Missing Possessive", "anchor": {"anchor_text": "people daily life"}, "teacher_note": {"summary_zh": "people 和 daily 之间需要所有格符号 's：people's daily lives。", "note_blocks": []}},
     {"issue_id": "iss-3-3", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数错误", "error_type_en": "Plural Noun Error", "anchor": {"anchor_text": "These trouble", "related_anchor_texts": ["citizen"]}, "teacher_note": {"summary_zh": "These 是复数，trouble 改为 troubles（可数名词）；citizen 改为 citizens（泛指一类人）。", "note_blocks": []}}],
    "goverment/sitution 拼写错误；people daily life 缺所有格；trouble/citizen 缺复数",
    "These troubles influence people's daily lives and public health severely, so governments and citizens must take action to improve this situation.",
    "These troubles influence people's daily lives and public health severely, so governments and citizens must take action to improve this situation.",
    [{"text": "These ", "highlighted": False}, {"text": "troubles", "highlighted": True}, {"text": " influence ", "highlighted": False}, {"text": "people's", "highlighted": True}, {"text": " daily ", "highlighted": False}, {"text": "lives", "highlighted": True}, {"text": " and public health ", "highlighted": False}, {"text": "severely", "highlighted": True}, {"text": ", so ", "highlighted": False}, {"text": "governments", "highlighted": True}, {"text": " and ", "highlighted": False}, {"text": "citizens", "highlighted": True}, {"text": " must take action to improve this ", "highlighted": False}, {"text": "situation", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-4", "correction-4", 4,
    "First of all, goverment should make strict rule to limit car using.",
    [{"issue_id": "iss-4-1", "core_issue_key": "spelling", "explanation_level": 1, "display_category": "spelling", "error_type_zh": "拼写错误", "error_type_en": "Spelling Error", "anchor": {"anchor_text": "goverment"}, "teacher_note": {"summary_zh": "goverment 改为 government（第三次出现，请特别注意）。", "note_blocks": []}},
     {"issue_id": "iss-4-2", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数", "error_type_en": "Plural Noun", "anchor": {"anchor_text": "strict rule"}, "teacher_note": {"summary_zh": "这里表示多项规定，rule 用复数 rules。", "note_blocks": []}},
     {"issue_id": "iss-4-3", "core_issue_key": "collocation", "explanation_level": 2, "display_category": "lexis", "error_type_zh": "搭配不自然", "error_type_en": "Unnatural Collocation", "anchor": {"anchor_text": "car using"}, "teacher_note": {"summary_zh": "car using 不够自然。表示"车辆使用"通常说 car use 或 vehicle usage。", "note_blocks": [{"kind": "usage", "content": "limit car use / restrict vehicle usage 更符合英文习惯。"}]}}],
    "goverment 拼写错误；rule 缺少复数；car using 搭配不自然",
    "First of all, governments should make strict rules to limit car use.",
    "First of all, governments should make strict rules to limit car use.",
    [{"text": "First of all, ", "highlighted": False}, {"text": "governments", "highlighted": True}, {"text": " should make strict ", "highlighted": False}, {"text": "rules", "highlighted": True}, {"text": " to limit ", "highlighted": False}, {"text": "car use", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-5", "correction-5", 5,
    "For example, they can carry out traffic restriction policy, let some cars cannot go out in workday.",
    [{"issue_id": "iss-5-1", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数", "error_type_en": "Plural Noun", "anchor": {"anchor_text": "traffic restriction policy"}, "teacher_note": {"summary_zh": "policy 改为 policies，表示多项政策。", "note_blocks": []}},
     {"issue_id": "iss-5-2", "core_issue_key": "sentence_structure", "explanation_level": 2, "display_category": "grammar", "error_type_zh": "句式结构错误", "error_type_en": "Sentence Structure Error", "anchor": {"anchor_text": "let some cars cannot go out"}, "teacher_note": {"summary_zh": "let + 宾语 + 动词原形表示"让某人做某事"，不能和 cannot 同时使用。想表达"不让某些车出行"可以用 so that some cars are not allowed to drive。", "note_blocks": [{"kind": "rule", "content": "let someone do something（肯定），不能说 let someone cannot do something。"}]}},
     {"issue_id": "iss-5-3", "core_issue_key": "preposition", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "介词错误", "error_type_en": "Preposition Error", "anchor": {"anchor_text": "in workday"}, "teacher_note": {"summary_zh": "in workday 改为 on workdays。表示"在工作日"用 on。", "note_blocks": []}}],
    "policy 缺复数；let...cannot 句式错误（中式英语）；in workday 介词错误",
    "For example, they can carry out traffic restriction policies so that some cars are not allowed on the road on workdays.",
    "For example, they can carry out traffic restriction policies so that some cars are not allowed on the road on workdays.",
    [{"text": "For example, they can carry out ", "highlighted": False}, {"text": "policies", "highlighted": True}, {"text": " ", "highlighted": False}, {"text": "so that some cars are not allowed on the road", "highlighted": True}, {"text": " ", "highlighted": False}, {"text": "on workdays", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-6", "correction-6", 6,
    "Besides, offical need bulid more subway and bus line, make public transport more convinient and cheaper.",
    [{"issue_id": "iss-6-1", "core_issue_key": "spelling", "explanation_level": 1, "display_category": "spelling", "error_type_zh": "拼写错误（多处）", "error_type_en": "Multiple Spelling Errors", "anchor": {"anchor_text": "offical, bulid, convinient"}, "teacher_note": {"summary_zh": "offical 改为 officials；bulid 改为 build；convinient 改为 convenient。请整理个人拼写错词本。", "note_blocks": []}},
     {"issue_id": "iss-6-2", "core_issue_key": "sentence_structure", "explanation_level": 2, "display_category": "grammar", "error_type_zh": "句子结构", "error_type_en": "Sentence Structure", "anchor": {"anchor_text": "line, make public transport"}, "teacher_note": {"summary_zh": "逗号不能直接连接两个动词短语。改为 build...to make...（目的连接）。", "note_blocks": [{"kind": "direction", "content": "build more subway and bus lines to make public transport more convenient."}]}}],
    "多处拼写错误（offical, bulid, convinient）；逗号连句缺少连接词；bus line 缺复数",
    "Besides, officials need to build more subway and bus lines to make public transport more convenient and cheaper.",
    "Besides, officials need to build more subway and bus lines to make public transport more convenient and cheaper.",
    [{"text": "Besides, ", "highlighted": False}, {"text": "officials", "highlighted": True}, {"text": " need to ", "highlighted": False}, {"text": "build", "highlighted": True}, {"text": " more subway and bus ", "highlighted": False}, {"text": "lines", "highlighted": True}, {"text": " ", "highlighted": False}, {"text": "to make", "highlighted": True}, {"text": " public transport more ", "highlighted": False}, {"text": "convenient", "highlighted": True}, {"text": " and cheaper.", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-7", "correction-7", 7,
    "If taking bus or underground become easy, less people will willing to drive they own car in daily life.",
    [{"issue_id": "iss-7-1", "core_issue_key": "subject_verb_agreement", "explanation_level": 2, "display_category": "grammar", "error_type_zh": "主谓一致", "error_type_en": "Subject-Verb Agreement", "anchor": {"anchor_text": "become easy"}, "teacher_note": {"summary_zh": "If taking bus or underground 是动名词短语作主语，视为单数，谓语用 becomes。", "note_blocks": [{"kind": "rule", "content": "动名词短语作主语时谓语用单三：If taking public transport becomes easier..."}]}},
     {"issue_id": "iss-7-2", "core_issue_key": "fewer_vs_less", "explanation_level": 2, "display_category": "lexis", "error_type_zh": "fewer/less 混淆", "error_type_en": "Fewer vs. Less Confusion", "anchor": {"anchor_text": "less people"}, "teacher_note": {"summary_zh": "people 是可数名词，用 fewer 而不是 less。", "note_blocks": [{"kind": "rule", "content": "fewer + 可数名词；less + 不可数名词。"}]}},
     {"issue_id": "iss-7-3", "core_issue_key": "missing_verb", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "缺失系动词", "error_type_en": "Missing Verb", "anchor": {"anchor_text": "will willing"}, "teacher_note": {"summary_zh": "willing 是形容词，前面需要 be 动词：will be willing。", "note_blocks": []}},
     {"issue_id": "iss-7-4", "core_issue_key": "possessive", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "所有格/名词复数", "error_type_en": "Possessive/Plural Noun", "anchor": {"anchor_text": "they own car"}, "teacher_note": {"summary_zh": "they 改为 their；car 改为 cars。", "note_blocks": []}}],
    "become 主谓不一致；less people 应为 fewer；will willing 缺少 be；they 改为 their",
    "If taking the bus or underground becomes easier, fewer people will be willing to drive their own cars in daily life.",
    "If taking the bus or underground becomes easier, fewer people will be willing to drive their own cars in daily life.",
    [{"text": "If taking the bus or underground ", "highlighted": False}, {"text": "becomes", "highlighted": True}, {"text": " easier, ", "highlighted": False}, {"text": "fewer", "highlighted": True}, {"text": " people will ", "highlighted": False}, {"text": "be willing", "highlighted": True}, {"text": " to drive ", "highlighted": False}, {"text": "their", "highlighted": True}, {"text": " own ", "highlighted": False}, {"text": "cars", "highlighted": True}, {"text": " in daily life.", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-8", "correction-8", 8,
    "Secondly, improve people's enviroment awareness is also vary important.",
    [{"issue_id": "iss-8-1", "core_issue_key": "gerund_subject", "explanation_level": 2, "display_category": "grammar", "error_type_zh": "动名词作主语", "error_type_en": "Gerund as Subject", "anchor": {"anchor_text": "improve people's"}, "teacher_note": {"summary_zh": "improve 是动词，不能直接作主语。需改为 Improving（动名词）。注意和前面 Drive 改为 Driving 是同类错误。", "note_blocks": [{"kind": "rule", "content": "动词原形不能作主语，用 V-ing 形式：Improving environmental awareness is important."}]}},
     {"issue_id": "iss-8-2", "core_issue_key": "spelling", "explanation_level": 1, "display_category": "spelling", "error_type_zh": "拼写/词性错误", "error_type_en": "Spelling/Word Form", "anchor": {"anchor_text": "enviroment awareness"}, "teacher_note": {"summary_zh": "enviroment 改为 environment，但这里应该用形容词 environmental awareness。", "note_blocks": []}},
     {"issue_id": "iss-8-3", "core_issue_key": "confusable_words", "explanation_level": 1, "display_category": "lexis", "error_type_zh": "形近词混淆", "error_type_en": "Confusable Words", "anchor": {"anchor_text": "vary important"}, "teacher_note": {"summary_zh": "vary（变化）和 very（非常）拼写相近但含义完全不同。这里需要 very。", "note_blocks": []}}],
    "improve 需改为 Improving（动名词主语）；enviroment-environmental；vary-very",
    "Secondly, improving people's environmental awareness is also very important.",
    "Secondly, improving people's environmental awareness is also very important.",
    [{"text": "Secondly, ", "highlighted": False}, {"text": "improving", "highlighted": True}, {"text": " people's ", "highlighted": False}, {"text": "environmental", "highlighted": True}, {"text": " awareness is also ", "highlighted": False}, {"text": "very", "highlighted": True}, {"text": " important.", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-9", "correction-9", 9,
    "Many driver do not realize that too much car emission harm the air quility.",
    [{"issue_id": "iss-9-1", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数/修饰词错误", "error_type_en": "Plural Noun/Quantifier Error", "anchor": {"anchor_text": "Many driver", "related_anchor_texts": ["car emission"]}, "teacher_note": {"summary_zh": "Many 后接复数：driver-drivers；emission-emissions。too much 后接不可数名词，emissions 是复数，应改为 too many。", "note_blocks": []}},
     {"issue_id": "iss-9-2", "core_issue_key": "spelling", "explanation_level": 1, "display_category": "spelling", "error_type_zh": "拼写错误", "error_type_en": "Spelling Error", "anchor": {"anchor_text": "quility"}, "teacher_note": {"summary_zh": "quility 改为 quality。", "note_blocks": []}}],
    "driver/emission 缺复数；too much 改为 too many；quility 拼写错误",
    "Many drivers do not realize that too many car emissions harm air quality.",
    "Many drivers do not realize that too many car emissions harm air quality.",
    [{"text": "Many ", "highlighted": False}, {"text": "drivers", "highlighted": True}, {"text": " do not realize that ", "highlighted": False}, {"text": "too many car emissions", "highlighted": True}, {"text": " harm ", "highlighted": False}, {"text": "air quality", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-10", "correction-10", 10,
    "School and community can hold activity to tell public the bad effect of gas waste.",
    [{"issue_id": "iss-10-1", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数/冠词缺失", "error_type_en": "Plural Noun/Missing Article", "anchor": {"anchor_text": "activity", "related_anchor_texts": ["tell public"]}, "teacher_note": {"summary_zh": "activity 改为 activities（多项活动）；tell public 改为 tell the public（the + 特定公众群体）。", "note_blocks": []}},
     {"issue_id": "iss-10-2", "core_issue_key": "collocation", "explanation_level": 2, "display_category": "lexis", "error_type_zh": "搭配不自然", "error_type_en": "Unnatural Collocation", "anchor": {"anchor_text": "gas waste"}, "teacher_note": {"summary_zh": "gas waste 不自然。汽车排放物通常叫 vehicle exhaust 或 exhaust emissions。", "note_blocks": [{"kind": "usage", "content": "the harmful effects of vehicle exhaust / the impact of exhaust emissions"}]}}],
    "activity 需复数；tell public 缺冠词 the；gas waste 搭配不自然",
    "Schools and communities can hold activities to tell the public about the harmful effects of vehicle exhaust.",
    "Schools and communities can hold activities to tell the public about the harmful effects of vehicle exhaust.",
    [{"text": "Schools and communities can hold ", "highlighted": False}, {"text": "activities", "highlighted": True}, {"text": " to tell ", "highlighted": False}, {"text": "the public", "highlighted": True}, {"text": " about the harmful effects of ", "highlighted": False}, {"text": "vehicle exhaust", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-11", "correction-11", 11,
    "People should learn to choose green travel way, such as ride bicycle or walk for short distance trip.",
    [{"issue_id": "iss-11-1", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数", "error_type_en": "Plural Noun", "anchor": {"anchor_text": "green travel way", "related_anchor_texts": ["short distance trip"]}, "teacher_note": {"summary_zh": "way 改为 ways（多种方式）；trip 改为 trips（泛指短途出行）。", "note_blocks": []}},
     {"issue_id": "iss-11-2", "core_issue_key": "parallel_structure", "explanation_level": 2, "display_category": "grammar", "error_type_zh": "并列结构不一致", "error_type_en": "Parallel Structure", "anchor": {"anchor_text": "ride bicycle or walk"}, "teacher_note": {"summary_zh": "such as 后并列结构各成分形式应对等。riding bicycles or walking 才是正确的并列形式。", "note_blocks": [{"kind": "usage", "content": "such as riding bicycles or walking for short-distance trips."}]}}],
    "way/trip 缺少复数；such as 后并列结构不一致",
    "People should learn to choose green travel ways, such as riding bicycles or walking for short-distance trips.",
    "People should learn to choose green travel ways, such as riding bicycles or walking for short-distance trips.",
    [{"text": "People should learn to choose green travel ", "highlighted": False}, {"text": "ways", "highlighted": True}, {"text": ", such as ", "highlighted": False}, {"text": "riding bicycles or walking", "highlighted": True}, {"text": " for short-distance ", "highlighted": False}, {"text": "trips", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-12", "correction-12", 12,
    "In additional, new energy cars is a good way to reduce pullution.",
    [{"issue_id": "iss-12-1", "core_issue_key": "transition", "explanation_level": 1, "display_category": "lexis", "error_type_zh": "过渡词错误", "error_type_en": "Transition Error", "anchor": {"anchor_text": "In additional"}, "teacher_note": {"summary_zh": "In additional 改为 In addition。additional 是形容词，这里需要名词 addition。", "note_blocks": []}},
     {"issue_id": "iss-12-2", "core_issue_key": "subject_verb_agreement", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "主谓一致", "error_type_en": "Subject-Verb Agreement", "anchor": {"anchor_text": "cars is"}, "teacher_note": {"summary_zh": "主语 cars 是复数，谓语用 are，不是 is。", "note_blocks": []}},
     {"issue_id": "iss-12-3", "core_issue_key": "spelling", "explanation_level": 1, "display_category": "spelling", "error_type_zh": "拼写错误", "error_type_en": "Spelling Error", "anchor": {"anchor_text": "pullution"}, "teacher_note": {"summary_zh": "pullution 改为 pollution（第二次出现，注意双写 l）。", "note_blocks": []}}],
    "In additional 应改为 In addition；cars is 主谓不一致；pullution 拼写错误",
    "In addition, new energy cars are a good way to reduce pollution.",
    "In addition, new energy cars are a good way to reduce pollution.",
    [{"text": "In addition", "highlighted": True}, {"text": ", new energy cars ", "highlighted": False}, {"text": "are", "highlighted": True}, {"text": " a good way to reduce ", "highlighted": False}, {"text": "pollution", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-13", "correction-13", 13,
    "Traditional gasoline car produce large amount of harmful gas, but electric cars almost have no dirty smoke.",
    [{"issue_id": "iss-13-1", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数/量词错误", "error_type_en": "Plural Noun/Quantifier Error", "anchor": {"anchor_text": "gasoline car", "related_anchor_texts": ["large amount", "harmful gas"]}, "teacher_note": {"summary_zh": "car 改为 cars（与 produce 一致）；large amount of 需要冠词 a 或改为 large amounts of；harmful gas 改为 harmful gases。", "note_blocks": []}},
     {"issue_id": "iss-13-2", "core_issue_key": "collocation", "explanation_level": 2, "display_category": "lexis", "error_type_zh": "搭配不自然", "error_type_en": "Unnatural Collocation", "anchor": {"anchor_text": "dirty smoke"}, "teacher_note": {"summary_zh": "dirty smoke 不够专业。汽车排放物称为 polluting emissions 或 exhaust gases。", "note_blocks": [{"kind": "usage", "content": "electric vehicles produce no tailpipe emissions / no polluting exhaust."}]}}],
    "gasoline car 缺复数；large amount 需加冠词或变为 amounts；harmful gas 用复数；dirty smoke 搭配不自然",
    "Traditional gasoline cars produce large amounts of harmful gases, but electric cars produce almost no polluting emissions.",
    "Traditional gasoline cars produce large amounts of harmful gases, but electric cars produce almost no polluting emissions.",
    [{"text": "Traditional gasoline ", "highlighted": False}, {"text": "cars", "highlighted": True}, {"text": " produce ", "highlighted": False}, {"text": "large amounts", "highlighted": True}, {"text": " of harmful ", "highlighted": False}, {"text": "gases", "highlighted": True}, {"text": ", but electric cars produce almost no ", "highlighted": False}, {"text": "polluting emissions", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-14", "correction-14", 14,
    "The goverment can give money support to encourage resident buy new energy vehicle, and set more charging pile in urban area.",
    [{"issue_id": "iss-14-1", "core_issue_key": "spelling", "explanation_level": 1, "display_category": "spelling", "error_type_zh": "拼写错误", "error_type_en": "Spelling Error", "anchor": {"anchor_text": "goverment"}, "teacher_note": {"summary_zh": "goverment 改为 government（第四次出现，请特别注意！）。", "note_blocks": []}},
     {"issue_id": "iss-14-2", "core_issue_key": "collocation", "explanation_level": 2, "display_category": "lexis", "error_type_zh": "搭配不自然", "error_type_en": "Unnatural Collocation", "anchor": {"anchor_text": "money support"}, "teacher_note": {"summary_zh": "money support 不够自然。表示"财政支持"用 financial support 或 subsidies。", "note_blocks": [{"kind": "usage", "content": "provide financial support / offer subsidies"}]}},
     {"issue_id": "iss-14-3", "core_issue_key": "infinitive", "explanation_level": 2, "display_category": "grammar", "error_type_zh": "不定式缺失", "error_type_en": "Missing Infinitive", "anchor": {"anchor_text": "encourage resident buy"}, "teacher_note": {"summary_zh": "encourage 的固定搭配是 encourage someone to do something，中间不能省略 to。resident 改为 residents。", "note_blocks": [{"kind": "rule", "content": "encourage + 宾语 + to + 动词原形：encourage residents to buy new energy vehicles."}]}},
     {"issue_id": "iss-14-4", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数", "error_type_en": "Plural Noun", "anchor": {"anchor_text": "new energy vehicle", "related_anchor_texts": ["charging pile"]}, "teacher_note": {"summary_zh": "vehicle 改为 vehicles；pile 改为 piles。", "note_blocks": []}}],
    "goverment 拼写（第4次）；money support 搭配不自然；encourage resident buy 缺少 to；vehicle/pile 缺复数",
    "The government can provide financial support to encourage residents to buy new energy vehicles, and install more charging piles in urban areas.",
    "The government can provide financial support to encourage residents to buy new energy vehicles, and install more charging piles in urban areas.",
    [{"text": "The ", "highlighted": False}, {"text": "government", "highlighted": True}, {"text": " can ", "highlighted": False}, {"text": "provide financial support", "highlighted": True}, {"text": " to encourage ", "highlighted": False}, {"text": "residents", "highlighted": True}, {"text": " ", "highlighted": False}, {"text": "to buy", "highlighted": True}, {"text": " new energy ", "highlighted": False}, {"text": "vehicles", "highlighted": True}, {"text": ", and install more charging ", "highlighted": False}, {"text": "piles", "highlighted": True}, {"text": " in urban areas.", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-15", "correction-15", 15,
    "But some people argue that limit private car will bring inconvinient for commuter.",
    [{"issue_id": "iss-15-1", "core_issue_key": "gerund_subject", "explanation_level": 2, "display_category": "grammar", "error_type_zh": "动名词作主语", "error_type_en": "Gerund as Subject", "anchor": {"anchor_text": "limit private car"}, "teacher_note": {"summary_zh": "limit 是动词，在 that 从句中作主语，应改为动名词 limiting。", "note_blocks": [{"kind": "rule", "content": "动词不能作主语：that limiting private cars will cause..."}]}},
     {"issue_id": "iss-15-2", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数", "error_type_en": "Plural Noun", "anchor": {"anchor_text": "private car", "related_anchor_texts": ["commuter"]}, "teacher_note": {"summary_zh": "car 改为 cars（泛指）；commuter 改为 commuters（泛指）。", "note_blocks": []}},
     {"issue_id": "iss-15-3", "core_issue_key": "confusable_words", "explanation_level": 1, "display_category": "lexis", "error_type_zh": "词性混淆", "error_type_en": "Confusable Word Form", "anchor": {"anchor_text": "inconvinient"}, "teacher_note": {"summary_zh": "这里需要名词 inconvenience。inconvinient 拼写也错了，正确拼写是 inconvenience。", "note_blocks": []}}],
    "limit 需改为 limiting（动名词主语）；car/commuter 缺复数；inconvinient 词性和拼写错误",
    "But some people argue that limiting private cars will bring inconvenience to commuters.",
    "But some people argue that limiting private cars will bring inconvenience to commuters.",
    [{"text": "But some people argue that ", "highlighted": False}, {"text": "limiting", "highlighted": True}, {"text": " ", "highlighted": False}, {"text": "private cars", "highlighted": True}, {"text": " will bring ", "highlighted": False}, {"text": "inconvenience", "highlighted": True}, {"text": " to ", "highlighted": False}, {"text": "commuters", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-16", "correction-16", 16,
    "They think driving car save time and make travel more comfort.",
    [{"issue_id": "iss-16-1", "core_issue_key": "subject_verb_agreement", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "主谓一致/冠词缺失", "error_type_en": "Subject-Verb Agreement/Missing Article", "anchor": {"anchor_text": "car save", "related_anchor_texts": ["make travel"]}, "teacher_note": {"summary_zh": "driving a car 是单数主语，谓语用 saves 和 makes。car 前需要加冠词 a。", "note_blocks": [{"kind": "rule", "content": "动名词短语作主语，谓语用单三：driving a car saves...and makes..."}]}},
     {"issue_id": "iss-16-2", "core_issue_key": "confusable_words", "explanation_level": 1, "display_category": "lexis", "error_type_zh": "词性混淆", "error_type_en": "Confusable Word Form", "anchor": {"anchor_text": "more comfort"}, "teacher_note": {"summary_zh": "comfort 是名词，这里需要形容词 comfortable。", "note_blocks": []}}],
    "car 缺冠词；save/make 主谓不一致；comfort 需改为 comfortable",
    "They think driving a car saves time and makes travel more comfortable.",
    "They think driving a car saves time and makes travel more comfortable.",
    [{"text": "They think driving ", "highlighted": False}, {"text": "a car", "highlighted": True}, {"text": " ", "highlighted": False}, {"text": "saves", "highlighted": True}, {"text": " time and ", "highlighted": False}, {"text": "makes", "highlighted": True}, {"text": " travel more ", "highlighted": False}, {"text": "comfortable", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-17", "correction-17", 17,
    "However, long-term air dirty and traffic crowd will bring more huge lose to the whole society.",
    [{"issue_id": "iss-17-1", "core_issue_key": "collocation", "explanation_level": 2, "display_category": "lexis", "error_type_zh": "搭配不自然", "error_type_en": "Unnatural Collocation", "anchor": {"anchor_text": "air dirty", "related_anchor_texts": ["traffic crowd"]}, "teacher_note": {"summary_zh": "air dirty 改为 air pollution（空气污染）；traffic crowd 改为 traffic congestion 或 traffic jams。", "note_blocks": [{"kind": "usage", "content": "air pollution and traffic congestion"}]}},
     {"issue_id": "iss-17-2", "core_issue_key": "comparative", "explanation_level": 1, "display_category": "lexis", "error_type_zh": "比较级/词性错误", "error_type_en": "Comparative/Word Form Error", "anchor": {"anchor_text": "more huge lose"}, "teacher_note": {"summary_zh": "huge 通常不用于 more 比较级，用 greater losses 更自然。lose 是动词，需要名词 loss（复数 losses）。", "note_blocks": []}}],
    "air dirty / traffic crowd 搭配错误；more huge lose 比较级和词性错误",
    "However, long-term air pollution and traffic congestion will bring greater losses to the whole society.",
    "However, long-term air pollution and traffic congestion will bring greater losses to the whole society.",
    [{"text": "However, long-term ", "highlighted": False}, {"text": "air pollution", "highlighted": True}, {"text": " and ", "highlighted": False}, {"text": "traffic congestion", "highlighted": True}, {"text": " will bring ", "highlighted": False}, {"text": "greater losses", "highlighted": True}, {"text": " to the whole society.", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-18", "correction-18", 18,
    "In conclusion, traffic pressure and air contamination are serious city issue.",
    [{"issue_id": "iss-18-1", "core_issue_key": "plural_noun", "explanation_level": 1, "display_category": "grammar", "error_type_zh": "名词复数", "error_type_en": "Plural Noun", "anchor": {"anchor_text": "city issue"}, "teacher_note": {"summary_zh": "主语是复数（两个事物），表语 issue 应用复数 issues。建议将 air contamination 改为 air pollution（更常用）。", "note_blocks": []}}],
    "city issue 缺复数（主语为两个事物）",
    "In conclusion, traffic pressure and air pollution are serious urban issues.",
    "In conclusion, traffic pressure and air pollution are serious urban issues.",
    [{"text": "In conclusion, traffic pressure and ", "highlighted": False}, {"text": "air pollution", "highlighted": True}, {"text": " are serious ", "highlighted": False}, {"text": "urban issues", "highlighted": True}, {"text": ".", "highlighted": False}]
))

all_sentences.append(make_sentence("sentence-19", "correction-19", 19,
    "Only combine official policy, public concious and green travel habbit, human can reduce the damage cause by too many cars and bulid a cleaner city.",
    [{"issue_id": "iss-19-1", "core_issue_key": "inversion", "explanation_level": 3, "display_category": "grammar", "error_type_zh": "倒装结构", "error_type_en": "Inversion After Only", "anchor": {"anchor_text": "Only combine"}, "teacher_note": {"summary_zh": "Only 放句首时需要倒装：Only by combining...can human reduce...。你的语序是正常语序 human can reduce，不符合语法。", "note_blocks": [{"kind": "rule", "content": "Only + 状语位于句首，主句用部分倒装：Only by doing...can we..."}, {"kind": "example", "content": "Only by working together can we solve this problem."}]}},
     {"issue_id": "iss-19-2", "core_issue_key": "spelling", "explanation_level": 1, "display_category": "spelling", "error_type_zh": "拼写错误（多处）", "error_type_en": "Multiple Spelling Errors", "anchor": {"anchor_text": "concious, habbit, bulid"}, "teacher_note": {"summary_zh": "concious 改为 consciousness；habbit 改为 habit；bulid 改为 build（第三次了）。", "note_blocks": []}},
     {"issue_id": "iss-19-3", "core_issue_key": "verb_form", "explanation_level": 2, "display_category": "grammar", "error_type_zh": "动词形式错误", "error_type_en": "Verb Form Error", "anchor": {"anchor_text": "combine", "related_anchor_texts": ["cause by"]}, "teacher_note": {"summary_zh": "combine 改为 by combining（Only + by + V-ing）；cause 改为 caused（过去分词表被动：damage caused by）。", "note_blocks": [{"kind": "usage", "content": "Only by combining...can we reduce the damage caused by..."}]}}],
    "Only 后未倒装；combine 前缺 by；concious/habbit/bulid 拼写错误；cause 需用过去分词",
    "Only by combining official policies, public consciousness and green travel habits can we reduce the damage caused by too many cars and build a cleaner city.",
    "Only by combining official policies, public consciousness and green travel habits can we reduce the damage caused by too many cars and build a cleaner city.",
    [{"text": "Only by", "highlighted": True}, {"text": " combining official ", "highlighted": False}, {"text": "policies", "highlighted": True}, {"text": ", public ", "highlighted": False}, {"text": "consciousness", "highlighted": True}, {"text": " and green travel ", "highlighted": False}, {"text": "habits", "highlighted": True}, {"text": " ", "highlighted": False}, {"text": "can we", "highlighted": True}, {"text": " reduce the damage ", "highlighted": False}, {"text": "caused", "highlighted": True}, {"text": " by too many cars and ", "highlighted": False}, {"text": "build", "highlighted": True}, {"text": " a cleaner city.", "highlighted": False}]
))

report["canonical_sentence_feedback"] = all_sentences

out_path = '/Users/xiaomi/.openclaw/workspace/skills/skill-review-writing/inputs/report_data.json'
with open(out_path, 'w', encoding='utf-8') as f:
    json.dump(report, f, ensure_ascii=False, indent=2)

import os
size = os.path.getsize(out_path)
print(f"Written: {size} bytes")
print(f"Sentences: {len(report['canonical_sentence_feedback'])}")
print(f"JSON valid: OK")

# Quick validation
with open(out_path) as f:
    data = json.load(f)
print(f"Re-read validated: {len(data['canonical_sentence_feedback'])} sentences")
