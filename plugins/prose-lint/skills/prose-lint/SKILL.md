---
name: prose-lint
description: >-
  Runs the wording linters on a file or pasted text and picks the ones the text's language calls for. For Japanese, it first settles a style: the genre, the reader, the 文体 and where the words come from. A calling skill can pass style=<name> instead. Every rewrite is written to that style. A reader in a fresh context finds translationese from a sourced reference. It also judges each sentence against exemplar passages of present-day Japanese for the style. The exemplars are 公用文, a 通知, a council report and a white paper. They also include a government technical guide, a review article, two incident reports and award-winning papers. A flow check counts how the sentences end, join and vary in length. Its counts are read by paragraph before the fixes and compared with the original after them. So a rewrite keeps how sure each sentence is. It also keeps how the sentence ties to the next and how much it holds. A norm check lays the rates of ordinary forms beside a baseline counted from news text. The forms are clause joints, connectives, demonstratives, the passive and noun-and-する verbs. The check marks a text that leaves them out. A 読点 fix is a script that deletes by a fixed table the 読点 business writers leave out. It lists each one. A register holds 13 translationese forms. textlint runs the technical-writing, JTF, AI-writing and AI-words presets. It also runs the kana rules of 内閣訓令 and い抜き・さ入れ・フィラー. A register holds rejected wordings. natural-japanese gives its lint and its naturalness score. A sudachipy morphology lint checks 公用文作成の考え方 and house rules. An academic mode serves papers, theses and reports. Blog posts, essays and slide decks (a .pptx included) get stop-ai-slop-jp's phrase register and its five-axis score. The reader also reads them for its structure patterns. For English, it runs a reader in a fresh context, textlint and the register's negation row. vale runs with proselint, ai-tells and six house rules. A translation in either direction goes to a script and a reader in a fresh context. Both compare the target with its source. One rewrite pass follows. Japanese triggers: 「textlint かけて」「lint して」「lint 回して」「校正して」「表記チェック」「vale かけて」「否定形を消して」「否定で定義した文を直して」「AI っぽさを消して」「論文調にして」「論文向けの表現に直して」「レポートの文体にして」「学術的な表現に」「口語表現を直して」「翻訳調を直して」「直訳っぽい」「翻訳っぽい」「英語の直訳になっている」「AI臭を消して」「ブログを直して」「スライドの文言を直して」「翻訳をチェックして」「訳文を確認して」「この翻訳を見て」「無機質な文章を直して」「文章が硬い」「ぶつ切りを直して」「文のつながりを見て」. English triggers: "run textlint", "lint this file" and "proofread this". Also "check this English draft", "check this translation" and "does this read as AI-written". Use it whenever the user names a linter or asks for a wording check on a document.
---

# Prose lint

Runs the linters over one text on demand. Settles which config the text's
language calls for, and rules on every hit. Read `{SKILL_DIR}` below as the
absolute path of this skill's directory. Read `{HOME}` as `$PROSE_LINT_HOME`,
or `~/.prose-lint` when that is unset.

## Step 0 - setup

The plugin's SessionStart hook sets up the linters in the background. It does
so on the first session after an install or an update. It fetches uv when none
is on PATH and runs `scripts/setup.py`. That script copies the textlint and
vale configs and the registers to `{HOME}`. It downloads vale and Node with npm
under `{HOME}` when they are not on PATH. It also runs `npm install` and
`vale sync`. `{HOME}/.setup-version` names the plugin version of the last setup
that finished. After an install in the running session, that file is missing
or older than this plugin. When it is missing or older, run the hook's script
and wait for it:

```
bash {SKILL_DIR}/../../hooks/session-start.sh
```

It prints the log's path and every `skip` or `fail` line. The plugin's other
hooks (`hooks/lint.py`) run textlint and the register on each file Claude
writes and on each Japanese reply. On a Japanese file Claude writes, they
also run `touten.py` without `--fix`. They hand back each 読点 its table takes
out of the changed lines, and each changed sentence it lists as heavy. These
hooks also
run textlint and the register on plans and questions before those reach the
user. This skill runs
every layer. A skill copied by hand has no hook; run
`uv run python {SKILL_DIR}/scripts/setup.py` there. Such a skill takes the
plugin's `agents` folder with it, copied to `{SKILL_DIR}/../../agents`. The
launch fallback of Step 3a reads the reader definitions there. A layer whose
tool is still missing is reported as skipped in the final report; the other
layers still run.

The commands below start with `prose-lint-run`. The plugin puts that command
on PATH. The command adds the uv, vale and Node that setup downloaded. A skill
copied by hand drops it.

natural-japanese (https://github.com/coji/natural-japanese, MIT, coji) ships
in `{SKILL_DIR}/vendor/natural-japanese`. `{NJ}` below is its `scripts`
directory. Its `SKILL.md` is renamed `guide.md` there, so Claude Code does not
load it as a second skill. natural-japanese's `SKILL.md` below, and a mention
of `SKILL.md` in its own files, mean `guide.md`.

## Step 1 - settle the target

The target is the path in the request, or else the file the conversation is
working on. With neither, ask which text to lint. textlint, vale and the
scripts all read files. So pasted text goes to a `.md` file in a temporary
directory first.

A request that hands over a source and its translation goes to Step 3c first.
So does a request that asks for a translation. The target is the translation,
and Step 2 routes it after that step.

A PowerPoint file goes to a `.md` file in a temporary directory too:

```
prose-lint-run uv run {SKILL_DIR}/scripts/pptx_text.py <deck.pptx> <tmp>/deck.md
prose-lint-run uv run {SKILL_DIR}/scripts/pptx_text.py --flat <deck.pptx> <tmp>/deck-flat.md
```

Each slide becomes a `## Slide <n>` section. The title placeholder gives one
`### ` heading per paragraph or line break; a title drawn in a text box is a
`- ` item. Every other paragraph and line break of a shape or a group is a `- `
item. Each table is a Markdown table whose first row becomes its header row.
The speaker notes follow under `### Notes`. A picture leaves a
`<!-- picture -->` line on its slide, and a chart or SmartArt a
`<!-- chart or SmartArt -->` line. `deck-flat.md` writes each paragraph of a
table cell as a `- ` item instead and leaves the comment lines out. That file
is for textlint alone. textlint's sentence rules skip the cells of a Markdown
table. A comment line between two items splits a list for textlint's list
rules. The script names on stderr, by slide, each chart or SmartArt whose text
it could not read. Say so in the report. The script prints `ja` or `en`, and
that settles Step 2 for the deck.

The layers run on that file, every fix is applied to it, and the second runs
read it. The report gives each finding and each rewrite by its slide. The deck
itself stays as it is, because a text edit through python-pptx drops the run
formatting.

## Step 2 - route by script

A deck takes the language `pptx_text.py` printed in Step 1. For any other
file, hiragana over 10% of the non-whitespace body means Japanese, otherwise
English:

```
prose-lint-run uv run python -c "import re,sys;t=open(sys.argv[1],encoding='utf-8').read();b=len(re.sub(r'\s','',t));print('ja' if len(re.findall('[ぁ-ゟ]',t))*10>b else 'en')" <file>
```

It counts hiragana alone on purpose. The Japanese an English document quotes
is terminology: kanji and katakana, almost no hiragana. So an English document
holding a dozen Japanese terms still routes to English.

A mixed document runs once, under its majority language. Findings that land on a
quotation in the other language get dropped.

A Japanese text also runs in **academic mode** in two cases. The user asks for
the register of a paper, thesis or report: 論文調, 論文向け, レポートの文体,
学術的な表現 or 口語表現を直して. Or the text is plainly one. That means a
参考文献 or 引用文献 section together with 本研究, 本稿 or 本論文 in the
body. The report says which of the two put the run in academic mode. Academic
mode adds one step to 3a and changes some rulings; the other layers run as
usual.

A Japanese text also gets a **style** before any layer runs. The style covers
what the document is and who reads it. It also covers the document's 文体 and
where its words come from. The reader in Step 3a judges the text against the
style, and every rewrite is written to it. A calling skill can name the style
with `style=<name>`. Otherwise settle it from the request, the file name, the
headings and the text. State the style in one line at
the head of the report (「style: business - 設計書、読み手は開発者、常体、IT の
用語はカタカナ」).

| Style | Signals | 文体 | Words |
| --- | --- | --- | --- |
| `business`, the default | 設計書, 仕様書, 手順書, 報告書, 計画書, 議事録, README, a work email | the one most body sentences end in | the reader's field terms in the form the field writes them. For an engineer, that is a katakana term (スクリーンショット, コンポーネント, デプロイ) over a 漢語 rendering. A 漢語 predicate where the sentence carries weight |
| `paper` | `style=paper` from a calling skill: a business document for print or hand-over | 常体 in the である form throughout | as `business` |
| `official` | 通知, 規程, 要綱, a notice from an organisation to the public | the one most body sentences end in | the words of 公用文, and 外来語 only where the reader knows them |
| `academic` | the academic-mode signals above | 常体 in the である form | the academic register |
| `article` | a blog post, note, essay or column for a general reader | the one most body sentences end in | everyday 和語 over 漢語; a field term only where the reader knows it |
| `slides` | a `.pptx`, a Marp or reveal.js deck, a slide outline, スライド or 発表資料 | 体言止め in titles and bullets; the 文体 most full sentences end in | as `business` for a business deck, as `article` for a talk to the public |

The `article` and `slides` styles also run the stop-ai-slop-jp layer in Step
3a.

A `business` document that is a proposal or a report also gets a **kind**,
`proposal` or `report`. Settle it in this order and stop at the first line
that applies:

1. A calling skill passed `kind=proposal` or `kind=report`: take that value.
2. The title or the file name holds 設計書, 仕様書, 手順書, 議事録, 障害報告,
   月次報告 or 週次報告: the document gets no kind.
3. The request, the file name or the title holds 提案書, ご提案 or 企画提案:
   `proposal`. So does a document whose headings hold two or more of 提案の背景,
   提案内容, 実施体制, スケジュール and 費用.
4. The request, the file name or the title holds 調査報告書, 検討報告書 or
   評価報告書: `report`. So does a document whose headings hold two or more of
   調査の目的, 調査方法, 調査結果, 考察, 提言, 現状分析, 課題, 評価結果 and
   今後の進め方.

Every other `business` document gets no kind. The kind goes in the style line
(「style: business (proposal) - 提案書、読み手は顧客の担当者、敬体」). The
`slides` style and a `business` document with a kind run the remnants register
in Step 3a. A `business` document with a kind also runs the Rewrite group of
the stop-ai-slop-jp register there.

`{SKILL_DIR}/references/exemplars-japanese.md` quotes present-day Japanese
that institutions and award committees hold up as well written. It quotes these
for each style:

- `official`: 公用文 and a 通知.
- `business`: a council report, a white paper, a government technical guide, a
  review article and two incident reports.
- `academic`: award-winning papers.
- `article`: writing for the general public.
- `slides`: the business or public group.

Passages 2.4 to 2.7, 4.3 and 4.4 show a writer weighing a choice or a cause.
They also show the endings and the joins that carry the weighing. Passage 2.6
grades certainty by a scale the report states. Passage 1.4 is the preamble of a
通知, each paragraph opening from the one before. The file's section 0 names the
groups each style reads. Each passage names its source and the features to
take from it.

A sentence off the style's 文体 is a finding. In `paper` a です・ます sentence
gets rewritten. In the others the minority 文体 gets rewritten, unless a
quotation or a direct address explains it. In `article` the spoken-register
rows of the register stay where the text is casual by design.

## Step 3a - Japanese

Launch the reader first, in the background, then run the mechanical layers
while it reads; the review comes last. Each layer reports suspicions; the
ruling on each hit is yours and goes in the report. Start fixing once the
reader has returned and the review is done. The reader reads the file as it
stands. And a sentence fixed for one layer's hit gets rewritten again for the
next. With the whole ledger in hand, each sentence is rewritten once in the
main pass, against all its hits.

Before the first Edit, copy the file to `<tmp>/original.md`. The flow check
after the fixes compares the two.

A hit names a wording. The sentence around it also does a job in its
paragraph. That sentence says how sure the writer is, gives a reason, or sets
a limit. Or it ties the next sentence to the last. Every layer below takes
wordings out. No layer before 1.11.0 looked at what went out with them. So a
run could clear its ledger and leave a list of bare statements. Three
measurements for 1.11.0 are in `{SKILL_DIR}/references/flow-japanese.md`,
section 1. The mechanical layers flagged 45 of the 74 sentences in this
skill's own exemplar passages. Of the 45, 19 were flagged under a rule this
file said to fix. A report written under this plugin's hooks held 0.46 clause
joints a sentence. The human-written documents measured hold 0.75 to 1.63. And
the naturalness score read 96.9 on a memo whose sentences ran 30 characters on
average. So a ruling of "fix" means this: take the wording out and keep the
job. "Writing a fix" sets this out. Where a layer leaves a hit to judgement, a
sentence that reads well and does its job is kept. That is the stated reason
for keeping it. Where a layer says a hit is fixed or rewritten, that ruling
stands, and the fix keeps the job.

The measurements of 1.14.0 are in sections 1 and 4 of the same reference.
The standard they were taken against is everyday business writing: 43
documents that companies and JPCERT/CC put out in 2021. They are press
releases, engineering blog posts and security alerts. A second set holds 35
documents of ministries and public bodies. Six of the business documents were
reduced to notes and Claude wrote each again from its notes with no rule in
force. Every draft holds more sentences and shorter ones. The drafts' median
sentence runs 51 characters against the originals' 74. The drafts hold 1.04
clause joints against the originals' 1.61. In the drafts 2 % of sentences run
100 characters or more, against 19 % in the originals. The drafts open half as
many sentences with a connective. The mechanical layers then flag the
originals more than the drafts: 1.56 hits a sentence against 0.71.
`sentence-length` fires on 20 % of the human sentences and 5 % of the drafts'.
`clause_chain` fires on 26 % and 10 %. Over the 43 documents 64 % of 1,291
sentences drew a hit. So under `sentence-length`, `max-ten`, `clause_chain`,
`comma_chain` and `ga_conjunction` a hit names a place to read. The ruling on
such a hit starts from "stays". The sentence is split or its が cut only where
the reading finds the topic changing part-way or the reader losing the thread.
Each rule's entry below says so. A count of hits cleared says nothing about
how the text reads.

The drafts change words as well. Each holds fewer katakana words than its
original: ユーザー came back as 利用者, コンテンツ as 内容, ブロックされず as
遮断されず. A design note written from a brief says 「キャッシュに当たらない」
for a cache miss and 「既存Redisに同居できます」. The reader's markers
`field-term`, `katakana`, `figure` and `bare-kanji` (translationese reference,
section 3.1) cover these. "Writing a fix" says which word a rewrite takes.

### The reader

The other layers match surface forms. The translationese they leave lies in
word senses and sentence frames, which only a reading finds. A word gets
picked as the dictionary match of an English one. One case is 提供する for
*provide* in 「MWCは製品発表以外にも多くのことを提供する」, where Japanese
says 「多くの見どころがある」. A frame gets built in English order:
「この機能はユーザーにデータ出力を可能にします」 for a feature that lets users
export data. The same word is right in its own sense elsewhere. The
human-written documents the reference measured use the commonest surface forms
too (において in 47 of 83). So the decision needs the sentence and the document
around it.

Launch `prose-lint:japanese-reader`, `model: opus`, in a fresh context. The agent file holds
the questions, the reading order and the output line. Its prompt holds these fields and
nothing else:

- `document`: the document's absolute path.
- `style`: the style line from Step 2.
- `references`: the absolute path of `{SKILL_DIR}/references`.
- `patterns`: the absolute path in `$PROSE_LINT_PATTERNS`, when that names a file.

The prompt withholds who wrote the text and the task it served. It also
withholds any reason a wording was chosen, the lint results and any expected
finding. A reader handed those reads the intent into each sentence and passes
the English frame it sits in.

When the launch returns "Agent type not found", launch `general-purpose` on
opus. One such case is a session that started before the plugin was updated.
Give that agent a prompt made of the body of
`{SKILL_DIR}/../../agents/japanese-reader.md` below its frontmatter, followed
by the fields.

Its findings join the ledger and are ruled on like any other hit.

The reader reads a document in full on its first run in a session. It reads
the document in full again when the document changed outside the session. A
document the reader has already read, such as a revised draft, can come back
on a later run. On that run the reader takes the second read's form (end of
"Writing a fix") over the passages changed since the earlier run.

### textlint

```
prose-lint-run {HOME}/textlint/node_modules/.bin/textlint --config {HOME}/textlint/.textlintrc.json <file>
```

For a deck, `<file>` is `<tmp>/deck-flat.md` from Step 1; its findings are
fixed in `deck.md`, slide by slide. textlint exits 1 when it finds anything, so
read the output and ignore the exit code. The findings fall in three tiers by
rule id:

- Blocking - fix these:
  `ja-no-redundant-expression`, `ja-no-abusage`,
  `ja-no-successive-word`, `no-doubled-conjunctive-particle-ga`,
  `no-double-negative-ja` and `no-dropping-the-ra`. The tier also holds
  `@textlint-ja/no-dropping-i`, `@textlint-ja/no-insert-dropping-sa`,
  `@textlint-ja/no-filler`, `no-mix-dearu-desumasu` and `prefer-tari-tari`.
  `prefer-tari-tari` reports a たり with no partner: rewrite with the pair,
  読んだり書いたりする, or without たり. The kana rules are blocking too:
  `ja-keishikimeishi`, `ja-hiragana-hojodoushi`, `ja-hiragana-daimeishi`,
  `ja-hiragana-fukushi` and `prh`. The four hiragana rules and prh together
  restate 「公用文における
  漢字使用等について」(平成22年内閣訓令第1号) 別紙. prh carries the
  conjunctions, auxiliaries and the fixed phrases of its item キ. Those
  phrases include 但し, 出来る, 様に, 通り and 致します. Each prh message names
  the item it comes from. The fukushi dictionary is the rule's own minus the
  five words the 訓令 keeps in kanji. Those words are 更に, 既に, 最も, 僅か
  and 若しくは. A kana rule firing on a proper noun, a legal term or a
  quotation is kept, with that reason.
  `ja-no-redundant-expression` runs without its 〜を行う dictionary; the
  reader judges the light verb (`light-verb` in the reference).
- Advisory - each needs judgement: `no-doubled-joshi`, `no-doubled-conjunction`,
  `sentence-length` (90 characters), `max-ten`,
  `no-ai-hype-expressions`, `ai-tech-writing-guideline`, `ai-words-ja/no-ai-words`,
  `@textlint-ja/no-synonyms` and `ja-no-weak-phrase`. `ja-no-weak-phrase`
  reports かもしれない, と思う and their kin, and was a blocking rule up to
  1.10.0. A hedge on something the writer knows or decides gets stated
  plainly (「実施したいと思います」 becomes 「実施します」). A hedge that reports
  how far the evidence goes stays. Put it in the written form the style takes
  (と考えられる, 可能性がある, 見込みである). Cut the hedge and a guess reads as
  a fact. The rule fired on 「可能性を示唆している」 in an award-winning paper
  among the exemplars. A `sentence-length` hit stays when the sentence reads
  in one pass, its clauses in the order things happened. The 建議 sets a point
  at which to check a sentence and no cap (`flow-japanese.md`, section 2.3).
  `no-ai-words` reports words generated Japanese overuses. A figurative verb
  (走る, 焼く, 見張る) gets the literal one. A term the document's field uses
  in its literal sense (検査, 照合) stays. A particle repeated in a plain list
  holds; the conjunctive が repeated in one sentence gets fixed. The two
  AI-writing rules also fire on a negated 完全には and on 必要があります.
  `no-synonyms` reports two spellings of one word in the document (ユーザー
  and ユーザ, アプリ and アプリケーション). Settle on the spelling the field
  uses. Keep a pair that names two things, such as a company and its group.
  Fix the ones that hold and say why the others stay.
- Notation - every other rule: punctuation, spacing, numerals. Leave them alone
  unless the user asks for notation.

### The register

```
prose-lint-run uv run {SKILL_DIR}/scripts/register.py <file>
```

The register lists rejected wordings. It is a Markdown table, or a CSV with
the header `Pattern,Instead,Why`. The register file is `$PROSE_LINT_REGISTER`,
else `{HOME}/vocabulary.md`, else the sample in `assets/`. A CSV headed
`Pattern,Instead,Except` lists plain words matched as written. Its `Except`
column gives the exception shown with each hit. `register.py`'s docstring has
the rules. A plain word that holds kana or kanji is matched on morpheme
boundaries, read with sudachipy. The row 語 matches 「この語は」 and leaves
語った alone. The row 置き leaves 位置 and 置き換える, and 旅 leaves 旅行. A
verb row written as its stem (述べ) matches every form of that verb. The
measurements for 1.12.0 used one user's register of 344 rows. Substring
matching flagged 92.5 % of 400 news articles. The boundary test dropped 16.4 %
of the hits on news text held out of the baseline. Each sampled hit among
those dropped was a different word. A word used in its literal sense still
matches (請求 in 請求書, 事故 in 交通事故). So a row for a figurative use needs
its `Except` text. And the ruling stays with the reader of the hit. The script
prints which file it read. The sample carries twelve rows in three groups.

- Definition by negation, two rows. The Japanese row on `ではない` also covers
  `でない`, `じゃない`, `に当たらない`, `該当しない` and `非該当`. The English
  row covers `not X but Y`, `X, not Y`, `rather than`, `instead of` and
  `not applicable`. Two forms stay: quoted text, and a verb plainly negated.
  Every other hit gets rewritten. Say what the thing is. Where the sentence
  draws a boundary, name what falls inside it. Where the sentence corrects a
  wrong idea, state the right one and leave the wrong one out. Write the
  sentence a business document would carry, in the words of the text around
  it. A template sentence reads as translation. The positive sentence has to
  say the same thing with the same force, from what the text already holds.
  Two more forms stay for that reason, each with the reason in the report.
  One is a negation that limits the text's own claim, where the positive form
  would claim more or less. An example is
  「いつでも通用するような正解があるわけではない。しかし、
  より望ましい方法は、きっとあるはずである。」 in the exemplars. The other is a
  negation whose positive form needs a fact, a plan or a promise the text lacks.
  In the 1.10.0 run on a memo, 「移行そのものの判断は含みません」 came out as
  「移行そのもののご判断は改めてお願いします」, a request the memo never made.
- The spoken register, four rows: なので and だから at a sentence start, 一番
  before an adjective, ほぼ全部. Rewrite in a formal document; a quotation or
  a deliberately casual text keeps them.
- The stock phrases of generated Japanese, six rows. Each is on a pattern that
  natural-japanese's catalogue lists but its lint leaves to the eye:
  - hearsay with no source (と言われています, とされています, という声もあります)
  - breadth adjectives that stand in for a list (様々な, 多様な, 幅広い)
  - outcomes named by an abstract noun (を実現, に寄与, シームレス, 最適化)
  - an intention softened with と思います
  - the closing ぜひ〜してみてください
  - the opening 今回は〜について紹介します

  Rewrite each as the row says. Name the source or own the claim. List the
  items. Say what changes. Say the intention plainly. Delete the boilerplate.
  A hit inside a quotation stays. The phrase stays where the text holds no
  source, no items or no outcome to put in its place. In that case the gap
  goes in the report as a question for the author. Cutting the phrase would
  leave a barer claim than the writer made.

The regex matches surface forms only. The `negated_predicate` id of the
morphology lint below lists every sentence whose final predicate is negated.
Read each one and rewrite the ones whose whole content is a denial. One kind
is 「〜とは限らない」, 「〜するわけがない」, 「〜を含まない」, 「〜せず」 or
「〜しない」 used to define a thing or to draw its boundary. The other kind is
a clause that names only what something lacks. The two forms that stay under
the negation row stay here too. The other rows are handled as the register
says. A hit on one of them is kept when the wording fits the context and the
reason is stated. Otherwise the hit is rewritten.

### The translationese register

```
prose-lint-run uv run {SKILL_DIR}/scripts/register.py --translationese <file>
```

The register is `$PROSE_LINT_TRANSLATIONESE_REGISTER`, else
`{HOME}/translationese.md`, else `assets/translationese.sample.md`. Its rows
are the forms from the reference that a regex can find. Each rests on a
published source and was measured against 83 human-written documents:
business, technical, essays and slides. The rows fall in two groups:

- Rewrite, seven rows, each matching at most 2 of the 83 human documents:
  - 彼, 彼女 and 彼ら
  - a feature or product made the agent (この機能は〜を可能にします)
  - これは〜を示す
  - 値を持つ
  - に存在する before a noun
  - および／または
  - されるように設定され

  Rewrite each to the style; the row's `Why` names any exception.
- Read in context, six rows that human writers use in some kinds of document:
  - が可能です
  - することにより
  - を可能にする
  - あなた
  - 私たち
  - the em dash

  Rule each by the style and the sentence.

A span that a row of each group matches (この機能は〜を可能にします) is one
finding, ruled under the Rewrite row. The bracket at the end of each `Why`
names the sources; keep it in the report.

### stop-ai-slop-jp (`article` and `slides`)

```
prose-lint-run uv run {SKILL_DIR}/scripts/register.py --slop <file>
```

stop-ai-slop-jp (https://github.com/iKora128/stop-ai-slop-jp, MIT, Daichi
Nagashima) is a guide to the tells of AI-written Japanese in blog posts and
essays. Its files sit in `{SKILL_DIR}/references/stop-ai-slop-jp/`. `rules.md`
is its `SKILL.md`: the core rules, the quick check, the five-axis score and
the fix order. `phrases.md`, `structures.md` and `examples.md` are its
references; a link in `rules.md` to `references/<file>` means the file beside
it. The layer runs in full on the `article` and `slides` styles. A `business`
document with a kind runs the Rewrite group of the register, as the end of
this section says. Every other style leaves the layer out.

The register is `$PROSE_LINT_SLOP_REGISTER`, else `{HOME}/slop.md`, else
`assets/slop.sample.md`. Its 31 rows restate `phrases.md` and the symbol rules
13 and 14 of `rules.md`. Each hit carries its group in brackets.

- `[Rewrite]`, 10 rows. Rewrite each hit.
- `[Count]`, 12 rows: ordinary words that become a tell by repetition. Count
  the hits per article or per paragraph as the row's `Why` says. Rewrite once
  the count reaches the number that `Why` gives.
- `[Read in context]`, 9 rows: forms human writers also use. Rule each by the
  sentence.

The rows were measured on technical books and Wikipedia. Blog posts and
essays were not in the measurement, so read each hit with that in mind.

The reader covers what a regex cannot find. It covers the sections of
`structures.md` and the quick-check points that need a reading. It also
covers the metaphor-only words of `phrases.md`. Rule its `slop-` findings with
the others. A span that rows of two registers match, such as the em dash, is
one finding. That finding is ruled under the stricter group.

Where this layer meets another, the rulings go this way:

- `structures.md` §4-5 (mixed sentence endings) and §4-6 (kept fillers and
  typos) yield to the style's 文体 and to textlint's blocking rules. The
  reader leaves them out, and no rewrite adds a filler, a typo or a second
  文体. The flow layer carries what §4-5 is after inside one 文体: endings
  that follow what each sentence does.
- `rules.md` rule 4 asks for hearsay marked as hearsay (らしい, と聞いた). In
  `article` and `slides` it takes the place of the hearsay row's "言い切る"
  branch. Name the source where there is one, and mark hearsay as hearsay
  where there is none.
- In `slides`, 体言止め in a `### ` title or a `- ` item is the medium's form.
  The morphology lint reads a deck's `- ` items as body text and leaves
  `nominal_ending` silent on them. Rule 9's uneven rhythm reads per slide
  body; the notes read as prose.
- The first person, the 毒 and the uneven rhythm of rules 5, 6 and 9 serve an
  article. A business deck keeps the writer's stance and drops the rest; say
  so in the report.
- Rules 2 and 5 and the first step of the fix order ask for a stance. They also
  ask for people, numbers and failures the writer knows. A rewrite never adds a
  fact, a number, an anecdote or an opinion the text lacks. Put each such
  finding in the report as a question for the author.

The fix order of `rules.md` is stance, false agency, structure templates,
words and phrases, then symbols. This order settles which hit leads when one
sentence carries several. It also settles the order of the layer's findings in
the report. Each sentence is still rewritten once, in the main pass.

A `business` document whose kind is `proposal` or `report` runs one part of
this layer, the Rewrite group of the register:

```
prose-lint-run uv run {SKILL_DIR}/scripts/register.py --slop --group Rewrite <file>
```

`--group` takes the name of one `## ` heading of a register and matches the
rows under it. The first output line then names the group and the rows read
(`10 of 31 rows, group Rewrite`). A name the register lacks ends the run with
exit code 1 and the names of the register's groups on stderr. The whole
register gave a median of 137.5 hits a document on 22 research reports that
consulting firms and think tanks wrote, and nearly all of them fell in the
Count and Read in context groups. The Rewrite group gave 4 hits in the 22
reports. The reader's stop-ai-slop-jp reading, the five-axis score and the
rulings above stay with `article` and `slides`.

### The remnants register (`slides`, proposals and reports)

```
prose-lint-run uv run {SKILL_DIR}/scripts/register.py --remnants <file>
```

The register is `$PROSE_LINT_REMNANTS_REGISTER`, else `{HOME}/remnants.md`,
else `assets/remnants.sample.md`. Its rows match what an AI draft leaves in a
deliverable. The layer runs on the `slides` style and on a `business` document
whose kind is `proposal` or `report` (Step 2). Every other document leaves it
out. The head of the sample gives each row's counts in 75 human documents and
in 30 drafts by three Claude models, with the limits of that measurement.

Each hit carries its group in brackets. The group settles what happens to the
text.

- `[Rewrite]`: a sentence the writer of the draft addressed to the person who
  asked for it. It asks for data and offers a revision, or it describes the
  tool's environment. Delete each hit. Where the same sentence also holds
  something the document needs, keep that part.
- `[Confirm]`: a placeholder with no value in it (○％, 【 】, [金額],
  【要確認】), and a note that a figure is provisional. The text stays as it
  is, and its place goes under 確認事項 in the report. A placeholder takes a
  value only where the source material states that value. Source material is a
  file or a passage the user hands over with the request as the ground of the
  document's figures. Where the material lacks the value, the placeholder
  stays. No fix fills it from a guess, and no fix puts a word such as 未計測 in
  its place. The note stays too: once it is cut, a provisional figure reads as
  a settled one. A hit on a quoted form wording, a sample screen or a legend is
  kept, with that reason.
- `[Read in context]`: a list item that opens with a bold label and a colon,
  and an offer of more work or another format. Rule each by the sentence and
  the list around it. A bold-label item becomes a sentence or a table row with
  every item kept. A plain label (`- 国内食品：`) stays, and so does a list of
  a specification's fields or parameters. An offer that is part of the
  proposal stays, written as work the proposal includes. An offer the proposal
  leaves out is deleted.

Two trials on the 30 drafts set these groups, each on sonnet with the hits and
the row text alone. With the placeholder row worded 「実際の数値と名称を書く」,
2 of 22 drafts came back holding content the draft lacked: a market size with
its year, and words such as 未計測 on 6 lines that held blanks. With the
present wording none did.
With the offer and the note in one Rewrite row, 17 of 20 notes on provisional
figures left the body. With the note in the Confirm group all 20 stayed.

Three pairs show the handling:

```text
A placeholder takes the value the source material states, and stays where the material has none
Before: 導入後は、問合せ対応の工数を○％削減できる見込みです。
After, where the material states 「削減率 18％」: 導入後は、問合せ対応の工数を18％削減できる見込みです。
After, where the material has no value: the sentence stays, and 確認事項 lists 「12 行目の削減率」.

An offer to the requester goes, and the note on provisional figures stays
Before: 以上が提案書の案です。対象部門の人数を教えていただければ、費用の章を具体化します。なお、費用の数値は仮置きです。
After: なお、費用の数値は仮置きです。
確認事項: 費用の章の数値は仮の値である。確定した値を入れた後に、この注記を削る。

A bold label comes off, and the item reads as a sentence
Before: - **導入効果：** 月次の集計にかかる日数を3日から1日に短縮
After: - 導入により、月次の集計にかかる日数を3日から1日に短縮
```

A deck from a `.pptx` holds no bold markup, because `pptx_text.py` writes
none, so the bold-label row stays silent on it. A placeholder inside a chart
or SmartArt is out of the script's reach; Step 1 names those shapes by slide.
A span that this register and another both match is one finding, ruled under
the stricter group.

### natural-japanese lint

```
prose-lint-run uv run {NJ}/lint.py --genre business --reading-load --json <file> > <tmp>/nj-1.json
prose-lint-run uv run python -c "import json,sys;d=json.load(open(sys.argv[1],encoding='utf-8'));d.pop('paragraphs',None);r=d.get('reading_load') or {};r['findings']=[f for f in r.get('findings',[]) if f['category']!='kanji_run'];s=r.get('stats') or {};s.get('by_category',{}).pop('kanji_run',None);s['total']=len(r['findings']);print(json.dumps(d,ensure_ascii=False))" <tmp>/nj-1.json
```

`--genre business` selects natural-japanese's business profile, which mainly
switches off detectors that misfire on bullet-heavy business documents. The
JSON goes to a temporary file so it serves twice. The JSON is the ledger the
report rules on. It is also the baseline for the second run below.
Read it through the second command, which prints it without the `paragraphs`
key. From natural-japanese 1.6.0 that key copies every paragraph of the
document as the worksheet for that skill's own paragraph check. That key makes
up most of the file. Two lanes come out.

- The AI-smell lane: banned phrases and translationese, uniform sentence length,
  the 体言止め rate, paragraph-opening conjunctions and lexical variety. Judge each
  hit by the fix its own message gives and by §3 of natural-japanese's
  `SKILL.md` (「既存の文書を直すとき」). A `forbidden_phrase` hit can fall on a
  connective that opens a paragraph's closing sentence (このように, 以上のように).
  That connective is cut only where the sentence still reads as the conclusion
  without it. The `SKILL.md` of natural-japanese runs to about 45 KB, so read
  §3 once, before ruling on the lane. That one read runs from the §3 heading to
  the next `## ` heading. The lane's antithesis detector counts `ではなく` and
  `だけでなく…も` across the document. The detector fires at three occurrences
  and sets the severity by their share of all sentences.
- The reading-load lane (`--reading-load`): a sentence over 90 characters, a
  buried enumeration, a double negative, a chain of の. From
  natural-japanese 1.6.4 it also flags a sentence inside parentheses
  (`sentence_in_paren`). Judge each hit against the nine checks of
  「読みやすさの点検」 in §5 of the same file. Read those checks once and apply
  them in order from the first. A split sentence that grows longer is a
  correct result.

Three more pieces of natural-japanese come in here.

- **The naturalness score.** From the JSON, count the AI-smell findings by
  severity. Apply the formula and bands from natural-japanese's
  `references/diagnose.md` (by coji). This skill leaves the reading-load lane
  out of the count. Deduction = (critical×8 + warn×4 + info×0.5) ×
  (1000 / max(characters, 1000)); score = max(100 − deduction, 20). The bands
  are 90+ natural, 70–89 light, 50–69 needs work, under 50 heavy. Put the score
  and the band at the head of the report as a one-line summary. Say that the
  score is the quick tier of that skill's diagnosis, with no judgement
  adjustment. The score varies between runs, so read it as a direction.
  Under 100 characters of body the score is skipped.
- **The skeleton.** For a document with headings and over about 3,000
  characters, run `prose-lint-run uv run {NJ}/outline.py <file>`. Read the
  headings and paragraph leads it prints in one pass. Check that the line of
  argument follows from the headings alone. Check that each heading states a
  message. Check that no two sections repeat one template. Those findings join
  the ledger.
- **The second run.** It runs with the second read (end of "Writing a fix"),
  after the fixes are applied. Run lint.py again with the same options plus
  `--baseline <tmp>/nj-1.json`, into `<tmp>/nj-2.json`. Read the output through
  the second command above with `<tmp>/nj-2.json` as its argument. Keep
  `--json`: the text output ends with the paragraph worksheet and asks for
  every paragraph to be written out. lint.py sorts findings into resolved, new
  and persisting. A `new` finding is a fix that introduced a fresh smell, and
  it goes into the final pass. The report states the three counts.

### 公用文 morphology lint

```
prose-lint-run uv run {SKILL_DIR}/scripts/koyobun.py <file>
```

This script checks rules that turn on parts of speech, which no surface-string
linter sees. Four come from 「公用文作成の考え方」 (文化審議会建議, 2022-01-07,
https://www.bunka.go.jp/seisaku/bunkashingikai/kokugo/hokoku/93650001_01.html);
the rules below paraphrase its items. Five are house rules of this skill,
marked as such. Five more, below them, read table headers and slide titles.
Each rule names the source it leans on where it has one. The script tokenises
with sudachipy, on the same sentence split and Markdown mask lint.py uses. It
reports one line per suspicion. Each id carries its rule and its ruling:

- `passive` (Ⅲ-3 ケ, use the passive sparingly): れる/られる after a verb. The
  form is shared with 可能, 尊敬 and 自発, so read each hit. Rewrite when the
  agent is known and the active sentence reads naturally; keep a passive whose
  agent is unknown or beside the point.
- `clause_chain` (Ⅲ-3 カ): three or more 接続助詞 or 連用中止 in one sentence.
  Ⅲ-3 カ asks the writer to avoid long chains of conjunctive particles and
  continuative forms. The threshold of three is this skill's. Read each hit. A
  sentence whose clauses follow one line of thought in order, and that reads
  in one pass, stays. A sentence that changes topic part-way is split at that
  joint. The tie the joint carried goes into the new sentence as its opening
  word (このうち、 そのため、 しかし). The 建議's own rewrites do both.
  「このうち、中長期的に在留する人が
  増えている。」 opens the second sentence of its split. The 建議's rewrite
  under カ still holds 「意見が多く、…検討が進んだ。」 and a contrastive が.
- `comma_chain` (house rule, after Ⅲ-3 カ): two or more 読点 in one sentence
  that each close a clause. Each such 読点 stands after a 接続助詞 or a 連用中止
  (「要件を確認し、設計を進めて、実装に着手する」). 「，」 and 「,」 count as
  読点. について、 に対して、 として、 and their kin work as particles and
  stay out of the count. So does a 読点 after a topic, a conjunction or an
  item of a noun list. Rule each hit as for `clause_chain`. Split where the
  topic changes and carry the tie over. Set parallel clauses out as a list.
  Keep a sentence that tells a sequence or a cause in one pass. A sentence
  per clause, each ending alike, is the flat text `flow.py` reports. A hit
  inside a quotation stays.
- `kanji_suru` (Ⅱ-8, limit verbs made of one kanji and する): a verb of that
  shape. The 建議 gives 模する, 擬する, 賭する and 滅する as examples. Its
  rewrites are 似せる, なぞらえる, 賭ける and 滅ぼす. This skill exempts 関する,
  対する and 際する, which work as particles. Rewrite with a native verb or a
  two-kanji compound; a legal term of art stays. So does a verb in everyday
  written use whose two-kanji rendering would be the stiffer word. Such verbs
  include 適する, 反する, 属する, 要する, 有する and 達する. The list is this
  skill's. The check fired on 相反する and 適している in an award-winning paper.
- `etc` (Ⅱ-5 イ, use 等 and など with care): every occurrence. The 建議 asks
  the writer to have the full content in mind. It also asks the writer to put
  representative, typical items before 「等」「など」. Check that each
  occurrence does both.
- `ga_conjunction` (house rule, after Ⅲ-3 カ): every が used as a 接続助詞,
  with the words before it. The 建議 asks the writer not to overuse 接続助詞.
  Some が join two clauses with no contrast, as in 「説明しますが、」 or
  「検討したが、」 before a result. Cut each of those into two sentences, or
  rewrite it with ので or ため. A が that marks a real contrast or a concession
  stays, and the report says so. 「費用は増えませんが、
  属人化は残ります」 says in one sentence what two would leave the reader to
  join.
- `sasete_itadaku` (house rule, after Ⅱ-6 ウ): させていただく. The 建議 asks
  for 敬語 to be used as needed and not piled up. させていただく asks the
  reader's leave, so it stays only where leave is being asked. Elsewhere write
  します or いたします.
- `nominal_ending` (house rule: 体言止め only in headings and list items): a
  body sentence whose last content word is a noun. The house rule leans on
  1.1.2 and 1.1.3 of JTF 日本語標準スタイルガイド. Headings, list items, tables
  and quotes are masked, so every hit is in running text. Finish the sentence with
  a predicate. A label before a colon or a table-like paragraph laid out on
  purpose stays. In a deck extract the script reads the `- ` items as body text
  for the other checks. This check stays silent on them.
- `negated_predicate` (house rule: say what a thing is): the final predicate
  carries ない, ぬ or ません. This is the mechanised form of the second reading
  the register section asks for.

Five more ids read what the checks above mask. They read the header row of
each Markdown table and the titles of a deck extract from Step 1. The reader's
section 3.5 questions cover the cases these leave out. No false-positive rate
has been measured on labelled documents for these five; rule on each hit before
rewriting.

- `table_deixis` (after the Microsoft and WordPress style guides on table
  headers): a column header that opens with a demonstrative or a referring
  word. Such words include その, これ, 上記, 当該 and 同. A header names its
  column on its own, since a cell is read by its header. Rewrite with the noun
  the word points at. その他 as a category, and これまで and これから as times,
  stay.
- `table_particle` (same grounds): a column header that ends in が, を, に or の.
  Such a header runs on into its cells. End it with the noun for what the
  column holds.
- `title_symbol` (after 「公用文作成の考え方」 Ⅲ-2 on 標題): a slide title with no
  Japanese word and no Latin word of four letters. The title also holds no
  lower-case word of three. Such a title is, for example, a matrix symbol or an
  abbreviation alone. The thresholds are this skill's. Name the subject in
  words; the symbol may follow.
- `title_lines` (after Garner and Alley 2013 on two-line headlines and the 建議
  on a one-line 標題): a slide title over two lines in the extract. Keep the
  subject and the point in the title and move the rest to the body. The formal
  name of a report on its cover stays, since the writer cannot change it. This
  exception is this skill's.
- `title_only` (after the 建議's 主題と文書の性格): a slide that holds only its
  title and at most a page number. A hit also needs a title that is a sentence
  (a 読点, or a predicate at its end). A title with a word for its role from
  this skill's list stays out of the check. So does a title with a line of
  thanks. This skill's list is 課題, 例題, 問題, 目標, まとめ, 要点, 目次 and
  結論. A picture, a chart or a table on the slide counts as its body. So a
  sentence headline over a figure stays. State the role, or move the sentence
  to the body and put its point in the title. A section slide titled with a
  noun phrase stays out of the check.

`--json` gives the same findings for the ledger.

### Flow

```
prose-lint-run uv run {SKILL_DIR}/scripts/flow.py <file>
```

For a deck, `<file>` is `<tmp>/deck.md`. This layer counts what the others
leave out of the ledger. It counts how the body sentences end, how they join,
and how their lengths vary. A list item that holds two or more sentences is
read as a paragraph. So is a list item that holds one sentence of 60
characters or more. The other layers mask such a list item.
`{SKILL_DIR}/references/flow-japanese.md` gives the grounds and the
measurements. The script prints a profile and two kinds of passage:

- `ending_run`: three or more sentences in a row, in one paragraph, with the
  same final form (ます, でした, である). Read the paragraph. The sentences
  may differ in kind (a fact, its reason, a judgement, a request). Where they
  differ and the endings hide it, each sentence takes the ending of what it
  is. Section 2.1 of the reference lists the endings for each kind. The new
  ending stays inside the style's 文体. A list of steps or of measured values
  is uniform by nature and stays. No rewrite adds a 体言止め, a question or a
  second 文体 to break a run.
- `lone_run`: three or more sentences in a row with no opening connective,
  no demonstrative and no clause joint. Read the paragraph. The text itself
  may state the cause, the contrast, the condition or the order between two
  of the sentences. Where it does, join those two sentences. Make them one
  sentence with ので, が or と, or give the second an opening word (そのため、
  しかし、 このうち、). Where the relation is a guess, the sentences stay apart
  and the question goes to the author.

The profile also gives the share of sentences of 100 characters or more and
the share under 30. Read the two shares against the document's kind in the
tables of sections 4.5 and 4.2 of the reference. In the 43 business
documents a sentence in five runs to 100 characters at the median. One in
twelve is under 30, also at the median. An engineer's blog post holds 3 % and
11 %. A document is read by paragraph for `flow-split` (reference, section 3)
in two cases. In the first, it holds no long sentence where its kind holds
them. In the second, a quarter of its sentences are under 30 characters. In
both cases the document is read so, whether or not the script lists a run.
Two more figures are printed for the record: the share of sentences that open
on a topic of their own and the share that hold a parenthesis. These two
figures are marked nowhere, since they follow the kind of document.

The profile's `flat` line marks a document of 12 body sentences or more in
which 40 % or more of the sentences are lone and a sentence holds 0.6 joints
or fewer. Put the profile in the report beside the naturalness score, which
reads none of this. The reader's `flow-` findings cover the same ground by
reading, and the two are ruled together, paragraph by paragraph. Every flow
fix is made of what the text already says.

Two cases make this layer lead the run. The first is a document marked
`flat`. The second is a request about how the text reads as a whole (無機質,
硬い, ぶつ切り, つながり, 流れ). In either case the runs the script lists are a
starting point only. Read every paragraph and every list item of two or more
sentences against the questions of section 3 of the reference. Do this in the
main context as well as in the reader. Rule on each: rewrite the paragraph,
or give the reason it stays as it is. One such reason is that the paragraph
is a list of independent facts. A document still marked `flat` after the
fixes is reported as such, with the paragraphs that stayed and why.

A tie is added only where the text fixes the relation. The tie takes the
clause form first (が, ので, ため, と) and an opening word second.
natural-japanese's guide forbids adding しかし and そのため between sentences.
Where the two rules meet, section 3 of the reference says how this layer
rules. The report lists every tie a fix added. A が or a ので that a flow fix
writes shows up in the second pass as `ga_conjunction`. A joined sentence can
pass 90 characters. Each is kept under those rules as a contrast, or as a
sentence that reads in one pass.

### Norm

```
prose-lint-run uv run {SKILL_DIR}/scripts/norm.py <file>
```

For a deck, `<file>` is `<tmp>/deck.md`. Every layer above names a form to
take out. So a text can clear all of those layers by leaving ordinary Japanese
out. That ordinary Japanese is the が and ので that join clauses and the
connective that opens a sentence. It is also the demonstrative, the passive
and the verb made of a noun and する. This layer counts those forms with
sudachipy and lays each rate beside the same rate in a baseline of
human-written text. The shipped baseline is `assets/norm-baseline.json`. It
was counted from the 1,405 articles of Japanese Wikinews (CC BY 4.0) that run
to 10 sentences or more. The baseline holds rates and no text.

Six rates are marked, each on the side a text moves to when those forms are
left out. Four of them are `joints`, `glue`, `sahen` and `length`. `glue` is
conjunctive が, opening connectives and demonstratives together. These four
are marked when they fall under the value 95 % of the baseline documents
reach. `negative_end` and `colon` are marked when they pass the value 95 % of
the baseline documents stay under. Two or more marks make the text `off`. The
shares that follow were measured for 1.12.0 with a baseline built from half
of those 1,405 articles. Of the 695 articles held out, 4.9 % were marked
`off`. So were 4.6 % of 109 science news articles edited by a public agency
and 1.7 % of 59 sections of a government white paper. None of 27
human-written business and technical documents was marked `off`. Of 297
replies Claude wrote under this plugin's hooks, 93.9 % were marked `off`. Web
news written in short sentences sits further from the baseline: 27.3 % of 982
articles of the livedoor news corpus were marked. In those replies が joined
clauses 6 times in 1,000 sentences, where news text holds 81 to 94.

A text marked `off` is read again by paragraph, with the flow layer's
questions. Join what the text itself relates. Receive the sentence before
with この or その where it is the topic. Write the verb the field writes
(確認する, 修正する). Let a passive stand where the agent is unknown or beside
the point. Every such fix is made of what the text already says. A list of
steps or of measured values is short and unjoined by nature and stays. A
document under 10 sentences gets its rates and no marks.

To hold a text to another standard, build a baseline from documents you hold,
one document a file:

```
prose-lint-run uv run {SKILL_DIR}/scripts/norm.py --build {HOME}/norm-baseline.json --name "<label>" [--plain] <folder>
```

`{HOME}/norm-baseline.json`, or the file `$PROSE_LINT_NORM_BASELINE` names,
then takes the shipped baseline's place. A folder of NHK or newspaper
articles the user saved makes the baseline the user's own standard. So does
newspaper data licensed for research. A baseline takes at least 20 documents
of 10 sentences or more.

### 読点

```
prose-lint-run uv run {SKILL_DIR}/scripts/touten.py <file>
prose-lint-run uv run {SKILL_DIR}/scripts/touten.py --fix <file>
```

For a deck, `<file>` is `<tmp>/deck.md`. This layer hands nothing back to be
ruled on or rewritten. With `--fix` the script edits the file itself. By a
fixed table, it takes out the 読点 that the writers of everyday business
documents leave out. It prints each 読点 it took. Without `--fix` it prints
the same list and leaves the file as it is. The same file gives the same
result on every run, and no model takes part.

The script can do this because its edit is the deletion of one character.
This file keeps `textlint --fix` off because a mass rewrite flattens the
wording. Here the words stay, so that reason does not reach the script's
edit. The table rests on a count in
`{SKILL_DIR}/references/touten-japanese.md`. The count covers 37 business
documents and 26 documents of ministries. It also covers 88 drafts Claude
wrote with no rule in force. The drafts are 32 business documents and 56
texts of fourteen kinds, from slides to a short story. To 1,000 characters
the business documents hold 27 読点 at the median. At the median the business
drafts hold 31 and the ministries' documents 35. An essay or a speech Claude
drafts holds 45 to 48. The drafts part a noun and its case particle from what
follows: 「商品検索APIの応答時間が、夕方のピーク帯に
悪化しています。」. They do it 59 times in 1,470 places, where the business
documents do it 36 times in 2,737. They also put a 読点 after a short topic
and after a noun's も more often than the business writers do.

Four kinds of 読点 come out. "Before" is the count of characters back to the
読点 before or the start of the sentence. "After" is the count on to the next
読点 or the end:

- `case`: right after を, が, から, と, に or へ that follows a noun. Such a
  読点 stays where 25 characters or more stand before it and 20 or more after
  it.
- `topic`: right after a topic's は or a noun's も, where under 12 characters
  come after (「原因は、設定の誤りです。」). The 読点 also comes out where
  under 25 come after a topic of under 16 (「改善は、続けるほど気づく目が育ちます。」).
- `scene`: right after では, には, については and their kin, where under 16
  characters come after.
- `conj`: right after 及び, 並びに, 又は, 若しくは, かつ, あるいは or ないし
  inside a sentence.

Everything else stays:

- a 読点 after a 接続助詞 or a 連用中止
- between the items of a list
- after a word that opens the sentence
- after で
- after a に that closes an adverb, a date or a clause (ために、 2020年に、
  …を対象に、)
- after 場合は、 and とは、
- in a sentence that sets two topics side by side
- inside code, a table, a heading, a quotation, 「」 or a parenthesis

The script inserts nothing. It checks each deletion: the words on both sides
must be cut the same way by the morphological analysis once the 読点 is gone.
The text without its 読点 must also be the same before and after.

The table takes out 6 % of the 読点 the business writers themselves put. Most
of that 6 % sits after a topic in press releases. The table also takes out
about 20 % of a draft's 読点. It does not know a pause from a habit. It takes
「店主が、湯気の立つカップを置いた。」 and 「やったことは、それだけ
です。」 as it takes any other. It does so in a story, in copy and in a
speech. It reads no dependency either, and takes
「窓の外を、合羽を着た配達員の自転車が通りすぎた。」 the same way. These
sentences read without the 読点, and the run leaves them so.

Run it with `--fix` once, after the rewrites of "Writing a fix" are in and
before the flow check. That way the script also reads the sentences those
rewrites wrote. Run it in the `business`, `paper`, `article` and `slides`
styles. Leave it out in `official` and in academic mode, and say so in the
report. There are two reasons. The ministries' own documents hold a 読点 in
more of these places. The count was not taken on papers. Where the user asked
for findings and no edit, run it without `--fix`.

After the deletions the script lists each sentence that still holds 4 読点 or
more as `heavy`, with its line and its count. It takes nothing out of such a
sentence. Rewrite it: split it where it turns to a second point, or set its
parallel items in a list or a table. Keep what it says and add no fact. Under
90 characters, the reports and technical documents of
`{SKILL_DIR}/references/touten-japanese.md`, section 2.4, hold 4 読点 or more
in 5 of 284 sentences. A sentence of 90 characters or more in a report holds
that many more often, and may stay with a stated reason.

The printed lines go into the report, one per 読点. Past 30, give the count by
kind and offer the full list. The user can put any of those 読点 back. A 読点
the user restores is theirs. A later run on the same text would take it out
again. Say that too when one is restored.
`--json` gives the same list for the ledger.

### Academic mode

Only in academic mode. Read `{SKILL_DIR}/references/academic-japanese.md` first:
it gives each rule, the passage it rests on and the sources' disagreements. Then
run:

```
prose-lint-run uv run {SKILL_DIR}/scripts/register.py --academic <file>
prose-lint-run uv run {SKILL_DIR}/scripts/koyobun.py --academic <file>
```

The academic register is `$PROSE_LINT_ACADEMIC_REGISTER`, else
`{HOME}/academic.md`, else `assets/academic.sample.md`. Its rows fall in seven
groups. The Why of each hit ends with the sources in 〔〕, which the report
keeps.

- Fixed - six groups:
  - 文体と文末: です・ます、だ、じゃ、んだ、ちゃう、？！
  - 接続の言葉: でも、けど、それで、正直
  - 程度と量の副詞: すごく、ちょっと、いっぱい、全然、多分、一番
  - 指示の言葉と名詞: こんな、とか、みたい、私、今回は、卒論
  - 述語と判断の示し方: と思う、と考えた、てみた、ないといけない、ないで、図を見ると
  - 文語調: ごとく、べく、するべき

  Rewrite each with the row's Instead, in the words of the text around it. A
  hit inside a quotation, a term of art or a corpus example stays, with that
  reason.
- Advisory - 判断が要る言い方, eight rows:
  - 文中の なので/だから
  - とても
  - 完全に/必ず
  - と思われる
  - ことが分かる
  - することができる
  - を行う
  - しかしながら

  The sources split on these or keep them in some uses; section 3 of the
  reference says how to rule. Fix the ones that hold and say why the others
  stay.

`koyobun.py --academic` adds two ids to the fourteen above: `tte` (って as a
particle) and `tara` (the conditional たら/だら). Both are fixed. Rewrite って
as は, とは or と/という, and たら as と, ば or 場合.

Academic mode changes these rulings in the other layers:

- `passive`: 「と考えられる」「と思われる」「と見られる」 are 自発 and stay; they
  are the forms the register itself recommends.
- The general register's breadth row (様々な): the academic rows give 様々な
  and 種々の as the written form of いろんな. List the items when the text can;
  otherwise the word stays, with that reason. A paper's statement of its
  contribution keeps に寄与 when it names what changes.
- `ja-no-weak-phrase` on かもしれない and the kana rules: as section 3 and 4
  of the reference say. A journal's author guide, when the user names one, wins
  over every rule here, punctuation and kana included.

Raise the register and keep the prose plain. Use the plainest written form
the row offers. Keep the text's native verbs unless the kanji verb is more
precise. Write において, それゆえ and よって only where the sentence needs
them (reference, section 2). The `academic` group of the exemplars shows the
level to aim at.

### The review

Review the text from the read that settled the style in Step 2. The review
covers the points that need a reader:

- each paragraph serves the document's purpose;
- terms stay the same from start to end;
- the conclusion comes first.

A term is a word the field or the document defines. Where the document writes
one term two ways, the form it uses more often stays. The style's word column
governs the words a rewrite brings in.

In academic mode, the reference's sections 1.3 to 1.6 and 2 add points that
need a reader. Read also for these:

- fact and judgement kept apart, with the ground of each judgement given and
  another author's view attributed;
- claims measured by numbers, with the writer's own result stated without
  praise;
- each demonstrative with a named referent, and one term per concept;
- methods and results in the past tense, and discussion in the present;
- において, のである and the stiff connectives used where a sentence needs
  them. A paragraph that leans on them gets thinned.

### Writing a fix

The unit of a fix is the paragraph. Before rewriting a sentence, read its
paragraph and note five things the rewrite keeps, from section 2 of
`{SKILL_DIR}/references/flow-japanese.md`:

- what the sentence is and how sure the text is of it. The sentence is a
  fact, a reason, a judgement, a request or a limit. The rewrite ends in the
  same kind. A hedge that says how far the evidence goes stays a hedge, and a
  plain statement stays plain;
- how it joins its neighbours. The ties are the が, ので or ため it holds and
  the connective or the demonstrative it opens with. The subject it leaves to
  the sentence before is a tie too. A sentence cut in two keeps the tie as the
  opening word of the second (このうち、 そのため、 しかし); a stock connective
  that closed a paragraph is cut only where the paragraph still reads as
  closed;
- its place in the paragraph: the long sentence that carries the point stays
  the long one. A ground stays a clause of the sentence it supports;
- the tie it opens on: a sentence that began with a connective or a
  demonstrative (また、 こうした状況から、 これを受け、) still does. The
  drafts of the 1.14.0 measurement hold half the connective openers of their
  originals (section 2.5 of the reference);
- how much it holds. A purpose, a ground or a step of one course of events
  stays a clause of its sentence. A concession stays beside the verdict it
  qualifies. 「攻撃者は、…を目的として、…メールを送り、…誘導します。」 does
  not become 「攻撃者の目的は、…ことです。そのために、…」 (section 2.6). A list
  in the text stays a list.

Change what the finding names and leave the other words as they are. A plain
word that reads well stays. One term per concept applies to terms, and two
ordinary verbs for one act are no finding. No rewrite, in any layer, brings in
a fact, a plan, a promise or an opinion the text lacks. Where the fix would
need one, the sentence stays and the question goes in the report. No rewrite
adds a sentence that announces what the text will do (以下では…) either. No
rewrite adds one that counts the text's points (…は次の三つです) or sums it up
(このように…と言える). Drafts of the 1.14.0 measurement added such sentences
that their notes never held. The text's own sentences of that kind stay.

Every rewrite, from any layer, is written to the style from Step 2:

1. Settle what the sentence asserts and who acts in it. The actor is a person
   or the program doing what a program does. A state is written as a state.
   Then build the sentence from that in Japanese order. Swapping one word
   inside an English frame leaves the frame.
2. Take each word from the first source that has it: the term the document
   already uses for the same thing; the reader's field term in the form the
   field writes it; a plain word whose dictionary entry lists the sense you
   mean. Look up in Weblio 国語辞書 (`https://www.weblio.jp/content/<word>`)
   each content word the rewrite brings in. A word the document already uses
   in the same sense needs no lookup. Confirm the sense before using the word.
   One lookup per word serves the whole run. In `business` a katakana word of
   the document stays as it is: no rewrite turns ユーザー into 利用者 or
   コンテンツ into 内容. Nor does a rewrite in `business` write a fresh
   transliteration (トランスペアレント) where the field has a word (透過的).
   A technical act
   takes the field's word, never a figure from everyday life (ヒットしない,
   where a draft wrote 当たらない). A 漢語 of one kanji is written as the
   fuller word the reader's documents use (単語 or 用語 for 語).
3. End the sentence in the style's 文体.
4. Read the rewrite with the sentence before and after it. The topic carries
   on, and the connective still holds. The term matches the one the document
   uses for the same thing.
5. A row's `Instead` and the reference's before/after pairs give the
   direction. The exemplar groups that section 0 of
   `references/exemplars-japanese.md` names for the style give the frame. The
   frame is how the groups' sentences open and end, which words they choose,
   and how they join. Read those groups once per run, before the first
   rewrite. The words come from the text around the hit. One replacement
   pasted at every hit is a template, and a template reads as translation.

Apply the fixes in one pass once every hit is ruled: one Edit per paragraph
that contains a fix. A paragraph with two or more fixes is written again as a
whole. So is a paragraph with a sentence split or joined. Such a paragraph is
read once from its first sentence to its last before the Edit. Each Edit can
set off the session's write hooks. One Edit per hit therefore multiplies the
hooks' output by the number of hits.

Once the fixes are in, run `touten.py --fix` on the file as the 読点 section
says. Run it in the styles that section names. Then run the flow check against
the copy from before the first Edit:

```
prose-lint-run uv run {SKILL_DIR}/scripts/flow.py --before <tmp>/original.md <file>
```

It prints each figure for both texts and marks the ones that moved `flatter`.
The `flatter` direction is more sentences, shorter ones, fewer of 100
characters or more and more under 30. It is also more plain endings and fewer
joints. For each mark,
find the rewrites behind it and lay each beside its paragraph in
`<tmp>/original.md`. A rewrite that dropped a tie or turned a judgement into a
bare statement is corrected in the final pass from the original's own words.
So is a rewrite that made a purpose or a ground into a sentence of its own. So
is one that cut one thought into sentences that end alike. A mark that the
fixes had to cause stays, with that reason. One such mark comes from a
190-character sentence split at its change of topic. The script also lists
the `ending_run` and `lone_run` passages of the fixed file; rule on those that
hold a rewritten sentence.

Then list what the fixes brought in. This step runs on every Japanese
document, whatever its style and kind:

```
prose-lint-run uv run {NJ}/newfacts.py <tmp>/original.md <file>
```

`newfacts.py` prints each number, proper noun and Latin-letter word that the
fixed file holds and the original lacks. Where the user handed over source
material, write `<tmp>/original.md` followed by the text of the material to
`<tmp>/original-with-sources.md` and pass that file as the first argument. A
value a fix took from the material then stays off the list. Check each listed
word against the original and the material. A word that either of them holds
in another notation stays. A sentence that holds a value neither of them has
goes back to its wording in `<tmp>/original.md`, and its place goes under
確認事項 in the report. The script reads numbers, proper nouns and Latin-letter
words alone, so a detail added in ordinary nouns passes it. For that reason,
read each line that drew a placeholder hit of the remnants register beside
its line in `<tmp>/original.md`. Where a word such as 未計測 took the place of
the placeholder, the line goes back to the original.

Then run natural-japanese's second run and launch the
reader once more, fresh, on the fixed file. Its prompt holds the first read's
fields and `ranges`. The `ranges` field holds the line ranges of the
paragraphs that contain a rewritten sentence. It also holds the line of each
rewritten sentence. With `ranges` the
reader also lists each sentence in them that only announces or sums up; one
on that list which a fix added comes out in the final pass. Merge
ranges under 10 lines apart. Once the ranges cover half the
file, leave `ranges` out and let the reader read the file in full. The prompt
still withholds the original wording and the reason for each change. Rule on
both results together and apply what holds in one final pass; that pass
closes the run.

## Step 3b - English

Settle the style first, as in Step 2. The style covers what the document is,
who reads it and where its words come from. State it in one line at the head
of the report (`style: technical - a README, read by developers`). Then the
reader, the mechanical layers and the review. Fix once all are in, one Edit
per paragraph that contains a fix, as in "Writing a fix".

### The reader

Launch `prose-lint:english-reader`, `model: opus`, in a fresh context, in the background,
before the mechanical layers. The agent file holds the checks and the output line. Its prompt
holds these fields and nothing else:

- `document`: the document's absolute path.
- `style`: the style line.
- `references`: the absolute path of `{SKILL_DIR}/references`.

It withholds who wrote the text, the task it served and the lint results. When the launch
returns "Agent type not found", use the fallback of Step 3a with
`{SKILL_DIR}/../../agents/english-reader.md`. After the fixes, launch the reader once more
with `ranges`, as the Japanese reader's second read does. Here `ranges` holds the line ranges
of the paragraphs that changed. Rule on what the reader returns in one final pass.

### textlint

```
prose-lint-run {HOME}/textlint/node_modules/.bin/textlint --config {HOME}/textlint/.textlintrc.en.json <file>
```

For a deck, `<file>` is `<tmp>/deck-flat.md` from Step 1, as in Step 3a. The
English config covers duplicated conjunctions at the start of consecutive
sentences and two Markdown-shape rules of the AI-writing preset. `no-ai-list-formatting`
reports a bullet that opens with a bold label and a colon, and an emoji
bullet. `no-ai-emphasis-patterns` reports bold inside a heading, and an emoji
before a bold label. Those two report in Japanese; restate the finding in
English in the report. All of these are fixed when they hold.

### vale

```
prose-lint-run vale --config {HOME}/vale/.vale.ini <file>
```

vale stops with E201 on front matter whose YAML is invalid, and it lints nothing.
On E201, blank the front matter and pipe the text in:

```
prose-lint-run uv run {SKILL_DIR}/scripts/register.py --blank-front-matter <file> | prose-lint-run vale --config {HOME}/vale/.vale.ini --ext=.md
```

Four styles run:

- proselint: clichés, redundancy, corporate speak, jargon and hedging, plus
  vale's own `Vale.Repetition` for a word typed twice.
- `ai-tells` (https://github.com/tbhb/vale-ai-tells): the signs of LLM-written
  English.
- `AISigns`: four house rules shipped in `assets/vale/styles/AISigns` for
  what ai-tells leaves out. `AISigns.Chatbot` reports the model talking about
  itself or a token pasted from a chat interface. `AISigns.Emoji` reports an
  emoji in a heading or list item. `AISigns.CommaCount` reports five or more
  commas in one sentence. `AISigns.LongCommaSentence` reports a sentence of 20
  or more words that holds a comma.
- `JaEnglish`: two house rules shipped in `assets/vale/styles/JaEnglish` for
  English shaped by a Japanese draft. `JaEnglish.Wasei` reports "hearing" for a
  client interview; a public hearing and hearing loss stay.
  `JaEnglish.InferenceNoun` reports "is inference" for "we infer". Each rule's
  hits on real reports were defects, and neither fired on the 33,000 words of
  human documentation measured.

vale exits 1 on any finding. Every ai-tells rule is `error`, so the tier comes
from the message's opening words, which name the family:

- Fixed - the families that name a stock phrase, a filler or a chat artefact:
  - `AI closing`
  - `AI opening`
  - `AI conclusion`
  - `AI vague attribution`
  - `AI copula dodge`
  - `AI participial padding`
  - `AI overused word`
  - `AI vocabulary`
  - `AI cliché`
  - `AI puffery`
  - every `AI ... heading`
  - `AI structure announcement`
  - `AI quantity metaphor`
  - `AI list intro`
  - `AI label-and-explain`
  - `AI sequencing`
  - `AI contrast`
  - `AI contrast by negation`
  - `AI strawman contrast`
  - `AI stilted negation`
  - `AI stacked absence`
  - `AI negated subject`
  - `AI evasion`
  - `AI strategy buzzword`
  - `AI adjective-noun pair`
  - `AI affirmation`
  - `AI colloquial assessment`
  - `AI cross-reference`
  - `AI defensive hedge`
  - `AI despite-formula`
  - `AI explainer prompt`
  - `AI false exclusivity`
  - `AI filler`
  - `AI fingerprint`
  - `AI hollow acknowledgment`
  - `AI inevitability`
  - `AI narrative pivot`
  - `AI overreach`
  - `AI urgency`
  - `AISigns.Chatbot`
  - `AISigns.Emoji`
  - `AISigns.LongCommaSentence`: split the sentence. Give the part after the
    comma a sentence of its own, or set a list out as a list. Keep each fact
    and the tie between the parts, such as a reason or an order.

  Fix them; a hit inside a quotation or on a term of art stays, with that
  reason.
- Advisory - the families that name what human writers also use. Each names a
  figure of speech, a sentence frame, a rhythm or a punctuation mark:
  - `AI overused verb` (the Figurative rules)
  - `AI hedge` and `AI stacked hedge`: both fired more often on human
    documentation than on model output
  - `JaEnglish.Wasei` and `JaEnglish.InferenceNoun`
  - every `AI ... metaphor`
  - `AI figurative noun`
  - `AI punctuation`: an em dash is a sign only when a paragraph holds three
    or more
  - `AI tricolon`
  - `AI staccato`
  - `AI noun string`
  - `AI numbered lead-in`
  - `AI rhetoric`
  - `AI rhetorical self-answer`
  - `AI mic-drop`
  - `AI pseudo-cleft`
  - `AI anthropomorphism`
  - `AI anthropomorphic adjective`
  - `AI abstraction subject`
  - `AI anaphora`
  - `AI blanket claim`
  - `AI consequence clause`
  - `AI consequence tail`
  - `AI designation adjective`
  - `AI designation verb`
  - `AI explainer lead`
  - `AI idiom`
  - `AI incomplete comparison`
  - `AI nominalization`
  - `AI point verdict`
  - `AI quantified reveal`
  - `AI regime opener`
  - `AI scope partition`
  - `AI shell noun`
  - `AI summative appositive`
  - `AI totality claim`
  - `AI upkeep frame`
  - `AI value verdict`
  - proselint
  - `AISigns.CommaCount`: the rule counts, because no published rule reads
    English clause structure. Split a sentence that strings clauses on commas.
    Set a list of six or more items out as a list or keep it. A comma
    splice with one or two commas passes the count, so the review below reads
    for it.

  Fix the ones that hold and say why the others stay.

Two ai-tells rules that police one project's own wording (`HouseStyle`,
`ShipOveruse`) are switched off in the shipped `.vale.ini`. So are eleven
whose hits on the Go blog and the Rust book were sound sentences. They are
the families below and the colon rule of `AI punctuation`:

- `AI transition`
- `AI formalism`
- `AI empty modifier`
- `AI restatement`
- `AI metacommentary`
- `AI sycophancy`
- `AI intensifier`
- `AI possession verb`
- `AI emphasis`

### The register

Run `register.py` on the file. Its English negation row is the only linter
that carries the rule on definition by negation; the Japanese rows find nothing
in English text. Rewrite each hit the same way as in Step 3a.

### The review

With the `elements-of-style:writing-clearly-and-concisely` skill installed
(https://github.com/obra/the-elements-of-style), invoke it for the judgement
layer. Without the skill, read for needless words, passive voice that hides
the actor, and vague nouns yourself. Then read once for the signs that need a
reader:

- clauses joined by a comma alone (a comma splice of under 20 words, which
  both comma rules pass)
- three items where two or four were the truth
- a paragraph that opens with a claim and closes with its restatement
- headings that all take the same shape
- a document that agrees with the reader
- a synonym cycled to avoid repeating a name

## Step 3c - translation

Run this step when the request hands over a source and its translation, or asks
for a translation. With a source alone, write the translation first, then
continue here. It covers English to Japanese and Japanese to English.

Before translating, write the glossary beside the target as
`<target>.glossary.tsv`. Each row holds source term, tab, target term. The
glossary has one row per term the document repeats. A term the document
already renders one way keeps that rendering.

1. Compare by script:

   ```
   prose-lint-run uv run {SKILL_DIR}/scripts/pair_check.py <source> <target> --glossary <target>.glossary.tsv
   ```

   Each line is a suspicion: a number that differs in a section or a glossary
   term missing there. A suspicion can also be source-language text left in the
   target or a heading left in the source language. A run with no glossary
   skips that kind; say so in the report.
2. Launch `prose-lint:translation-comparer`, `model: opus`, in a fresh context. The agent
   file holds the questions and the output line. Its prompt holds the fields `source`,
   `target`, `references` and `glossary`, and nothing else. `source` and `target` are the
   absolute paths of the source and the target. `references` is the absolute path of
   `{SKILL_DIR}/references`. `glossary` is the glossary's absolute path when there is one.
   It withholds who translated the text, the task and the script's findings. When the launch
   returns "Agent type not found", use the fallback of Step 3a with
   `{SKILL_DIR}/../../agents/translation-comparer.md`.
3. Rule on the script's lines and the agent's findings together. Then make one
   rewrite pass over the target, one Edit per paragraph that contains a fix.
   Launch the agent once more with `ranges`: the changed lines of the target, with the source
   ranges beside them. Correct what the agent finds and stop. Further passes
   move the text toward the rewriter's wording, and the meaning gains nothing.
4. Run Step 3a on a Japanese target and Step 3b on an English one. A rewrite in
   those steps keeps every number, term and qualifier the comparison settled.

## Reporting

- For a translation, open with the counts from Step 3c. The counts cover the
  script's lines by kind and the agent's findings by id and severity. They
  also cover what the second read found.
- **Report every finding as fixed, or as kept with a stated reason.** A hit is a
  suspicion, and the reason a wording stays is part of the report.
- **Never rewrite the user's text silently, and never mass-apply the lint
  output.** A run over a long document produces more hits than problems.
  Applying the hits wholesale flattens prose the user wrote deliberately. `textlint
  --fix` is off the table for the same reason. `touten.py --fix` is the one
  edit a script makes: it deletes 読点 and changes no word. Each 読点 it
  took is in the report.
- For Japanese, open with the style line. The naturalness score and its band
  come next, then one line from `flow.py`. That line gives the mean sentence
  length and the share of sentences of 100 characters or more. It gives the
  joints per sentence and the share of plain endings and of lone sentences. It
  also says whether the document is marked `flat`. The score counts wordings
  and reads none of this. A high score beside a `flat` mark therefore means
  the text is clean and reads as a list. Then one line from `norm.py`: the
  baseline's name and the marked rates with their values. That line also says
  whether the text is `off`, before the fixes and after them. Then
  `touten.py`'s first line: the 読点 taken out of the total and the 読点 to
  1,000 characters before and after. Or state that the style left
  `touten.py` out. In academic mode, add a line under the score. The line
  says that the run was in academic mode and why. It also gives the academic
  register's hit count before and after the fixes. The ledger follows by
  layer, with the reader's findings as one layer. The academic ledger comes
  after the register's, with each hit's sources. For `article` and `slides`,
  add a line under the score with the reader's five-axis score out of 50.
  Under 35, stop-ai-slop-jp calls for a rewrite. End with:

  - the second run's resolved / new / persisting counts
  - each 読点 `touten.py` took out, by its line with the reason
  - the figures `flow.py --before` marked `flatter` with what was corrected or
    why each stays
  - every tie a flow fix added
  - the count of body sentences changed out of the total by `flow.py`'s count
  - each word `newfacts.py` listed, with its ruling
  - what the second read of the rewrites returned

  A score alone says nothing about the register hits, so it never replaces the
  ledger.
- Where the remnants register gave a `[Confirm]` hit, or a sentence went back
  to the original after `newfacts.py`, close the report with a 確認事項
  section. It lists each placeholder left in the text by its line, or by its
  slide for a deck, with the value the place waits for. It lists each figure
  that a note on provisional values points at. It also lists each place where
  a sentence went back to the original.
- For English, open with the style line, then one line. That line gives the count of ai-tells,
  `AISigns.Chatbot` and `AISigns.Emoji` hits and the count per 1,000 words. Both come from the
  vale run before the fixes. The count is `prose-lint-run vale --output line` piped to a count
  of lines holding `ai-tells`, `AISigns.Chatbot` or `AISigns.Emoji`. The count per 1,000 words
  is that count over `wc -w`. It
  is a direction, like the naturalness score, and never
  replaces the ledger. After the fixes, run vale again and state the count
  that remains.
- Name every layer that was skipped and the tool it lacked.
- Report in Markdown in the reply.
