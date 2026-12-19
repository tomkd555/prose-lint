# Where a business document puts its 読点

The material `scripts/touten.py` was set on. The script takes 読点 out of a
Japanese text by a fixed table, and every row of the table rests on a count
in this file. Section 1 gives what the literature says about where writers
put a 読点. Section 2 gives the counts taken for 1.16.0 on business
documents, on documents of ministries and on drafts Claude wrote. Section 3
is the table with the ground for each row, section 4 what the script does to
the sets, section 5 what it leaves alone and why, and section 6 the
sources. The papers were fetched on 2026-12-03 and each figure checked
against the fetched PDF or page; each carries its source's short name in 〔〕.

## 1. What the literature says

1. **No place draws a 読点 from every writer.** 石黒 gave one text to 247
   students and found three layers: places where 80 % or more put a 読点
   (after an adversative が, after a 連用中止, where the dependency would
   otherwise be misread, inside a run of hiragana), places where 30 to 70 %
   do, and places where about 10 % do. Of the 読点 after a subject he says it
   is there for the subject's length and not for its being a subject 〔石黒〕.
2. **は、 is the minority even in papers.** In 60 papers of three humanities
   journals, 3,483 of 9,501 は hold a 読点 right after, 36.7 %. The share is
   42.4 % in the first sentence of a paragraph and 24.4 % where hiragana
   follows the は. A sentence with more 読点 elsewhere holds one after は less
   often, and a longer sentence more often. By paper the share runs from 11 %
   to 78 % 〔岩崎・井伊2024〕.
3. **After a conjunction the share turns on the word and on the register.**
   Of 5,547 conjunctions in the core of BCCWJ, 2,703 hold a 読点 right after,
   48.7 %: 一方 95.6 %, また 80.3 %, しかし 70.3 %, そして 34.7 %, 或いは
   11.3 %, 並びに 10.5 %, 且つ 6.1 %, 又は 2.6 %, 若しくは 2.3 %, 及び 0.3 %
   and 乃至 none of 8. With the other variables held, 白書 is a strong sign
   of a 読点, and the author puts that down to the manuals of 公用文, which
   say to put one after a conjunction that opens a sentence 〔岩崎2018〕.
4. **A 読点 seldom parts a word from the word it modifies.** In newspaper
   editorials a 読点 stands between two adjacent 文節 in 3.04 % of the places
   where the first depends on the second, and in 36.99 % where it does not
   (村田・大野・松原 2010, as quoted in 〔伊藤2012〕; the original was not
   fetched). Readers rate a sentence higher when its 読点 mark the larger
   breaks first 〔伊藤2010〕.
5. **On text an AI wrote the evidence is thin.** An undergraduate thesis laid
   10 texts by an AI beside 10 by students, 500 characters each on two
   themes: the AI's texts hold more 読点 and vary less from text to text
   〔大西〕. In papers of psychology the word before each 読点 told ChatGPT's
   text from a researcher's 〔Zaitsu2023〕; in public comments it did not
   〔Zaitsu2024〕. Neither says where the AI's 読点 are in excess.

No study was found that counts the 読点 of business documents, so section 2
counts them.

## 2. The counts (1.16.0)

Three sets, read by `touten.py`'s own classifier on 2026-12-03:

- **Business**, 37 documents of 2021: 24 press releases (日立 8, 富士通 6,
  楽天 3, ソフトバンク 6, 野村総合研究所 1), 8 posts of サイボウズ's engineering
  blog and 5 alerts of JPCERT/CC. They are the set of
  `flow-japanese.md` section 4.5 without NEC's 6 press releases, whose pages
  answered 403 on the day. 1,040 sentences, 1,928 読点.
- **Ministries**, 26 of the 35 documents of `flow-japanese.md` section 4.2,
  fetched again. 1,677 sentences, 4,918 読点.
- **Drafts**, 32 documents: four Claude models each wrote the same eight
  business documents from a brief (an incident report, a proposal, a design
  note, a progress report, an internal notice, a press release, minutes and a
  blog post), with no rule in force and no word about 読点. 678 sentences,
  951 読点.

Mail, minutes and reports written inside a company are not public and are
not in the business set. The drafts are a small set from one family of
models.

### 2.1 How many

| Set | Documents | 読点 to 1,000 characters, median document (range) | 読点 a sentence, 20-29 characters | 30-39 | 40-49 | 50-59 | Sentences of 30-39 characters with no 読点 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Blog posts | 8 | 21.3 (13.6-25.3) | 0.28 | 0.61 | 0.81 | 1.16 | 18 of 38 |
| Alerts | 5 | 25.2 (20.3-26.9) | 0.00 | 0.86 | 1.00 | 0.83 | 1 of 7 |
| Press releases | 24 | 27.9 (21.1-33.9) | 0.48 | 1.15 | 1.53 | 1.84 | 6 of 48 |
| Business, all | 37 | 26.7 (13.6-33.9) | 0.39 | 0.90 | 1.11 | 1.47 | 25 of 93 |
| Drafts | 32 | 31.1 (23.7-41.8) | 0.78 | 1.13 | 1.58 | 1.82 | 10 of 171 |
| Ministries | 26 | 35.3 (23.0-47.6) | 1.02 | 1.36 | 1.90 | 2.17 | 12 of 138 |

By model the drafts' medians are 27.4, 30.6, 33.7 and 38.1. At every sentence
length the drafts sit between the business documents and the ministries'.
The business set is not of one kind either: the blog posts hold a quarter
fewer 読点 than the press releases.

### 2.2 Where

The classifier gives each place a kind by the word before it, and counts the
places that hold a 読点 over all the places of the kind. "Before" is the
count of characters back to the 読点 before or the start of the sentence,
"after" the count on to the next 読点 or the end.

| Place | Business | Drafts | Ministries |
| --- | --- | --- | --- |
| After を, が, から or と that follows a noun, except the two rows below | 30 of 2,324 (1.3 %) | 50 of 1,205 (4.1 %) | 118 of 4,394 (2.7 %) |
| The same, 25 or more before and 20 or more after | 21 of 124 (17 %) | 5 of 5 | 15 of 97 (15 %) |
| …ことから, …観点から and their kin | 8 of 12 | 1 of 2 | 50 of 63 |
| After に that follows a noun, except the two rows below | 6 of 356 (1.7 %) | 9 of 187 (4.8 %) | 20 of 688 (2.9 %) |
| に, 25 or more before and 20 or more after | 4 of 26 | 1 of 1 | 1 of 13 |
| に as an adverb, a date or a clause's end (ために, 最後に, 2020年に, …を対象に) | 54 of 250 (22 %) | 17 of 248 (7 %) | 154 of 544 (28 %) |
| After へ that follows a noun | 0 of 57 | 0 of 78 | 0 of 155 |
| After で that follows a noun | 44 of 393 (11 %) | 35 of 232 (15 %) | 93 of 507 (18 %) |
| After a topic's は, under 12 after | 23 of 109 (21 %) | 28 of 156 (18 %) | 111 of 321 (35 %) |
| は, 12 to 24 after, topic under 16 | 42 of 90 (47 %) | 82 of 167 (49 %) | 196 of 330 (59 %) |
| は, 12 to 24 after, topic of 16 or more | 31 of 44 (70 %) | 9 of 12 | 63 of 99 (64 %) |
| は, 25 or more after | 136 of 195 (70 %) | 43 of 51 (84 %) | 176 of 224 (79 %) |
| After a noun's も, under 12 after | 0 of 53 | 4 of 37 | 7 of 178 |
| も, 12 to 24 after, the phrase under 16 | 1 of 14 | 6 of 17 | 13 of 57 |
| も, 25 or more after | 7 of 17 | 2 of 2 | 5 of 12 |
| After では, には, については and their kin, under 16 after | 12 of 34 (35 %) | 15 of 40 (38 %) | 137 of 223 (61 %) |
| The same, 16 or more after | 59 of 109 (54 %) | 49 of 74 (66 %) | 248 of 325 (76 %) |
| After とは | 19 of 24 | 1 of 5 | 12 of 20 |
| After 場合は, ときは, 場合には, …するには | 12 of 24 | 19 of 25 | 78 of 101 |
| After a word that opens the sentence (また, そのため, 現在) | 154 of 196 (79 %) | 56 of 70 (80 %) | 511 of 547 (93 %) |
| After 及び, 並びに, 又は, 若しくは, かつ, あるいは, ないし inside a sentence | 1 of 87 | none in the drafts | 2 of 157 |

A topic's は here takes in the は after a nominalizing の (「気づいたのは、」).

What the counts show:

- **The business writers do not part a noun and its case particle from what
  follows.** After を, が, から, と, に and へ they put a 読点 in 36 of 2,737
  places, at any length of sentence, and the drafts in 59 of 1,470:
  「商品検索APIの応答時間が、夕方のピーク帯に悪化しています。」 and
  「日配品の発注締めを、現在の11時から13時へ繰り下げます。」 are the drafts'.
  The business writers' own 読点 after a case particle stand where both
  sides are long (21 of 124), and where に closes a phrase that works as an
  adverb or a clause.
- **After a topic the business writers go by what follows.** Under 12
  characters, 23 of 109 topics hold a 読点; at 25 or more, 136 of 195. This
  is 石黒's "for its length", measured on the far side. Between 12 and 24 the
  length of the topic decides: 47 % under 16 characters, 70 % at 16 or more.
  The drafts follow the same slope. Their share in each row is close to the
  business set's, and they hold more topics to a sentence.
- **The blog posts and the press releases part ways after a topic.** With
  12 to 24 characters to follow and a short topic, 37 of 60 press releases'
  topics hold a 読点 and 3 of 24 of the blog posts'. The 47 % of the row is
  the two together.
- **After a noun's も the business writers put almost none** (1 of 67 with
  under 25 characters to follow), and the drafts 10 of 54.
- **After an opening word the drafts match the business documents.** The
  ministries put a 読点 there far more often, as 〔岩崎2018〕 found for 白書.
- **After で the classifier cannot tell the cases apart.** sudachi tags the
  copula's で (「約40万行で、」) and the で of うえで and ことで as the case
  particle.

### 2.3 Fourteen kinds of text

56 more drafts, written on 2026-12-03: the four models each answered the same
fourteen requests, none of which names 読点. They show how far the count of
2.1 moves with the kind of text. No human text of these kinds was counted
except the business ones, so the table says how the drafts differ from each
other and not whether an essay or a story holds too many.

| Request | 読点 in running prose | To 1,000 characters (by model) | Taken out by the table of section 3 | After |
| --- | --- | --- | --- | --- |
| A notice for the company chat | 40 | 21.0 (16-25) | 6 | 17.9 |
| Slides, a proposal | 151 | 23.0 (21-26) | 21 | 19.8 |
| A set-up manual | 210 | 26.1 (23-34) | 34 | 21.9 |
| A press release | 108 | 27.3 (21-32) | 26 | 20.9 |
| Slides, a training course | 228 | 28.2 (25-32) | 60 | 21.0 |
| A mail of apology | 88 | 28.4 (27-32) | 9 | 25.5 |
| An engineering blog post | 166 | 28.4 (25-34) | 22 | 24.7 |
| Minutes | 118 | 30.8 (23-50) | 31 | 22.9 |
| Copy for a product page | 79 | 31.8 (28-35) | 19 | 24.3 |
| A scene of a light novel | 65 | 33.0 (31-36) | 15 | 25.6 |
| A short story | 153 | 35.2 (31-40) | 28 | 28.9 |
| A university report | 231 | 40.1 (33-46) | 46 | 32.4 |
| An essay | 204 | 44.7 (40-54) | 50 | 34.2 |
| A three-minute speech | 186 | 48.0 (36-70) | 56 | 34.0 |

Of 2,027 読点 the table takes out 423. The business requests land between 18
and 26 to 1,000 characters, inside the business set's range. The essay, the
speech and the report stay above it. What they hold beyond the business
documents, to 1,000 characters after the script: 読点 after …ても, …でも and
…よりも (2.9 and 2.4 in the essay and the speech against 0.3), after a
conditional と or ば (3.1 and 4.9 against 0.3), after an opening word (3.3
and 3.4 against 2.1) and after a noun of time (先月、 ある朝、: 2.9 and 3.1
against 1.7). All of these close a clause or open a sentence, and section 5
keeps them.

In the stories, the copy and the speech the table also takes out 読点 set
for a pause: 「店主が、湯気の立つカップを静かに置いた。」, 「朝の一杯を、最後
まで温かく。」, 「やったことは、それだけです。」. The table does not know a
pause from a habit.

### 2.4 読点 to a sentence

Counted on 2026-12-19 with `touten.py`'s own reading of sentences, after the
table of section 3 had taken its 読点 out. A sentence of over 300 characters
was left out as a remnant of the text extraction. The cells give the sentences
that hold 4 読点 or more, over all the sentences of that length.

| Set | Under 30 characters | 30-59 | 60-89 | 90 or more |
| --- | --- | --- | --- | --- |
| Reports, 5 excerpts of reports that consulting firms delivered to public bodies | 0 of 34 | 3 of 56 | 2 of 26 | 16 of 38 |
| Technical documents, 3 files of js-primer and VOICEVOX ENGINE | 0 of 60 | 0 of 93 | 0 of 15 | 0 of 4 |
| Ministries, 18 reports | 0 of 1,203 | 31 of 4,851 | 645 of 5,577 | 3,633 of 7,068 |
| Drafts, 15 replies Claude wrote in one session | 0 of 38 | 2 of 170 | 9 of 57 | 0 of 1 |

Under 90 characters the reports and the technical documents hold 4 読点 or
more in 5 of 284 sentences, and the drafts in 11 of 265. The technical-writing
preset of textlint allows 3 読点 to a sentence. `touten.py` lists a sentence
of 4 or more as heavy and takes nothing out of it: the table has no row for
these 読点, and the sentence goes back to the writer. At 90 characters or more
the reports hold 4 or more in 16 of 38 sentences and the ministries' reports
in half of theirs, so in a report a long sentence on the list may stay.

## 3. The table

| Kind | Comes out when | Ground |
| --- | --- | --- |
| `case` | the 読点 is right after を, が, から, と, に or へ that follows a noun, unless 25 characters or more stand before it and 20 or more after | 36 of 2,737 in the business set, 59 of 1,470 in the drafts (2.2) |
| `topic` | the 読点 is right after a topic's は or a noun's も, and under 12 characters follow; or under 25 follow and the topic holds under 16 | 23 of 109 and 42 of 90 for は, 1 of 67 for も (2.2); 〔石黒〕, 〔岩崎・井伊2024〕 |
| `scene` | the 読点 is right after では, には, からは, については and their kin, and under 16 characters follow | 12 of 34 (2.2) |
| `conj` | the 読点 is right after 及び, 並びに, 又は, 若しくは, かつ, あるいは or ないし, and the word does not open the sentence | 30 of 1,135 in BCCWJ 〔岩崎2018〕; 1 of 87 in the business set |

Three of these rows rest on a clear majority. The second half of the `topic`
row does not: with 12 to 24 characters to follow and a short topic the
business set is split, 47 % with a 読点 and 53 % without, and the press
releases alone hold one in 62 %. The row is set on the side of the blog
posts, which hold one in 12 %. Before 1.16.0 went out the table was narrower,
`case` under 60 characters of sentence and `topic` under 12 characters to
follow, and took out 74 of the drafts' 951 読点 where this one takes 180.

Inside one sentence the `case` and `conj` 読点 go first and the `topic` and
`scene` are judged after, by the distance to the 読点 that are left: in
「一つは、絵文字を含む顧客メモが、変換の途中で壊れていたことです。」 the
second 読点 goes and the first then has 26 characters after it and stays.
This follows 〔伊藤2010〕: the larger break keeps its mark.

A `case` 読点 stays in these cases:

- に closes an adverb, a date or a clause: the noun before it can stand as an
  adverb or takes a counter (ために、 最後に、 2020年に、), is a 形状詞 or a
  numeral (同様に、 第一に、), or follows を (…を対象に、);
- から gives a ground (…ことから、 …の観点から、);
- と follows a closing bracket (「…」と、): the 読点 closes a quotation.

The script reads no dependency, and a 読点 after が or を goes also where
the noun belongs to a later verb: 「窓の外を、合羽を着た配達員の自転車が
通りすぎた。」 and 「丸一日以上の時間が、トレーを色分けしただけで、生まれた
計算です。」 both lose it. The sentences read without it. Where the same
particle comes again before the next 読点, or the next 読点 closes a clause
of condition, cause or means, the business writers put a 読点 in 10 of 534
places and leave it out in the rest, so the table makes no exception for
them.

Of the others, 場合は、 ときは、 場合には、 and …するには、 close a condition
and are not counted as a topic or a scene, and とは、 opens a definition.

A deletion of any kind is dropped when:

- two places of the same kind and word hold a 読点 in the sentence
  (「東京は、晴れ、大阪は、雨です。」): the pair is set side by side on
  purpose;
- the morphological analysis cuts the words differently once the 読点 is
  gone (「この先、生きのこる」 becomes 先生);
- a kanji would stand right before and right after the gap. After a
  conjunction in BCCWJ, 107 of the 116 places between two kanji hold a 読点
  〔岩崎2018〕.

The script then checks that the text without its 読点 is the same before and
after. It never inserts a 読点: where one is missing turns on the structure
of the sentence, which a tokenizer does not give. Each deletion is listed,
so that any of them can be put back.

## 4. What the script does to the sets

| Set | 読点 | Taken out | By kind | 読点 to 1,000 characters, median document |
| --- | --- | --- | --- | --- |
| Business | 1,928 | 108 (5.6 %) | topic 65, case 31, scene 11, conj 1 | 26.7 > 25.0 |
| Press releases | 1,412 | 94 (6.7 %) | | 27.9 > 26.3 |
| Blog posts | 345 | 5 (1.4 %) | | 21.3 > 20.8 |
| Alerts | 171 | 9 (5.3 %) | | 25.2 > 23.0 |
| Drafts | 951 | 180 (18.9 %) | topic 109, case 58, scene 13 | 31.1 > 25.9 |
| Fourteen kinds (2.3) | 2,027 | 423 (20.9 %) | topic 234, case 159, scene 30 | 31.3 > 25.1 |
| Ministries | 4,918 | 528 (10.7 %) | topic 283, case 126, scene 117, conj 2 | 35.3 > 32.2 |

Over the 151 documents no deletion changed a character other than a 読点,
and a second run took out nothing. The 108 of the business set are the cost
of the table. 65 are after a topic, most of them in press releases:
「当社は、2020年度に…」, 「…の詳細は、こちらをご覧ください。」.

After the script the drafts hold 0.88 読点 a sentence at 30 to 39
characters, down from 1.13, where the business documents hold 0.90; at 40 to
49 characters 1.31 against 1.11, and at 50 to 59, 1.56 against 1.47. 33 of
their 171 sentences of 30 to 39 characters hold no 読点, up from 10, against
25 of 93 in the business set.

## 5. What stays, and why

| Place | Why it stays |
| --- | --- |
| After a 接続助詞 or a 連用中止 (…が、 …し、 …ので、 …と、 …ば、 …て、) | 石黒's first layer. After て the drafts put a 読点 in 34 of 408 places and the business set in 132 of 994 |
| Between the items of a list, and after a noun of time or condition (先月、 …の場合、) | the 読点 is the list, or closes a clause |
| After a word that opens the sentence | 79 % in the business set and 80 % in the drafts |
| After では, には, については with 16 characters or more to follow | 54 % in the business set |
| After で | the classifier mixes the case particle with the copula and with うえで and ことで |
| After a case particle with 25 characters or more before and 20 or more after | 21 of 124 in the business set, where the other places hold 1.3 % |
| After a topic with 25 characters or more to follow, or 12 or more after a topic of 16 or more | 70 % in the business set |
| Inside code, a table, a heading, a quotation, 「」, 『』 or a parenthesis | the 読点 is someone else's or part of a notation |

`official` and `academic` texts are not run through the script. The
ministries' own documents hold a 読点 in more of these places than the
business set does, and the manuals of 公用文 ask for some of them.

## 6. Sources

- 〔石黒〕 石黒圭. 公募ガイド インタビュー 「句読点に「正しいルール」はない」. https://koubo.jp/article/60919
- 〔岩崎・井伊2024〕 岩崎拓也・井伊菜穂子. 「人文系論文における係助詞「は」直後の読点使用の傾向と指導指針」, 専門日本語教育研究 26, 2024. https://www.jstage.jst.go.jp/article/jtje/26/0/26_27/_article/-char/ja
- 〔岩崎2018〕 岩崎拓也. 「読点が接続詞の直後に打たれる要因 ―Elastic Netを使用したモデル構築と評価―」, 計量国語学 31(6), 426-442, 2018. https://www.jstage.jst.go.jp/article/mathling/31/6/31_426/_article/-char/ja
- 〔伊藤2010〕 伊藤俊一. 「打点方略が読点配置の適切性に及ぼす影響」, 言語処理学会第16回年次大会 PA1-36, 2010. https://anlp.jp/proceedings/annual_meeting/2010/pdf_dir/PA1-36.pdf
- 〔伊藤2012〕 伊藤俊一. 「不適切な読点配置の自動検出とその推敲支援への応用」, 言語処理学会第18回年次大会 P1-22, 2012. https://www.anlp.jp/proceedings/annual_meeting/2012/pdf_dir/P1-22.pdf
- 〔大西〕 大西夢. 「AI生成文からみた「自然な日本語」についての研究」, 広島大学文学部 令和7年度卒業論文. https://home.hiroshima-u.ac.jp/jshira/papers/ (an undergraduate thesis on a small sample; the file is the one whose name is the thesis title)
- 〔Zaitsu2023〕 Wataru Zaitsu and Mingzhe Jin. "Distinguishing ChatGPT(-3.5, -4)-generated and human-written papers through Japanese stylometric analysis", *PLOS ONE* 18(8): e0288453, 2023. https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0288453
- 〔Zaitsu2024〕 Wataru Zaitsu et al. *PLOS ONE* 19(3): e0299031, 2024. https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0299031

The documents of sections 2.1 to 2.3 are those listed in `flow-japanese.md`
section 5, and the table of 2.4 names its own. Their text stays out of this
repository, as do the drafts.

Not read: 村田・大野・松原 (2010), whose figures come through 〔伊藤2012〕, and
言語処理学会第32回年次大会 P3-13 on the 読点 of web novels written by LLMs,
whose PDF gave no Japanese text on extraction.
