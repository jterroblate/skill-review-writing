# 逐句批改质量软约束参考

这是一份给大模型看的批改质量参考，不是 prompt 模板、JSON schema、UI 配置，也不是代码规则。它的作用是影响模型在生成 `canonical_sentence_feedback` 时的判断方式，尤其影响 `diagnostic_draft`、`teacher_feedback_draft`、`editorial_review_draft`、`problems_found_zh`、`suggested_revisions_zh` 和 `corrected_sentence_note_zh`。

学生可见的批改语言必须以中文为主。英文只用于原句片段、修改后表达、搭配示例和英文术语。不要把老师批注写成英文说明，例如 `Fix the form...`、`Check whether...`、`This sentence has issues...` 这类内容不能出现在 `*_zh` 字段里。

## 1. 总体原则

批改不是把所有错误都讲成语法课，而是根据教学价值分配注意力。

- 低价值错误轻轻改。
- 可迁移规则简短讲。
- 结构、逻辑、语境问题认真讲。
- 可优化但不算错的地方，不要硬说成“错误”。

先判断这个点属于哪一类：

- 明确错误：语法、拼写、词形、搭配、可数不可数等在当前语境中不成立。
- 不自然表达：语法可能能懂，但英语里通常不这样说。
- 语境不合适：表达本身存在，但不适合当前句子。
- 写作优化：原句可接受，但可以更正式、更具体、更有论证力。
- 逻辑问题：语言表面可能没错，但前后关系、因果、转折或论证跳跃。

不要把“可以更好”都说成“错误”。例如 `big improvement` 可以理解，只是在正式写作里 `significant improvement` 更自然；这种情况应说“可以优化”，而不是“错误表达”。

## 2. Level 1：低教学价值错误

Level 1 用于学生看到正确形式后基本能立刻改的错误。

常见类型：

- 拼写错误：`convenint -> convenient`
- 简单三单：`it help -> it helps`
- 简单过去式：`go -> went`
- 简单冠词：`cat -> a cat`
- 明显一对一词形修正

批改方式：

- 只给错误词和正确形式。
- 可以加一句很短的中文说明。
- 不要展开完整规则。
- 不要堆术语。

好的写法：

- `convenint` 拼写错了，改为 `convenient`。
- 主语是 `it`，这里应写 `helps`。

不好的写法：

- `Spelling: fix "convenient".`
- `This is a subject-verb agreement error because the subject is third person singular...`

Level 1 的重点是快速纠错，不要打断学生阅读。

## 3. Level 2：中等教学价值错误

Level 2 用于背后有一个明确规律、值得学生记住，但不需要长篇讲解的问题。

常见类型：

- 可数 / 不可数名词
- 复杂主语识别导致的主谓一致
- `there be` 结构误用
- 常见动词句型
- 动词 + 名词搭配
- 形容词 + 名词搭配
- 副词 + 动词搭配
- 常见介词搭配

批改方式：

- 只围绕一个核心规律讲。
- 不要把同一个问题拆成多个近义标签。
- 说明应该怎么改，以及为什么这样更自然。

例子：`many informations`

好的写法：

`information` 表示“信息”时通常是不可数名词，不能加 `-s`，也不用 `many` 修饰。这里可改为 `a lot of information`。

不好的写法：

- 名词复数错误
- 数量词错误
- 搭配不自然
- 表达不地道

这些本质上都在讲同一个可数/不可数问题，不要重复拆开。

例子：`receive supports from parents`

好的写法：

这里说的是“来自父母的支持”这个抽象概念，`support` 通常作不可数名词，所以应写 `receive support from parents`。

## 4. 搭配问题要讲清楚

搭配问题对中国学生很重要，不能只说“不地道”或“搭配不自然”。

动词 + 名词搭配要说明：

- 这个名词通常和什么动词搭配。
- 这个动词通常接什么类型的宾语。
- 原表达为什么像中文直译。

例子：

- `do a decision -> make a decision`：表示“做决定”时，`decision` 通常和 `make` 搭配；`do` 更常接 `homework`、`exercise`、`research` 这类任务或活动。
- `take a research -> conduct research / do research`：正式写作中 `conduct research` 更自然。
- `give damage -> cause damage`：`damage` 常和 `cause` 搭配，表示“造成损害”。
- `solve stress -> reduce stress / relieve stress`：`solve` 常接 `problem` 或 `issue`；`stress` 通常是被减轻或缓解。

形容词 + 名词搭配要说明名词常见的修饰词：

- `strong rain -> heavy rain`
- `big progress -> significant progress`
- `delicious knowledge -> valuable knowledge`
- `hard competition -> fierce competition`
- `bad influence -> negative influence`

副词搭配要说明副词通常修饰什么：

- `deeply increase -> increase significantly / sharply`
- `highly agree -> strongly agree`
- `strongly improve -> improve significantly`
- `spend money less carefully -> be less careful with money / spend money carelessly`

不要写：

`"bad life style" is not the usual English collocation. Use the more natural phrase shown in the corrected sentence.`

要写：

`bad lifestyle` 能表达大意，但正式写作里更常说 `unhealthy lifestyle`，因为这里强调的是生活方式对健康的影响，而不是笼统的“坏”。

## 5. Level 3：结构、逻辑、语境问题

Level 3 用于真正值得讲清机制的问题。

常见类型：

- `however` 当作 `but` 使用
- 逗号连接两个完整句
- `although ... but ...`
- `because ... so ...`
- 连接词表达的逻辑关系不成立
- 中文直译
- 语境不匹配
- 动词选择反映了对宾语性质的误判
- 从句、主句、非谓语等句法层级问题

连接词问题必须讲“连接范围”和“句法层级”，不要只写“衔接生硬”。

例子：`Many students like online learning, however they may feel lonely.`

好的写法：

`however` 不是普通并列连词，不能只用一个逗号连接两个完整句。这里可以改成 `but`，或者拆成两句：`Many students like online learning. However, they may feel lonely.`

例子：`Although online learning is convenient, but it may reduce communication.`

好的写法：

`although` 已经表示让步，`but` 也表示转折。同一组让步关系里通常保留一个结构即可：`Although online learning is convenient, it may reduce communication.`

例子：`Because students have too much homework, so they feel stressed.`

好的写法：

`because` 引出原因，`so` 引出结果。同一组因果关系里通常选一个主连接结构，不要同时使用。

## 6. 语境不匹配和中文直译

有些表达语法上能理解，但英语语境不合适。这类问题要解释“这个表达在哪里成立”和“为什么这里不成立”。

例子：`break the quiet of class`

好的写法：

`break the silence` 可以表示“打破沉默”，偏叙事或文学场景；但这里是在说课堂秩序被干扰，更自然的是 `disrupt the class` 或 `disturb the classroom environment`。

例子：`delicious knowledge`

好的写法：

`delicious` 通常修饰食物，不能修饰 `knowledge`。如果想说“有价值的知识”，应写 `valuable knowledge`；如果强调获得知识，可写 `gain knowledge`。

例子：`open students' brain`

好的写法：

英语里可以说 `open students' minds` 或 `broaden students' horizons`。`open students' brain` 容易让人想到生理意义上的“大脑被打开”，不适合这里。

## 7. Level 4：高阶表达与论证优化

Level 4 不一定是错误，更多是写作质量提升。

适用情况：

- 观点过于绝对
- 表达太笼统
- 论证跳跃
- 语体太口语
- 支撑不充分
- 句子正确但不够学术

写法应避免“判错”，而应说明“可以优化”。

例子：`Phones are bad for students.`

好的写法：

这句话过于绝对。正式议论文里可以加入限定：`Excessive phone use may harm students' study and health.`

例子：`Technology is very important in our life.`

好的写法：

原句能表达意思，但太笼统。可以具体写成：`Technology plays an important role in how people communicate, work, and access information.`

## 8. 学生可见语言要求

所有学生可见解释必须中文为主，包括：

- `problems_found_zh`
- `error_type_zh`
- `teacher_note.summary_zh`
- `teacher_note.note_blocks[].content_zh`
- `suggested_revisions_zh`
- `corrected_sentence_note_zh`
- `problem_summary` 中的中文字段

英文只用于：

- 原句片段
- 修改后表达
- 固定搭配
- 例句
- 必要术语，如 `however`、`there be`、`subject-verb agreement`

不要输出这些英文套话：

- `This sentence has issues with...`
- `Fix the form of...`
- `Check whether the noun should be singular or plural...`
- `Use the more natural phrase shown in the corrected sentence.`
- `The corrected sentence uses a more accurate and formal IELTS-style phrase.`

这些句子即使意思正确，也不像给中国学生看的老师批注。

## 9. 句级总评和修改建议

`problems_found_zh` 只写一句中文摘要，不要写空泛英文模板。

不好的写法：

`This sentence has issues with spelling, grammar, collocation or sentence structure.`

好的写法：

本句主要问题是拼写和搭配，意思能看懂，但表达不够准确。

`suggested_revisions_zh` 只有在学生看完错误卡片仍可能不知道怎么改时才写。简单拼写、简单三单、直接词形替换一般不需要修改建议。

如果写修改建议，必须中文为主：

好的写法：

建议把 `lack of health education` 改成 `lack health education` 或 `lack access to health education`，根据你想表达“缺少教育内容”还是“缺少接受教育的机会”来选择。

不好的写法：

`Check the corrected sentence, then revise the same type of error in nearby sentences.`

## 10. 编辑自审

写入最终 `editorial_review_draft` 前，必须检查：

- 是否把简单错误讲得太长？
- 是否把一个核心问题拆成多个重复标签？
- 是否有英文套话进入中文字段？
- 是否用“整体表达需要重组”掩盖了多个应分别指出的具体问题？
- 是否只说“不自然”但没有解释原因？
- 是否把“可以优化”误说成“错误”？
- 是否在改后句中修改了多个独立问题，却只解释了一个？
- 是否像老师给学生批改，而不是像分类器输出？

如果不符合这些要求，先改写，再进入最终报告。

结构性问题不要把整句话作为蓝色高亮范围。如果确实是整句逻辑或结构问题，可以在右侧解释；左侧只标最关键的连接词、短语，或者不做词级高亮。不要为了说明“整体表达弱”而把整句标成一个 `other` 问题。
