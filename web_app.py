"""
医疗器械电气安全自动测试与报告系统 — Web 交互界面
启动: python web_app.py  →  浏览器 http://127.0.0.1:5002
"""

import sys, os
from pathlib import Path
os.chdir(Path(__file__).parent)

from flask import Flask, render_template_string, request, jsonify, send_file

# 项目模块
from data_model import TestReport
from generate_mock_data import generate_mock_data
from judge_engine import judge_batch
from excel_loader import load_from_excel, save_to_excel
from report_generator import build_report
from gb9706_limits import list_all_items

app = Flask(__name__)

HTML = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1.0">
<title>电气安全自动测试与报告</title>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+SC:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
	<script>
	(function(){
	var s=document.createElement('script');
	s.src='https://cdn.bootcdn.net/ajax/libs/Chart.js/4.4.0/chart.umd.min.js';
	s.onerror=function(){
	var f=document.createElement('script');
	f.src='https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js';
	document.head.appendChild(f);
	};
	document.head.appendChild(s);
	})();
	</script>
<style>
  :root{
    --bg:#f5f5f7;
    --card:#ffffff;
    --text:#1d1d1f;
    --text2:#86868b;
    --accent:#0071e3;
    --green:#34c759;
    --red:#ff3b30;
    --amber:#ff9500;
    --border:#e5e5ea;
    --shadow:0 2px 12px rgba(0,0,0,0.06);
    --shadow-lg:0 8px 30px rgba(0,0,0,0.08);
    --radius:16px;
    --radius-sm:10px;
    --font:'Noto Sans SC',-apple-system,BlinkMacSystemFont,sans-serif;
    --mono:'JetBrains Mono','SF Mono',monospace;
  }
  *{margin:0;padding:0;box-sizing:border-box}
  body{font-family:var(--font);background:var(--bg);color:var(--text);min-height:100vh;-webkit-font-smoothing:antialiased}
  .nav{background:rgba(255,255,255,0.72);backdrop-filter:saturate(180%) blur(20px);-webkit-backdrop-filter:saturate(180%) blur(20px);border-bottom:1px solid var(--border);padding:0 28px;height:48px;display:flex;align-items:center;justify-content:space-between;position:sticky;top:0;z-index:100}
  .nav .logo{font-size:18px;font-weight:700;color:var(--text);letter-spacing:-0.02em}
  .nav .logo span{color:var(--accent)}
  .container{max-width:1100px;margin:0 auto;padding:32px 24px 48px}
  h1{font-size:32px;font-weight:700;letter-spacing:-0.02em;margin-bottom:6px}
  .subtitle{font-size:16px;color:var(--text2);margin-bottom:32px}
  .actions{display:flex;gap:10px;flex-wrap:wrap;margin-bottom:24px;align-items:center}
  .btn{display:inline-flex;align-items:center;gap:6px;padding:10px 22px;border-radius:20px;font-size:14px;font-weight:500;border:none;cursor:pointer;font-family:var(--font);transition:all 0.15s;background:#fff;color:var(--text);box-shadow:var(--shadow)}
  .btn:hover{transform:translateY(-1px);box-shadow:var(--shadow-lg)}
  .btn:active{transform:scale(0.98)}
  .btn-primary{background:var(--accent);color:#fff}
  .btn-primary:hover{background:#0077ed}
  .btn-outline{background:#fff;border:1px solid var(--border)}
  .btn-outline:hover{border-color:var(--accent);color:var(--accent)}
  .btn:disabled{opacity:0.4;cursor:not-allowed;transform:none}
  .status-text{font-size:13px;color:var(--text2);margin-left:auto}
  .grid-2{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-bottom:20px}
  .card{background:var(--card);border-radius:var(--radius);padding:24px;box-shadow:var(--shadow)}
  .card-title{font-size:13px;font-weight:600;color:var(--text2);text-transform:uppercase;letter-spacing:0.06em;margin-bottom:16px}
  .metrics{display:grid;grid-template-columns:repeat(3,1fr);gap:12px;text-align:center}
  .metric .val{font-size:34px;font-weight:700;font-family:var(--mono);letter-spacing:-0.03em}
  .metric .val.accent{color:var(--accent)}.metric .val.green{color:var(--green)}.metric .val.red{color:var(--red)}
  .metric .lbl{font-size:12px;color:var(--text2);margin-top:6px}
  .gauge-wrap{width:120px;height:120px;margin:16px auto 0;position:relative}
  .gauge-wrap svg{transform:rotate(-90deg)}
  .gauge-wrap .g-text{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:var(--mono);font-size:24px;font-weight:700}
  .chart-box{height:260px}
  .data-card{overflow-x:auto}
  table{width:100%;border-collapse:collapse;font-size:12.5px}
  th{text-align:left;padding:10px 12px;border-bottom:2px solid var(--border);color:var(--text2);font-weight:500;font-size:11px;text-transform:uppercase;letter-spacing:0.04em}
  td{padding:9px 12px;border-bottom:1px solid #f0f0f5;font-family:var(--mono);font-size:12px}
  tr.fail td{color:var(--red)}
  .tag{display:inline-block;padding:2px 8px;border-radius:12px;font-size:11px;font-weight:600}
  .tag-pass{background:rgba(52,199,89,0.12);color:var(--green)}
  .tag-fail{background:rgba(255,59,48,0.12);color:var(--red)}
  #spinner{margin:12px 0;display:none;height:2px;background:linear-gradient(90deg,transparent,var(--accent),transparent);animation:scan 1.4s ease-in-out infinite}
  #spinner.on{display:block}
  @keyframes scan{0%{transform:translateX(-100%)}100%{transform:translateX(400%)}}
  @media(max-width:760px){.grid-2{grid-template-columns:1fr}.metrics{grid-template-columns:repeat(3,1fr)}}
</style>
</head>
<body>
<nav class="nav"><div class="logo"><span>MedTest</span> Studio</div></nav>
<div class="container">
  <h1>电气安全自动测试</h1>
  <p class="subtitle">GB 9706.1-2020 有源医疗器械检测与报告生成</p>

  <div class="actions">
    <button class="btn btn-primary" onclick="generate()">生成模拟数据并分析</button>
    <button class="btn btn-outline" onclick="document.getElementById('upload').click()">上传 Excel 文件</button>
    <input type="file" id="upload" accept=".xlsx,.xls" onchange="upload(this)" hidden>
    <button class="btn btn-outline" id="btn-pdf" disabled onclick="window.open('/api/report','_blank')">下载 PDF 报告</button>
    <span class="status-text" id="status">就绪</span>
  </div>
  <div id="spinner"></div>

  <div class="grid-2">
    <div class="card">
      <div class="card-title">判定结果</div>
      <div class="metrics">
        <div class="metric"><div class="val accent" id="mt-total">--</div><div class="lbl">检测总数</div></div>
        <div class="metric"><div class="val green" id="mt-pass">--</div><div class="lbl">合格</div></div>
        <div class="metric"><div class="val red" id="mt-fail">--</div><div class="lbl">不合格</div></div>
      </div>
      <div class="gauge-wrap">
        <svg viewBox="0 0 120 120"><circle cx="60" cy="60" r="52" fill="none" stroke="var(--border)" stroke-width="8"/><circle cx="60" cy="60" r="52" fill="none" stroke="var(--green)" stroke-width="8" stroke-linecap="round" id="g-arc" stroke-dasharray="326.7" stroke-dashoffset="326.7"/></svg>
        <div class="g-text" id="g-text">--%</div>
      </div>
    </div>
    <div class="card">
      <div class="card-title">各项目合格率</div>
      <div class="chart-box"><canvas id="chart"></canvas></div>
    </div>
  </div>

  <div class="card data-card">
    <div class="card-title">检测数据明细</div>
    <table><thead><tr><th>样本编号</th><th>测试项目</th><th>实测值</th><th>限值</th><th>判定</th><th>条款</th></tr></thead><tbody id="tb"><tr><td colspan="6" style="text-align:center;color:var(--text2);padding:40px">点击按钮开始分析</td></tr></tbody></table>
  </div>
</div>

<script>
async function generate(){
  await api('/api/generate',{method:'POST'});
}
async function upload(inp){
  if(!inp.files[0])return;
  const f=new FormData();f.append('file',inp.files[0]);
  await api('/api/upload',{method:'POST',body:f});
}
async function api(path,opts={}){
  document.getElementById('spinner').classList.add('on');
  document.getElementById('status').textContent='分析中...';
  try{
    const r=await fetch(path,opts);
    if(!r.ok)throw new Error((await r.json()).error||'Error');
    const d=await r.json();
    render(d);
    document.getElementById('status').textContent='分析完成';
  }catch(e){
    document.getElementById('status').textContent='错误: '+e.message;
    alert(e.message);
  }finally{
    document.getElementById('spinner').classList.remove('on');
  }
}
function render(d){
  document.getElementById('mt-total').textContent=d.total;
  document.getElementById('mt-pass').textContent=d.pass_count;
  document.getElementById('mt-fail').textContent=d.fail_count;
  const rate=d.pass_rate||0;
  document.getElementById('g-arc').setAttribute('stroke-dashoffset',326.7*(1-rate/100));
  document.getElementById('g-arc').style.stroke=rate>=90?'var(--green)':rate>=70?'var(--amber)':'var(--red)';
  document.getElementById('g-text').textContent=rate.toFixed(0)+'%';
  document.getElementById('btn-pdf').disabled=false;

  const tb=document.getElementById('tb');
  tb.innerHTML='';
  (d.records||[]).forEach(r=>{
    const tr=document.createElement('tr');
    if(r.result==='FAIL')tr.className='fail';
    tr.innerHTML='<td>'+h(r.sample_id)+'</td><td>'+h(r.test_item)+'</td><td>'+h(r.measured_value)+' '+h(r.unit)+'</td><td>'+h(r.operator_sign)+' '+h(r.limit_value)+' '+h(r.unit)+'</td><td><span class="tag '+(r.result==='PASS'?'tag-pass':'tag-fail')+'">'+h(r.result)+'</span></td><td>'+h(r.clause)+'</td>';
    tb.appendChild(tr);
  });

  if(window._chart)window._chart.destroy();
  try{const ctx=document.getElementById('chart').getContext('2d');const items=d.item_stats||[];window._chart=new Chart(ctx,{type:'bar',data:{labels:items.map(i=>i.name),datasets:[{data:items.map(i=>i.rate),backgroundColor:items.map(i=>i.rate>=90?'#34c759':i.rate>=70?'#ff9500':'#ff3b30'),borderRadius:6}]},options:{responsive:true,maintainAspectRatio:false,plugins:{legend:{display:false}},scales:{x:{ticks:{color:'#86868b',font:{size:10}},grid:{display:false}},y:{min:0,max:100,ticks:{color:'#86868b',callback:v=>v+'%'},grid:{color:'#f0f0f5'}}}}})}catch(e){console.warn('Chart.js failed, skip:',e.message)}
}
function h(v){return v==null?'-':String(v)}
</script>
</body>
</html>'''


@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/api/generate", methods=["POST"])
def api_generate():
    try:
        out_dir = Path("output")
        out_dir.mkdir(parents=True, exist_ok=True)

        records = generate_mock_data(n_samples=3)
        records = judge_batch(records)

        report = TestReport(lab_name="MedTest Studio", records=records)
        build_report(report, str(out_dir / "report.pdf"))
        save_to_excel(records, str(out_dir / "results.xlsx"))

        from data_model import Result
        groups = {}
        for r in records:
            item = r.test_item
            if item not in groups:
                groups[item] = {"total": 0, "pass": 0}
            groups[item]["total"] += 1
            if r.result == Result.PASS:
                groups[item]["pass"] += 1
        item_stats = [{"name": k, "rate": round(v["pass"]/v["total"]*100, 1) if v["total"] else 0} for k, v in groups.items()]

        return jsonify({
            "total": len(records),
            "pass_count": sum(1 for r in records if r.result.value == "PASS"),
            "fail_count": sum(1 for r in records if r.result.value == "FAIL"),
            "pass_rate": report.pass_rate,
            "item_stats": item_stats,
            "records": [{"sample_id": r.sample_id, "test_item": r.test_item, "measured_value": r.measured_value, "unit": r.unit, "limit_value": r.limit_value, "operator_sign": r.operator_sign, "result": r.result.value if r.result else "N/A", "clause": r.clause or "-"} for r in records],
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/upload", methods=["POST"])
def api_upload():
    try:
        f = request.files.get("file")
        if not f:
            return jsonify({"error": "No file"}), 400
        out_dir = Path("output")
        out_dir.mkdir(parents=True, exist_ok=True)
        up = out_dir / "uploaded.xlsx"
        f.save(str(up))

        records = load_from_excel(str(up))
        records = judge_batch(records)
        report = TestReport(lab_name="MedTest Studio", records=records)
        build_report(report, str(out_dir / "report.pdf"))
        save_to_excel(records, str(out_dir / "results.xlsx"))

        from data_model import Result
        groups = {}
        for r in records:
            item = r.test_item
            if item not in groups:
                groups[item] = {"total": 0, "pass": 0}
            groups[item]["total"] += 1
            if r.result == Result.PASS:
                groups[item]["pass"] += 1
        item_stats = [{"name": k, "rate": round(v["pass"]/v["total"]*100, 1) if v["total"] else 0} for k, v in groups.items()]

        return jsonify({
            "total": len(records),
            "pass_count": sum(1 for r in records if r.result.value == "PASS"),
            "fail_count": sum(1 for r in records if r.result.value == "FAIL"),
            "pass_rate": report.pass_rate,
            "item_stats": item_stats,
            "records": [{"sample_id": r.sample_id, "test_item": r.test_item, "measured_value": r.measured_value, "unit": r.unit, "limit_value": r.limit_value, "operator_sign": r.operator_sign, "result": r.result.value if r.result else "N/A", "clause": r.clause or "-"} for r in records],
        })
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


@app.route("/api/report", methods=["GET"])
def api_report():
    p = Path("output/report.pdf")
    if not p.exists():
        return jsonify({"error": "未生成报告"}), 404
    return send_file(str(p), mimetype="application/pdf", download_name="GB9706_检测报告.pdf")


if __name__ == "__main__":
    import socket
    def _lan_ip():
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except Exception:
            return "127.0.0.1"

    host = "0.0.0.0"
    lan = _lan_ip()

    # 屏蔽 Flask 开发服务器警告，让启动输出更干净
    import logging
    logging.getLogger("werkzeug").setLevel(logging.ERROR)

    print("\n" + "=" * 56)
    print("  MedTest Studio — GB 9706.1 电气安全自动测试系统")
    print("=" * 56)
    print(f"  本机访问:  http://127.0.0.1:5002")
    print(f"  局域网访问: http://{lan}:5002")
    print("=" * 56)
    print("  按 Ctrl+C 停止服务\n")
    app.run(debug=False, port=5002, host=host)
