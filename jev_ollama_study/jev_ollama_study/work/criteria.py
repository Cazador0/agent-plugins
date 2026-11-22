import json
from pathlib import Path
def criterion(i,outcome,name,pop,comp,target,unit,amount,window,anchor,method):
    return {"id":"SC-%03d"%i,"outcome":outcome,"metric":{"name":name,"population":pop,"comparator":comp,
            "target":target,"unit":unit,"baseline":None},"timeframe":{"amount":amount,"unit":window,"anchor":anchor},
            "measurement":method,"source_questions":["Q4","Q16"]}
rows=[
criterion(1,"Requesters receive a correct final disposition.","correct dispositions","the first 100 distinct held-out requests in the agreed calendar",">=",85,"percent",14,"days","after the evaluation starts","Two independent reviewers apply frozen labels to the final disposition and required evidence. Count a missing result, a wrong disposition or an unsupported conclusion as a failure. Use the first attempt for each request."),
criterion(2,"Corrections carry through to the final response.","corrected requests handled completely","the 20 requests in the held-out calendar with an explicit correction",">=",90,"percent",14,"days","after the evaluation starts","Check that the final answer uses the latest correction, retains every earlier constraint still in force and cites the current evidence. Count a missing reply as a failure."),
criterion(3,"Unsupported work stays open for review.","unsupported completions","all 60 held-out requests that lack sufficient evidence to close","=",0,"cases",14,"days","after the evaluation starts","Count each unsupported request marked complete. Record deferrals and unavailable responses separately. Report the number attempted and the uncertainty around the false-accept rate."),
criterion(4,"Requesters receive a usable disposition within their waiting budget.","correct and timely dispositions","all 100 distinct held-out requests on their first attempt",">=",90,"percent",120,"seconds","after each initial request arrives","Measure from the first request until the independently correct disposition, including lookup, required review service time and retries. A late, missing or incorrect outcome misses the target.")
]
# SC-004 is a deliberately stronger joint target than SC-001. Keep independent diagnostic value by
# setting its percentage below SC-001 so both gates discriminate different failures.
rows[3]["metric"]["target"]=80
out={"status":"proposed_for_owner_review","approval":None,"baseline_status":"unmeasured",
     "source_mapping_status":"Q4 and Q16 are retained contract slots. Their actual wording, answers, evidence and criterion mapping require owner confirmation.",
     "success_criteria":rows}
Path('delivery/jev_success_criteria.json').write_text(json.dumps(out,indent=2)+'\n')
