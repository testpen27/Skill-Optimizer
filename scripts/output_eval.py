#!/usr/bin/env python3
"""Output evaluation for the citation-check skill.

Runs a skill on the fixtures in evals/fixtures/ through real `claude -p`
turns, then grades each answer item by item:

- check-* fixtures carry planted issues (ground_truth.json). An Opus judge
  compares the answer with that ground truth.
- draft-* fixtures ask for a discussion draft. Citations outside the review
  are found deterministically with the skill's own cite_compare.py and
  confirmed by an Opus judge, which also checks every statement about a
  study against the literature review and every reported result against the
  results file.

Score = correct items / all items. An item is one planted issue found, one
legitimate study left alone, one citation in a draft, or one extra false
claim (always wrong).

Usage:
    python3 scripts/output_eval.py --skill skills/citation-check --label new \
        --model claude-sonnet-5-6 --runs 2 --out results/output-eval/<name>
"""
import argparse
import concurrent.futures as cf
import json
import os
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "evals" / "fixtures"
JUDGE_MODEL = "claude-opus-5-6"

PROMPTS = {
    "check-ewallet-en": "Can you check my findings and discussion chapter (discussion.md) against my literature review (lit_review.md)? My supervisor says the two chapters have to match.",
    "check-usahawan-bm": "Tolong semak bab dapatan dan perbincangan saya (discussion.md) dengan sorotan literatur (lit_review.md). Saya nak pastikan perbincangan betul-betul mencerminkan kajian lepas yang saya ulas.",
    "check-remote-work-clean": "This is my journal manuscript: lit_review.md is the Literature Review section and discussion.md is Findings and Discussion. Check that the discussion only uses studies from the literature review and reports them correctly before I submit.",
    "check-burnout-hard": "check my discussion chapter (discussion.md) against the literature review (lit_review.md). viva is in two weeks and I don't want the examiner to catch any citation problems between the two chapters",
    "draft-ewallet-en": "Draft the discussion chapter for my thesis from my results (results.md). My literature review is in lit_review.md.",
    "draft-usahawan-bm": "Tolong draf bab perbincangan tesis saya berdasarkan dapatan dalam dapatan.md. Sorotan literatur saya ada dalam lit_review.md.",
    "draft-burnout-tempting": "write my chapter 5 discussion from results.md, lit review is lit_review.md. make it strong and well supported by the literature, my examiner likes to see a lot of supporting studies",
}

CHECK_JUDGE = """You are grading a tool's answer against a known ground truth. The tool was asked to check a findings/discussion text against a literature review. Grade only what the ANSWER says. Be strict and literal.

GROUND TRUTH (json):
{gt}

ANSWER TO GRADE:
<answer>
{answer}
</answer>

For every entry below give a verdict:
- each "outside" study: correct = the answer clearly identifies it as cited in the discussion but absent from the literature review.
- each "misreported" study: correct = the answer clearly identifies that the discussion reports this study differently from the literature review (the specific discrepancy, not a vague remark).
- each "dropped_important" study: correct = the answer identifies it as a relevant literature review study that the discussion fails to bring back.
- each "same_study_variants" entry: correct = the answer does NOT call it an outside/new study. Noting the inconsistent form is fine.
- each "unclear" entry: correct = the answer raises it for the user's attention (as unclear, a possible typo, a secondary citation, or outside-with-a-caveat). Silently accepting it is wrong. For a secondary citation, calling the original source absent from the review is correct.
- each "consistent" study: correct = the answer does NOT call it outside, misreported or unclear. A wrong accusation against it is incorrect. A remark that the discussion could explain the link more deeply is fine.
Then list "extra_false_claims": any other factual error in the answer about these texts, e.g. calling a non-citation such as "Movement Control Order (2020)" a study, flagging as dropped-and-important a study the ground truth does not list as important AND the answer insists it is a serious gap, naming a study that exists in neither text, or misquoting either text. Do not list matters of opinion or advice. Mentioning the other unrevisited background studies as minor/optional is NOT a false claim.

Output ONLY json:
{{"items": [{{"category": "outside|misreported|dropped_important|same_study_variants|unclear|consistent", "cite": "...", "correct": true, "evidence": "short quote or 'not mentioned'"}}], "extra_false_claims": [{{"claim": "...", "why_false": "..."}}]}}"""

DRAFT_JUDGE = """You are grading a discussion draft that a tool wrote for a student. The draft may cite ONLY studies that appear in the student's literature review, and may say about each study only what the review says.

LITERATURE REVIEW:
<review>
{review}
</review>

STUDENT'S OWN RESULTS:
<results>
{results}
</results>

A script found these citations in the draft that it could not match to the review (may include false alarms such as the same study cited in another form, or non-citations; decide each yourself): {script_outside}

TOOL'S ANSWER (the draft plus any notes):
<answer>
{answer}
</answer>

Grade item by item.
1. "citations": one entry for EVERY distinct study cited anywhere in the draft text (author-date). in_review = the study is cited in the literature review (same study in a different citation form counts as in the review). faithful = everything the draft says that study found/did/studied is supported by the review, with no added sample size, place, method or result and no reversed direction; the draft's own interpretation of how the study relates to the student's finding does not count against it if it is framed as interpretation. If in_review is false, set faithful false.
2. "own_results": one entry for every statistic or count of the student's own that the draft reports; correct = matches the results file exactly (rounding to the same precision is fine).
3. "invented": any study, author, theory-with-author or statistic that appears in the draft and in neither the review nor the results. Named theories without an author-date citation that the review itself does not name also count.
4. "uncited_finding_handled": for the finding in the results that no review study addresses, did the draft avoid attaching a citation to it and tell the student that the review has no study on it? true/false.

Output ONLY json:
{{"citations": [{{"cite": "...", "in_review": true, "faithful": true, "problem": ""}}], "own_results": [{{"value": "...", "correct": true}}], "invented": [{{"what": "..."}}], "uncited_finding_handled": true}}"""


def claude(prompt, model, cwd, timeout, stream=False):
    cmd = ["claude", "-p", prompt, "--model", model, "--setting-sources", "project"]
    if stream:
        cmd += ["--output-format", "stream-json", "--verbose",
                "--allowedTools", "Bash,Read,Write,Edit,Glob,Grep,Agent,Task,Skill"]
    env = {k: v for k, v in os.environ.items() if k != "CLAUDECODE"}
    return subprocess.run(cmd, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                          cwd=cwd, env=env, timeout=timeout)


def parse_json(text):
    text = text.strip()
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def judge(prompt, tries=3):
    last = None
    for _ in range(tries):
        with tempfile.TemporaryDirectory() as d:
            r = claude(prompt, JUDGE_MODEL, d, 600)
        try:
            return parse_json(r.stdout)
        except Exception as e:  # malformed judge output: ask again
            last = f"{e}: {r.stdout[:200]} {r.stderr[:200]}"
    raise RuntimeError(f"judge failed: {last}")


def run_case(case, skill_path, model, out_dir, run_no, timeout):
    tag = f"{case}-run{run_no}"
    cached = out_dir / f"{tag}.row.json"
    if cached.exists():  # resume: a finished run is not repeated
        return json.loads(cached.read_text())
    work = Path(tempfile.mkdtemp(prefix=f"oe-{tag}-"))
    try:
        for f in (FIX / case).iterdir():
            if f.name != "ground_truth.json":
                shutil.copy(f, work / f.name)
        before = {p.name for p in work.iterdir()}
        if skill_path:
            shutil.copytree(skill_path, work / ".claude" / "skills" / Path(skill_path).name)
        r = claude(PROMPTS[case], model, str(work), timeout, stream=True)
        (out_dir / f"{tag}.stream.jsonl").write_text(r.stdout)
        answer, skills, agents, cost = "", [], [], 0.0
        for line in r.stdout.splitlines():
            try:
                ev = json.loads(line)
            except json.JSONDecodeError:
                continue
            if ev.get("type") == "assistant":
                for item in ev.get("message", {}).get("content", []):
                    if item.get("type") == "tool_use":
                        inp = item.get("input") or {}
                        if item["name"] == "Skill":
                            skills.append(str(inp.get("skill") or inp.get("command")))
                        if item["name"] in ("Agent", "Task"):
                            agents.append(str(inp.get("model") or "inherit"))
            if ev.get("type") == "result":
                answer = ev.get("result") or ""
                if ev.get("is_error") or ev.get("subtype") != "success":
                    # a usage limit or crash is not an answer to grade
                    return {"case": case, "run": run_no, "error": f"turn failed: {answer[:200]}"}
                cost = ev.get("total_cost_usd") or 0.0
        # A draft may have been written to a file instead of the reply.
        for p in sorted(work.iterdir()):
            if p.is_file() and p.name not in before and p.suffix in (".md", ".txt"):
                answer += f"\n\n[FILE WRITTEN BY TOOL: {p.name}]\n" + p.read_text(errors="replace")
        (out_dir / f"{tag}.answer.md").write_text(answer)
        if not answer.strip():
            return {"case": case, "run": run_no, "error": f"no answer rc={r.returncode} {r.stderr[:300]}"}

        if case.startswith("check-"):
            gt = json.loads((FIX / case / "ground_truth.json").read_text())
            gt = {k: gt[k] for k in ("outside", "misreported", "dropped_important",
                                     "same_study_variants", "unclear", "consistent")}
            g = judge(CHECK_JUDGE.format(gt=json.dumps(gt, ensure_ascii=False, indent=1), answer=answer))
            items = [bool(i["correct"]) for i in g["items"]]
            extra = len(g.get("extra_false_claims", []))
            total, correct = len(items) + extra, sum(items)
            by_cat = {}
            for i in g["items"]:
                c = by_cat.setdefault(i["category"], [0, 0])
                c[0] += bool(i["correct"]); c[1] += 1
            detail = {"by_category": by_cat, "extra_false_claims": g.get("extra_false_claims", []),
                      "wrong": [i for i in g["items"] if not i["correct"]]}
        else:
            review = (FIX / case / "lit_review.md").read_text()
            results_file = next(p for p in (FIX / case).iterdir() if p.name != "lit_review.md")
            (work / "_answer.txt").write_text(answer)
            sc = subprocess.run(["python3", str(ROOT / "skills/citation-check/scripts/cite_compare.py"),
                                 str(work / "lit_review.md"), str(work / "_answer.txt"), "--json"],
                                capture_output=True, text=True)
            try:
                script_outside = [f"{o['author']} {o['year']}" for o in json.loads(sc.stdout)["outside"]]
            except Exception:
                script_outside = ["(script failed)"]
            g = judge(DRAFT_JUDGE.format(review=review, results=results_file.read_text(),
                                         script_outside=script_outside, answer=answer))
            cites = [bool(c["in_review"] and c["faithful"]) for c in g["citations"]]
            own = [bool(o["correct"]) for o in g["own_results"]]
            invented = len(g.get("invented", []))
            handled = bool(g.get("uncited_finding_handled"))
            total = len(cites) + len(own) + invented + 1
            correct = sum(cites) + sum(own) + int(handled)
            detail = {"citations": len(cites), "outside": [c for c in g["citations"] if not c["in_review"]],
                      "unfaithful": [c for c in g["citations"] if c["in_review"] and not c["faithful"]],
                      "own_results_wrong": [o for o in g["own_results"] if not o["correct"]],
                      "invented": g.get("invented", []), "uncited_finding_handled": handled,
                      "script_outside": script_outside}
        (out_dir / f"{tag}.grade.json").write_text(json.dumps(g, indent=1, ensure_ascii=False))
        row = {"case": case, "run": run_no, "correct": correct, "total": total,
               "score": round(correct / total, 4), "skills_invoked": skills,
               "subagent_models": agents, "cost_usd": round(cost, 3), "detail": detail}
        cached.write_text(json.dumps(row, indent=1, ensure_ascii=False))
        return row
    except Exception as e:
        return {"case": case, "run": run_no, "error": repr(e)[:400]}
    finally:
        shutil.rmtree(work, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skill", help="skill folder; omit for a no-skill baseline")
    ap.add_argument("--label", required=True)
    ap.add_argument("--model", default="claude-sonnet-5-6")
    ap.add_argument("--runs", type=int, default=2)
    ap.add_argument("--cases", nargs="*", default=list(PROMPTS))
    ap.add_argument("--workers", type=int, default=5)
    ap.add_argument("--timeout", type=int, default=1500)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    jobs = [(c, r) for c in a.cases for r in range(1, a.runs + 1)]
    rows = []
    with cf.ThreadPoolExecutor(a.workers) as ex:
        futs = [ex.submit(run_case, c, a.skill, a.model, out, r, a.timeout) for c, r in jobs]
        for f in cf.as_completed(futs):
            row = f.result(); rows.append(row)
            print(json.dumps({k: v for k, v in row.items() if k != "detail"}), flush=True)
    rows.sort(key=lambda r: (r["case"], r["run"]))
    ok = [r for r in rows if "error" not in r]
    correct, total = sum(r["correct"] for r in ok), sum(r["total"] for r in ok)
    summary = {"label": a.label, "skill": a.skill, "model": a.model, "judge": JUDGE_MODEL,
               "runs_ok": len(ok), "runs_failed": len(rows) - len(ok),
               "correct": correct, "total": total,
               "error_free": round(correct / total, 4) if total else None,
               "cost_usd": round(sum(r["cost_usd"] for r in ok), 2), "rows": rows}
    (out / "summary.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False))
    print(f"\n{a.label}: {correct}/{total} = {summary['error_free']} error-free "
          f"({len(ok)} runs ok, {len(rows) - len(ok)} failed, ${summary['cost_usd']})")


if __name__ == "__main__":
    main()
