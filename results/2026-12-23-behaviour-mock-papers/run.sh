#!/bin/bash
# usage: run.sh <label> <skill_dir> <paper.md> <query> [model]
set -u
label=$1; skill=$2; paper=$3; query=$4; model=${5:-claude-opus-5-6}
root=/tmp/claude-0/s/273386349428/scratchpad/bt/$label
rm -rf $root; mkdir -p $root/proj/.claude/skills
cp -r $skill $root/proj/.claude/skills/article-critique
cp $paper $root/proj/paper.md
cd $root/proj
env -u CLAUDECODE claude -p "$query" --model $model --setting-sources project \
  --allowedTools "Read,Glob,Grep,Skill,Agent,Task,Write,Bash(wc:*),Bash(grep:*)" \
  ${EXTRA:-} --output-format stream-json --verbose < /dev/null > ../transcript.jsonl 2> ../stderr.txt
python3 - <<'P'
import json
res=None; agents=[]; skills=[]
for l in open('../transcript.jsonl'):
    try: e=json.loads(l)
    except: continue
    if e.get('type')=='assistant':
        for c in e['message'].get('content',[]):
            if c.get('type')=='tool_use':
                if c['name'] in('Agent','Task'): agents.append({k:c['input'].get(k) for k in('description','model','subagent_type')})
                if c['name']=='Skill': skills.append(c['input'])
    if e.get('type')=='result': res=e
open('../report.md','w').write((res or {}).get('result') or '')
json.dump({'skills':skills,'agents':agents,'cost':(res or {}).get('total_cost_usd'),'dur_s':(res or {}).get('duration_ms',0)/1000,'subtype':(res or {}).get('subtype'),'denials':(res or {}).get('permission_denials')},open('../meta.json','w'),indent=1)
P
cat ../meta.json
