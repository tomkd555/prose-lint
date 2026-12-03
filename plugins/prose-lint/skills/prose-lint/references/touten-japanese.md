# Where a business document puts its 読点

The material `scripts/touten.py` was set on. The script takes 読点 out of a
Japanese text by a fixed table, and every row of the table rests on a count
in this file. Section 1 gives what the literature says about where writers
put a 読点. Section 2 gives the counts taken for 1.16.0 on business
documents, on documents of ministries and on drafts Claude wrote. Section 3
is the table with the ground for each row, section 4 what the script does to
the three sets, section 5 what it leaves alone and why, and section 6 the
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
places that hold a 読点 over all the places of the kind.

| Place | Business | Drafts | Ministries |
| --- | --- | --- | --- |
| After を, が, から or と that follows a noun, sentence under 60 characters | 2 of 602 (0.3 %) | 48 of 915 (5.2 %) | 32 of 944 (3.4 %) |
| を | 0 of 358 | 16 of 428 | 2 of 420 |
| が | 2 of 157 | 13 of 318 | 15 of 344 |
| から | 0 of 27 | 12 of 83 | 14 of 50 |
| と | 0 of 60 | 7 of 86 | 1 of 130 |
| The same four, sentence of 60 characters or more | 57 of 1,858 (3.1 %) | 8 of 297 (2.7 %) | 151 of 3,610 (4.2 %) |
| After に that follows a noun, under 60 | 14 of 165 (8.5 %) | 17 of 337 (5.0 %) | 36 of 273 (13.2 %) |
| After で that follows a noun, under 60 | 11 of 102 (10.8 %) | 29 of 177 (16.4 %) | 28 of 124 (22.6 %) |
| After a topic's は, under 6 characters to the next 読点 or the end | 6 of 35 (17 %) | 4 of 36 (11 %) | 27 of 76 (36 %) |
| 6 to 11 characters | 17 of 70 (24 %) | 24 of 114 (21 %) | 88 of 245 (36 %) |
| 12 to 15 | 27 of 51 (53 %) | 30 of 76 (39 %) | 86 of 153 (56 %) |
| 16 to 24 | 47 of 83 (57 %) | 60 of 104 (58 %) | 179 of 278 (64 %) |
| 25 or more | 138 of 196 (70 %) | 46 of 54 (85 %) | 178 of 227 (78 %) |
| After では, には, については and their kin | 99 of 184 (54 %) | 72 of 129 (56 %) | 459 of 649 (71 %) |
| After a word that opens the sentence (また, そのため, 現在) | 154 of 196 (79 %) | 56 of 70 (80 %) | 511 of 547 (93 %) |
| After 及び, 並びに, 又は, 若しくは, かつ, あるいは, ないし inside a sentence | 1 of 87 | none in the drafts | 2 of 157 |

What the counts show:

- **The drafts part a noun and its case particle from what follows, in short
  sentences, and the business documents do not.** 「商品検索APIの応答時間が、
  夕方のピーク帯に悪化しています。」 and 「日配品の発注締めを、現在の11時から
  13時へ繰り下げます。」 are the drafts'. In the business set a 読点 after を,
  が, から or と comes in long sentences: all 22 after を are in sentences of
  60 characters or more.
- **After a topic the business writers go by what follows.** Under 12
  characters to the next 読点 or the end of the sentence, 23 of 105 topics
  hold one (22 %); at 25 characters or more, 138 of 196. This is 石黒's
  "for its length", measured on the far side. The drafts follow the same
  slope, and under 12 characters their share (28 of 150, 19 %) is the
  business set's.
- **After an opening word and after では or には the drafts match the
  business documents.** The ministries put a 読点 there far more often, as
  〔岩崎2018〕 found for 白書.
- **After に and で the classifier cannot tell the cases apart.** sudachi
  tags the copula's で (「約40万行で、」) and the で of うえで and ことで as the
  case particle, and に takes in ために and をもとに. Business writers put a
  読点 after these about one time in ten.

## 3. The table

| Kind | Comes out when | Ground |
| --- | --- | --- |
| `case` | the 読点 is right after を, が, から or と that follows a noun, and the sentence holds under 60 characters without its spaces and 読点 | 2 of 602 in the business set, 48 of 915 in the drafts (2.2) |
| `topic` | the 読点 is right after a topic's は, and under 12 characters follow before the next 読点 or the end of the sentence | 23 of 105 in the business set (2.2); 〔石黒〕, 〔岩崎・井伊2024〕 |
| `conj` | the 読点 is right after 及び, 並びに, 又は, 若しくは, かつ, あるいは or ないし, and the word does not open the sentence | 30 of 1,135 in BCCWJ 〔岩崎2018〕; 1 of 87 in the business set |

Inside one sentence the `case` and `conj` 読点 go first and the `topic` is
judged after, by the distance to the 読点 that are left: in
「一つは、絵文字を含む顧客メモが、変換の途中で壊れていたことです。」 the
second 読点 goes and the first then has 26 characters after it and stays.
This follows 〔伊藤2010〕: the larger break keeps its mark.

A deletion is dropped when any of these holds:

- two places of the same kind and word hold a 読点 in the sentence
  (「東京は、晴れ、大阪は、雨です。」): the pair is set side by side on
  purpose;
- the と follows a closing bracket (「…」と、): the 読点 closes a quotation;
- the morphological analysis cuts the words differently once the 読点 is
  gone (「この先、生きのこる」 becomes 先生);
- a kanji would stand right before and right after the gap. After a
  conjunction in BCCWJ, 107 of the 116 places between two kanji hold a 読点
  〔岩崎2018〕.

The script then checks that the text without its 読点 is the same before and
after. It never inserts a 読点: where one is missing turns on the structure
of the sentence, which a tokenizer does not give.

## 4. What the script does to the three sets

| Set | 読点 | Taken out | By kind | 読点 to 1,000 characters, median document |
| --- | --- | --- | --- | --- |
| Business | 1,928 | 25 (1.3 %) | topic 22, case 2, conj 1 | 26.7 > 25.7 |
| Drafts | 951 | 74 (7.8 %) | case 48, topic 26 | 31.1 > 29.7 |
| Ministries | 4,918 | 137 (2.8 %) | topic 105, case 30, conj 2 | 35.3 > 34.9 |

Over the 95 documents no deletion changed a character other than a 読点, and
a second run took out nothing. The 25 of the business set are the cost of the
table: 22 are a topic before a short close, such as 「…の詳細は、こちらをご覧
ください。」 in a press release.

The script closes part of the gap of 2.1 and no more. After it the drafts
hold 1.04 読点 a sentence at 30 to 39 characters, down from 1.13, where the
business documents hold 0.90. The rest lies where the share by place is the
same in both sets (section 5), so it comes from how the drafts build their
sentences, which is the flow layer's ground.

## 5. What stays, and why

| Place | Why it stays |
| --- | --- |
| After a 接続助詞 or a 連用中止 (…が、 …し、 …ので、 …て、) | 石黒's first layer; the drafts' share after て is 28 % and the business set's 33 % |
| Between the items of a list | the 読点 is the list |
| After a word that opens the sentence | 79 % in the business set and 80 % in the drafts |
| After では, には, については | 54 % and 56 % |
| After に and で | the classifier mixes the case particle with the copula and with ために, うえで and ことで |
| After を, が, から, と in a sentence of 60 characters or more | 3.1 % in the business set and 2.7 % in the drafts |
| After a topic with 12 characters or more to follow | the share rises with the distance in every set |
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

The documents of section 2 are those listed in `flow-japanese.md` section 5;
their text stays out of this repository, as do the drafts.

Not read: 村田・大野・松原 (2010), whose figures come through 〔伊藤2012〕, and
言語処理学会第32回年次大会 P3-13 on the 読点 of web novels written by LLMs,
whose PDF gave no Japanese text on extraction.
