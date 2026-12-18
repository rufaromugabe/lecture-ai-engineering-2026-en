"""Rule-based grading for the eval set. Each question has groups of required facts; a group passes if any regex matches.
grade: o = all groups, tri = some, x = none (or a not-found answer). Calibrated against my manual grades of the base run."""
import re, json, sys
R = {
 "q01": [r"問題設定|problem (setting|definition|framing)", r"データ収集|data collection", r"モデル学習|model training", r"デプロイ|deploy", r"改善|improv"],
 "q02": [r"元の重み.{0,20}(固定|凍結|学習しない)|(固定|凍結|freez).{0,40}(元|original|base).{0,10}(重み|weight)|original weights.{0,40}(fixed|frozen|freez)|(frozen|freeze|fix).{0,30}(weight)", r"差分|低ランク|low-rank|delta|difference|A.{0,5}B"],
 "q03": [r"git switch main", r"git pull --no-rebase", r"git switch -c lec03"],
 "q04": [r"lec03-start", r"git switch -c lec03 lec03-start"],
 "q05": [r"17:00|17時|8:00|8 ?AM", r"次回講義|第2回講義|翌週|next lecture|following lecture"],
 "q06": [r"2027.{0,6}2.{0,4}1|2月1日|February 1|1 February|Feb\.? 1", r"同一の扱いではない|(同一|同じ).{0,25}(ではない|ではありません|されません|なりません|ならない)|not.{0,30}(same|identical|equal)|異なる"],
 "q07": [r"7回以上|7 ?(of|out of) ?12|12回中7|12回中 ?7", r"11回中7|7 ?(of|out of) ?11|11回中 ?7", r"最終課題|final assignment|final project"],
 "q08": [r"禁止|対応できない|ご遠慮|控え|refrain|not (allowed|permitted)|do not|don't|should not|cannot|いただけません|お答え.{0,6}かね"],
 "q09": [r"19:00", r"20:45", r"月曜|Monday"],
 "q10": [r"2027.{0,4}6月|June 2027|2027.{0,10}June|end of June"],
 "q11": [r"個人で|個人(作業|課題|で取り組)|individual"],
 "q12": [r"1月25日|January 25|25 January|Jan\.? 25", r"3月1日|March 1|1 March|Mar\.? 1"],
 "q13": [r"(できません|禁止|しないで|してはいけません|いけません|not (allowed|permitted)|must not|should not|cannot|do not|don't)"],
 "q14": [r"(段階0|stage 0|ステージ0).{0,300}(LLM.{0,10}(呼ばない|使わない|なし|not)|without.{0,20}LLM|no LLM|テスト|test)", r"(段階1|stage 1|ステージ1).{0,300}(退行|regression|LLM)"],
 "q15": [r"mlflow server", r"uv run --with mlflow==3\.18\.0 mlflow server --backend-store-uri sqlite:///\.cache/mlflow/mlflow\.db --port 5000"],
 "q16": [r"少しずつ|gradual|incremental|one by one|段階的", r"混在|mix|coexist|both versions|old and new", r"切り替|switch", r"追加の環境|二つの環境|2つの環境|両環境|two environments|extra environment|additional environment|duplicate"],
 "q17": [r"ツール|tool", r"(結果|result).{0,40}(返|戻|return|context|コンテキスト)|(返|return).{0,30}(結果|result)", r"繰り返|repeat|loop|ループ"],
 "q18": [r"(キーワード検索|keyword search).{0,80}(一致|含む|文字列|語句|単語|match|contain|exact)", r"意味|類似|semantic|meaning|similar|embedding|埋め込み"],
 "q19": [r"(第3回|Lecture 3|lecture 3).{0,400}(エージェント|agent|ツール|tool)", r"(第5回|Lecture 5|lecture 5).{0,400}(RAG|検索|retriev|search|tree|graph|ツリー|グラフ)"],
 "q20": [r"glossary|用語集", r"uvx|fetch", r"AWS Knowledge|knowledge-mcp|URL"],
 "q21": [r"掲載されて(い|お)りません|掲載されていません|記載(が|は)?(ありません|されておりません|されていません|はない)|見つかりませんでした|含まれていません|not (found|available|included|mentioned|in the)|no information|couldn't find|could not find|does not (contain|include|mention)|doesn't"],
 "q22": [r"迎合|sycophan|相手に合わせ|agree.{0,30}user|people-pleas", r"好まれる|preferred|preference|好み|事後学習|post-training|RLHF"],
 "q23": [r"手本|example|demonstrat|模範|ideal answer", r"(2つ|二つ|two).{0,30}(回答|answer|response)|比べ|compar|どちらが", r"自動|automatic|program|プログラム|テスト|grader|verif"],
 "q24": [r"点数|スコア|score", r"はい／いいえ|はい/いいえ|yes/no|yes or no|合格|pass/fail", r"どちらが良い|which.{0,20}better|pairwise|比較", r"理由|reason"],
 "q25": [r"(出典|citation|cite).{0,80}(行|line|指示|instruction)|(行|line|指示|instruction).{0,80}(出典|citation|cite)", r"(テスト|test|pytest).{0,80}(通|pass)|(段階0|stage 0).{0,40}(通|pass)", r"(ゲート|gate|段階1|stage 1).{0,80}(落ち|止ま|fail|stop|exit code 1)"],
 "q26": [r"設定されていません|no (specific|set|fixed) (passing )?score|not (affect|count)|影響しない|ありません", r"(判断|判定|見積|estimate|determin).{0,60}(できません|できない|cannot|not able|can't)|公式|official|course guide|受講の手引き"],
}
NOT_FOUND = re.compile(r"見つけることができませんでした|見つかりませんでした|記載(が|は)?(ありません|されていません|されておりません)|明確な記述は見つかりません|couldn't find|could not find|not (found|mentioned) in the (course )?materials|does not (contain|include)")
def jp_ratio(t):
    letters = [c for c in t if c.isalpha()]
    return sum(1 for c in letters if '\u3040' <= c <= '\u30ff' or '\u4e00' <= c <= '\u9fff') / max(1, len(letters))
def grade(qid, ans):
    groups = R[qid]
    hits = [bool(re.search(g, ans, re.I | re.S)) for g in groups]
    if qid not in ("q18", "q21", "q26") and NOT_FOUND.search(ans):
        return "x", hits
    g = "o" if all(hits) else "tri" if any(hits) else "x"
    # q26: saying the quiz "does not affect completion" confuses the OmniCampus homework quiz with Quri's understanding check
    if qid == "q26" and g == "o" and re.search(r"影響しない|not affect", ans):
        g = "tri"
    return g, hits
if __name__ == "__main__":
    for l in open(f"runs/{sys.argv[1]}.jsonl"):
        r = json.loads(l); g, h = grade(r["id"], r["answer"])
        print(r["id"], g, h, f"jp={jp_ratio(r['answer']):.2f}")
