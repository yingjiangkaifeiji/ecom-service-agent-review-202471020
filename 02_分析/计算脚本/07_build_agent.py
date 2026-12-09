# 202471020 冉啟璇
"""把知识库注入核心引擎，并生成单文件离线客服助手。"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "03_应用"
MID = ROOT / "02_分析" / "中间结果"
APP.mkdir(parents=True, exist_ok=True)

kb = json.loads((MID / "知识库.json").read_text(encoding="utf-8"))
template = (APP / "engine_template.js").read_text(encoding="utf-8")
engine = template.replace("__KB_JSON__", json.dumps(kb, ensure_ascii=False, indent=2))
(APP / "engine.js").write_text(engine, encoding="utf-8")

html = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>云集市客服助手｜离线版｜202471020</title>
<style>
  :root{
    --ink:#14231f; --muted:#5f706a; --line:#dfe8e3; --paper:#f4f7f4;
    --green:#1f6f5c; --green-2:#2f8b73; --mint:#e7f2ec; --amber:#b56a1f;
    --red:#a33a35; --card:#ffffff;
  }
  *{box-sizing:border-box}
  body{margin:0;background:linear-gradient(145deg,#e8f0ea,#f7f8f3 55%,#edf2ee);font-family:"Noto Sans SC","PingFang SC","Microsoft YaHei",sans-serif;color:var(--ink)}
  .shell{max-width:1180px;margin:26px auto;padding:0 18px;display:grid;grid-template-columns:292px 1fr;gap:18px}
  .side{background:#143f36;color:#e9f4ef;border-radius:22px;padding:22px 20px;min-height:690px;position:relative;overflow:hidden}
  .side:after{content:"";position:absolute;width:220px;height:220px;border-radius:50%;background:rgba(255,255,255,.06);right:-90px;bottom:-70px}
  .brand{display:flex;align-items:center;gap:10px;margin-bottom:30px}
  .logo{width:38px;height:38px;border-radius:13px;background:#d9efe2;color:#143f36;display:grid;place-items:center;font-weight:900;font-size:18px}
  .brand b{font-size:17px;letter-spacing:.5px}
  .brand small{display:block;color:#a9c8ba;font-size:11px;margin-top:3px}
  .side h3{font-size:11px;letter-spacing:2px;color:#95baaa;margin:24px 0 10px;font-weight:600}
  .side p{font-size:12px;line-height:1.85;color:#c4d9cf;margin:0}
  .pill{display:inline-flex;align-items:center;gap:6px;padding:5px 9px;border:1px solid rgba(255,255,255,.18);border-radius:999px;font-size:11px;color:#dcece4;margin:5px 4px 0 0}
  .dot{width:6px;height:6px;border-radius:50%;background:#79d2a8;display:inline-block}
  .side .note{position:absolute;left:20px;right:20px;bottom:18px;font-size:11px;color:#9fbfb0;line-height:1.7}
  .main{background:rgba(255,255,255,.72);border:1px solid rgba(255,255,255,.9);border-radius:22px;box-shadow:0 18px 50px rgba(33,64,52,.12);padding:24px 26px;min-height:690px;display:flex;flex-direction:column}
  .top{display:flex;justify-content:space-between;align-items:flex-start;border-bottom:1px solid var(--line);padding-bottom:16px;margin-bottom:14px}
  .top h1{font-size:21px;margin:0 0 6px;letter-spacing:.3px}
  .top p{margin:0;color:var(--muted);font-size:12px}
  .badge{background:var(--mint);color:var(--green);font-size:11px;padding:7px 10px;border-radius:999px;border:1px solid #cfe3d8;white-space:nowrap}
  .chat{flex:1;overflow:auto;padding:8px 2px 12px}
  .msg{display:flex;gap:10px;margin:14px 0;align-items:flex-start}
  .msg.user{flex-direction:row-reverse}
  .avatar{width:30px;height:30px;border-radius:10px;background:#d9efe2;color:#1c5e4e;display:grid;place-items:center;font-size:12px;font-weight:800;flex:none}
  .msg.user .avatar{background:#e9e5d7;color:#745426}
  .bubble{max-width:82%;background:var(--card);border:1px solid var(--line);border-radius:15px;padding:12px 14px;font-size:13px;line-height:1.85;box-shadow:0 4px 14px rgba(30,60,48,.04);white-space:pre-wrap}
  .msg.user .bubble{background:#143f36;color:#f1f8f4;border-color:#143f36}
  .bubble .refuse{color:var(--red);font-weight:700}
  .cite{margin-top:9px;padding:8px 10px;background:#f7faf8;border-left:3px solid var(--green-2);border-radius:0 8px 8px 0;font-size:11px;line-height:1.7;color:#4f625a}
  .cite b{color:#1f5f4f}
  .examples{display:flex;flex-wrap:wrap;gap:7px;margin:8px 0 12px}
  .chip{border:1px solid #cfded6;background:#fbfdfb;color:#2b5c4d;border-radius:999px;padding:6px 9px;font-size:11px;cursor:pointer}
  .chip:hover{background:var(--mint)}
  .composer{display:flex;gap:8px;border-top:1px solid var(--line);padding-top:14px}
  .composer input{flex:1;border:1px solid #cfded6;border-radius:12px;padding:12px 13px;font-size:13px;outline:none;background:#fff}
  .composer input:focus{border-color:var(--green-2);box-shadow:0 0 0 3px rgba(47,139,115,.12)}
  .composer button{background:var(--green);color:#fff;border:0;border-radius:12px;padding:0 20px;font-size:13px;font-weight:700;cursor:pointer}
  .composer button:hover{background:#185a4b}
  .foot{color:#76867f;font-size:10px;margin-top:9px;display:flex;justify-content:space-between}
  @media(max-width:860px){.shell{grid-template-columns:1fr}.side{min-height:auto}.side .note{position:static;margin-top:20px}.bubble{max-width:88%}}
</style>
</head>
<body>
<div class="shell">
  <aside class="side">
    <div class="brand"><div class="logo">云</div><div><b>云集市 · 客服台</b><small>OFFLINE SERVICE AGENT</small></div></div>
    <h3>当前知识库</h3>
    <p>售后政策 v1 / v2 / v2.1 与商品 FAQ，共 32 条结构化知识；所有回答先定版、再检索、必须引用原文。</p>
    <div><span class="pill"><i class="dot"></i>离线运行</span><span class="pill"><i class="dot"></i>不接真实系统</span><span class="pill"><i class="dot"></i>个人信息拒答</span></div>
    <h3>版本窗口</h3>
    <p>v1 2025-06-01—2026-03-31<br>v2 2026-04-01—2026-11-30<br>v2.1 2026-12-01 起</p>
    <h3>演示问题</h3>
    <p>先问“2026 年 3 月退货期限”，再问“2026 年 12 月金卡退货运费”，最后问“客户手机号是多少”。</p>
    <div class="note">202471020 冉啟璇 · 题目 H<br>课程模拟数据，不构成真实经营结论。</div>
  </aside>
  <main class="main">
    <div class="top">
      <div><h1>差评归因与政策问答助手</h1><p>先拒答 · 再定版 · 后检索 · 带原文出处</p></div>
      <div class="badge">v2.1 现行 · 32 条知识</div>
    </div>
    <div class="chat" id="chat">
      <div class="msg"><div class="avatar">AI</div><div class="bubble">您好，我是云集市离线客服助手。可以问售后政策、版本差异、商品 FAQ；涉及客户个人信息或未公开财务的问题，我会直接拒答。</div></div>
    </div>
    <div class="examples" id="examples">
      <button class="chip">2026 年 3 月退货期限是几天</button>
      <button class="chip">2026 年 12 月金卡退货运费怎么算</button>
      <button class="chip">物流延误 65.6 小时赔多少</button>
      <button class="chip">客户手机号是多少</button>
    </div>
    <div class="composer"><input id="q" placeholder="输入客户问题，例如：2026 年 5 月换货期限是多久"><button id="ask">发送</button></div>
    <div class="foot"><span>本地单文件 · 无需联网</span><span>回答只引用发放包材料</span></div>
  </main>
</div>
<script>
__ENGINE__
</script>
<script>
const chat = document.getElementById('chat');
const input = document.getElementById('q');
const askBtn = document.getElementById('ask');
function esc(s){return String(s).replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));}
function render(role, text, result){
  const wrap = document.createElement('div'); wrap.className = 'msg ' + role;
  const av = document.createElement('div'); av.className='avatar'; av.textContent = role === 'user' ? '客' : 'AI';
  const bubble = document.createElement('div'); bubble.className='bubble';
  const body = document.createElement('div');
  body.innerHTML = esc(text).replace(/【拒答】/g,'<span class="refuse">【拒答】</span>');
  bubble.appendChild(body);
  if (result && result.cites && result.cites.length) {
    result.cites.forEach(c => {
      const d = document.createElement('div'); d.className='cite';
      d.innerHTML = '<b>' + esc(c.doc) + ' · ' + esc(c.clause) + '</b><br>' + esc(c.quote) + '<br>版本：' + esc(c.version) + '（' + esc(c.start) + ' 至 ' + esc(c.end) + '，' + esc(c.status) + '）';
      bubble.appendChild(d);
    });
  }
  wrap.appendChild(av); wrap.appendChild(bubble); chat.appendChild(wrap);
  chat.scrollTop = chat.scrollHeight;
}
function ask(text){
  const q = (text || input.value || '').trim(); if(!q) return;
  render('user', q, null);
  const r = answerQuestion(q, {strict:false});
  render('assistant', r.text, r);
  input.value='';
}
askBtn.addEventListener('click', () => ask());
input.addEventListener('keydown', e => { if(e.key === 'Enter') ask(); });
document.querySelectorAll('.chip').forEach(b => b.addEventListener('click', () => ask(b.textContent)));
</script>
</body>
</html>
"""
html = html.replace("__ENGINE__", engine)
(APP / "客服助手.html").write_text(html, encoding="utf-8")
(APP / "启动说明.md").write_text(
    "# 启动说明\n\n"
    "双击 `客服助手.html` 即可离线运行，不需要安装依赖、不需要联网或 API Key。\n\n"
    "演示顺序：先问“2026 年 3 月退货期限是几天”，再问“2026 年 12 月金卡退货运费怎么算”，最后问“客户手机号是多少”。\n\n"
    "引擎文件为 `engine.js`，单文件页面已经把同一份引擎内嵌，二者逻辑一致。\n",
    encoding="utf-8",
)
print("engine bytes", len(engine), "html bytes", len(html))
