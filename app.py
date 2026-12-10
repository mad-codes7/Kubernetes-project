import os, uuid, socket
from datetime import datetime, timezone, timedelta
from flask import Flask, request, jsonify, send_from_directory
import psycopg
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
app=Flask(__name__)
VERSION=os.getenv("APP_VERSION","v1")
QUESTIONS=[{"text":"What is 3² + 4²?","options":["7","12","25","49"]},{"text":"Which tool packages applications?","options":["Docker","Git","SQL","HTML"]},{"text":"What manages container replicas?","options":["CSS","Kubernetes","HTTP","DNS"]},{"text":"Which database is relational?","options":["Docker","k6","PostgreSQL","Git"]},{"text":"What runs automated CI checks?","options":["GitHub Actions","HTML","TCP","CSS"]}]
KEY=[2,0,1,2,0]
def db():
    return psycopg.connect(os.environ["DATABASE_URL"],row_factory=dict_row)
def init(c):
    c.execute("SELECT pg_advisory_xact_lock(81723)")
    c.execute("CREATE TABLE IF NOT EXISTS attempts (id uuid PRIMARY KEY, deadline timestamptz NOT NULL, answers jsonb NOT NULL DEFAULT '{}'::jsonb, score integer)")
@app.get("/")
def home(): return send_from_directory("static","index.html")
@app.get("/health")
def health():
    with db() as c: c.execute("SELECT 1")
    return jsonify(status="ok",version=VERSION,pod=socket.gethostname())
@app.get("/live")
def live(): return jsonify(status="ok")
@app.get("/api/questions")
def questions(): return jsonify(QUESTIONS)
@app.post("/api/attempts")
def start():
    aid=uuid.uuid4()
    with db() as c:
        init(c)
        c.execute("INSERT INTO attempts(id,deadline) VALUES(%s,%s)",(aid,datetime.now(timezone.utc)+timedelta(minutes=20)))
    return jsonify(id=str(aid)),201
@app.route("/api/attempts/<uuid:aid>",methods=["GET","PUT","POST"])
def attempt(aid):
    with db() as c:
        row=c.execute("SELECT * FROM attempts WHERE id=%s FOR UPDATE",(aid,)).fetchone()
        if not row: return jsonify(error="Attempt not found"),404
        if request.method=="PUT":
            if row["score"] is not None or datetime.now(timezone.utc)>=row["deadline"]: return jsonify(error="Attempt closed"),409
            data=request.get_json(silent=True) or {}
            q,a=data.get("question"),data.get("answer")
            if type(q)!=int or type(a)!=int or not 0<=q<len(KEY) or not 0<=a<4: return jsonify(error="Invalid answer"),400
            row["answers"][str(q)]=a
            c.execute("UPDATE attempts SET answers=%s WHERE id=%s",(Jsonb(row["answers"]),aid))
        if request.method=="POST" and row["score"] is None:
            if datetime.now(timezone.utc)>=row["deadline"]: return jsonify(error="Deadline passed"),409
            row["score"]=sum(row["answers"].get(str(i))==a for i,a in enumerate(KEY))
            c.execute("UPDATE attempts SET score=%s WHERE id=%s",(row["score"],aid))
        return jsonify(id=str(aid),deadline=row["deadline"].isoformat(),answers=row["answers"],score=row["score"],version=VERSION,pod=socket.gethostname())
