import datetime
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
import time
from pathlib import Path

root = Path.cwd()
h = root / 'evidence/harness2'
o = root / 'evidence/ollama'
old = root / 'inputs/unpacked/jev-agent-harness/jev-agent-harness'
receipts = []
def check(name, cwd, argv, base):
    start = time.monotonic()
    result = subprocess.run(argv, cwd=cwd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    text = result.stdout.replace(str(root),"<study>")
    receipts.append({"suite":name,"source":base,"argv":["python3" if x==sys.executable else x for x in argv],
                     "exit_code":result.returncode,"test_wall_seconds":round(time.monotonic()-start,3),
                     "tail":text.splitlines()[-5:]})
    if result.returncode:raise ValueError(name)
    return text
check("Existing Jev controller",old,[sys.executable,"-m","unittest","discover","-s","tests","-q"],"prior user-provided release")
check("Ollama session memory",o/'.agents/memory',[sys.executable,"-m","unittest","-q"],"ac273291f6a3504edb443144c81a31250aa60560")
check("Harness2 workflow suite",h,[sys.executable,"-m","unittest","discover","-s","tests","-p","test_workflow.py","-q"],"7ff93ad6bcd2db6a0ee87fd60b9c6af12a14e963")
check("Companion wire and validation fixtures",root,[sys.executable,"work/check_wire.py","-q"],"local loopback mock / independent response handler")
selftest = json.loads(check("Companion self-test",root,[sys.executable,"delivery/jev_ollama_eval.py","self-test"],"no network"))
criteria = json.loads(check("Draft criteria structure",root,[sys.executable,"delivery/jev_ollama_eval.py","criteria-check","delivery/jev_success_criteria.json"],"no network"))
old_demo=json.loads((root/'inputs/jev-demo-fresh.log').read_text())
d=root/'trials/harness2-k2'
sessions=[]
for path in sorted((d/'runs').rglob("summary.json")):
    data=json.loads(path.read_text())
    for mode,v in data['modes'].items():
        sessions.append({"task":data['task_id'],"mode":mode,"k":data['k'],"R":v['ledger']['R'],"P":v['ledger']['P'],
                         "session_attempts":v['ledger']['session_attempts'],"fallbacks":v['fell_back']})
journal=next((root/'trials/memory-project').rglob("journal.jsonl"))
mem={"session":journal.parent.name,"fixture_only":True,"source":".agents/memory/agent_memory.py",
     "events":[json.loads(v) for v in journal.read_text().splitlines()]}
trace={"fixture_only":True,"source_rows":(d/'sources/ledger-1/ledger.csv').read_text().splitlines(),
       "baseline":(d/'executions/demo-oc-agg2/ledger-1/base1/trajectory.md').read_text().splitlines(),
       "candidate":(d/'executions/demo-oc-agg2/ledger-1/agg1/trajectory.md').read_text().splitlines()}
raw=json.loads((root/'evidence/manifest.json').read_text())
trees=json.loads((root/'evidence/trees.json').read_text())
verified=[]
for r in sorted(raw,key=lambda r:(r['n'],r['path'])):
    b=(root/'evidence'/r['n']/r['path']).read_bytes()
    assert hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==r['blob']
    verified.append({"repository":r['n'],"path":r["path"],"git_blob":r['blob']})
out={"study_date":"2026-11-20","execution_host":platform.system()+" "+platform.machine(),"python":platform.python_version(),
     "scope":"Deterministic fixtures, source retrieval and read-only repository evidence. No target-Mac, authenticated Jev or cloud model inference ran.",
     "requested_repositories":{"Cazador0/harness2":{"revision":"7ff93ad6bcd2db6a0ee87fd60b9c6af12a14e963","tracked_blobs":len(trees["harness2"])},
        "Cazador0/ollama":{"revision":"ac273291f6a3504edb443144c81a31250aa60560","tracked_blobs":len(trees["ollama"])},
        "Cazador0/zeus":{"revision":None,"lookup":"GitHub 404; installation and owner-scoped search returned no match."}},
     "source_blobs_verified":verified,"test_receipts":receipts,"new_client_self_test":selftest,"draft_structure":criteria,
     "controller_demo":old_demo,"harness_demo":json.loads((d/'demo.json').read_text()),"harness_ledgers":sessions,
     "observed_rollout":trace,"observed_journal":mem,
     "retrieval":json.loads((root/"work/retrieval_results.json").read_text()),
     "prior_artifact_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'inputs').rglob('*.zip')},
     "companion_sha256":{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
         [root/'delivery/jev_ollama_eval.py',root/'delivery/jev_success_criteria.json']}}
(root/'delivery/jev_study_evidence.json').write_text(json.dumps(out,indent=2,ensure_ascii=False)+'\n')
print(len(verified),'verified source blobs;',len(sessions),'mode ledgers;',len(out["retrieval"]["queries"]),'retrieval outcomes.')
