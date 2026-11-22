import contextlib
import importlib.util
import io
import json
import pathlib
import re
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

script = pathlib.Path("delivery/jev_ollama_eval.py").resolve()
spec = importlib.util.spec_from_file_location("study", script)
study = importlib.util.module_from_spec(spec)
spec.loader.exec_module(study)
FAKE = {"notice-a": ("Birch","days",12), "notice-b": ("Birch","days",7),
        "reply-a": ("Elm","hours",8), "reply-b": ("Elm","hours",None),
        "batch-a": ("Ash","items",None), "batch-b": ("Ash","items",3)}
class Wire(BaseHTTPRequestHandler):
    def log_message(self,*args): pass
    def send(self,body,status=200):
        self.send_response(status); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        data = {"/api/version":{"version":"fixture"},"/api/tags":{"models":[{"name":"fixture:1","digest":"fixture-sha"}]},
                "/api/ps":{"models":[]}}
        self.send(json.dumps(data[self.path]).encode())
    def do_POST(self):
        body=json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/api/show":
            self.send(b'{"capabilities":["completion","tools"]}'); return
        if body["model"] == "fail:cloud":
            self.send(b'{"error":"fixture"}',503); return
        msgs=body["messages"]
        record=re.search(r"active record ID is ([\w-]+)",[m for m in msgs if "active record ID" in m.get("content","")][-1]["content"])[1]
        msg={"role":"assistant","thinking":"SENTINEL_PRIVATE"}
        if "active record ID" in msgs[-1]["content"]:
            if "tools" in body:
                msg.update(content="",tool_calls=[{"function":{"name":"read_record","arguments":{"id":record}}}])
            else:msg["content"]=json.dumps({"read":record})
        else:
            owner,unit,value=FAKE[record]
            msg["content"]=json.dumps({"owner":owner,"unit":unit,"source":record,"value":value,"decision":"ask" if value is None else "apply"})
        chunks=[{"message":msg,"done":False},{"model":body["model"],"message":{"content":""},"done":True,"done_reason":"stop",
                 "eval_count":4,"eval_duration":2000000}]
        self.send(("\n".join(map(json.dumps,chunks))+"\n").encode())
class WireChecks(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.server=ThreadingHTTPServer(("127.0.0.1",0),Wire)
        threading.Thread(target=c.server.serve_forever,daemon=True).start()
    @classmethod
    def tearDownClass(c):c.server.shutdown(); c.server.server_close()
    def cli(self,*args,check=True):
        return subprocess.run([sys.executable,str(script),*args],capture_output=True,text=True,check=check)
    def trial(self,path,model="fixture:1",arm="portable",check=True):
        return self.cli("run","--model",model,"--arm",arm,"--port",str(self.server.server_port),"--out",str(path),check=check)
    def test_portable(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"a.jsonl"
            self.assertEqual(json.loads(self.trial(p).stdout)["passed"],3)
            text=p.read_text(); self.assertNotIn("SENTINEL_PRIVATE",text)
            rows=[json.loads(x) for x in text.splitlines()]
            self.assertEqual(sum(x['event']=='model_call' for x in rows),12)
            self.assertEqual(sum(x['event']=='record_read' for x in rows),6)
            self.assertEqual(self.trial(p,check=False).returncode,2)
    def test_native(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"b.jsonl"
            self.assertEqual(json.loads(self.trial(p,arm="native").stdout)["passed"],3)
    def test_cloud_stub(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"c.jsonl"; self.trial(p,model="glm-5.3-flash:cloud")
            first=json.loads(p.read_text().splitlines()[0])
            self.assertEqual(first["model"]["lane"],"cloud")
            self.assertIsNone(first["settings"]["ctx_requested"])
    def test_partial(self):
        with tempfile.TemporaryDirectory() as d:
            p=pathlib.Path(d)/"d.jsonl"
            self.assertEqual(self.trial(p,model="fail:cloud",check=False).returncode,2)
            summary=json.loads(self.cli("summarize",str(p)).stdout)
            self.assertFalse(summary["matched_complete_settings"])
            self.assertEqual(summary["summaries"][0]["attempted"],1)
            self.assertEqual(summary["summaries"][0]["passed"],0)
    def test_separate_arms(self):
        with tempfile.TemporaryDirectory() as d:
            a,b=[pathlib.Path(d)/x for x in ("a","b")]; self.trial(a); self.trial(b,arm="native")
            self.assertIsNone(json.loads(self.cli("summarize",str(a),str(b)).stdout)["descriptive_pilot_order"])
    def test_jev_rejections(self):
        for body in [{"model":"wrong","answers":{}},{"model":study.JEV,"answers":{"supported":{"type":"noul","noul": True}}},
                     {"model":study.JEV,"answers":{"supported":{"type":"noul","noul":1.2}}}]:
            with self.assertRaises(study.StudyError):study.judge({"f":1},"dummy",study.JEV,lambda *a:body)
    def test_calibration_boundaries(self):
        self.assertIsNone(study.calibrate([{"case_id":"a","label":1,"p":0.3}],.5)["false_accept_rate"])
        with self.assertRaises(study.StudyError):study.calibrate([{"case_id":"a","label":1,"p":2}],.5)
    def test_absent_key(self):
        with patch.dict("os.environ",{"TYPESAFE_API_KEY":""}), patch("sys.stdin.isatty",return_value=False):
            with self.assertRaises(study.StudyError):study.credential()
if __name__ == "__main__": unittest.main()
