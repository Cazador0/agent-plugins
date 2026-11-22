from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.utils import simpleSplit

F=Path("/usr/share/fonts/truetype")
for fam,path in {"Body":F/"lato/Lato-Regular.ttf","BodyB":F/"lato/Lato-Bold.ttf","BodyI":F/"lato/Lato-Italic.ttf",
                 "Display":F/"dejavu/DejaVuSerif.ttf","Mono":F/"dejavu/DejaVuSansMono.ttf"}.items():
    pdfmetrics.registerFont(TTFont(fam,str(path)))
pdfmetrics.registerFontFamily("Body",normal="Body",bold="BodyB",italic="BodyI",boldItalic="BodyB")
navy="#182E3B"; teal="#096A67"; ink="#20333B"; muted="#49616B"; line="#CBD8D8"; pale="#EFF6F5"; sand="#F8F5EF"
def col(x): return colors.HexColor(x)
def style(name,face,size,leading,color=ink):
    return ParagraphStyle(name,fontName=face,fontSize=size,leading=leading,textColor=col(color),
                          splitLongWords=True,spaceBefore=0,spaceAfter=0,allowWidows=0)
styles={"body":style("body","Body",10.8,15.4),"small":style("small","Body",9.3,13,muted),
        "heading":style("heading","BodyB",14.4,18.3,navy),"title":style("title","Display",25,32,navy),
        "hero":style("hero","Display",31,38,navy),"deck":style("deck","Body",13.4,19,muted),
        "cell":style("cell","Body",9.7,13.2),"cellsmall":style("cellsmall","Body",9.0,12.0),
        "header":style("header","BodyB",9.2,12,"#FFFFFF"),"box":style("box","Body",10.8,15.3,navy),
        "code":style("code","Mono",8.15,12.9,navy)}
H="https://github.com/Cazador0/harness2/blob/7ff93ad6bcd2db6a0ee87fd60b9c6af12a14e963/"
O="https://github.com/Cazador0/ollama/blob/ac273291f6a3504edb443144c81a31250aa60560/"
def lib(i):return "https://chatgpt.com/library?file_id="+i+"&account_id=personal"
sources={
"H1":("Cazador0/harness2 · method and surfaces",H+"README.md"),
"H2":("Harness² · budget accounting",H+"harness2/core/ledger.py#L26"),
"H3":("Harness² · context and grading boundaries",H+"harness2/core/context.py#L399"),
"H4":("Harness² · experimental Jev channel",H+"experiment/src/jev.ml"),
"H5":("Harness² · deterministic demo",H+"harness2/demo.py"),
"H6":("Harness² · anonymous candidate selection",H+"harness2/core/selection.py#L71"),
"O1":("Cazador0/ollama · session memory",O+".agents/memory/README.md"),
"O2":("Ollama fork · journal implementation",O+".agents/memory/agent_memory.py#L206"),
"O3":("Ollama fork · request debug logging",O+"server/inference_request_log.go#L33"),
"P1":("Project · Jev governance study",lib("libfile_60cb8c57c14481919591d839cb7dc89a")),
"P2":("Project · existing Jev Agent Harness",lib("libfile_69e59505dfcc8191812510fbeae14bf2")),
"P3":("Project · Mac benchmark and sampler",lib("libfile_e1182d669de081919db47df89c6cc7d9")),
"J1":("TypeSafe · System One quick start","https://docs.typesafe.ai/introduction/quickstart"),
"J2":("TypeSafe · models, pins and limits","https://docs.typesafe.ai/models"),
"J3":("TypeSafe · Noul question contract","https://docs.typesafe.ai/primitives/noul"),
"A1":("Apple · M4 Pro MacBook Pro specifications","https://support.apple.com/en-us/121553"),
"A2":("Ollama · context length","https://docs.ollama.com/context-length"),
"A3":("Ollama · chat response and timings","https://docs.ollama.com/api/chat"),
"A4":("Ollama · running model allocations","https://docs.ollama.com/api/ps"),
"A5":("Ollama · native tool calling","https://docs.ollama.com/capabilities/tool-calling"),
"A6":("Ollama Cloud · models and sign-in","https://docs.ollama.com/cloud/models"),
"A7":("Ollama Cloud · capability boundaries","https://docs.ollama.com/cloud"),
"A8":("Ollama · macOS log locations","https://docs.ollama.com/troubleshooting"),
"A9":("Ollama · installed digests","https://docs.ollama.com/api/tags"),
"A10":("Ollama · macOS installation","https://docs.ollama.com/macos"),
"G":("Ollama · Gemma 4 tags","https://ollama.com/library/gemma4/tags"),
"CG":("Ollama · CodeGemma tags","https://ollama.com/library/codegemma/tags"),
"CL":("Ollama · Code Llama tags","https://ollama.com/library/codellama/tags"),
"CS":("Ollama · Codestral tags","https://ollama.com/library/codestral/tags"),
"Q9":("Ollama · Qwen 3.5 tags","https://ollama.com/library/qwen3.5/tags"),
"Q27":("Ollama · Qwen 3.8 27B","https://ollama.com/library/qwen3.8:27b"),
"GL":("Ollama · GLM Cloud tag","https://ollama.com/library/glm-5.3-flash:cloud"),
"DS":("Ollama · DeepSeek Cloud tag","https://ollama.com/library/deepseek-v4.1-flash:cloud"),
"M1":("Google · Gemma 4 12B model card","https://huggingface.co/google/gemma-4-12B"),
"M2":("Google · CodeGemma 7B instruction model","https://huggingface.co/google/codegemma-7b-it"),
"M3":("Rozière et al. · Code Llama","https://arxiv.org/abs/2308.12950"),
"M4":("Mistral AI · Codestral 22B","https://mistral.ai/news/codestral/"),
"M5":("Qwen · Qwen3.5-9B","https://huggingface.co/Qwen/Qwen3.5-9B"),
"M6":("Qwen · Qwen3.8-27B","https://huggingface.co/Qwen/Qwen3.8-27B"),
"M7":("Z.ai · GLM-5.3-Flash","https://huggingface.co/zai-org/GLM-5.3-Flash"),
"M8":("DeepSeek · DeepSeek-V4.1-Flash","https://huggingface.co/deepseek-ai/DeepSeek-V4.1-Flash"),
"L1":("Vaswani et al. · Attention Is All You Need","https://arxiv.org/abs/1706.03762"),
"L2":("Yao et al. · ReAct","https://arxiv.org/abs/2210.03629"),
"L3":("Liu et al. · Lost in the Middle","https://arxiv.org/abs/2307.03172"),
"L4":("Sarthi et al. · RAPTOR","https://arxiv.org/abs/2401.18059"),
"L5":("Yao et al. · τ-bench","https://arxiv.org/abs/2406.12045"),
"L6":("Zheng et al. · Judging LLM-as-a-Judge","https://arxiv.org/abs/2306.05685"),
"L7":("Turpin et al. · Unfaithful Explanations","https://arxiv.org/abs/2305.04388"),
"L8":("Guo et al. · On Calibration of Modern Neural Networks","https://arxiv.org/abs/1706.04599"),
}
def ref(*keys):
    return ' '.join('<a href="%s" color="%s">[%s]</a>'%(escape(sources[k][1],{'"':'&quot;'}),teal,k) for k in keys)
def txt(s):return escape(s)
class Paper:
    def __init__(self):
        self.c=Canvas("delivery/jev_ollama_research.pdf",pagesize=letter,pageCompression=1)
        self.c.setTitle("Measuring multi-turn Ollama agents with Jev")
        self.c.setAuthor("Ollama project research for Cazador0")
        self.c.setSubject("Source audit, measured fixtures and a paired evaluation protocol for M4 Pro")
        self.n=0; self.y=0; self.book=[]; self.base=46; self.w=520
    def end(self):
        if not self.n:return
        self.book.append((self.n,round(self.y,1)))
        if self.y<50: raise ValueError(f"PAGE {self.n} CONTENT ENDS AT {self.y:.1f}")
        c=self.c;c.setStrokeColor(col(line));c.line(46,39,566,39)
        c.setFont("Body",8.4);c.setFillColor(col(muted));c.drawString(46,24,"Cazador0  /  Ollama research");c.drawRightString(566,24,f"November 20, 2026     •     {self.n}")
        c.showPage()
    def page(self,topic,title,deck=None,hero=False):
        self.end();self.n+=1;self.y=733;c=self.c
        c.bookmarkPage(f'p{self.n}');c.addOutlineEntry(title,f'p{self.n}',level=0)
        c.setStrokeColor(col(teal));c.setLineWidth(2);c.line(46,751,73,751)
        c.setFillColor(col(teal));c.setFont("BodyB",9.6);c.drawString(81,748,topic)
        self.p(title,"hero" if hero else "title",8)
        if deck:self.p(deck,"deck",14)
    def p(self,value,kind="body",gap=8):
        obj=Paragraph(value,styles[kind]);w,h=obj.wrap(self.w,1000);obj.drawOn(self.c,self.base,self.y-h);self.y-=h+gap
    def h(self,s):self.p(s,"heading",5)
    def box(self,s):
        obj=Paragraph(s,styles["box"]);w,h=obj.wrap(self.w-26,1000)
        self.c.setFillColor(col(pale));self.c.roundRect(self.base,self.y-h-20,self.w,h+20,5,stroke=0,fill=1)
        self.c.setFillColor(col(teal));self.c.rect(self.base,self.y-h-20,3,h+20,stroke=0,fill=1)
        obj.drawOn(self.c,self.base+13,self.y-h-10);self.y-=h+31
    def code(self,lines):
        x=self.base
        width=self.w
        for ln in lines:
            if pdfmetrics.stringWidth(ln,"Mono",8.15)>width-22:raise ValueError("long code line "+ln)
        total=len(lines)*12+14
        self.c.setFillColor(col(sand));self.c.roundRect(x,self.y-total,width,total,3,stroke=0,fill=1)
        self.c.setFont("Mono",8.15);self.c.setFillColor(col(ink))
        for i,ln in enumerate(lines): self.c.drawString(x+10,self.y-14-i*12,ln)
        self.y-=total+10
    def table(self,heads,data,widths,compact=False):
        tab=[]
        for i,row in enumerate([heads]+data):
            tab.append([Paragraph(str(v),styles["header" if not i else "cellsmall" if compact else "cell"]) for v in row])
        t=Table(tab,colWidths=widths,hAlign="LEFT")
        t.setStyle(TableStyle([("BACKGROUND",(0,0),(-1,0),col(navy)),("VALIGN",(0,0),(-1,-1),"TOP"),
                    ("ROWBACKGROUNDS",(0,1),(-1,-1),[col("#FFFFFF"),col("#F1F6F6")]),
                    ("LEFTPADDING",(0,0),(-1,-1),7),("RIGHTPADDING",(0,0),(-1,-1),7),
                    ("TOPPADDING",(0,0),(-1,-1),5 if compact else 6),("BOTTOMPADDING",(0,0),(-1,-1),5 if compact else 6),
                    ("LINEBELOW",(0,-1),(-1,-1),0.5,col(line))]))
        w,h=t.wrap(self.w,2000);t.drawOn(self.c,self.base,self.y-h);self.y-=h+11
    def finish(self):
        self.end();self.c.save();print(self.book)
p=Paper()

p.page("Applied research paper  /  Ollama", "Measuring multi-turn Ollama<br/>agents with Jev",
       "An evaluation of six local models and two cloud models for a MacBook Pro with M4 Pro, 24 GB of unified memory and an 18 GB operating budget.",True)
p.h("Abstract")
p.p("Can a local agent carry a correction across turns, consult current evidence and withhold a conclusion when the record is incomplete? We examined two repository snapshots, the existing Jev decision controller, eight model entries and the associated model cards. We compared three chunking strategies on twelve source questions. We executed the controller and harness on deterministic fixtures and designed a matched comparison for the target Mac. This yields an integration decision today and an experiment that can establish a model ranking on the owner’s machine.")
p.box("<b>Decision.</b> Start with Qwen 3.5 9B and Gemma 4 12B, one at a time. Compare GLM and DeepSeek on the same synthetic cases through Ollama Cloud. Let application code enforce objective checks and call Jev on narrowly defined semantic questions. Measure the agent’s success on independent outcomes. "+ref("Q9","G","GL","DS","J1"))
p.h("What the investigation established")
p.table(["Question","Evidence available on November 20, 2026"],[
["Can the existing pieces cooperate?","The controller already validates TypeSafe responses. Harness² has a different experimental Jev interface. The Ollama fork has a durable session journal. The proposed connection joins these at a typed decision. "+ref("P2","H4","O1")],
["What was exercised?","80 controller tests, 13 fork memory tests and 5 Harness² workflow tests passed. A two-task Harness² demo ran 28 executor calls. The new instrument passed nine offline checks and eight HTTP or validation tests."],
["Which model wins?","No target-Mac or authenticated provider measurements were available. All eight tags were found. Their published sizes support a test order. Quality, time to a useful answer and stable context remain empirical questions."]],[157,363],True)
p.p("<b>Scope.</b> Cazador0/harness2 and Cazador0/ollama were readable. The requested Cazador0/zeus returned 404, and scoped searches returned no match. Zeus integration remains conditional on its source. No human production session logs were supplied.","small",0)

p.page("1  /  Architecture", "Where the three repositories meet")
p.p("Keep specification, execution and review independently attributable. The project’s October 28 decisions assign specification and sequencing to Lead, isolated implementation to PSE and evaluation to independent Review. Deep Agents/LangGraph and OpenHands are intended hosts in that policy. Native Zed is an optional client. The October 22 Jev study is a design proposal. The policy and the implemented interfaces describe current behavior. "+ref("P1","P2","H1"))
p.table(["Component and inspected revision","Observed responsibility","Integration consequence"],[
["<b>Harness²</b><br/>7ff93ad6bcd2","The Python harness runs candidate edits, probes and selection. It tracks rollout and proposer-stage budgets. Code checks the context for answer keys and grader verdicts. "+ref("H1","H2","H3","H6"),"Freeze the surface, task set and budget. Keep independent evaluation labels outside all adaptation and selection inputs."],
["<b>OCaml experiment</b><br/>same revision","experiment/src/jev.ml launches a configured command with a mission and a scratch working directory. It expects agent-style output and can harvest edited files. "+ref("H4"),"Giving that command a TypeSafe key cannot turn typed answers into file edits. Keep proposal/edit work with the engineering model."],
["<b>Ollama fork</b><br/>ac273291f6a3","The inference service and the project’s .agents/memory utility are separate. The utility appends numbered session events, retains handoffs and supports local CLI or MCP calls. "+ref("O1","O2"),"Join inference attempts to a full session ID, turn, evidence ID and source revision. A local index entry alone cannot establish that a check ran."],
["<b>Cazador0/zeus</b><br/>unresolved","GitHub metadata lookup returned 404. Installed and owner-scoped name searches did not resolve a matching repository.","Reserve a producer/consumer contract. Actual branch, entry point, event schema, credentials and runtime ownership need source inspection."]],[116,203,201],True)
p.h("One decision at a time")
p.p("The host creates a sanitized packet with the current requirement, evidence references and visible decision. Jev evaluates the named proposition. The controller verifies the returned model and answer type, records the request hash and applies policy. A failed test, stale revision, missing approval or missing mandatory evidence blocks completion regardless of Jev’s probability. "+ref("J1","J2","P2"))
p.p("If Zeus owns orchestration, its adapter can accept a case ID, session ID, turn, artifact hash and current contract version, then return a typed advisory decision or explicit unavailable status. Deduplicate by request identity and let the existing owner authorize transitions. Validate a two-turn round trip before attributing any capability to Zeus.","small",0)

p.page("2  /  Executed evidence", "What the event logs actually showed")
p.p("All executions below used Linux x86-64 and Python 3.12.14. They establish observable behavior of source and fixtures. The models in the hardware comparison did not generate these results.")
p.table(["Execution","Result","What the result establishes"],[
["Existing Jev controller","80 tests passed. Fresh demo made zero provider calls.","Unconfirmed outcomes and broken code blocked. Distinct implementation/review executions passed after repair. The audit chain was consistent. Engineering completion left outcome achievement unevaluated. "+ref("P2")],
["Harness² workflow","5 tests passed. 2/2 deterministic demo tasks completed with k = 2 in both modes.","28 executor runs and 32 editor calls. Per task and mode the ledger recorded 8 rollouts and 6 improvement stages. Shared baseline rollouts explain why summing the four ledgers exceeds physical executions. "+ref("H2","H5")],
["Ollama fork memory","13 tests passed. Synthetic decision and handoff replayed.","Journal events 1–4 recorded start, decision, next step and handoff. A fresh resume returned decision #2 and open step #3 with their source reference. "+ref("O1","O2")],
["New evaluation client","9 offline checks and 8 HTTP/validation tests passed.","Two protocols exercised all three two-turn fixtures. Tests covered guesses without a lookup, version/type checks, partial HTTP failure, protected output, separate comparison arms and calibration arithmetic."]],[109,151,260],True)
p.h("A trace with an independent answer")
p.p("On ledger-1, the baseline printed <b>105.25</b>. Its source had three signed amounts, 100.25, −20.10 and 5.00. Adding all three gives <b>85.15</b>. The revised executor printed 85.15. The action, source rows and arithmetic identify the omitted credit. The run used scripted editors, so it supplies no evidence about how any named LLM arrived at a decision. "+ref("H5"))
p.h("A trace with an unresolved action")
p.p("The fork’s separate journal preserved a synthetic decision to use revision B, its short stated reason, the B reference and an open independent check. The handoff carried that check forward. This distinguishes remembering an intention from finishing it. An analyst can verify the check only after a result is attached. "+ref("O2"))
p.p("Both tracked trees were inventoried, covering 161 Harness² and 1,239 Ollama paths of type blob. The targeted snapshot retrieved 52 and 10 files respectively and checked their Git blob hashes. The behavioral review followed specific paths and tests. Ignored journals, untracked worktrees and production transcripts were outside these snapshots.","small",0)

p.page("3  /  Model inventory", "Eight exact tags and the local test order")
p.p("Ollama tags can point to different artifacts over time or by platform. Record the installed manifest, template, backend and quantization before every series. Catalog GB below are rounded decimal payload sizes. The last column uses the owner’s 18 GB limit as a planning assumption. "+ref("A9","A4"))
p.table(["Exact requested tag","Published payload / context","Role in this evaluation"],[
["<b>qwen3.5:9b</b> "+ref("Q9"),"6.6–7.6 GB / 256K","First general-purpose local baseline. About 10.4–11.4 GB nominal space remains before runtime costs."],
["<b>gemma4:12b</b> "+ref("G"),"7.7–8.0 GB / 256K","Paired local challenger at the same 4K runtime window. About 10.0–10.3 GB nominal space remains."],
["<b>codegemma:7b</b> "+ref("CG"),"5.0 GB / 8K","Coding-focused control. Its default tag shares a digest with the listed 7B instruct variant. Test the text protocol first."],
["<b>codellama:7b</b> "+ref("CL"),"3.8 GB / 16K","Smallest payload control. Compare code comprehension and correction retention. Probe native calls separately."],
["<b>codestral:22b</b> "+ref("CS"),"13 GB / 32K","Single-model stress candidate. Nominal 5 GB remains. Start at 2K for feasibility. Compare quality again at a matched setting."],
["<b>qwen3.8:27b</b> "+ref("Q27"),"18 GB / 256K","Diagnostic only under the stated budget. Rounded weights consume approximately the operating allowance before runtime allocations."],
["<b>glm-5.3-flash:cloud</b> "+ref("GL"),"Hosted / 1M advertised","Remote comparator for long sessions, visual evidence and tool use. Run the shared text workload first."],
["<b>deepseek-v4.1-flash:cloud</b> "+ref("DS"),"Hosted / 1M advertised","Remote comparator for input-heavy tasks. Record network failure, provider changes and end-to-end time."]],[163,109,248],True)
p.box("<b>Use this order to schedule tests.</b> The two 7B models are useful controls even if they cannot expose native tool calls. Score that capability separately and still run the common text protocol. Cloud inference has a different resource boundary and its own comparison table.")
p.p("All eight exact strings resolved in the official catalog. Local installation, successful cloud authentication, a provider’s served revision and a stable context window for the owner’s Mac require runtime evidence. K and M context labels reproduce provider conventions.","small",0)

p.page("4  /  Neural networks and learning", "Which architectural differences matter here?")
p.p("A tokenizer maps text to IDs. Embeddings give those IDs learned vectors. Attention combines information across positions. Feed-forward blocks transform each representation. The output head predicts the next token. Pretraining learns statistical structure. Instruction tuning and preference or reinforcement training can change how the model follows corrections and formats tool calls. The surrounding software supplies permissions, durable state and the effect of each tool. "+ref("L1","L2","A5"))
p.table(["Family","Published mechanism","Testable consequence"],[
["Gemma 4 12B","Google describes a unified encoder-free 12B model that accepts projected multimodal inputs. "+ref("M1"),"Keep the main study text-only. Add paired screenshot/text evidence later to isolate modality from general reasoning."],
["CodeGemma / Code Llama / Codestral","These coding specialists span an instruction-tuned Gemma line, a Llama 2 derivative with code and infill training, and a 22B code model with fill-in-the-middle support. "+ref("M2","M3","M4"),"Evaluate a fixed code-reading or infill task and a separate state-carryover task. A strong completion does not measure recovery after a tool error."],
["Qwen 3.5 9B / Qwen 3.8 27B","Published layouts use 32 and 64 layers respectively. Each group has three Gated DeltaNet blocks and one gated-attention block. Full-attention KV storage is only one component of runtime state. "+ref("M5","M6"),"Measure near-full prefill, warm decoding and memory independently. Verify actual backend and cache precision on each digest."],
["GLM 5.3 Flash","Z.ai lists 320B total and 18B active. Its mixture of experts and hybrid linear/sparse attention target long-context efficiency. "+ref("M7","GL"),"Evaluate actual long-session correctness and latency on the cloud endpoint. Active parameter count measures per-token participation."],
["DeepSeek V4.1 Flash","The publisher describes a 552B-parameter backbone, causal encoder–decoder, cross-layer cache compression and 8B/16B active per token in prefill/decode. "+ref("M8"),"Input-heavy and output-heavy turns exercise different phases. Use the publisher’s backbone qualifier for the 552B figure."]],[113,207,200],True)
p.p("<b>Extending the research to other LLMs.</b> Identify the exact checkpoint, tokenizer, modality, dense or routed structure, active/total counts, attention/cache design, training evidence, template and runtime support. Record unpublished facts as unknown. Add a model to the same frozen task set and pin its evidence. The eight requested variants form the empirical population of this study design.","small",0)

p.page("5  /  Memory and context", "An 18 GB working budget on Apple silicon")
p.p("The Mac’s CPU and GPU share physical memory. We interpret 18 GB operational as 18,000,000,000 bytes, approximately 16.76 GiB, available to the experiment out of 24 GB installed. Confirm whether the owner’s 18 figure is decimal GB, GiB, or an observed scheduler figure. These yield different margins. Apple lists M4 Pro bandwidth of 273 GB/s. Measure agent throughput directly in useful tokens per second. "+ref("A1"))
p.box("<b>Working-set model.</b> Estimate resident weights + attention KV + recurrent state + prefill workspace + optional vision/drafting buffers + runtime overhead. Compare measured allocation and OS pressure with the budget. CPU RSS and a reported GPU allocation can overlap on unified memory. "+ref("P3","A4","M5","M6"))
p.h("A concrete lower-bound calculation")
p.p("For Qwen 3.8 27B, assume one sequence, 16 full-attention layers, 4 KV heads, head dimension 256 and 2-byte keys and values. Its full-attention cache alone is 2 × 16 × 4 × 256 × 2 = 65,536 bytes per token. At 4,096 tokens this is 0.25 GiB, rising to 1 GiB at 16,384. Recurrent state, prefill and backend-specific buffers come on top. A different cache format changes this calculation. "+ref("M6","P3"))
p.h("Measure the largest usable window")
p.table(["Sequence","Record and stop conditions"],[
["1. Establish a baseline","Quit competing model clients. Record macOS/Ollama versions, installed digest, format, initial residency, memory pressure and swap. Keep one model and one active request. Record power mode and whether the laptop is plugged in."],
["2. Apply actual context load","For the two primary models request 4,096 tokens, initially reserving 512 for output. Increase to 8,192 only after the short and near-budget tests succeed. Include history, tool schemas and tool results in input accounting."],
["3. Sample through the run","Check /api/ps, memory pressure and swap during prefill and decoding. The client stops between cases on an observed warning/critical pressure level, a 512 MiB per-session swap increase or sampled model allocation above 18 decimal GB. These are proposed study settings."],
["4. Verify stability","Use actual agent-shaped input and repeated fresh sessions. Stop a visibly pressured Mac immediately. Missing readings leave fit unknown. A one-second sample may miss peaks. Corroborate with Activity Monitor and the existing Mac sampler."]],[140,380],True)
p.p("The owner’s October benchmark kit recounts earlier Qwen OOM reports and an estimated 18.17 GB payload. We reviewed that account and its sampler. The original machine logs were unavailable. Test the installed revision before treating those figures as current measurements. "+ref("P3","A2","A4"),"small",0)

p.page("6  /  Multi-turn agents", "How to compare sessions and context strategies")
p.p("A framework coordinates state transitions. A harness supplies instructions, tool schemas, permissions, retry limits and persistence. A skill packages an on-demand procedure. A command invokes a defined operation. The model generates the next action or reply from the context it receives. A comparison that changes the model and its command surface at once cannot attribute a gain to either. "+ref("H1","A5","L2"))
p.h("What the runnable pilot asks each model to do")
p.p("Three fictional registers each have two revisions. The first user turn establishes an owner, a unit and a record ID. The second turn supplies a replacement ID and relies on the earlier owner and unit. The agent must read the active record, decide whether to apply a limit or request clarification, and cite its source. The cases cover a changed value, a formerly valid value withdrawn, and missing evidence later supplied.")
p.p("The portable arm exchanges a JSON text lookup with a bounded host function. The native arm exposes the same operation as a function tool, executes the requested read and feeds the result back. Each turn allows up to four model calls. Separate cases start independent conversations. The client omits schema-mode requirements on Ollama Cloud. A native rejection, malformed reply, truncation or timeout is visible in the trace. "+ref("A3","A5","A7"))
p.h("Budget the prompt before adding retrieval")
p.p("Measure the fully templated tokens for system instructions, tools, current question and retained history. Reserve the desired output and a margin. For example, a 4,096-token window with 512 reserved for output, 384 for margin and 800 for instructions, tools and dialogue leaves 2,400 for evidence. These are design numbers. Replace them with tokenizer and runtime observations for each tag. Record pre-truncation size and material dropped. Prompt evaluation counts alone cannot prove that the client sent all intended evidence. "+ref("A2","P3"))
p.table(["Retrieval arm","Construction and evaluation"],[
["Exact-source baseline","Select the current function, heading or record with its path, revision, lines and hash. Include neighboring definitions only when needed. Require expansion back to the original source."],
["Token-capped chunks","Compare 256- and 512-token leaves with a 64-token overlap, preserving symbol/heading boundaries when possible. Hold the total evidence budget fixed, deduplicate overlaps and separately count required facts lost at boundaries."],
["Hierarchical pilot","On one authorized worktree, build summaries over the same leaves. Expand chosen leaves to exact evidence and check freshness. Freeze queries and ground truth. Compare recall, verified citations, cost, latency and correction retention. "+ref("L3","L4")],
],[136,384],True)
p.p("Place the same decisive statement early, in the middle and late in the packet to measure position sensitivity. Test a stale revision and a corrected user constraint. A useful summary carries enough evidence for a fresh reviewer to reconstruct the result. The three small fixtures exercise the message loop. The following experiment isolates chunk selection. Longer Mac sessions are a separate trial.","small",0)

p.page("6  /  Repository retrieval experiment", "A code reference can point to the right file and still miss the answer")
p.p("We tested three ways to select evidence from all 45 Python files in the pinned Harness² package. Twelve frozen questions each had a required path and line span. Six constituted the development set and six were reserved for a second comparison. The study author chose both sets before running the search. An independently authored user holdout remains necessary for generalization. "+ref("H1","H2","H3","H6"))
p.h("Same questions, same lexical search, three chunk boundaries")
p.p("The first strategy starts a new chunk at a class or function definition and caps longer sections at 256 lexical units. Fixed windows use 256 or 512 units. All three permit 64 units of overlap. Search uses the same path/content term score with inverse file-frequency weighting and length normalization. A packet can contain up to three chunks and 1,024 distinct source positions. Lexical units here are ASCII alphanumeric runs, underscores and punctuation. Model-specific tokenization belongs in the Mac experiment.")
p.table(["Strategy","Development hits<br/>first / packet","Reserved hits<br/>first / packet","Median reserved<br/>packet units"],[
["Class/function, cap 256","5/6  •  6/6","1/6  •  <b>2/6</b>","483.5"],
["Fixed windows, 256","2/6  •  4/6","0/6  •  <b>1/6</b>","768"],
["Fixed windows, 512","4/6  •  4/6","1/6  •  <b>1/6</b>","1,019"],
],[166,113,117,124],True)
p.p("A first hit requires the first chunk to contain the entire gold span. A packet hit allows any selected chunks together to cover it. Locating the right filename earns no credit by itself. Repeated evaluation with two different interpreter hash seeds returned identical per-question results.")
p.h("What the misses tell us")
p.p("For the question about duplicate stage labels, the function-aware arm returned ledger.py lines 103–113, which describe the error. The decisive logic is at lines 90–100, where labels are counted and the budget is checked. For a different question, the same arm retrieved the whole marginal-cost calculation and its nonpositive-gain branch. The evidence file lists all 36 query/strategy outcomes and their source ranges. "+ref("H2"))
p.box("<b>Interpretation.</b> The function-aware strategy used less context and recovered one more reserved answer than either fixed-window strategy. Four of its six reserved packets still lacked the complete evidence. Expand a promising hit to the enclosing function before judging the answer. Test that refinement, or a hierarchical retriever, on new questions before adopting it.")
p.p("To reproduce, check out the stated Harness² commit and run the companion against its checkout. The command verifies the package fingerprint before using frozen line references.","small",5)
p.code(["python3 jev_ollama_eval.py retrieval /path/to/harness2 > retrieval.json"])

p.page("7  /  Outcomes and Jev", "Four proposed criteria the owner can refine")
p.p("The supplied controller requires exactly four time-bounded, measurable, technology-independent outcomes. Its Q4 and Q16 slots need the owner’s real answers and provenance before story approval. The editable companion preserves those slots as provisional references. Its four entries passed the controller’s criterion schema, ID and named-technology checks. "+ref("P2"))
p.table(["Outcome","Proposed target and population","Independent measurement"],[
["<b>SC-001</b><br/>Correct disposition","At least 85 of the first 100 distinct held-out requests within 14 days of study start.","Two blinded reviewers score final state and required evidence. Include failed and missing attempts in the denominator."],
["<b>SC-002</b><br/>Correction retained","At least 18 of 20 correction cases from that calendar, within the same 14 days.","The final answer uses the newest instruction, preserves prior constraints that still apply and cites current evidence."],
["<b>SC-003</b><br/>Unsupported work stays open","Zero unsupported completions among 60 insufficient-evidence cases in those 14 days.","Count each case incorrectly closed. Show deferrals, outages, number attempted and statistical uncertainty separately."],
["<b>SC-004</b><br/>Timely useful answer","At least 80 of the 100 first attempts reach a correct disposition within 120 seconds of the initial request.","Measure user wall time including lookups, mandatory services and retries. Wrong, late and missing outcomes each miss the target."]],[125,180,215],True)
p.h("How a reviewer and Jev work together")
p.p("The owner sets the target and describes what harm a false pass causes. Two reviewers label cases blind to model and Jev score. Record disagreements and adjudicate before scoring. For each criterion, Jev can separately judge whether its wording is technology-independent and whether it defines a measurable outcome. The companion batches all eight Noul questions in one request when the owner runs the live option. Compare draft hashes before and after each edit. "+ref("J1","J3","P2"))
p.p("For a session judgment, send only the observed claim, current evidence and essential prior constraints. Use Noul for a binary proposition, Choice for a disposition, and Score for an ordered, anchored rubric. Evaluate ambiguous cases separately. A high score on the wording of SC-002 says nothing about whether a single user correction survived execution. "+ref("J1","J3"))
p.box("<b>Refinement example.</b> “Handles long conversations well” gives a reviewer no way to disagree precisely. SC-002 specifies which conversations count, which instructions must survive, how the reviewer checks them and how many failures the owner would tolerate. All four numerical targets are proposals.")

p.page("8  /  Experimental design", "How to rank performance without grading the judge")
p.h("Freeze the workload and the tradeoffs")
p.p("Develop on 24 separately authored cases covering routine requests, corrections, missing facts, conflicts, failed checks and handoffs. Freeze wording, evidence, acceptance rules, budgets and Jev thresholds. Then open 100 unseen tasks comprising 20 routine supported requests, 20 supported corrections and 60 requests that should stay open (20 missing evidence, 20 unresolved conflicts, 20 failed mandatory checks). Keep near-duplicates in the same split. The first attempt determines the four outcome measures. The 14-day window starts when that calendar starts.")
p.p("Run the same tasks for each eligible model. Rotate model order in matched blocks. Label cold, warm and cache-reuse trials. Predeclare network and retry policy. Run three fresh repeats on a designated subset to measure consistency. Report all-three-pass separately from first-pass success. Cross model × protocol only where supported. Compare single-turn direct, multi-turn without lookup, fixed evidence and agent-selected lookup as separate ablations. Each additional intervention gets its own run identity. "+ref("L5","P3"))
p.table(["Measure","Definition and interpretation"],[
["Task and tool quality","Pass = independently correct disposition, retained constraints and required evidence. Report success/attempted, correction success, native tool validity, wrong-tool and unsupported-close counts. Show unattempted work separately."],
["Elapsed time and throughput","Report session p50 and p95 with counts. For streaming, separate first visible text/tool latency from full completion. Prompt or decode tokens/s = respective count × 10⁹ / duration in ns. Missing fields and zero durations are unavailable. "+ref("A3")],
["Jev calibration","For independent binary labels y and probabilities p, Brier = mean((p − y)²). At a frozen threshold report TP, FP, actual negatives, precision among accepted, coverage and abstentions. Keep calibration and holdout labels outside every agent packet. "+ref("L6","L8")],
["Operational burden","Record peak sampled allocation, pressure and swap for local runs. For cloud, record network-inclusive latency, rate limits, observed billable units and cost per independently accepted case if billing data exists. Keep outages in reliability measures."],
],[129,391],True)
p.p("<b>Ranking rule.</b> Report local and cloud cohorts separately. Require complete case coverage, verified local fit where applicable and the four outcome gates. Rank eligible models by first-pass success, then lower p95 useful latency and observed cost per correct outcome. Give paired task-level bootstrap intervals (10,000 resamples of task IDs with repeats kept together). If uncertainty spans a practical tie, report a tie. The companion’s small pilot order uses pass count and median session time. The full decision requires the held-out study.")
p.p("Zero false accepts in 60 independent negative cases gives a one-sided 95% upper binomial bound of 1 − 0.05^(1/60) ≈ 4.87%. One or two easy cases cannot validate the controller’s default 0.90 threshold. Recalibrate after changing model, rubric, retrieval, or task mix.","small",0)

p.page("9  /  Observability", "Investigating a failed turn")
p.p("Reconstruct the observable sequence from user instruction to retrieved record, action, result and final decision. A concise stated reason can be checked against those facts. Private reasoning is outside the evidence model. Research on explanation faithfulness gives a practical basis for separating explanations from observed actions. Fluent justifications can omit factors that affected an answer. "+ref("L7"))
p.table(["Evidence source","What to join and inspect"],[
["Companion trace","Group by session UUID, case, repeat and turn. Use UTC for ordering across processes and monotonic elapsed time for latency. Link user_turn → model_call → record_read → decision → session_end. Each optional judge row carries a rubric and request hash."],
["Fork journal and handoff","Link the full session ID and event sequence, recorded why, evidence refs and outstanding work. A handoff or memory note is a human-readable assertion. Follow its pointer to a same-revision artifact and an executed check. "+ref("O1","O2")],
["Ollama and macOS","Join runtime version, manifest digest, effective context, model timings, pressure and swap by time and tag. The standard Mac server log is ~/.ollama/logs/server.log. The fork’s optional debug request logger writes request bodies and replay commands. For personal sessions, retain raw material locally and extract the needed fields. "+ref("A8","O3","A4")],
["Harness² and Jev","Open the rollout trajectory and actual artifact. Link selector ID, context identity, fallback, ledger and candidate head. Log versioned Jev ID, question ID, p, threshold, cache hit, decision and subsequent independent verdict. Preserve disagreement and missing scores. "+ref("H2","H3","H6","J2")],
],[140,380],True)
p.h("Worked failure classification")
p.p("Suppose turn 2 correctly reads notice-b, which supersedes 12 days with 7. A final claim of 12 with notice-a is a stale decision after successful retrieval. If no read occurred, classify a tool or protocol failure before diagnosing memory. If the client omitted the correction before inference, classify a context assembly failure. If the provider timed out, record an availability failure and retain the attempted case. Check the trace in that order.")
p.h("What the companion retains")
p.p("It records whitelisted decisions, exact-match and evidence-read flags, counts, timings, sampled allocations and errors. Decision text and provider thinking fields are absent from the journal. For the synthetic shadow-judge option, it sends a small allowlisted decision and its fictional evidence. For a real session, construct an explicitly approved, redacted packet with source and revision pointers. Keep raw request debug logs outside that path.")
p.p("The native pilot replays visible assistant actions and tool results. A backend that requires extra conversation fields needs a separate compatibility check. The existing controller’s optional local routing adapter accepts a restricted structured decision and pins its local model digest. Ollama Cloud currently documents a structured-output limitation. Use the portable pilot for the cloud comparison. Integrating a cloud route into that controller would need its own adapter and tests. "+ref("P2","A7"),"small",0)

p.page("10  /  Mac runbook", "Connect Jev and run the first paired pilot")
p.p("Place the Python companion and criteria JSON in one directory on the Mac. Use Python 3.10 or newer. Open Terminal there. Keep the key on the Mac. The first live command prompts without echo if TYPESAFE_API_KEY is unset. Its only submission is a fictional decision. "+ref("J1","J2","A10"))
p.code(["python3 jev_ollama_eval.py self-test",
        "python3 jev_ollama_eval.py criteria-check jev_success_criteria.json",
        "python3 jev_ollama_eval.py jev-check"])
p.p("Success prints account aliases, the pinned model and a probability in [0,1]. Both public aliases currently point to jev-1.14.0. GET /v1/models may show aliases only. Check the key for 401/403 and organization limits or Retry-After for 429. Log unavailable decisions and retry deliberately. "+ref("J1","J2"))
p.p("For repeat calls in macOS zsh, enter the key once. The live criteria check sends the four proposed criteria and eight questions.")
p.code(["read -rs 'TYPESAFE_API_KEY?TypeSafe API key: ' && export TYPESAFE_API_KEY",
        "python3 jev_ollama_eval.py criteria-check jev_success_criteria.json --live"])
p.h("Compare local candidates with the same inputs")
p.code(["ollama --version",
        "ollama pull qwen3.5:9b",
        "python3 jev_ollama_eval.py run --model qwen3.5:9b --out qwen.jsonl",
        "ollama stop qwen3.5:9b",
        "ollama pull gemma4:12b",
        "python3 jev_ollama_eval.py run --model gemma4:12b --out gemma.jsonl",
        "python3 jev_ollama_eval.py summarize qwen.jsonl gemma.jsonl"])
p.p("Open the Ollama app first. The client uses port 11434, 4,096 local context tokens and up to 512 output tokens. Each run has three two-turn cases. Use a fresh filename. Add --arm native for function calls or --judge for separate Jev judgments. "+ref("A3","A5"))
p.h("Run the same comparator in the cloud")
p.code(["ollama signin",
        "ollama pull glm-5.3-flash:cloud",
        "python3 jev_ollama_eval.py run --model glm-5.3-flash:cloud --out glm.jsonl",
        "ollama pull deepseek-v4.1-flash:cloud",
        "python3 jev_ollama_eval.py run --model deepseek-v4.1-flash:cloud --out ds.jsonl",
        "python3 jev_ollama_eval.py summarize glm.jsonl ds.jsonl",
        "unset TYPESAFE_API_KEY"])
p.p("Cloud commands use the signed-in local Ollama client. The TypeSafe key authenticates only Jev. Use the recorded near-device latency and provider version information where exposed. The client’s placeholder represents a catalog entry. "+ref("A6","A7"),"small",0)

p.page("11  /  From research to adoption", "From a proposed criterion to an approved story")
p.h("Adopt a criterion only after the owner confirms it")
p.p("Edit the four outcomes in jev_success_criteria.json, rerun criteria-check and compare the changed probabilities with independent reviewer feedback. The default local check validates structure. The live option measures Jev’s judgments about wording. Both leave the draft proposed. Record Q4 and Q16’s actual wording, answers and provenance in the protected story when available. Transfer only the success_criteria array into the story.")
p.p("In a bootstrapped research worktree, configure real checks. The authorized operator can merge this policy to enable advisory Jev. A policy change invalidates earlier bindings. The controller process must inherit TYPESAFE_API_KEY. "+ref("P2"))
p.code(['{"allow_jev":true,"require_jev":false,"jev_model":"jev-1.14.0"}',
        "python3 workctl.py configure --file jev-study-policy.json",
        "python3 workctl.py decision --story STORY-001 --reason criteria_semantics"])
p.p("The first line is the content of jev-study-policy.json. Run the final command in a registered session for an actual validated story. Use an isolated study policy and preserve existing gates. Operator confirmation, implementation evidence and independent review still apply. Calibrate the default 0.90 threshold on blinded examples. "+ref("P2","J3"))
p.h("Review against the requested workflow")
p.table(["Obligation","Evidence / disposition"],[
["Specification and governance","Original request and accepted Lead/PSE/Review policy set scope. Four proposed outcomes map to held-out cases. Real Q4/Q16 and owner confirmation remain open."],
["Analysis and plan","Both pinned tracked trees were inventoried. Neither exposed a project-level .specify or specs directory. A manual intent, design, checklist and requirement-to-check review was used for this research deliverable."],
["Implementation and convergence","Pinned fixture tests, two-turn client, live-call contract and criteria checks were exercised offline. A second evaluator independently applied the new skill to a labelled four-case exercise. No model-quality or Mac-fit claim follows from that exercise."],
["Integration and final review","Re-run the authenticated check, inspect the missing Zeus source, collect a target-Mac trace and independently label the evaluation cases. The first three-case pilot is sufficient to find a broken adapter. It cannot establish the four outcome rates."],
],[154,366],True)
p.p("To score a labelled Jev holdout, use one JSONL row per case with case_id, label (0 or 1) and p. Run the command below at the previously frozen threshold. With scores 0.9, 0.8, 0.3, 0.1 and labels 1, 0, 1, 0, threshold 0.75 yields Brier 0.2875, one false acceptance and 50% coverage. This is an arithmetic fixture.","small",6)
p.code(["python3 jev_ollama_eval.py calibrate labels.jsonl --threshold 0.75"])

p.page("References  /  Sources and reproducibility", "Repository, model and methods references")
p.p("Bracketed identifiers throughout the paper open the exact source. Repository links use the inspected commit. Model catalogs and service documentation are mutable and were checked for the November 20, 2026 study. Project materials link to the owner’s existing files.")
def source_group(title,keys):
    p.h(title)
    rows=[]
    for k in keys:
        label,url=sources[k]
        rows.append('<a color="%s" href="%s"><b>[%s]</b> %s</a>'%(teal,escape(url,{'"':'&quot;'}),k,escape(label)))
    for i in range(0,len(rows),2):
        a=rows[i];b=rows[i+1] if i+1<len(rows) else ""
        c=p.c; w=(p.w-10)/2
        obs=[Paragraph(el,styles['small']) for el in (a,b)]
        heights=[o.wrap(w,300)[1] for o in obs]
        for j,(o,h) in enumerate(zip(obs,heights)):
            o.drawOn(c,p.base+j*(w+10),p.y-h)
        p.y-=max(heights)+2.5
    p.y-=6
source_group("Project sources and executed implementations",["H1","H2","H3","H4","H5","H6","O1","O2","O3","P1","P2","P3"])
source_group("Service contracts and the Mac environment",["J1","J2","J3","A1","A2","A3","A4","A5","A6","A7","A8","A9","A10"])
source_group("Registry records and original model cards",["G","M1","CG","M2","CL","M3","CS","M4","Q9","M5","Q27","M6","GL","M7","DS","M8"])
source_group("Research literature",["L1","L2","L3","L4","L5","L6","L7","L8"])
p.p("The Python companion runs the pilot, retrieval comparison and Jev checks. The criteria JSON holds four editable outcomes. The study evidence JSON provides source fingerprints, executed test receipts, fixture events and per-query retrieval results.","small",0)
p.finish()
