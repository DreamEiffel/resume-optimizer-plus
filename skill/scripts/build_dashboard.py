#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build_dashboard.py — 简历优化师技能的交付层渲染器。

读取 AI 生成的结构化分析结果 (analysis.json) 与可选投递记录 (applications.json)，
渲染出一个**自包含**的交互式 HTML 求职仪表板。所有交互逻辑基于浏览器 localStorage +
原生 JavaScript；「交给 AI 重新分析」按钮会打包当前简历 / JD / MBTI，复制为提示词，
供使用者贴回自己的 agent（如「简历优化师」）重跑 AI——无需任何 API Key、零配置。不依赖任何外部 CDN。

用法:
    python build_dashboard.py --analysis analysis.json \
                               [--applications applications.json] \
                               --output dashboard.html
"""
import argparse
import json
import os
import sys

TEMPLATE = r"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>🎯 AI简历优化师 · 个人求职系统</title>
<style>
  :root{
    --paper:#f3ecdc; --paper-2:#faf6ea; --card:#fdfbf4;
    --ink:#2b2b2b; --ink-soft:#4a443c; --muted:#8c8070;
    --line:#e3d8c2; --line-soft:#efe7d6;
    --vermilion:#9e2b25; --vermilion-soft:#f2e2de; --vermilion-line:#d9b6b0;
    --jade:#4f6151; --jade-soft:#e7ede8;
    --ok:#3f6f4a; --ok-bg:#e7f0e8;
    --bad:#9e2b25; --bad-bg:#f2e2de;
    --radius:10px; --shadow:0 1px 5px rgba(70,50,20,.07);
    --serif:"Songti SC","STSong","Noto Serif CJK SC","SimSun",serif;
    --sans:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
  }
  *{box-sizing:border-box}
  body{margin:0;background:
      radial-gradient(circle at 18% 12%, rgba(158,43,37,.04), transparent 40%),
      radial-gradient(circle at 82% 88%, rgba(79,97,81,.05), transparent 42%),
      var(--paper);
    color:var(--ink);
    font-family:var(--sans); line-height:1.75; font-size:15px}
  .wrap{max-width:1040px;margin:0 auto;padding:28px 22px 60px}
  h1,h2,h3{margin:0 0 12px;font-family:var(--serif);font-weight:700;letter-spacing:.5px}
  h2{font-size:20px;color:var(--ink);border-left:4px solid var(--vermilion);padding-left:12px}
  h3{font-size:16px;color:var(--ink-soft);margin-top:14px}
  .card{background:var(--card);border-radius:var(--radius);box-shadow:var(--shadow);
    padding:22px 24px;margin-bottom:20px;border:1px solid var(--line-soft);
    border-top:3px solid var(--vermilion-line)}
  .head{display:flex;align-items:center;gap:26px;flex-wrap:wrap}
  .seal{width:62px;height:62px;flex:0 0 auto;border-radius:8px;background:var(--vermilion);
    color:#f7efe4;display:flex;align-items:center;justify-content:center;
    font-family:var(--serif);font-weight:700;font-size:15px;line-height:1.15;text-align:center;
    box-shadow:inset 0 0 0 2px rgba(247,239,228,.35);letter-spacing:1px}
  .title{font-size:26px;font-weight:700;font-family:var(--serif);letter-spacing:1px}
  .sub{color:var(--muted);font-size:13px;margin-top:5px;line-height:1.6}
  .ring{position:relative;width:150px;height:150px;flex:0 0 auto}
  .ring svg{transform:rotate(-90deg)}
  .ring .num{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;
    flex-direction:column;font-family:var(--serif)}
  .ring .num b{font-size:34px;color:var(--vermilion)}
  .ring .num span{font-size:12px;color:var(--muted)}
  label{display:block;font-size:13px;color:var(--muted);margin:12px 0 5px;font-family:var(--serif)}
  input,textarea,select{width:100%;padding:10px 12px;border:1px solid var(--line);
    border-radius:8px;font-size:14px;font-family:var(--sans);background:#fffdf8;color:var(--ink);
    transition:.15s}
  input:focus,textarea:focus,select:focus{outline:none;border-color:var(--vermilion);
    box-shadow:0 0 0 3px var(--vermilion-soft)}
  textarea{min-height:130px;resize:vertical}
  .row{display:flex;gap:14px;flex-wrap:wrap}
  .row > div{flex:1;min-width:180px}
  button{cursor:pointer;border:none;border-radius:8px;padding:10px 18px;font-size:14px;
    font-weight:600;background:var(--vermilion);color:#f7efe4;transition:.15s;font-family:var(--sans)}
  button:hover{filter:brightness(1.06)}
  button.ghost{background:#fff;color:var(--vermilion);border:1px solid var(--vermilion-line)}
  button.ghost:hover{background:var(--vermilion-soft)}
  button.danger{background:transparent;color:var(--bad);border:1px solid var(--vermilion-line)}
  .tag{display:inline-block;border-radius:4px;padding:4px 11px;font-size:13px;margin:4px 8px 4px 0;
    border:1px solid var(--line)}
  .tag.ok{background:var(--ok-bg);color:var(--ok);border-color:#cfe3d2}
  .tag.bad{background:var(--bad-bg);color:var(--bad);border-color:var(--vermilion-line)}
  .tag.blue{background:var(--jade-soft);color:var(--jade);border-color:#cdddd2}
  .quote{background:#fbf6ea;border-left:4px solid var(--jade);padding:13px 15px;
    border-radius:6px;color:var(--ink-soft);font-size:14px}
  .grid2{display:grid;grid-template-columns:1fr 1fr;gap:18px}
  .grid2 > div{background:#fbf6ea;border:1px solid var(--line-soft);border-radius:8px;padding:14px 16px}
  .star-card{background:#fbf6ea;border:1px solid var(--line-soft);border-radius:8px;padding:15px;margin-bottom:12px}
  .star-card .orig{background:#fffdf8;border:1px solid var(--line);border-radius:6px;padding:11px;font-size:13px;color:var(--ink-soft);white-space:pre-wrap}
  .star-card .rew{background:#fff; border:1px dashed var(--vermilion);border-radius:6px;padding:11px;font-size:14px;white-space:pre-wrap;margin-top:9px;color:var(--ink)}
  .imp{margin-top:6px;color:var(--jade);font-size:13px}
  .imp::before{content:"↳ 改进：";font-weight:700}
  .pri{display:inline-block;font-size:11px;padding:1px 8px;border-radius:3px;margin-left:8px;font-family:var(--sans)}
  .pri.high{background:var(--bad-bg);color:var(--bad)}
  .pri.mid{background:#f0e6cf;color:#8a6d2f}
  .pri.low{background:var(--jade-soft);color:var(--jade)}
  .tabs{display:flex;gap:6px;margin-bottom:16px;border-bottom:1px solid var(--line);
    flex-wrap:wrap;padding-bottom:0}
  .tabs button{background:transparent;color:var(--muted);border:none;border-bottom:3px solid transparent;
    border-radius:0;padding:9px 14px;font-weight:600;font-family:var(--serif);letter-spacing:1px}
  .tabs button.active{color:var(--vermilion);border-bottom-color:var(--vermilion)}
  .fu{display:flex;align-items:flex-end;gap:10px;flex-wrap:wrap}
  .fu .stage{flex:1;min-width:120px;text-align:center}
  .fu .bar{background:var(--jade);border-radius:6px 6px 0 0;color:#f7efe4;font-weight:700;padding:7px 0}
  .fu .lab{font-size:12px;color:var(--muted);margin-top:5px}
  table{width:100%;border-collapse:collapse;font-size:14px}
  th,td{text-align:left;padding:9px 11px;border-bottom:1px solid var(--line-soft)}
  th{color:var(--muted);font-weight:600;font-size:13px;font-family:var(--serif)}
  .collapse > summary{cursor:pointer;font-weight:600;color:var(--vermilion);font-family:var(--serif);
    letter-spacing:1px;list-style:none}
  .collapse > summary::-webkit-details-marker{display:none}
  .collapse > summary::before{content:"▾ ";}
  .collapse[open] > summary::before{content:"▴ ";}
  .hidden{display:none}
  .promptbox{width:100%;min-height:160px;margin-top:10px;background:#fffdf8;border:1px dashed var(--vermilion-line);
    border-radius:8px;padding:12px;font-size:13px;color:var(--ink-soft);white-space:pre-wrap;font-family:var(--sans)}
  .toast{position:fixed;left:50%;bottom:30px;transform:translateX(-50%);
    background:var(--ink);color:#f7efe4;padding:11px 20px;border-radius:10px;font-size:14px;
    opacity:0;transition:.25s;pointer-events:none;z-index:50;font-family:var(--sans)}
  .toast.show{opacity:1}
  @media(max-width:680px){.grid2{grid-template-columns:1fr}.head{gap:16px}}
</style>
</head>
<body>
<div class="wrap" id="app"></div>
<div class="toast" id="toast"></div>

<script>
const SEED = __DATA__;
const KEYS = {profile:"profile", resume:"resume", jd:"jd", analysis:"analysis", apps:"applications"};
// 安全存储层：在沙箱 iframe（预览面板）/ file:// 等禁用 localStorage 的环境下降级为内存存储，
// 避免 load() 抛 SecurityError 导致整页空白。
const _mem = {};
const store = {
  getItem(k){ try{ return localStorage.getItem(k); }catch(e){ return (k in _mem)?_mem[k]:null; } },
  setItem(k,v){ try{ localStorage.setItem(k,v); }catch(e){ _mem[k]=v; } },
  removeItem(k){ try{ localStorage.removeItem(k); }catch(e){ delete _mem[k]; } }
};
function load(){
  const out = JSON.parse(JSON.stringify(SEED));
  // 优先级：若 SEED 已含非空数据（来自 Skill 渲染），则不再读 localStorage，
  // 避免上一次实验的旧简历/JD 覆盖本次结果。
  const seedHasData = (out.resume && out.resume.length) || (out.jd && out.jd.length);
  if(!seedHasData){
    for(const k in KEYS){
      const v = store.getItem("ro_"+KEYS[k]);
      if(v){ try{ out[KEYS[k]] = JSON.parse(v); }catch(e){} }
    }
  }
  if(!out.applications) out.applications = [];
  return out;
}
function save(){
  const d = window.__D__;
  store.setItem("ro_profile", JSON.stringify(d.profile));
  store.setItem("ro_resume", JSON.stringify(d.resume));
  store.setItem("ro_jd", JSON.stringify(d.jd));
  store.setItem("ro_analysis", JSON.stringify(d.analysis));
  store.setItem("ro_applications", JSON.stringify(d.applications));
}
const esc = s => (s==null?"":String(s)).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
const STAGES = ["简历过筛","一面","二面","三面","HR面","Offer"];
const FAIL = ["拒信","默拒"];
const mbtis=["ISTJ","ISFJ","INFJ","INTJ","ISTP","ISFP","INFP","INTP","ESTP","ESFP","ENFP","ENTP","ESTJ","ESFJ","ENFJ","ENTJ","未填写"];
// 浏览器内可本地读取：纯文本直接读，PDF/Word 走前端解析（尽力而为，离线可用）
const UP_EXT = [".txt",".text",".markdown",".json",".csv",".tsv",".html",".htm",".log",".yaml",".yml",".pdf",".doc",".docx",".docm"];
const BIN_EXT = [".pdf",".doc",".docx",".docm"];

function ringSVG(pct){
  const r=58,c=2*Math.PI*r, off=c*(1-pct/100);
  return `<svg width="140" height="140"><circle cx="70" cy="70" r="${r}" fill="none" stroke="#e5e7eb" stroke-width="12"/>`+
    `<circle cx="70" cy="70" r="${r}" fill="none" stroke="var(--brand)" stroke-width="12" stroke-linecap="round" stroke-dasharray="${c.toFixed(1)}" stroke-dashoffset="${off.toFixed(1)}"/>`+
    `<text x="70" y="92" text-anchor="middle" font-size="26" font-weight="700" fill="var(--brand)" transform="rotate(90 70 70)">${pct}%</text></svg>`;
}
function render(){
  const d = window.__D__ = load();
  const a = d.analysis||{};
  const m = a.mbtiAnalysis||{};
  const app = document.getElementById("app");
  let html = "";
  // 模块1 头部
  html += `<div class="card head"><div class="seal">求职<br>锦囊</div><div class="ring">${ringSVG(a.matchScore||0)}</div>`+
    `<div><div class="title">简历优化师 · 个人求职系统</div>`+
    `<div class="sub">执笔为剑，落墨成舟 · 数据仅存于本地浏览器</div></div></div>`;
  // 模块2 个人档案 —— 已移除（姓名/学校/专业/年级不再单独维护）
  // 模块3 简历与JD
  html += `<div class="card collapse"><details open><summary>简历与 JD 文本（Skill 已自动填入，浏览器内仍可手动编辑）</summary>`+
    `<label>简历文本</label><textarea id="t_resume">${esc(d.resume)}</textarea>`+
    `<label>JD 文本</label><textarea id="t_jd">${esc(d.jd)}</textarea>`+
    `<div style="margin-top:10px;display:flex;gap:10px;align-items:center;flex-wrap:wrap">`+
    `<button id="btnAnalyze" onclick="reAnalyze()">交给 AI 重新分析</button>`+
    `<button class="ghost" onclick="updateTexts()">仅保存文本</button>`+
    `<span id="analyzeState" class="sub"></span></div>`+
    `<div class="sub" style="margin-top:6px">改简历 / JD 或切换 MBTI 后，点「交给 AI 重新分析」会打包当前内容，复制为提示词贴给「简历优化师」即可重跑（无需任何 Key）。</div>`+
    `<div id="promptWrap"></div>`+
    `</details></div>`;
  // 分析中心（Tab 化：匹配度 / 竞争力优劣势 / 简历优化 / MBTI 适配 / 面试准备）
  html += `<div class="card"><h2>📊 综合分析中心</h2>`+
    `<div class="tabs" id="anaTabs">`+
      `<button id="tab_match" onclick="switchTab('match')">🎯 匹配度</button>`+
      `<button id="tab_comp" onclick="switchTab('comp')">💪 竞争力优劣势</button>`+
      `<button id="tab_tune" onclick="switchTab('tune')">🛠 简历优化</button>`+
      `<button id="tab_mbti" onclick="switchTab('mbti')">🧬 MBTI 适配</button>`+
      `<button id="tab_interview" onclick="switchTab('interview')">🎤 面试准备</button>`+
    `</div>`+
    `<div id="anaPanel"></div></div>`;
  // 模块8 投递追踪
  html += `<div class="card"><h2>投递追踪器</h2><div class="row">`+
    `<div><label>公司名</label><input id="a_company" placeholder="如 字节跳动"></div>`+
    `<div><label>岗位类型</label><input id="a_position" placeholder="如 数据分析实习生"></div>`+
    `<div><label>结果</label><select id="a_result">${STAGES.concat(FAIL).map(r=>`<option>${r}</option>`).join("")}</select></div>`+
    `<div style="display:flex;align-items:flex-end"><button onclick="addApp()">记录本次投递</button></div></div>`+
    `<table style="margin-top:12px"><thead><tr><th>日期</th><th>公司</th><th>岗位</th><th>结果</th><th></th></tr></thead><tbody id="appBody"></tbody></table></div>`;
  // 模块9 复盘
  html += `<div class="card"><h2>复盘报告</h2><div id="reviewBox"></div>`+
    `<button class="ghost" onclick="renderReview()">生成 / 刷新复盘报告</button></div>`;
  // 模块10 数据管理
  html += `<div class="card"><h2>数据管理</h2><div class="row" style="align-items:center">`+
    `<button class="ghost" onclick="exportData()">导出数据 (JSON)</button>`+
    `<button class="ghost" onclick="document.getElementById('imp').click()">导入数据</button>`+
    `<input id="imp" type="file" accept="application/json" class="hidden" onchange="importData(this)">`+
    `<button class="danger" onclick="clearAll()">清空所有数据</button></div>`+
    `<div class="sub" style="margin-top:8px">导出 / 导入为 JSON，便于备份与分享；清空需二次确认。</div></div>`;
  app.innerHTML = html;
  syncTabs(); renderTab(); renderApps(); renderReview(true);
  window.__tab__ = window.__tab__||"match";
  window.__introKey__ = "short";
}
// ---------- 分析中心 Tab ----------
function syncTabs(){
  const t=window.__tab__||"match";
  ["match","comp","tune","mbti","interview"].forEach(id=>{const b=document.getElementById("tab_"+id);if(b)b.classList.toggle("active",id===t);});
}
function switchTab(k){ window.__tab__=k; syncTabs(); renderTab(); }
function renderTab(){
  const a=window.__D__.analysis||{};
  const t=window.__tab__||"match";
  const box=document.getElementById("anaPanel"); if(!box) return;
  let h="";
  if(t==="match"){
    const matched=(a.matchedKeywords||[]).map(k=>`<span class="tag ok" title="${esc(k.evidence||"")}">${esc(k.word)} ✓</span>`).join("");
    const missing=(a.missingKeywords||[]).map(k=>`<span class="tag bad">${esc(k.word)} · JD${k.frequency||""}次</span>`).join("");
    // 雷达图 SVG
    const rs=a.radarScores||{};
    const dims=Object.keys(rs);
    if(dims.length){
      const W=380, H=380, cx=190, cy=190, r=130, n=dims.length;
      const angle=i=>((2*Math.PI)/n)*i;
      // 数据多边形
      let poly="";
      for(let i=0;i<n;i++){
        const val=(rs[dims[i]]||0)/100;
        const x=cx+Math.cos(angle(i))*r*val, y=cy+Math.sin(angle(i))*r*val;
        poly+=`${x.toFixed(1)},${y.toFixed(1)} `;
      }
      // 网格环
      let rings="";
      for(let pct=25;pct<=100;pct+=25){
        let pts=""; const pr=r*pct/100;
        for(let i=0;i<n;i++) pts+=`${(cx+Math.cos(angle(i))*pr).toFixed(1)},${(cy+Math.sin(angle(i))*pr).toFixed(1)} `;
        rings+=`<polygon points="${pts.trim()}" fill="none" stroke="#e0d6c2" stroke-width="0.8"/>`;
      }
      // 轴线
      let axes="";
      for(let i=0;i<n;i++) axes+=`<line x1="${cx}" y1="${cy}" x2="${(cx+Math.cos(angle(i))*r).toFixed(1)}" y2="${(cy+Math.sin(angle(i))*r).toFixed(1)}" stroke="#e0d6c2" stroke-width="0.8"/>`;
      // 标签（水平放置，按左右自动选锚点）
      let labels="";
      for(let i=0;i<n;i++){
        const lr=r+30, lx=cx+Math.cos(angle(i))*lr, ly=cy+Math.sin(angle(i))*lr;
        const a=angle(i);
        // 水平锚点
        const cosA=Math.cos(a), sinA=Math.sin(a);
        let anchor="middle", dx=0;
        if(cosA>0.2){ anchor="start"; dx=4; }
        else if(cosA<-0.2){ anchor="end"; dx=-4; }
        // 垂直微调
        let dyName="0.4em", dyScore="16";
        if(sinA<-0.6){ dyName="-0.5em"; dyScore="14"; }
        else if(sinA>0.6){ dyName="1.3em"; dyScore="18"; }
        labels+=`<text x="${(lx+dx).toFixed(1)}" y="${ly.toFixed(1)}" text-anchor="${anchor}" font-size="12" fill="var(--ink-soft)" font-family="var(--serif)" transform="rotate(90,${(lx+dx).toFixed(1)},${ly.toFixed(1)})"><tspan dy="${dyName}">${esc(dims[i])}</tspan><tspan x="${(lx+dx).toFixed(1)}" dy="${dyScore}" font-size="11" fill="var(--vermilion)" font-weight="700">${rs[dims[i]]||0}</tspan></text>`;
      }
      const radar=`<div class="ring" style="width:${W}px;height:${H}px;flex:0 0 auto;margin:0 auto;aspect-ratio:1/1">
        <svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="xMidYMid meet" style="width:100%;height:100%;display:block">${rings}${axes}
          <polygon points="${poly.trim()}" fill="rgba(158,43,37,0.13)" stroke="var(--vermilion)" stroke-width="2" stroke-linejoin="round"/>
          ${labels}</svg></div>`;
      h+=`<div style="display:flex;align-items:flex-start;gap:24px;flex-wrap:wrap;margin-bottom:10px">`+
        `<div style="flex:0 0 auto;min-width:180px"><div style="font-size:40px;font-weight:800;color:var(--vermilion)">${a.matchScore||0}%<span style="font-size:14px;color:var(--muted)"> 综合匹配度</span></div>`+
        `<div style="height:8px;background:#e5e7eb;border-radius:6px;overflow:hidden;margin:6px 0"><div style="height:100%;width:${a.matchScore||0}%;background:var(--vermilion)"></div></div></div>`+
        `<div style="flex:1 1 400px;min-width:380px;display:flex;justify-content:center">${radar}</div></div>`+
        `<div class="quote" style="margin:8px 0 14px">${esc(a.radarAnalysis||"")}</div>`;
    } else {
      h+=`<div style="font-size:40px;font-weight:800;color:var(--vermilion)">${a.matchScore||0}%<span style="font-size:14px;color:var(--muted)"> 综合匹配度</span></div>`+
        `<div style="height:8px;background:#e5e7eb;border-radius:6px;overflow:hidden;margin:6px 0 14px"><div style="height:100%;width:${a.matchScore||0}%;background:var(--vermilion)"></div></div>`;
    }
    h+=`<h3>已命中关键词</h3><div>${matched||'<span class="sub">无</span>'}</div>`+
      `<h3>缺失关键词</h3><div>${missing||'<span class="sub">无</span>'}</div>`+
      `<h3>HR 3 秒诊断</h3><div class="quote">${esc(a.hrDiagnosis||"")}</div>`;
  } else if(t==="comp"){
    const c=a.competitiveness||{};
    const summary=c.summary?`<div class="quote" style="margin-bottom:14px">${esc(c.summary)}</div>`:"";
    const strs=(c.strengths||[]).map(s=>`<li><b>${esc(s.point||"")}</b>${s.detail?`：${esc(s.detail)}`:""}`+
      (s.evidence?`<div class="sub">佐证：${esc(s.evidence)}</div>`:"")+`</li>`).join("");
    const weaks=(c.weaknesses||[]).map(s=>`<li><b>${esc(s.point||"")}</b>${s.detail?`：${esc(s.detail)}`:""}`+
      (s.impact?`<div class="sub">影响：${esc(s.impact)}</div>`:"")+
      (s.improvement?`<div class="imp">${esc(s.improvement)}</div>`:"")+`</li>`).join("");
    h+= summary+`<div class="grid2"><div><h3>优势竞争力</h3><ul>${strs||'<span class="sub">暂无</span>'}</ul></div>`+
      `<div><h3>待补 / 劣势</h3><ul>${weaks||'<span class="sub">暂无</span>'}</ul></div></div>`;
  } else if(t==="tune"){
    const adv=(a.resumeAdvice||[]).map(x=>{
      const pri=x.priority==="高"?"high":(x.priority==="中"?"mid":"low");
      const pr=x.priority?`<span class="pri ${pri}">${esc(x.priority)}</span>`:"";
      return `<div class="star-card" style="margin-bottom:10px"><div style="font-weight:700">📌 ${esc(x.aspect||"")}${pr}</div>`+
        `<div class="sub" style="margin:4px 0"><b>改法：</b>${esc(x.action||"")}</div>`+
        `<div class="sub"><b>为什么：</b>${esc(x.reason||"")}</div></div>`;
    }).join("");
    const stars=(a.starResults||[]).map((s,i)=>`<div class="star-card" style="margin-bottom:10px"><div style="font-weight:700;margin-bottom:6px">${esc(s.title||("经历"+(i+1)))}</div>`+
      `<div class="orig">原始：${esc(s.original||"")}</div>`+
      `<div class="rew">重构：${esc(s.rewritten||"")}</div>`+
      `<div style="margin-top:8px">${(s.transferable||[]).map(tt=>`<span class="tag blue">${esc(tt)}</span>`).join("")}`+
      `<button class="ghost" style="float:right" onclick="copyText(${i})">复制</button></div></div>`).join("");
    h+=`<h3>🛠 简历调整建议</h3>${adv||'<div class="sub">暂无</div>'}`+
      `<h3 style="margin-top:14px">⭐ STAR 经历重构</h3>${stars||'<div class="sub">暂无</div>'}`;
  } else if(t==="mbti"){
    const m=a.mbtiAnalysis||{};
    const mb=window.__D__.profile||{};
    h+=`<div class="row" style="align-items:flex-end;margin-bottom:12px"><div style="flex:0 0 240px"><label>我的 MBTI 类型</label>`+
      `<select id="p_mbti" onchange="onMbtiChange()">${mbtis.map(g=>`<option ${g==(mb.mbti||"未填写")?"selected":""}>${g}</option>`).join("")}</select></div>`+
      `<button onclick="saveMbti()">保存类型</button></div>`;
    if(m.provided){
      const lvlColor={"高":"var(--ok)","中":"#d97706","低":"var(--bad)"}[m.fitLevel]||"var(--muted)";
      h+=`<div>适配度评级：<b style="color:${lvlColor}">${esc(m.fitLevel)}</b></div>`+
        `<div class="sub" style="margin:6px 0">${esc(m.rolePortrait||"")}</div>`+
        `<h3>优势发挥方向</h3><ul>${(m.strengths||[]).map(s=>`<li>${esc(s)}</li>`).join("")}</ul>`+
        `<h3>面试盲区与应对</h3><ul>${(m.blindSpots||[]).map(b=>`<li><b>${esc(b.weakness)}</b> → ${esc(b.strategy)}</li>`).join("")}</ul>`;
    } else {
      h+=`<div class="quote">💡 填写你的 MBTI 性格类型（如 INTJ、ENFP 等），可获得更精准的性格适配分析和面试建议。</div>`;
    }
  } else if(t==="interview"){
    const si=a.selfIntroduction||{};
    h+=`<div class="tabs" style="margin-bottom:8px"><button id="it1" class="active" onclick="switchIntro('short')">1 分钟版</button>`+
      `<button id="it2" onclick="switchIntro('long')">3 分钟版</button></div>`+
      `<div id="introBox" class="quote" style="white-space:pre-wrap">${esc(si.short||"")}</div>`+
      `<h3 style="margin-top:14px">追问预案</h3>`;
    const fqs=a.followUpQuestions||[];
    // 按 category 分组
    const cats={}; fqs.forEach(q=>{const c=q.category||"常规"; if(!cats[c]) cats[c]=[]; cats[c].push(q);});
    const catKeys=Object.keys(cats);
    // 分类二级 Tab
    if(catKeys.length>1){
      window.__fqCat__=window.__fqCat__||catKeys[0];
      h+=`<div class="tabs" style="margin-bottom:10px">`;
      catKeys.forEach(c=>{
        const cls=window.__fqCat__===c?"active":"";
        h+=`<button id="fq_${c}" class="${cls}" onclick="switchFq('${c}')">${c==='刁钻'?'🔥':c==='深度'?'🔍':'📋'} ${c}</button>`;
      });
      h+=`</div>`;
      h+=`<div id="fqList"></div>`;
    } else {
      h+=fqs.map(q=>cardFq(q)).join("");
    }
  }
  box.innerHTML=h;
  if(t==="interview"){ const cats=Object.keys((a.followUpQuestions||[]).reduce((m,q)=>{m[q.category||"常规"]=1;return m;},{})); if(cats.length>1) renderFq(); }
}
function saveMbti(){
  const d=window.__D__; d.profile = Object.assign({}, d.profile, {mbti:val("p_mbti")});
  save(); toast("MBTI 类型已保存");
}
function updateTexts(){
  const d=window.__D__; d.resume=val("t_resume"); d.jd=val("t_jd");
  if(document.getElementById("p_mbti")) d.profile=Object.assign({},d.profile,{mbti:val("p_mbti")});
  save();
  toast("文本已保存；点「交给 AI 重新分析」可重新生成报告");
}
// 编辑（上传/手改）后：仅保存文本，真正的 AI 重分析由使用者把内容贴回 agent 完成
function afterEdit(){
  updateTexts();
  toast("已保存；改完点「交给 AI 重新分析」即可重算");
}
// 修改 MBTI 后：保存类型（真正的性格重算由 agent 完成）
function onMbtiChange(){
  saveMbti();
  toast("MBTI 类型已保存；点「交给 AI 重新分析」可结合新类型重算");
}
// ---------- 交给 AI 重新分析：打包当前简历/JD/MBTI 为提示词（零 Key、零配置）----------
function buildPrompt(resume, jd, mbti){
  const has = mbti && mbti!=="未填写";
  const schema = '{"matchScore":0-100整数,"matchedKeywords":[{"word":"","evidence":"简历中的原文佐证","frequency":整数}],"missingKeywords":[{"word":"JD要求但简历缺失","frequency":整数}],"hrDiagnosis":"HR 3秒视角的一段诊断","competitiveness":{"summary":"总体竞争力评语","strengths":[{"point":"优势点","detail":"说明","evidence":"简历原文佐证"}],"weaknesses":[{"point":"劣势点","detail":"说明","impact":"对求职影响","improvement":"可落地改进建议"}]},"resumeAdvice":[{"aspect":"简历调整方面","priority":"高/中/低","action":"具体改法","reason":"为何有效"}],"mbtiAnalysis":{"provided":true/false,"fitLevel":"高/中/低","rolePortrait":"","strengths":[""],"blindSpots":[{"weakness":"","strategy":""}]},"starResults":[{"title":"经历X - 补强方向：","original":"","rewritten":"S..T..A..R..","transferable":[""]}],"selfIntroduction":{"short":"1分钟版","long":"3分钟版"},"followUpQuestions":[{"question":"面试官可能追问","answerFramework":"备答思路"}]}';
  let sys = "你是资深互联网 HR + 简历辅导教练。请把候选人简历与目标 JD 做语义匹配（同义词也算命中，如『用户增长』≈『拉新』），用 STAR 法则重写经历，结合 MBTI 给性格适配建议，预测面试追问。重点给出丰富的竞争力分析：① 竞争力总评；② 优势竞争力（point/detail/evidence）；③ 劣势/待补（point/detail/impact/improvement，improvement 要具体到字句级改法）；④ 简历调整建议（aspect/priority/action/reason，按优先级排序）。只输出一个严格的 JSON 对象，不要 markdown 代码块、不要多余解释。JSON 结构必须是：" + schema;
  sys += has ? "。候选人已提供 MBTI，请把 mbtiAnalysis.provided 设为 true 并给出适配分析。" : "。候选人未提供 MBTI，请把 mbtiAnalysis.provided 设为 false，其余字段留空数组/字符串。";
  const user = "【MBTI】" + (has?mbti:"未填写") + "\n\n【简历】\n" + resume + "\n\n【目标 JD】\n" + jd;
  return {system:sys, user:user};
}
function copyRaw(t){
  try{ if(navigator.clipboard&&navigator.clipboard.writeText) return navigator.clipboard.writeText(t); }catch(e){}
  const ta=document.createElement("textarea"); ta.value=t; document.body.appendChild(ta); ta.select();
  try{ document.execCommand("copy"); }catch(e){} ta.remove();
}
async function reAnalyze(){
  const d=window.__D__;
  const resume=val("t_resume").trim(), jd=val("t_jd").trim();
  const mbti=document.getElementById("p_mbti")?val("p_mbti"):((d.profile&&d.profile.mbti)||"未填写");
  d.resume=resume; d.jd=jd; d.profile=Object.assign({},d.profile,{mbti}); save();
  if(!resume||!jd){ toast("请先填写 / 上传简历和 JD"); return; }
  const p=buildPrompt(resume,jd,mbti);
  const full = "请用「简历优化师」技能，按以下输入重新分析并重生成仪表板：\n\n"+p.system+"\n\n"+p.user;
  // 复制到剪贴板（优先异步 API，失败回退 execCommand）
  let copied=false;
  try{ if(navigator.clipboard&&navigator.clipboard.writeText){ await navigator.clipboard.writeText(full); copied=true; } }catch(e){}
  if(!copied) copyRaw(full);
  // 在页面内展示提示词，便于手动复制 / 检查
  const wrap=document.getElementById("promptWrap");
  if(wrap) wrap.innerHTML = `<div class="sub" style="margin-top:10px">已打包并${copied?"复制":"生成"}提示词 ✓ 贴给「简历优化师」即可重新分析：</div>`+
    `<textarea class="promptbox" readonly onclick="this.select()">${esc(full)}</textarea>`;
  toast("已复制提示词，贴给「简历优化师」即可重新分析");
}
// ---------- 浏览器内文件解析（纯前端、离线可用，不依赖任何 CDN）----------
function winAnsi(b){
  const T={0x80:"€",0x82:"‚",0x83:"ƒ",0x84:"„",0x85:"…",0x86:"†",0x87:"‡",0x88:"ˆ",0x89:"‰",0x8a:"Š",0x8b:"‹",0x8c:"Œ",0x8e:"Ž",0x91:"‘",0x92:"’",0x93:"“",0x94:"”",0x95:"•",0x96:"–",0x97:"—",0x98:"˜",0x99:"™",0x9a:"š",0x9b:"›",0x9c:"œ",0x9e:"ž",0x9f:"Ÿ",0xa0:" ",0xa1:"¡",0xa2:"¢",0xa3:"£",0xa4:"¤",0xa5:"¥",0xa6:"¦",0xa7:"§",0xa8:"¨",0xa9:"©",0xaa:"ª",0xab:"«",0xac:"¬",0xad:"­",0xae:"®",0xaf:"¯",0xb0:"°",0xb1:"±",0xb2:"²",0xb3:"³",0xb4:"´",0xb5:"µ",0xb6:"¶",0xb7:"·",0xb8:"¸",0xb9:"¹",0xba:"º",0xbb:"»",0xbc:"¼",0xbd:"½",0xbe:"¾",0xbf:"¿",0xc0:"À",0xc1:"Á",0xc2:"Â",0xc3:"Ã",0xc4:"Ä",0xc5:"Å",0xc6:"Æ",0xc7:"Ç",0xc8:"È",0xc9:"É",0xca:"Ê",0xcb:"Ë",0xcc:"Ì",0xcd:"Í",0xce:"Î",0xcf:"Ï",0xd0:"Ð",0xd1:"Ñ",0xd2:"Ò",0xd3:"Ó",0xd4:"Ô",0xd5:"Õ",0xd6:"Ö",0xd7:"×",0xd8:"Ø",0xd9:"Ù",0xda:"Ú",0xdb:"Û",0xdc:"Ü",0xdd:"Ý",0xde:"Þ",0xdf:"ß",0xe0:"à",0xe1:"á",0xe2:"â",0xe3:"ã",0xe4:"ä",0xe5:"å",0xe6:"æ",0xe7:"ç",0xe8:"è",0xe9:"é",0xea:"ê",0xeb:"ë",0xec:"ì",0xed:"í",0xee:"î",0xef:"ï",0xf0:"ð",0xf1:"ñ",0xf2:"ò",0xf3:"ó",0xf4:"ô",0xf5:"õ",0xf6:"ö",0xf7:"÷",0xf8:"ø",0xf9:"ù",0xfa:"ú",0xfb:"û",0xfc:"ü",0xfd:"ý",0xfe:"þ",0xff:"ÿ"};
  return T[b]||String.fromCharCode(b);
}
async function inflateRaw(bytes, fmt){
  const ds=new DecompressionStream(fmt||'deflate-raw');
  const stream=new Blob([bytes]).stream();
  const buf=await new Response(stream.pipeThrough(ds)).arrayBuffer();
  return new Uint8Array(buf);
}
function decodeXmlEntities(s){
  return s.replace(/&lt;/g,"<").replace(/&gt;/g,">").replace(/&quot;/g,'"').replace(/&apos;/g,"'")
    .replace(/&#(\d+);/g,(m,n)=>String.fromCodePoint(+n))
    .replace(/&#x([0-9A-Fa-f]+);/g,(m,n)=>String.fromCodePoint(parseInt(n,16)))
    .replace(/&amp;/g,"&");
}
// DOCX: 解析 ZIP + 解压 word/document.xml
function parseZip(bytes){
  const dv=new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let eocd=-1;
  for(let i=bytes.length-22;i>=0;i--){ if(dv.getUint32(i,true)===0x06054b50){eocd=i;break;} }
  if(eocd<0) throw new Error("不是有效的 Office 文档");
  const cdCount=dv.getUint16(eocd+10,true);
  let cdOff=dv.getUint32(eocd+16,true);
  const out={};
  for(let n=0;n<cdCount;n++){
    if(dv.getUint32(cdOff,true)!==0x02014b50) break;
    const method=dv.getUint16(cdOff+10,true);
    const compSize=dv.getUint32(cdOff+20,true);
    const fnLen=dv.getUint16(cdOff+28,true);
    const exLen=dv.getUint16(cdOff+30,true);
    const cmLen=dv.getUint16(cdOff+32,true);
    const lho=dv.getUint32(cdOff+42,true);
    const name=new TextDecoder().decode(bytes.subarray(cdOff+46,cdOff+46+fnLen));
    const lfnLen=dv.getUint16(lho+26,true);
    const lexLen=dv.getUint16(lho+28,true);
    const dataStart=lho+30+lfnLen+lexLen;
    out[name]={method, comp:bytes.subarray(dataStart,dataStart+compSize)};
    cdOff+=46+fnLen+exLen+cmLen;
  }
  return out;
}
async function extractDocx(file){
  const bytes=new Uint8Array(await file.arrayBuffer());
  const entries=parseZip(bytes);
  const doc=entries["word/document.xml"];
  if(!doc) throw new Error("未找到 word/document.xml");
  let raw=doc.comp;
  if(doc.method===8) raw=await inflateRaw(doc.comp,'deflate-raw');
  let xml=new TextDecoder("utf-8").decode(raw);
  let text=xml.replace(/<w:p\b[^>]*>/g,"\n").replace(/<w:tab\b[^>]*>/g,"\t").replace(/<[^>]+>/g,"");
  text=decodeXmlEntities(text);
  return text.replace(/\n{3,}/g,"\n\n").replace(/[ \t]+\n/g,"\n").trim();
}
// PDF: 解压 FlateDecode 流 + 抽取 Tj/TJ 文本（尽力而为）
function parseToUnicode(text){
  const map=new Map();
  let m, re=/beginbfchar([\s\S]*?)endbfchar/g;
  while((m=re.exec(text))){
    const body=m[1]; let p, pr=/<([0-9A-Fa-f]+)>\s+<([0-9A-Fa-f]+)>/g;
    while((p=pr.exec(body))) map.set(parseInt(p[1],16),String.fromCodePoint(parseInt(p[2],16)));
  }
  let m2, re2=/beginbfrange([\s\S]*?)endbfrange/g;
  while((m2=re2.exec(text))){
    const body=m2[1]; let r, rr=/<([0-9A-Fa-f]+)>\s+<([0-9A-Fa-f]+)>\s+(?:<([0-9A-Fa-f]+)>|\[([\s\S]*?)\])/g;
    while((r=rr.exec(body))){
      const start=parseInt(r[1],16), end=parseInt(r[2],16);
      if(r[3]){ let dst=parseInt(r[3],16); for(let c=start;c<=end;c++) map.set(c,String.fromCodePoint(dst++)); }
      else{ const arr=[...r[4].matchAll(/<([0-9A-Fa-f]+)>/g)].map(x=>parseInt(x[1],16)); let k=0; for(let c=start;c<=end;c++) map.set(c,String.fromCodePoint(arr[k++]||c)); }
    }
  }
  return map;
}
function unquotePdf(s){
  s=s.trim();
  if(s[0]==="(" && s[s.length-1]===")") s=s.slice(1,-1);
  const out=[];
  for(let i=0;i<s.length;i++){
    if(s[i]==="\\"){
      const c=s[++i];
      if(c==="n") out.push("\n"); else if(c==="r") out.push("\r"); else if(c==="t") out.push("\t");
      else if(c==="b") out.push("\b"); else if(c==="f") out.push("\f");
      else if(c>="0"&&c<="7"){ let oct=c,j=0; while(j<2 && i+1<s.length && s[i+1]>="0" && s[i+1]<="7"){ oct+=s[++i]; j++; } out.push(String.fromCharCode(parseInt(oct,8))); }
      else out.push(c);
    } else out.push(s[i]);
  }
  return out.join("");
}
function pdfStringDecode(str, tuMap){
  const bytes=[]; for(let i=0;i<str.length;i++) bytes.push(str.charCodeAt(i)&0xff);
  if(tuMap && tuMap.size && bytes.length%2===0){
    const o=[]; for(let i=0;i<bytes.length;i+=2){ const cid=(bytes[i]<<8)|bytes[i+1]; o.push(tuMap.get(cid)||String.fromCharCode(bytes[i+1])); } return o.join("");
  }
  return bytes.map(b=>b<0x80?String.fromCharCode(b):winAnsi(b)).join("");
}
function pdfHexDecode(s){
  s=s.replace(/[<>\s]/g,"");
  let out=""; for(let i=0;i<s.length;i+=2) out+=String.fromCharCode(parseInt(s.substr(i,2),16));
  return out;
}
async function inflatePdfStreams(bytes){
  let s=""; for(let i=0;i<bytes.length;i++) s+=String.fromCharCode(bytes[i]);
  const re=/<<([\s\S]*?)>>\s*stream\r?\n([\s\S]*?)\r?\nendstream/g;
  let m; const jobs=[];
  while((m=re.exec(s))){ if(/FlateDecode/.test(m[1])){ const comp=m[2]; const cb=new Uint8Array(comp.length); for(let i=0;i<comp.length;i++) cb[i]=comp.charCodeAt(i)&0xff; jobs.push({idx:m.index,end:re.lastIndex,cb}); } }
  const inf=[];
  for(const j of jobs){ try{ const out=await inflateRaw(j.cb,'deflate'); let dec=""; for(let i=0;i<out.length;i++) dec+=String.fromCharCode(out[i]); inf.push({idx:j.idx,end:j.end,dec}); }catch(e){} }
  for(let i=inf.length-1;i>=0;i--){ s=s.slice(0,inf[i].idx)+inf[i].dec+s.slice(inf[i].end); }
  return s;
}
async function extractPdf(file){
  const bytes=new Uint8Array(await file.arrayBuffer());
  const text=await inflatePdfStreams(bytes);
  const tu=parseToUnicode(text);
  const parts=[];
  const re=/(?:\((?:[^()\\]|\\.)*\)|<[0-9A-Fa-f\s]+>)\s*Tj|\[[^\]]*?\]\s*TJ/g;
  let m;
  while((m=re.exec(text))){
    const tok=m[0];
    if(tok.endsWith("Tj")){
      const body=tok.slice(0,tok.length-2).trim();
      parts.push(pdfStringDecode(body[0]==="("?unquotePdf(body):pdfHexDecode(body), tu));
    } else {
      const inner=tok.slice(tok.indexOf("[")+1, tok.lastIndexOf("]"));
      const re2=/\((?:[^()\\]|\\.)*\)|<[0-9A-Fa-f\s]+>/g; let mm, acc="";
      while((mm=re2.exec(inner))){ const t=mm[0]; acc += t[0]==="("?unquotePdf(t):pdfHexDecode(t); }
      parts.push(pdfStringDecode(acc, tu));
    }
  }
  return parts.join(" ").replace(/\s{2,}/g," ").trim();
}
// 浏览器内本地读取上传文件，填入对应文本域并保存（不联网、不重跑 AI）
async function handleUpload(taId, inp){
  const f=inp.files[0]; if(!f) return;
  const ext=f.name.lastIndexOf(".")>=0?f.name.slice(f.name.lastIndexOf(".")).toLowerCase():"";
  const ta=document.getElementById(taId);
  try{
    if([".pdf",".doc",".docx",".docm"].indexOf(ext)>=0){
      if(ext===".doc"){ toast(".doc 旧格式需另存为 .docx，或在对话中由 AI 解析"); inp.value=""; return; }
      const txt=(ext===".docx"||ext===".docm")?await extractDocx(f):await extractPdf(f);
      if(ta) ta.value=txt; afterEdit();
      toast("已解析并保存："+f.name+(txt.length<40?"（内容偏少，可能扫描件或编码受限，建议对话中由 AI 解析）":""));
    } else if(UP_EXT.indexOf(ext)>=0){
      const rd=new FileReader();
      rd.onload=()=>{ if(ta) ta.value=rd.result; afterEdit(); toast("已读取并保存："+f.name); };
      rd.onerror=()=>toast("文件读取失败，请重试");
      rd.readAsText(f);
    } else {
      toast("不支持的格式："+ext+"；请上传 .txt/.md/.pdf/.docx 等，或在对话中由 AI 解析");
      inp.value="";
    }
  }catch(e){
    toast("解析失败："+(e && e.message ? e.message : e)+"；建议在对话中由「简历优化师」用 AI 解析");
    inp.value="";
  }
}
function val(id){const e=document.getElementById(id);return e?e.value:"";}
function copyText(i){const s=(window.__D__.analysis.starResults||[])[i];if(s)navigator.clipboard.writeText(s.rewritten||"");toast("已复制重构内容");}
function switchIntro(k){
  window.__introKey__=k;
  const box=document.getElementById("introBox"); if(box) box.textContent=(window.__D__.analysis.selfIntroduction||{})[k]||"";
  const b1=document.getElementById("it1"), b2=document.getElementById("it2");
  if(b1) b1.classList.toggle("active",k==="short");
  if(b2) b2.classList.toggle("active",k==="long");
}
function switchFq(cat){
  window.__fqCat__=cat;
  document.querySelectorAll("[id^='fq_']").forEach(b=>b.classList.remove("active"));
  const b=document.getElementById("fq_"+cat); if(b) b.classList.add("active");
  renderFq();
}
function cardFq(q){
  return `<div class="star-card" style="margin-bottom:8px"><b>问：${esc(q.question)}</b><div class="sub" style="margin-top:4px">备答思路：${esc(q.answerFramework||"")}</div></div>`;
}
function renderFq(){
  const box=document.getElementById("fqList"); if(!box) return;
  const fqs=window.__D__.analysis.followUpQuestions||[];
  const cat=window.__fqCat__||"";
  const items=cat?fqs.filter(q=>(q.category||"常规")===cat):fqs;
  box.innerHTML=items.map(q=>cardFq(q)).join("");
}
function addApp(){
  const c=val("a_company"),p=val("a_position"),r=val("a_result");
  if(!c||!p){toast("请填写公司与岗位");return;}
  const d=window.__D__;
  d.applications.unshift({id:Date.now(),company:c,position:p,result:r,date:new Date().toISOString().slice(0,10)});
  save(); renderApps(); renderReview(true); toast("已记录");
}
function delApp(id){window.__D__.applications=window.__D__.applications.filter(x=>x.id!=id);save();renderApps();renderReview(true);}
function renderApps(){
  const tb=document.getElementById("appBody"); if(!tb)return;
  tb.innerHTML=window.__D__.applications.map(a=>`<tr><td>${a.date}</td><td>${esc(a.company)}</td><td>${esc(a.position)}</td><td>${esc(a.result)}</td><td><button class="ghost" onclick="delApp(${a.id})">删除</button></td></tr>`).join("");
}
function renderReview(silent){
  const box=document.getElementById("reviewBox"); if(!box)return;
  const apps=window.__D__.applications;
  const rv=(window.__D__.analysis.review)||{};
  if(apps.length<3){
    if(!silent) box.innerHTML=`<div class="sub">投递记录需 ≥ 3 条才能生成复盘报告（当前 ${apps.length} 条）。</div>`;
    return;
  }
  const total=apps.length;
  const screened=apps.filter(a=>!["拒信","默拒"].includes(a.result)).length;
  const interview=apps.filter(a=>STAGES.slice(1).includes(a.result)).length;
  const offer=apps.filter(a=>a.result==="Offer").length;
  const pct=(n)=>total?Math.round(n/total*100):0;
  let h=`<div class="fu" style="margin:8px 0 14px">`+
    stage("投递",total)+stage("过筛",screened)+stage("面试",interview)+stage("Offer",offer)+`</div>`;
  h+=`<div class="sub">过筛率 ${pct(screened)}% · 面试率 ${pct(interview)}% · Offer 率 ${pct(offer)}%</div>`;
  if(rv.highMatchFeatures||rv.failureCommonalities||rv.suggestions){
    h+=`<h3 style="margin-top:12px">高匹配度特征</h3><ul>${(rv.highMatchFeatures||[]).map(x=>`<li>${esc(x)}</li>`).join("")}</ul>`;
    h+=`<h3>失败共性</h3><ul>${(rv.failureCommonalities||[]).map(x=>`<li>${esc(x)}</li>`).join("")}</ul>`;
    h+=`<h3>建议投递方向</h3><ul>${(rv.suggestions||[]).map(x=>`<li>${esc(x)}</li>`).join("")}</ul>`;
  } else {
    h+=`<div class="quote" style="margin-top:10px">💡 量化漏斗已生成；定性结论（高匹配度特征 / 失败共性 / 建议方向）请再次调用「简历优化师」技能，由 AI 基于你的经历与投递数据补充。</div>`;
  }
  box.innerHTML=h;
}
function stage(lab,n){return `<div class="stage"><div class="bar" style="height:${Math.max(20,n*6)}px">${n}</div><div class="lab">${lab}</div></div>`;}
function exportData(){
  const d=window.__D__; const blob=new Blob([JSON.stringify(d,null,2)],{type:"application/json"});
  const a=document.createElement("a");a.href=URL.createObjectURL(blob);a.download="resume-optimizer-data.json";a.click();
}
function importData(inp){
  const f=inp.files[0]; if(!f)return; const rd=new FileReader();
  rd.onload=()=>{try{const d=JSON.parse(rd.result);Object.assign(window.__D__,d);if(!window.__D__.applications)window.__D__.applications=[];save();render();toast("导入成功");}catch(e){toast("导入失败：JSON 格式错误");}};
  rd.readAsText(f);
}
function clearAll(){if(confirm("确定清空所有本地数据？此操作不可撤销。")){Object.values(KEYS).forEach(k=>store.removeItem("ro_"+k));render();toast("已清空");}}
function toast(msg){const t=document.getElementById("toast");t.textContent=msg;t.classList.add("show");setTimeout(()=>t.classList.remove("show"),1800);}
render();
</script>
</body>
</html>
"""

def main():
    ap = argparse.ArgumentParser(description="渲染简历优化师自包含 HTML 仪表板")
    ap.add_argument("--analysis", required=True, help="AI 分析结果 JSON 路径")
    ap.add_argument("--applications", help="可选：投递记录 JSON 路径")
    ap.add_argument("--output", required=True, help="输出 HTML 路径")
    args = ap.parse_args()

    with open(args.analysis, "r", encoding="utf-8") as f:
        analysis = json.load(f)

    applications = []
    if args.applications:
        if not os.path.exists(args.applications):
            sys.stderr.write("[warn] applications 文件不存在，跳过\n")
        else:
            with open(args.applications, "r", encoding="utf-8") as f:
                applications = json.load(f)
            if not isinstance(applications, list):
                sys.stderr.write("[warn] applications 不是数组，已忽略\n")
                applications = []

    data = dict(analysis)
    data["applications"] = applications

    safe = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    html = TEMPLATE.replace("__DATA__", safe)

    out_dir = os.path.dirname(os.path.abspath(args.output))
    if out_dir and not os.path.isdir(out_dir):
        os.makedirs(out_dir, exist_ok=True)
    with open(args.output, "w", encoding="utf-8") as f:
        f.write(html)
    sys.stderr.write(f"[ok] 已生成 {args.output} （{len(html)} 字节，自包含）\n")


if __name__ == "__main__":
    main()
