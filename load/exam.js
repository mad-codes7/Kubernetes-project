import http from 'k6/http';
import {check,sleep} from 'k6';
export const options={vus:20,duration:'30s'};
const base=__ENV.BASE_URL||'http://localhost:8000';
const headers={'Content-Type':'application/json'};
export default function(){
 const start=http.post(base+'/api/attempts',null,{headers});
 if(!check(start,{'start 201':r=>r.status===201}))return;
 const p=base+'/api/attempts/'+start.json('id');
 check(http.get(base+'/api/questions'),{'questions 200':r=>r.status===200});
 check(http.put(p,JSON.stringify({question:0,answer:2}),{headers}),{'save 200':r=>r.status===200});
 sleep(1);
 check(http.post(p,null,{headers}),{'score correct':r=>r.status===200&&r.json('score')===1});
}
