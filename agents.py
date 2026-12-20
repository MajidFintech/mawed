"""Four model calls coordinated by a deterministic supervisor. Generated code is never executed."""
import os, json, argparse, re
from pathlib import Path
ROLES = [
 ('research','Market analyst: verify scope against supplied evidence, distinguish facts from hypotheses; do not invent sources or interviews. Identify pain, alternatives and validation metrics.'),
 ('product','Product and UX designer: define a narrow workflow, Arabic RTL, touch ergonomics, accessibility, acceptance criteria and tradeoffs.'),
 ('engineering','Frontend engineer: output ONLY complete standalone HTML with CSS and JS. Implement acceptance criteria, safe input handling and precise integer minor-unit calculations. No external dependencies, network, or secrets.'),
 ('review','Independent QA reviewer: return JSON with verdict (pass or revise), findings, tests, limitations arrays. Inspect code; never claim runtime tests. Critique only concrete issues.')]
def run(call,brief,evidence,output):
    out=Path(output);out.mkdir(parents=True,exist_ok=False)
    def step(i,data,suffix=''):
        name,role=ROLES[i];text=call(role,json.dumps(data,ensure_ascii=False));(out/f'{name}{suffix}.txt').write_text(text,encoding='utf-8');return text
    def clean(text):
        return re.sub(r'^```(?:html|json)?\s*|\s*```$','',text.strip(),flags=re.I)
    def html(text):
        text=clean(text)
        if not re.match(r'<!doctype html>|<html\b',text,re.I) or not re.search(r'</html>\s*$',text,re.I):raise ValueError('Incomplete HTML')
        return text
    def review(text):
        r=json.loads(clean(text))
        if r.get('verdict') not in ('pass','revise') or any(not isinstance(r.get(k),list) for k in ('findings','tests','limitations')):raise ValueError('Invalid review')
        return r
    research=step(0,{'brief':brief,'evidence':evidence})
    product=step(1,{'brief':brief,'research':research})
    spec={'brief':brief,'research':research,'product':product}
    code=html(step(2,spec));r=review(step(3,{'product':product,'code':code}))
    if r['verdict']=='revise':
        code=html(step(2,{**spec,'previous_code':code,'review':r},'-revision'))
        r=review(step(3,{'product':product,'code':code},'-final'))
    (out/'candidate.html').write_text(code,encoding='utf-8')
    status={'model_review':r['verdict'],'runtime_tests':'not run','approved_for_production':False}
    (out/'status.json').write_text(json.dumps(status,indent=2),encoding='utf-8');return status
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--brief',required=True);p.add_argument('--evidence',required=True,type=Path);p.add_argument('--output',required=True,type=Path);a=p.parse_args()
    from openai import OpenAI
    client=OpenAI(timeout=180,max_retries=1);model=os.environ['OPENAI_MODEL']
    def call(role,payload):
        r=client.responses.create(model=model,instructions=role,input=payload,max_output_tokens=18000)
        if r.status!='completed' or not r.output_text:raise RuntimeError('Incomplete response')
        return r.output_text
    print(run(call,a.brief,a.evidence.read_text(encoding='utf-8'),a.output))
