#!/usr/bin/env python3
"""DeepSeek写3款游戏。用户输入<=3: 1需求(user_input_1.txt) 2自动修复回喂(脚本) 3验收README。
轨迹: traces/prompts.jsonl 等效记录(时间/模型/请求/响应摘要/token)，密钥经surrogate不落盘。
可选mitmproxy: mitmdump -p 8080 --set hardump=traces/trace.har 后设HTTPS_PROXY并装CA。"""
import json,sys,os,time,re,urllib.request,urllib.error,subprocess,pathlib
sys.path.insert(0,"/opt/muse/skills/custom-connector-setup/bin")
from dynamic_credentials import add_surrogate_to_request, read_json_response
ROOT=pathlib.Path(__file__).parent; MODEL=os.environ.get("DS_MODEL","deepseek-chat")
class NR(urllib.request.HTTPRedirectHandler):
 def redirect_request(self,*a): raise RuntimeError("redirect refused")
def call(messages):
 payload={"model":MODEL,"messages":messages,"temperature":0.3,"max_tokens":8000}
 req=urllib.request.Request("https://api.deepseek.com/chat/completions",data=json.dumps(payload).encode(),method="POST")
 req.add_header("Content-Type","application/json")
 add_surrogate_to_request(req,"custom.deepseek",allowed_hosts=["api.deepseek.com"])
 t0=time.time()
 try:
  with urllib.request.build_opener(NR()).open(req,timeout=300) as r: resp=read_json_response(r)
 except urllib.error.HTTPError as e:
  resp={"http_status":e.code,"body":e.read().decode(errors="replace")[:2000]}
 with open(ROOT/"traces/prompts.jsonl","a") as f:
  f.write(json.dumps({"ts":time.strftime("%Y-%m-%dT%H:%M:%S%z"),"model":MODEL,"elapsed_s":round(time.time()-t0,1),
   "request_messages":messages,"response":resp},ensure_ascii=False)+"\n")
 if "choices" not in resp: raise SystemExit(f"API失败: {json.dumps(resp)[:500]}")
 return resp["choices"][0]["message"]["content"]
def extract(t):
 m=re.search(r"```(?:html)?\s*(.*?)```",t,re.S); return (m.group(1) if m else t).strip()
def check(html):
 scripts=re.findall(r"<script[^>]*>(.*?)</script>",html,re.S)
 for s in scripts:
  p=subprocess.run(["node","--check","/dev/stdin"],input=s.encode(),capture_output=True)
  if p.returncode: return p.stderr.decode()[:1000]
 return "" if "<html" in html.lower() and scripts else "missing html/script"
GAMES=[("game1-naiwa","点奶蛙大挑战"),("game2-snake","贪吃蛇进化版"),("game3-2048","2048")]
spec=(ROOT/"user_input_1.txt").read_text()
for slug,name in GAMES:
 msgs=[{"role":"system","content":"你是前端游戏工程师，只输出完整单文件HTML代码块。"},
       {"role":"user","content":spec+f"\n现在只写第款：{name}"}]
 for attempt in range(4):
  html=extract(call(msgs)); err=check(html)
  (ROOT/f"games/{slug}.html").write_text(html)
  print(slug,"attempt",attempt,"bytes",len(html),"err",err[:120])
  if not err: break
  msgs+=[{"role":"assistant","content":html},{"role":"user","content":f"【自动修复回喂】语法检查失败，修复后只输出完整HTML：\n{err}"}]
print("done")
