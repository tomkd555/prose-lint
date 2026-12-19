# Remnants register

What an AI draft leaves in a proposal, a report or a slide deck, as regex rows:
a placeholder with no value in it, a sentence written to the person who asked
for the draft, a note that a figure is provisional, a bullet that opens with a
bold label, and an offer of more work. `scripts/register.py --remnants` reads
the tables below. prose-lint runs it on the `slides` style and on a `business`
document it reads as a proposal or a report. The bracket at the end of each
`Why` is the row's id.

The `## ` heading above a row names its group, and `register.py` prints it
with each hit.

- Rewrite: the sentence leaves the deliverable. Delete it, or rewrite it where
  part of it belongs to the document.
- Confirm: the text stays as it is, and the place goes under 確認事項 in the
  report. A placeholder takes a value only where the source material the
  author handed over states it.
- Read in context: forms a proposal or a specification also uses. Rule each by
  the sentence and the list around it.

## How the rows were measured

Each row was counted in five sets of documents. The first four are the 75
human documents.

- `decks`: 34 slide deliverables that consulting firms and think tanks
  delivered to public bodies, 1.92 million characters.
- `reports`: 22 research reports by the same kind of author, 2.05 million
  characters.
- `ir`: 8 earnings presentations and mid-term plans of listed companies, 0.16
  million characters.
- `gov`: 5 slide decks and 6 reports of ministries, 0.42 million characters.
- `drafts`: 30 proposals, reports and slide decks that Claude Code 2.1.353
  wrote on sonnet, opus and haiku from 10 plain instructions, with no rule
  file, hook or plugin loaded, 0.08 million characters.

`register.py` gave these counts with the rows below: the documents a row
matched out of the set, and the hits in brackets.

```text
Row   Group            decks      reports    ir        gov        drafts
N02a  Rewrite          0/34       0/22       0/8       0/11       25/30 (40)
N01   Confirm          4/34 (7)   1/22 (5)   1/8 (3)   2/11 (3)   22/30 (488)
N02b  Confirm          0/34       0/22       0/8       0/11       19/30 (39)
N25   Read in context  -          -          -         -          23/30 (233)
N26   Read in context  0/34       0/22       0/8       0/11       9/30 (9)
```

The hits of N01 in the human documents are quoted form wordings, sample
entries, chart legends, question labels and a list mark that stands before a
name.

Two limits apply to every figure here.

- The drafts come from three Claude models. A count in the draft column says
  what these three models wrote, and another model can leave other remnants.
- The human documents are mostly reports and slides in 常体. A wording that
  only です・ます text carries cannot be judged from its count in them.

The human documents are text extracted from PDF files, which holds no bold
markup. The row on bold labels was therefore counted in 103 Markdown documents
people wrote (js-primer and VOICEVOX ENGINE): it matched 4 lines of 1 document.

Copy this file to `~/.prose-lint/remnants.md`, or point
`PROSE_LINT_REMNANTS_REGISTER` at your own. The rules for a good row are those
of `vocabulary.sample.md`.

## Rewrite

| Pattern | Instead | Why |
| --- | --- | --- |
| いただけ(?:れば\|ると)[^。\n]{0,40}(?:書き直し\|書き換え\|書き上げ\|具体化\|仕上げ\|完成\|絞り込\|埋め\|修正でき\|調整でき\|調整し\|作成でき\|作成し\|読み込め)\|この(?:環境\|セッション)では\|ファイルを(?:直接)?(?:作成\|生成\|書き出\|読み書き)[^。\n]{0,14}(?:できない\|できません\|手段がない) | 成果物から削る。 | 下書きの作成者が依頼者に宛てた文である。依頼者に情報を求めて改稿を申し出る文と、ツールの環境を説明する文がある。提案する業務の中で顧客に依頼する文は残す。〔N02a〕 |

## Confirm

| Pattern | Instead | Why |
| --- | --- | --- |
| [〇○◯]{1,3}(?:[%％]\|円\|億\|万\|人\|名\|件\|店舗\|か月\|割\|時間\|点\|社)\|【[ 　]+】\|〔[ 　]+〕(?!内)\|［[ 　]+］\|(?<!^[ \t]*[-*+][ \t])\[[ 　]+\](?![(（内])\|【[^】\n]{0,14}[〇○◯][^】\n]{0,6}】\|【[^】\n：:]{0,12}(?:名\|年月日)】\|【要(?:確認\|記入\|入力)】\|(?<![!\]\p{Han}\p{Hiragana}\p{Katakana}\w])\[[^\]\n：:\|]{0,8}(?:名\|金額\|日付\|番号\|数)\](?![(\[:：]) | 元の資料にある数値と名称を入れる。資料にない値は推測で埋めず、プレースホルダーを残して確認事項に挙げる。 | 値が入っていない箇所である。空欄の記法を説明する文と、空欄への記入を求める文も、値が入るまで本文に残す。様式の文言や画面の見本を引用した箇所は残す。〔N01〕 |
| 私の(?:知識\|仮定\|既存知識)\|私が置いた\|仮置き(?:です\|の\|にして\|と\|して)\|仮の(?:値\|数値\|例\|目安\|内容)\|プレースホルダー?\|(?:差し替え\|置き換え)て(?:ください\|ご利用\|使って\|お使い)\|要(?:記入\|入力)箇所 | 注記は本文に残し、該当する数値を確認事項に挙げる。 | 数値が仮の値であることを断る注記か、数値の差し替えを求める文である。注記を削ると、仮の数値が確定した値として成果物に残る。〔N02b〕 |

## Read in context

| Pattern | Instead | Why |
| --- | --- | --- |
| ^\s*(?:[-*・]\|\d+\.)\s*\*\*[^*\n]{1,24}(?:[:：]\*\*\|\*\*\s*[:：]) | ラベルを外して文で書くか、表にする。 | 太字のラベル（`**見出し**：`）で始まる箇条書きである。「国内食品：」のように太字を使わない項目ラベルは残す。仕様の項目やパラメーターを並べた一覧も残す。〔N25〕 |
| ご希望(?:があれば\|でしたら)\|ご要望があれば\|必要(?:であれば\|でしたら)[^。\n]{0,40}(?:できます\|書けます)\|も(?:作成\|対応\|出力)できます\|(?:への変換\|の作成)も可能です | 提案に含める作業は本文に書き、含めない申し出は削る。 | 追加の作業や別の形式を申し出る文である。提案の一部として書いた申し出は残す。〔N26〕 |
