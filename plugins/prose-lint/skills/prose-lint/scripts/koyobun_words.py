"""koyobun_words.py - the word lists and hint texts koyobun.py's checks read."""

import re

# について, に対して, として and their kin: a 格助詞, a verb and て to the
# tokeniser, one particle to the reader, so they join no clauses.
COMPOUND_PARTICLES = {
    ("に", "つく"),
    ("に", "対する"),
    ("に", "関する"),
    ("に", "よる"),
    ("に", "おく"),
    ("に", "とる"),
    ("と", "する"),
}
# The guideline's examples are 模する, 擬する, 賭する and 滅する. These three work
# as particles, so this script exempts them.
KANJI_SURU_ALLOW = {"関する", "対する", "際する"}
KANJI_SURU_RE = re.compile(r"^[一-鿿々]する$")
NEGATORS = {"ない", "ぬ", "ん"}
HINTS = {
    "passive": "受身。動作主を主語にして能動で書けるなら書き換える",
    "clause_chain": "接続助詞・中止法が {n} 箇所。文を分ける",
    "comma_chain": "読点で節を {n} 回つないだ文。節ごとに文を分けるか、箇条書きにする",
    "kanji_suru": "漢字１字＋する。二字の熟語か訓読みの動詞で書く",
    "nominal_ending": "本文の体言止め。述語で終える",
    "etc": "「等」「など」。前に代表的・典型的なものを挙げる",
    "ga_conjunction": "接続助詞「が」。逆接でなければ文を切るか、「ので」「ため」で続ける",
    "sasete_itadaku": "「させていただく」。相手の許可を得る場面でなければ「します」「いたします」で書く",
    "negated_predicate": "文末の述語が否定。何であるかを書く（動詞を単に打ち消した文は残る）",
    "tte": "助詞「って」。話し言葉の形。主題なら「は」「とは」、引用なら「と」「という」で書く",
    "tara": "仮定の「たら」。話し言葉の形。「と」「ば」「場合」で書く",
    "table_deixis": "表の見出しが「{word}」で始まる。指す語を見出しに書き、見出しだけで列の値が分かるようにする",
    "table_particle": "表の見出しが助詞「{word}」で終わり、セルへ続く。列の値を表す名詞で終える",
    "title_symbol": "タイトルが記号と英数字だけ。何を示すかを言葉で書く",
    "title_lines": "タイトルが {n} 行。主題と要点を 2 行以内にまとめ、残りは本文に書く",
    "title_only": "タイトルだけのスライドの文に、役割を表す語（課題、まとめ、結論など）がない。役割を書くか、文を本文に移して要点をタイトルにする",
}
# Words that point at text outside a table header. The 同 words are listed one
# by one, since 同義語 and 同順位 name no earlier item; 同 as a word of its own
# (「同」「同 減少」「同、2022年」) is matched in _header_findings.
REFERRING = {
    "この",
    "その",
    "あの",
    "これ",
    "それ",
    "あれ",
    "ここ",
    "そこ",
    "あそこ",
    "こちら",
    "そちら",
    "あちら",
    "当該",
    "上記",
    "下記",
    "前記",
    "後記",
    "上述",
    "前述",
    "後述",
    "左記",
    "右記",
    "前者",
    "後者",
    "その後",
    "同上",
    "同左",
    "同右",
    "同前",
    "同社",
    "同氏",
    "同年",
    "同月",
    "同日",
    "同所",
    "同表",
    "同図",
    "同欄",
}
ROLE_WORDS = {"課題", "例題", "問題", "目標", "まとめ", "要点", "目次", "結論"}


def finding(line: int, check: str, excerpt: str, **fmt) -> dict:
    return {
        "line": line,
        "check": check,
        "excerpt": excerpt,
        "hint": HINTS[check].format(**fmt),
    }
