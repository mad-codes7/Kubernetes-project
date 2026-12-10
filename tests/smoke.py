import json, urllib.request, urllib.error, os
base=os.getenv("BASE_URL","http://localhost:8000")
def req(path,method="GET",data=None):
    r=urllib.request.Request(base+path,method=method,data=json.dumps(data).encode() if data is not None else None,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(r,timeout=10) as f: return json.load(f)
assert req("/health")["status"]=="ok"
assert len(req("/api/questions"))==5
p="/api/attempts/"+req("/api/attempts","POST")["id"]
assert req(p,"PUT",{"question":0,"answer":2})["answers"]["0"]==2
assert req(p)["answers"]["0"]==2
assert req(p,"POST")["score"]==1
assert req(p,"POST")["score"]==1
try:
    req(p,"PUT",{"question":0,"answer":0})
    raise AssertionError("Accepted edit after submission")
except urllib.error.HTTPError as e: assert e.code==409
print("PASS: health, autosave, resume, scoring, duplicate submit, closed attempt")
