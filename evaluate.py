"""Run the same FAQ cases with and without the verification agent."""

import argparse
import json
import os
import re
from collections import defaultdict
from datetime import datetime, timezone
from statistics import mean

from rag import ROOT, build_workflow, run_question


def normalized(text: str) -> str:
    return re.sub(r"[^가-힣a-z0-9]", "", text.lower())


def passed(case: dict, result: dict) -> bool:
    if case["source_id"] is None:
        return result["status"] == "abstained"
    answer = normalized(result["answer"])
    return (
        result["status"] == "answered"
        and case["source_id"] in {source["id"] for source in result["sources"]}
        and all(any(normalized(choice) in answer for choice in group) for group in case["expected"])
    )


def comparison(rows: dict) -> list[str]:
    lines = [
        "| 설정 | 정답률 | 근거 없는 질문 보류율 | 답할 수 있는 질문 보류 | 평균 응답 시간(ms) | 실행 오류 |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for label, cases in rows.items():
        unknown = [result for case, result, _ in cases if case["source_id"] is None]
        correct = sum(success for _, _, success in cases)
        abstained = sum(result["status"] == "abstained" for result in unknown)
        over_abstained = sum(case["source_id"] is not None and result["status"] == "abstained"
                             for case, result, _ in cases)
        errors = sum(result["status"] == "error" for _, result, _ in cases)
        latency = mean(result["elapsed_ms"] for _, result, _ in cases)
        lines.append(f"| {label} | {correct}/{len(cases)} ({correct / len(cases):.0%}) | "
                     f"{abstained}/{len(unknown)} ({abstained / len(unknown):.0%}) | "
                     f"{over_abstained} | {latency:.2f} | {errors} |")
    return lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Use OpenAI instead of the offline sample.")
    args = parser.parse_args()
    if args.live and not os.getenv("OPENAI_API_KEY"):
        parser.error("--live requires OPENAI_API_KEY.")
    mode = "openai" if args.live else "demo"
    workflow = build_workflow(mode)
    cases = json.loads((ROOT / "eval_cases.json").read_text(encoding="utf-8"))
    rows = defaultdict(list)
    for verify, name in [(False, "검증 끔"), (True, "검증 켬")]:
        for case in cases:
            result = run_question(workflow, case["question"], verify=verify)
            rows[name].append((case, result, passed(case, result)))
    now = datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    table = comparison(rows)
    report = [
        "# FAQ 챗봇 평가", "", f"실행 시각 {now} · 모델 {workflow[1]}", "",
        *table, "", "## 질문별 실행 기록", "",
        "| 질문 ID | 설정 | 처리 결과 | 채점 | 실행 ID |",
        "|---|---|---|---|---|",
    ]
    for label, entries in rows.items():
        for case, result, success in entries:
            status = {"answered": "답변", "abstained": "보류", "error": "오류"}[result["status"]]
            report.append(f"| {case['id']} | {label} | {status} | {'통과' if success else '실패'} | "
                          f"`{result['run_id']}` |")
    destination = ROOT / "results" / f"eval-{mode}.md"
    destination.write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(table))
    print(f"Report: {destination}")
    return int(any(result["status"] == "error" for entries in rows.values() for _, result, _ in entries))


if __name__ == "__main__":
    raise SystemExit(main())
