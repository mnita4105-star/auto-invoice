#!/usr/bin/env python3
"""
INVOICE PRO — Web Edition launcher (Android-friendly).
Run in Pydroid 3 (or plain Python on PC).
Serves the invoice app on http://127.0.0.1:<port> and opens it.
"""
import os, sys, time, socket, tempfile, threading, subprocess, webbrowser
from pathlib import Path
import http.server

# ---------------------------------------------------------------------------
# HTML
# ---------------------------------------------------------------------------
HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta name="theme-color" content="#0f1419">
<title>Invoice Pro — Web Edition</title>
<style>
  :root {
    --bg:#0f1419;--panel:#171e26;--panel2:#1f2833;--field:#0b1015;
    --border:#2b3743;--text:#dce6f0;--muted:#7b8b9c;
    --accent:#00d9b2;--accent-dk:#00a88a;--blue:#4fa8ff;
    --danger:#ff5f56;--warn:#ffbd2e;--ok:#2ecc71;--ink:#04231d;
  }
  *,*::before,*::after{box-sizing:border-box}
  html,body{margin:0;padding:0}
  body{background:var(--bg);color:var(--text);
    font-family:-apple-system,"Segoe UI",Roboto,"Helvetica Neue",Arial,sans-serif;
    font-size:14px;line-height:1.4;min-height:100vh;
    display:flex;flex-direction:column}
  input,textarea,button,select{font-family:inherit;font-size:inherit}
  button{cursor:pointer}
  .toolbar{background:var(--panel);border-bottom:1px solid var(--border);
    display:flex;align-items:center;justify-content:space-between;
    padding:8px 14px;gap:12px;flex-wrap:wrap}
  .brand{display:flex;align-items:center;gap:10px}
  .logo{background:var(--accent);color:var(--ink);width:30px;height:30px;
    border-radius:3px;display:flex;align-items:center;justify-content:center;
    font-weight:800;font-size:12px}
  .titles h1{font-size:15px;margin:0;letter-spacing:1px}
  .titles small{display:block;font-size:9px;letter-spacing:2.4px;
    color:var(--muted);margin-top:2px}
  .actions{display:flex;gap:6px;flex-wrap:wrap}
  .btn{background:var(--panel2);color:var(--text);
    border:1px solid var(--border);border-radius:3px;
    padding:7px 14px;font-weight:700;font-size:11px;
    letter-spacing:1px;text-transform:uppercase;
    transition:background .15s,border-color .15s}
  .btn:hover{background:#263241;border-color:#3a4a5c}
  .btn.accent{background:var(--accent);color:var(--ink);border-color:var(--accent)}
  .btn.accent:hover{background:var(--accent-dk);border-color:var(--accent-dk)}
  .btn.ghost{background:transparent}
  .btn.ghost:hover{background:var(--panel2)}
  .btn.sm{padding:5px 10px;font-size:10px}
  main{padding:14px;max-width:1280px;margin:0 auto;width:100%;
    flex:1;display:flex;flex-direction:column;gap:12px}
  .panel{background:var(--panel);border:1px solid var(--border);
    border-radius:4px;overflow:hidden}
  .panel-head{padding:10px 14px;border-bottom:1px solid var(--border);
    display:flex;justify-content:space-between;align-items:center;
    background:var(--panel2)}
  .panel-head h2{font-size:11px;letter-spacing:1.6px;color:var(--accent);
    margin:0;font-weight:800}
  .panel-body{padding:12px 14px}
  .grid-2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
  .grid-details{display:grid;grid-template-columns:repeat(6,1fr);gap:10px}
  .field label{display:block;font-size:10px;color:var(--muted);
    letter-spacing:1.2px;text-transform:uppercase;
    font-weight:600;margin-bottom:4px}
  .field input,.field textarea{width:100%;background:var(--field);
    color:var(--text);border:1px solid var(--border);border-radius:3px;
    padding:7px 9px;font-size:13px;outline:none;
    transition:border-color .15s,box-shadow .15s}
  .field input:focus,.field textarea:focus{border-color:var(--accent);
    box-shadow:0 0 0 2px rgba(0,217,178,.15)}
  .field input.mono,.field textarea.mono{
    font-family:ui-monospace,Consolas,"Courier New",monospace}
  .field textarea{resize:vertical;min-height:52px}
  .party-form{display:flex;flex-direction:column;gap:10px}
  .two-col{display:grid;grid-template-columns:1fr 1fr;gap:10px}
  .item-head{display:grid;
    grid-template-columns:34px 1fr 76px 106px 128px 40px;gap:6px;
    padding:6px 14px;background:var(--panel2);
    border-bottom:1px solid var(--border);
    font-size:10px;color:var(--muted);letter-spacing:1.2px;
    text-transform:uppercase;font-weight:700}
  .item-head .r{text-align:right}
  .item-row{display:grid;
    grid-template-columns:34px 1fr 76px 106px 128px 40px;gap:6px;
    padding:5px 14px;align-items:center;
    border-bottom:1px solid var(--border)}
  .item-row:last-child{border-bottom:none}
  .item-row .idx{color:var(--muted);
    font-family:ui-monospace,monospace;font-size:11px;text-align:center}
  .item-row .cell{display:flex;flex-direction:column;min-width:0}
  .item-row .cell[data-label]::before{content:attr(data-label);
    display:none;font-size:9px;color:var(--muted);
    letter-spacing:1px;margin-bottom:2px;font-weight:700}
  .item-row input{width:100%;background:var(--field);color:var(--text);
    border:1px solid var(--border);border-radius:3px;
    padding:6px 8px;font-size:13px;outline:none}
  .item-row input:focus{border-color:var(--accent);
    box-shadow:0 0 0 2px rgba(0,217,178,.15)}
  .item-row input.in-qty,.item-row input.in-price{
    text-align:right;font-family:ui-monospace,monospace}
  .item-row .amt-text{text-align:right;color:var(--accent);
    font-family:ui-monospace,monospace;font-size:13px;padding:6px 0;
    overflow-wrap:anywhere}
  .item-row .del{background:transparent;border:0;color:var(--danger);
    font-size:16px;padding:4px;border-radius:3px;text-align:center}
  .item-row .del:hover{background:rgba(255,95,86,.12)}
  .empty-hint{padding:20px;text-align:center;
    color:var(--muted);font-size:12px}
  .totals-grid{display:grid;grid-template-columns:1fr auto;
    gap:8px 16px;align-items:center}
  .totals-grid .t-label{color:var(--muted);font-size:11px;
    letter-spacing:1.2px;text-transform:uppercase;font-weight:700}
  .totals-grid .t-value{font-family:ui-monospace,monospace;
    font-size:14px;text-align:right}
  .totals-grid input{text-align:right;background:var(--field);
    color:var(--text);border:1px solid var(--border);border-radius:3px;
    padding:5px 8px;font-family:ui-monospace,monospace;
    width:110px;justify-self:end}
  .totals-grid input:focus{border-color:var(--accent);outline:none}
  .totals-grid .total-label{font-size:12px;color:var(--text);
    padding-top:10px;border-top:2px solid var(--border)}
  .totals-grid .total-value{color:var(--accent);font-size:20px;
    font-weight:800;padding-top:10px;
    border-top:2px solid var(--border)}
  .chip{display:inline-flex;align-items:center;gap:5px;
    padding:4px 10px;border-radius:3px;
    font-size:10px;font-weight:800;letter-spacing:1.2px;
    text-transform:uppercase;cursor:pointer;user-select:none}
  .chip.DRAFT{background:var(--panel2);color:var(--muted)}
  .chip.SENT{background:#17304a;color:var(--blue)}
  .chip.PAID{background:#12352a;color:var(--ok)}
  .chip.OVERDUE{background:#3d1f22;color:var(--danger)}
  .chip.VOID{background:#242424;color:var(--muted)}
  .statusbar{background:var(--panel);border-top:1px solid var(--border);
    padding:6px 14px;font-size:11px;color:var(--muted);
    display:flex;justify-content:space-between;gap:10px}
  .modal{display:none;position:fixed;inset:0;
    background:rgba(0,0,0,.72);z-index:100;
    align-items:center;justify-content:center;padding:16px}
  .modal.open{display:flex}
  .modal-card{background:var(--panel);border:1px solid var(--border);
    border-radius:6px;max-width:900px;width:100%;
    max-height:calc(100vh - 32px);display:flex;flex-direction:column;
    overflow:hidden;box-shadow:0 20px 60px rgba(0,0,0,.5)}
  .modal-head{padding:12px 16px;border-bottom:1px solid var(--border);
    display:flex;justify-content:space-between;align-items:center;
    background:var(--panel2)}
  .modal-head h2{margin:0;font-size:12px;letter-spacing:1.6px;
    color:var(--accent);font-weight:800}
  .modal-foot{padding:10px 16px;border-top:1px solid var(--border);
    display:flex;gap:6px;justify-content:flex-end;
    flex-wrap:wrap;background:var(--panel2)}
  .modal-body{padding:16px;overflow:auto;flex:1}
  .modal-close{background:transparent;border:0;color:var(--muted);
    font-size:22px;padding:0 6px;line-height:1}
  .modal-close:hover{color:var(--text)}
  .paper-viewport{background:#2a3540;padding:16px;overflow:auto;
    display:flex;justify-content:center;align-items:flex-start;
    min-height:100%}
  @media (max-width:780px){
    .grid-details{grid-template-columns:repeat(2,1fr)}
    .grid-2{grid-template-columns:1fr}
    .item-head{display:none}
    .item-row{grid-template-columns:1fr 1fr 1fr 40px;
      grid-template-areas:"idx idx idx del" "desc desc desc desc"
                          "qty price amt amt";
      gap:6px;padding:8px;border-bottom:1px solid var(--border)}
    .item-row .idx{grid-area:idx;text-align:left}
    .item-row .desc-cell{grid-area:desc}
    .item-row .qty-cell{grid-area:qty}
    .item-row .price-cell{grid-area:price}
    .item-row .amount-cell{grid-area:amt}
    .item-row .del{grid-area:del;text-align:right;align-self:start}
    .item-row .cell[data-label]::before{display:block}
    .totals-grid input{width:90px}
    .modal{padding:0}
    .modal-card{max-height:100vh;height:100vh;border-radius:0;max-width:none}
    .titles small{display:none}
  }
  @media print{
    @page{size:A4;margin:0}
    html,body{background:#fff!important}
    body>*{display:none!important}
    body>#previewModal{display:block!important;position:static!important;
      background:#fff!important;padding:0!important;inset:auto!important}
    #previewModal .modal-head,#previewModal .modal-foot{display:none!important}
    #previewModal .modal-card{box-shadow:none!important;border:0!important;
      border-radius:0!important;max-width:none!important;width:100%!important;
      max-height:none!important;height:auto!important;
      background:#fff!important;display:block!important}
    #previewModal .modal-body{padding:0!important;
      overflow:visible!important;max-height:none!important}
    #previewModal .paper-viewport{overflow:visible!important;
      padding:0!important;background:#fff!important;
      display:block!important;min-height:0!important}
    .invoice-paper{box-shadow:none!important;
      min-height:295mm!important;margin:0!important}
  }
</style>
<style id="paperStyle"></style>
</head>
<body>

<header class="toolbar">
  <div class="brand">
    <div class="logo">IP</div>
    <div class="titles">
      <h1>INVOICE PRO</h1>
      <small>ENGINEERING EDITION · WEB</small>
    </div>
  </div>
  <div class="actions">
    <button class="btn ghost" onclick="newInvoice()">＋ NEW</button>
    <button class="btn ghost" onclick="openModal('loadModal')">⬆ LOAD</button>
    <button class="btn ghost" onclick="saveJSON()">💾 SAVE</button>
    <button class="btn accent" onclick="openPreview()">PREVIEW / EXPORT</button>
  </div>
</header>

<main>
  <section class="panel">
    <div class="panel-head">
      <h2>INVOICE DETAILS</h2>
      <span id="statusChip" class="chip DRAFT" data-status="DRAFT"
            onclick="cycleStatus()">● DRAFT</span>
    </div>
    <div class="panel-body">
      <div class="grid-details">
        <div class="field"><label>Invoice No.</label>
          <input type="text" id="invoiceNumber" class="mono"></div>
        <div class="field"><label>Issue Date</label>
          <input type="date" id="issueDate" class="mono"></div>
        <div class="field"><label>Due Date</label>
          <input type="date" id="dueDate" class="mono"></div>
        <div class="field"><label>PO / Reference</label>
          <input type="text" id="poRef" placeholder="—"></div>
        <div class="field"><label>Currency</label>
          <input type="text" id="currency" class="mono" maxlength="6"></div>
        <div class="field"><label>Terms (days)</label>
          <input type="number" id="termsDays" class="mono" min="0" step="1"></div>
      </div>
    </div>
  </section>

  <div class="grid-2">
    <section class="panel">
      <div class="panel-head"><h2>FROM · YOUR COMPANY</h2></div>
      <div class="panel-body party-form">
        <div class="field"><label>Company / Name</label>
          <input type="text" id="fromName"></div>
        <div class="field"><label>Address</label>
          <textarea id="fromAddr" rows="2"></textarea></div>
        <div class="two-col">
          <div class="field"><label>Email</label>
            <input type="email" id="fromEmail"></div>
          <div class="field"><label>Phone</label>
            <input type="tel" id="fromPhone"></div>
        </div>
      </div>
    </section>
    <section class="panel">
      <div class="panel-head"><h2>BILL TO · CLIENT</h2></div>
      <div class="panel-body party-form">
        <div class="field"><label>Client / Name</label>
          <input type="text" id="toName"></div>
        <div class="field"><label>Address</label>
          <textarea id="toAddr" rows="2"></textarea></div>
        <div class="two-col">
          <div class="field"><label>Email</label>
            <input type="email" id="toEmail"></div>
          <div class="field"><label>Phone</label>
            <input type="tel" id="toPhone"></div>
        </div>
      </div>
    </section>
  </div>

  <section class="panel">
    <div class="panel-head">
      <h2>LINE ITEMS</h2>
      <button class="btn accent sm" onclick="addItem()">＋ ADD LINE</button>
    </div>
    <div class="item-head">
      <div>NO.</div><div>DESCRIPTION</div><div class="r">QTY</div>
      <div class="r">UNIT PRICE</div><div class="r">AMOUNT</div><div></div>
    </div>
    <div id="itemsBody"></div>
  </section>

  <div class="grid-2">
    <section class="panel">
      <div class="panel-head"><h2>NOTES / TERMS</h2></div>
      <div class="panel-body">
        <div class="field"><textarea id="notes" rows="5"
          style="min-height:120px;"></textarea></div>
      </div>
    </section>
    <section class="panel">
      <div class="panel-head"><h2>TOTALS</h2></div>
      <div class="panel-body">
        <div class="totals-grid">
          <div class="t-label">Subtotal</div>
          <div class="t-value" id="subtotalDisplay">$0.00</div>
          <div class="t-label">Discount</div>
          <input type="number" id="discount" step="0.01" min="0" value="0">
          <div class="t-label">Tax (%)</div>
          <input type="number" id="taxRate" step="0.01" min="0" value="0">
          <div class="t-label">Tax Amount</div>
          <div class="t-value" id="taxDisplay" style="color:var(--warn);">$0.00</div>
          <div class="total-label">TOTAL</div>
          <div class="total-value" id="totalDisplay">$0.00</div>
        </div>
      </div>
    </section>
  </div>
</main>

<footer class="statusbar">
  <span id="statusLine">Ready.</span>
  <span id="countLine">0 items</span>
</footer>

<div class="modal" id="previewModal">
  <div class="modal-card">
    <div class="modal-head">
      <h2>INVOICE PREVIEW</h2>
      <button class="modal-close"
        onclick="closeModal('previewModal')">×</button>
    </div>
    <div class="modal-body" style="padding:0;">
      <div class="paper-viewport"><div id="previewBody"></div></div>
    </div>
    <div class="modal-foot">
      <button class="btn ghost" onclick="exportHTML()">⬇ HTML</button>
      <button class="btn ghost" onclick="exportCSV()">⬇ CSV</button>
      <button class="btn ghost" onclick="saveJSON()">⬇ JSON</button>
      <button class="btn accent" onclick="printInvoice()">🖨 PRINT / SAVE PDF</button>
    </div>
  </div>
</div>

<div class="modal" id="loadModal">
  <div class="modal-card" style="max-width:520px;">
    <div class="modal-head">
      <h2>LOAD INVOICE</h2>
      <button class="modal-close"
        onclick="closeModal('loadModal')">×</button>
    </div>
    <div class="modal-body">
      <p style="margin-top:0;color:var(--muted);font-size:13px;">
        Choose a JSON file, or paste invoice JSON below.
      </p>
      <input type="file" accept=".json,application/json" id="loadFile"
             style="margin-bottom:14px;">
      <div class="field">
        <label>Or paste JSON</label>
        <textarea id="loadText" rows="8" class="mono"
          style="font-size:12px;"></textarea>
      </div>
    </div>
    <div class="modal-foot">
      <button class="btn ghost"
        onclick="closeModal('loadModal')">CANCEL</button>
      <button class="btn accent"
        onclick="loadFromText()">LOAD FROM TEXT</button>
    </div>
  </div>
</div>

<script>
const STORAGE_KEY='invoicepro.web.v1';
const STATUS_FLOW=['DRAFT','SENT','PAID','OVERDUE','VOID'];
const PAPER_CSS=`
  .invoice-paper{width:210mm;min-height:297mm;background:#fff;color:#1b2431;
    display:flex;flex-direction:column;position:relative;
    font-family:-apple-system,"Segoe UI",Roboto,Helvetica,Arial,sans-serif;
    font-size:12px;line-height:1.5;overflow:hidden;
    box-shadow:0 10px 34px rgba(15,25,40,.25);margin:0 auto}
  .invoice-paper *{box-sizing:border-box;margin:0;padding:0}
  .ip-band{padding:22px 26px;background:#101820;color:#e8f1f8;
    display:flex;justify-content:space-between;align-items:flex-start}
  .ip-brand{font-size:19px;font-weight:700;letter-spacing:.4px;line-height:1.25}
  .ip-brand small{display:block;font-size:9px;letter-spacing:3px;
    color:#00d9b2;font-weight:700;margin-top:6px}
  .ip-doc{text-align:right}
  .ip-doc h1{font-size:24px;letter-spacing:6px;font-weight:300;margin:0}
  .ip-doc .ip-no{font-family:ui-monospace,Consolas,"Courier New",monospace;
    color:#00d9b2;font-size:13px;margin-top:6px;letter-spacing:1px}
  .ip-meta{padding:12px 26px;background:#f6f8fa;border-bottom:1px solid #e3e8ee;
    display:flex;gap:16px;flex-wrap:wrap}
  .ip-meta>div{flex:1;min-width:100px}
  .ip-k{font-size:8.5px;letter-spacing:1.4px;color:#7a8797;
    text-transform:uppercase;font-weight:600}
  .ip-v{font-size:12px;font-weight:700;margin-top:4px}
  .ip-parties{padding:20px 26px 4px;display:flex;gap:32px}
  .ip-parties>div{flex:1;min-width:0}
  .ip-ptitle{font-size:8.5px;letter-spacing:1.6px;color:#00a88a;
    font-weight:800;text-transform:uppercase;margin-bottom:7px}
  .ip-pname{font-weight:700;font-size:13px}
  .ip-pbody{color:#4a5768;line-height:1.55;white-space:pre-line;margin-top:3px;
    overflow-wrap:break-word}
  .ip-items{padding:8px 26px 0;flex:1}
  .ip-items table{width:100%;border-collapse:collapse}
  .ip-items thead th{background:#101820;color:#cfdae6;font-size:8.5px;
    letter-spacing:1.3px;text-align:left;padding:9px 10px;
    text-transform:uppercase;font-weight:700}
  .ip-items thead th.r{text-align:right}
  .ip-items tbody td{padding:9px 10px;border-bottom:1px solid #e8edf2;
    vertical-align:top;overflow-wrap:break-word}
  .ip-items tbody td.r{text-align:right;
    font-family:ui-monospace,Consolas,"Courier New",monospace}
  .ip-items tbody tr:nth-child(even){background:#fafbfc}
  .ip-totals{padding:14px 26px 0;margin-left:auto;width:56%}
  .ip-trow{display:flex;justify-content:space-between;padding:5px 0;
    font-size:12px;color:#4a5768}
  .ip-trow .ip-tv{font-family:ui-monospace,Consolas,"Courier New",monospace;
    color:#1b2431}
  .ip-trow.total{border-top:2px solid #101820;margin-top:8px;padding-top:11px;
    font-size:16px;font-weight:800;color:#101820}
  .ip-trow.total .ip-tv{color:#00a88a}
  .ip-notes{padding:20px 26px;color:#4a5768;font-size:11px;
    white-space:pre-line;line-height:1.65;overflow-wrap:break-word}
  .ip-foot{padding:10px 26px;border-top:1px solid #e3e8ee;color:#93a1b1;
    font-size:9px;letter-spacing:.6px;display:flex;
    justify-content:space-between;margin-top:auto}
  .ip-wm{position:absolute;top:42%;left:0;right:0;text-align:center;
    font-size:120px;font-weight:900;color:rgba(0,168,138,.09);
    letter-spacing:14px;transform:rotate(-18deg);pointer-events:none}
`;
let state={counter:1000,termsDays:14,currency:'$',
  company:{name:'',addr:'',email:'',phone:''},current:null};
let saveTimer=null;
document.addEventListener('DOMContentLoaded',init);
function init(){document.getElementById('paperStyle').textContent=PAPER_CSS;
  loadState();bindEvents();
  if(state.current)fillForm(state.current);else newInvoice();recalc();}
function loadState(){try{const raw=localStorage.getItem(STORAGE_KEY);
  if(raw){const p=JSON.parse(raw);if(p&&typeof p==='object')Object.assign(state,p);}}
  catch(e){console.warn('loadState',e);}}
function saveState(){try{localStorage.setItem(STORAGE_KEY,JSON.stringify(state));}
  catch(e){console.warn('saveState',e);}}
function scheduleSave(){clearTimeout(saveTimer);
  saveTimer=setTimeout(()=>{try{const d=collect();state.current=d;
    state.company=d.from;state.currency=d.currency;
    state.termsDays=parseInt(document.getElementById('termsDays').value,10)||14;
    saveState();}catch(e){console.warn(e);}},400);}
function bindEvents(){
  document.querySelector('main').addEventListener('input',()=>{recalc();scheduleSave();});
  document.getElementById('issueDate').addEventListener('change',refreshDueDate);
  document.getElementById('termsDays').addEventListener('input',refreshDueDate);
  document.getElementById('loadFile').addEventListener('change',loadFile);
  document.querySelectorAll('.modal').forEach(m=>{
    m.addEventListener('click',e=>{if(e.target===m)closeModal(m.id);});});
  document.addEventListener('keydown',e=>{if(e.key==='Escape'){
    document.querySelectorAll('.modal.open').forEach(m=>closeModal(m.id));}});
  window.addEventListener('beforeprint',()=>{
    document.getElementById('previewBody').innerHTML=buildInvoiceHTML(collect());});
}
function refreshDueDate(){const issue=document.getElementById('issueDate').value;
  const days=parseInt(document.getElementById('termsDays').value,10)||0;
  if(!issue)return;const d=new Date(issue);if(isNaN(d))return;
  d.setDate(d.getDate()+days);
  document.getElementById('dueDate').value=d.toISOString().slice(0,10);
  scheduleSave();}
function num(v){if(v==null)return 0;
  const s=String(v).replace(/[, ]/g,'').trim();const n=parseFloat(s);
  return isNaN(n)?0:n;}
function fmtQty(v){const n=num(v);return Number.isInteger(n)?String(n):String(n);}
function moneyFmt(v,cur){return cur+Number(v||0).toLocaleString('en-US',
  {minimumFractionDigits:2,maximumFractionDigits:2});}
function nextNumber(){state.counter=(parseInt(state.counter,10)||1000)+1;
  const y=new Date().getFullYear();
  return `INV-${y}-${String(state.counter).padStart(4,'0')}`;}
function escapeHTML(s){return String(s==null?'':s)
  .replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;')
  .replace(/"/g,'&quot;');}
function safeName(s){return String(s||'invoice')
  .replace(/[^A-Za-z0-9._-]+/g,'_').replace(/^_+|_+$/g,'')||'invoice';}
function cycleStatus(){const chip=document.getElementById('statusChip');
  const cur=chip.dataset.status||'DRAFT';const i=STATUS_FLOW.indexOf(cur);
  const nxt=STATUS_FLOW[(i+1)%STATUS_FLOW.length];setStatus(nxt);scheduleSave();}
function setStatus(s){const chip=document.getElementById('statusChip');
  chip.dataset.status=s;chip.className='chip '+s;chip.textContent='● '+s;}
function addItem(desc='',qty=1,price=0){
  const wrap=document.getElementById('itemsBody');
  const row=document.createElement('div');row.className='item-row';
  row.innerHTML=`
    <div class="idx">1</div>
    <div class="cell desc-cell"><input type="text" class="in-desc"
      placeholder="Item description"></div>
    <div class="cell qty-cell" data-label="QTY"><input type="number"
      class="in-qty" step="any" min="0" value="1"></div>
    <div class="cell price-cell" data-label="UNIT"><input type="number"
      class="in-price" step="0.01" min="0" value="0"></div>
    <div class="cell amount-cell" data-label="AMOUNT">
      <div class="amt-text">$0.00</div></div>
    <button class="del" title="Remove">✕</button>`;
  row.querySelector('.in-desc').value=desc;
  row.querySelector('.in-qty').value=qty;
  row.querySelector('.in-price').value=price;
  row.querySelector('.del').addEventListener('click',()=>{
    row.remove();renumber();checkEmpty();recalc();scheduleSave();});
  ['in-desc','in-qty','in-price'].forEach(cls=>{
    row.querySelector('.'+cls).addEventListener('input',()=>{
      recalc();scheduleSave();});});
  wrap.appendChild(row);renumber();checkEmpty();recalc();scheduleSave();}
function removeAllItems(){document.getElementById('itemsBody').innerHTML='';}
function renumber(){document.querySelectorAll('#itemsBody .item-row').forEach((r,i)=>{
  r.querySelector('.idx').textContent=i+1;});}
function checkEmpty(){const body=document.getElementById('itemsBody');
  const hasItems=body.querySelector('.item-row');
  const hint=document.getElementById('emptyHint');
  if(hasItems){if(hint)hint.remove();}
  else if(!hint){const el=document.createElement('div');el.id='emptyHint';
    el.className='empty-hint';
    el.textContent='No line items yet — click ＋ ADD LINE to begin.';
    body.appendChild(el);}}
function collectItems(){return Array.from(
  document.querySelectorAll('#itemsBody .item-row')).map(r=>({
    desc:r.querySelector('.in-desc').value,
    qty:num(r.querySelector('.in-qty').value),
    price:num(r.querySelector('.in-price').value)}));}
function recalc(){const items=collectItems();let subtotal=0;
  const cur=document.getElementById('currency').value.trim()||'$';
  document.querySelectorAll('#itemsBody .item-row').forEach((r,i)=>{
    const it=items[i];const amt=it.qty*it.price;subtotal+=amt;
    r.querySelector('.amt-text').textContent=moneyFmt(amt,cur);});
  const discount=num(document.getElementById('discount').value);
  const taxRate=num(document.getElementById('taxRate').value);
  const taxable=Math.max(0,subtotal-discount);
  const tax=taxable*taxRate/100;const total=taxable+tax;
  document.getElementById('subtotalDisplay').textContent=moneyFmt(subtotal,cur);
  document.getElementById('taxDisplay').textContent=moneyFmt(tax,cur);
  document.getElementById('totalDisplay').textContent=moneyFmt(total,cur);
  document.getElementById('countLine').textContent=
    items.length+(items.length===1?' item':' items');}
function collect(){return{
  number:document.getElementById('invoiceNumber').value.trim(),
  date:document.getElementById('issueDate').value,
  due:document.getElementById('dueDate').value,
  po:document.getElementById('poRef').value.trim(),
  status:document.getElementById('statusChip').dataset.status||'DRAFT',
  currency:document.getElementById('currency').value.trim()||'$',
  from:{name:document.getElementById('fromName').value.trim(),
    addr:document.getElementById('fromAddr').value.trim(),
    email:document.getElementById('fromEmail').value.trim(),
    phone:document.getElementById('fromPhone').value.trim()},
  to:{name:document.getElementById('toName').value.trim(),
    addr:document.getElementById('toAddr').value.trim(),
    email:document.getElementById('toEmail').value.trim(),
    phone:document.getElementById('toPhone').value.trim()},
  items:collectItems(),tax:num(document.getElementById('taxRate').value),
  discount:num(document.getElementById('discount').value),
  notes:document.getElementById('notes').value};}
function fillForm(d){
  document.getElementById('invoiceNumber').value=d.number||'';
  document.getElementById('issueDate').value=d.date||'';
  document.getElementById('dueDate').value=d.due||'';
  document.getElementById('poRef').value=d.po||'';
  document.getElementById('currency').value=d.currency||'$';
  setStatus((d.status||'DRAFT').toUpperCase());
  const fr=d.from||{};
  document.getElementById('fromName').value=fr.name||'';
  document.getElementById('fromAddr').value=fr.addr||'';
  document.getElementById('fromEmail').value=fr.email||'';
  document.getElementById('fromPhone').value=fr.phone||'';
  const to=d.to||{};
  document.getElementById('toName').value=to.name||'';
  document.getElementById('toAddr').value=to.addr||'';
  document.getElementById('toEmail').value=to.email||'';
  document.getElementById('toPhone').value=to.phone||'';
  document.getElementById('taxRate').value=d.tax!=null?d.tax:0;
  document.getElementById('discount').value=d.discount!=null?d.discount:0;
  document.getElementById('notes').value=d.notes||'';
  removeAllItems();
  const items=(d.items&&d.items.length)?d.items:[{desc:'',qty:1,price:0}];
  items.forEach(it=>addItem(it.desc||'',it.qty!=null?it.qty:1,it.price||0));
  recalc();}
function newInvoice(){const today=new Date();
  const days=parseInt(state.termsDays,10)||14;const due=new Date(today);
  due.setDate(due.getDate()+days);
  document.getElementById('invoiceNumber').value=nextNumber();
  document.getElementById('issueDate').value=today.toISOString().slice(0,10);
  document.getElementById('dueDate').value=due.toISOString().slice(0,10);
  document.getElementById('poRef').value='';
  document.getElementById('currency').value=state.currency||'$';
  document.getElementById('termsDays').value=days;setStatus('DRAFT');
  const c=state.company||{};
  document.getElementById('fromName').value=c.name||'';
  document.getElementById('fromAddr').value=c.addr||'';
  document.getElementById('fromEmail').value=c.email||'';
  document.getElementById('fromPhone').value=c.phone||'';
  document.getElementById('toName').value='';
  document.getElementById('toAddr').value='';
  document.getElementById('toEmail').value='';
  document.getElementById('toPhone').value='';
  document.getElementById('taxRate').value=0;
  document.getElementById('discount').value=0;
  document.getElementById('notes').value=
    `Payment due within ${days} days.\nThank you for your business.`;
  removeAllItems();addItem('',1,0);recalc();scheduleSave();
  setStatusLine('New invoice — '+document.getElementById('invoiceNumber').value);}
function setStatusLine(msg){document.getElementById('statusLine').textContent=msg;}
function openModal(id){document.getElementById(id).classList.add('open');}
function closeModal(id){document.getElementById(id).classList.remove('open');}
function openPreview(){
  document.getElementById('previewBody').innerHTML=buildInvoiceHTML(collect());
  openModal('previewModal');}
function printInvoice(){
  document.getElementById('previewBody').innerHTML=buildInvoiceHTML(collect());
  if(!document.getElementById('previewModal').classList.contains('open')){
    openModal('previewModal');}
  setTimeout(()=>window.print(),120);}
function buildInvoiceHTML(d){const esc=escapeHTML;
  const cur=d.currency||'$';const money=v=>moneyFmt(v,cur);
  const from=d.from||{};const to=d.to||{};const items=d.items||[];
  const subtotal=items.reduce((s,it)=>s+it.qty*it.price,0);
  const discount=Math.max(0,d.discount||0);
  const taxable=Math.max(0,subtotal-discount);
  const tax=taxable*(d.tax||0)/100;const total=taxable+tax;
  const rows=items.map((it,i)=>`
    <tr><td>${i+1}</td><td>${esc(it.desc||'—')}</td>
      <td class="r">${esc(fmtQty(it.qty))}</td>
      <td class="r">${money(it.price)}</td>
      <td class="r">${money(it.qty*it.price)}</td></tr>`).join('')||
    `<tr><td colspan="5" style="color:#93a1b1">No line items.</td></tr>`;
  const discountRow=discount>0
    ?`<div class="ip-trow"><span>Discount</span><span class="ip-tv">−${money(discount)}</span></div>`:'';
  const taxRow=(d.tax||0)>0
    ?`<div class="ip-trow"><span>Tax (${esc(String(d.tax))}%)</span><span class="ip-tv">${money(tax)}</span></div>`:'';
  const company=from.name||'Your Company';
  const fromBody=[from.addr,from.email,from.phone].filter(Boolean).join('\n');
  const toBody=[to.addr,to.email,to.phone].filter(Boolean).join('\n');
  const wm=d.status==='PAID'?'<div class="ip-wm">PAID</div>':
    d.status==='VOID'?'<div class="ip-wm">VOID</div>':'';
  return `
    <div class="invoice-paper">${wm}
      <div class="ip-band">
        <div class="ip-brand">${esc(company)}<small>INVOICE</small></div>
        <div class="ip-doc"><h1>INVOICE</h1>
          <div class="ip-no">${esc(d.number||'—')}</div></div>
      </div>
      <div class="ip-meta">
        <div><div class="ip-k">Issue Date</div><div class="ip-v">${esc(d.date||'—')}</div></div>
        <div><div class="ip-k">Due Date</div><div class="ip-v">${esc(d.due||'—')}</div></div>
        <div><div class="ip-k">PO / Reference</div><div class="ip-v">${esc(d.po||'—')}</div></div>
        <div><div class="ip-k">Status</div><div class="ip-v">${esc(d.status||'DRAFT')}</div></div>
      </div>
      <div class="ip-parties">
        <div><div class="ip-ptitle">From</div>
          <div class="ip-pname">${esc(from.name||'—')}</div>
          <div class="ip-pbody">${esc(fromBody)}</div></div>
        <div><div class="ip-ptitle">Bill To</div>
          <div class="ip-pname">${esc(to.name||'—')}</div>
          <div class="ip-pbody">${esc(toBody)}</div></div>
      </div>
      <div class="ip-items"><table><thead><tr>
        <th style="width:34px">NO.</th><th>Description</th>
        <th class="r" style="width:56px">Qty</th>
        <th class="r" style="width:105px">Unit Price</th>
        <th class="r" style="width:115px">Amount</th>
      </tr></thead><tbody>${rows}</tbody></table></div>
      <div class="ip-totals">
        <div class="ip-trow"><span>Subtotal</span><span class="ip-tv">${money(subtotal)}</span></div>
        ${discountRow}${taxRow}
        <div class="ip-trow total"><span>TOTAL</span><span class="ip-tv">${money(total)}</span></div>
      </div>
      <div class="ip-notes">${esc(d.notes||'')}</div>
      <div class="ip-foot"><span>${esc(company)}</span>
        <span>${esc(d.number||'')}</span></div>
    </div>`;}
function downloadFile(name,content,mime){
  const blob=new Blob([content],{type:mime});
  const url=URL.createObjectURL(blob);
  const a=document.createElement('a');a.href=url;a.download=name;
  document.body.appendChild(a);a.click();document.body.removeChild(a);
  setTimeout(()=>URL.revokeObjectURL(url),1500);}
function saveJSON(){const d=collect();state.current=d;
  state.company=d.from;state.currency=d.currency;saveState();
  downloadFile(safeName(d.number)+'.json',JSON.stringify(d,null,2),'application/json');
  setStatusLine('Saved '+safeName(d.number)+'.json');}
function exportCSV(){const d=collect();
  const rows=[['No.','Description','Qty','Unit Price','Amount']];
  d.items.forEach((it,i)=>{rows.push([i+1,it.desc,it.qty,
    it.price.toFixed(2),(it.qty*it.price).toFixed(2)]);});
  const csv=rows.map(r=>r.map(v=>{const s=String(v==null?'':v);
    return /[",\n]/.test(s)?'"'+s.replace(/"/g,'""')+'"':s;}).join(',')).join('\n');
  downloadFile(safeName(d.number)+'.csv',csv,'text/csv');
  setStatusLine('Exported '+safeName(d.number)+'.csv');}
function exportHTML(){const d=collect();const paper=buildInvoiceHTML(d);
  const html=`<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Invoice ${escapeHTML(d.number)}</title>
<style>
  @page{size:A4;margin:0}
  html,body{margin:0;padding:0;background:#e9edf2}
  body{display:flex;justify-content:center;padding:20px 0;min-height:100vh}
  ${PAPER_CSS}
  @media print{body{background:#fff;padding:0;display:block}
    .invoice-paper{box-shadow:none;min-height:295mm;margin:0}}
</style></head><body>${paper}</body></html>`;
  downloadFile(safeName(d.number)+'.html',html,'text/html');
  setStatusLine('Exported '+safeName(d.number)+'.html');}
function loadFile(ev){const file=ev.target.files&&ev.target.files[0];
  if(!file)return;const reader=new FileReader();
  reader.onload=()=>{try{const data=JSON.parse(reader.result);
    applyLoaded(data);closeModal('loadModal');
    setStatusLine('Loaded '+file.name);}catch(e){alert('Invalid JSON file: '+e.message);}};
  reader.readAsText(file);ev.target.value='';}
function loadFromText(){const txt=document.getElementById('loadText').value.trim();
  if(!txt){alert('Paste JSON or choose a file.');return;}
  try{const data=JSON.parse(txt);applyLoaded(data);closeModal('loadModal');
    document.getElementById('loadText').value='';
    setStatusLine('Loaded from pasted JSON');}
  catch(e){alert('Invalid JSON: '+e.message);}}
function applyLoaded(data){if(!data||typeof data!=='object')throw new Error('Not an object');
  fillForm(data);state.current=data;
  state.company=data.from||state.company;
  state.currency=data.currency||state.currency;saveState();}
</script>
</body>
</html>
"""

# ---------------------------------------------------------------------------
# LAUNCHER
# ---------------------------------------------------------------------------
def find_free_port(start=8765, count=60):
    for port in range(start, start + count):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                s.bind(("127.0.0.1", port))
            return port
        except OSError:
            continue
    raise RuntimeError("No free port available")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a, **k): pass
    def log_error(self, *a, **k): pass


def make_server(directory, port):
    handler = lambda *a, **k: QuietHandler(*a, directory=str(directory), **k)
    return http.server.ThreadingHTTPServer(("127.0.0.1", port), handler)


def write_html(directory):
    p = Path(directory) / "index.html"
    p.write_text(HTML, encoding="utf-8")
    return p


def target_dir():
    for d in (Path("/storage/emulated/0/Download"),
              Path("/storage/emulated/0/Documents"),
              Path.home(),
              Path(tempfile.gettempdir())):
        try:
            d.mkdir(parents=True, exist_ok=True)
            probe = d / ".invoicepro_write_test"
            probe.write_text("x", encoding="utf-8")
            probe.unlink()
            return d
        except Exception:
            continue
    return Path(tempfile.gettempdir())


def try_open(url):
    try:
        if webbrowser.open(url, new=2):
            return True
    except Exception:
        pass
    for cmd in (
        ["am", "start", "-a", "android.intent.action.VIEW", "-d", url],
        ["am", "start", "-W", "-a", "android.intent.action.VIEW", "-d", url],
        ["am", "start", "-a", "android.intent.action.VIEW",
         "-c", "android.intent.category.BROWSABLE", "-d", url],
    ):
        try:
            r = subprocess.run(cmd, capture_output=True, text=True, timeout=8)
            combined = (r.stdout or "") + (r.stderr or "")
            if r.returncode == 0 and "Error" not in combined \
                    and "Failure" not in combined:
                return True
        except Exception:
            continue
    return False


def main():
    out_dir = target_dir()
    html_path = write_html(out_dir)
    port = find_free_port()
    url = f"http://127.0.0.1:{port}/index.html"

    httpd = make_server(out_dir, port)
    threading.Thread(target=httpd.serve_forever, daemon=True).start()

    print("=" * 62)
    print("  INVOICE PRO — WEB EDITION")
    print("=" * 62)
    print(f"  File: {html_path}")
    print(f"  URL:  {url}")
    print()

    if try_open(url):
        print("  ✓ Browser launch attempted.")
    else:
        print("  ⚠ Could not auto-launch a browser on this device.")
        print()
        print("  MANUAL STEPS:")
        print("    1. Open Chrome (or any browser)")
        print("    2. In the address bar type:")
        print()
        print(f"         {url}")
        print()
        print("    3. The app will load.")

    print()
    print("  ⓘ The server is running now. Keep this Pydroid tab open")
    print("     while you use the app. Press Stop (Pydroid) to close.")
    print()

    try:
        while True:
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nShutting down…")
    finally:
        try:
            httpd.shutdown()
            httpd.server_close()
        except Exception:
            pass


if __name__ == "__main__":
    main()