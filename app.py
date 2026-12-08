import json
import streamlit as st
import pandas as pd
import random
import datetime
import textwrap
import google.generativeai as genai
import streamlit.components.v1 as components
from pathlib import Path

genai.configure(api_key=st.secrets["GEMINI_API_KEY"])
model = genai.GenerativeModel("gemini-3.6-flash")

st.set_page_config(page_title="CloudGenie", page_icon="☁️", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:ital,wght@0,400..800;1,400..800&family=DM+Mono:wght@400;500&display=swap');

/* =====================================================================
   Tokens — one type scale, three radii, one accent
   ===================================================================== */
:root {
    --ink: #060A18;
    --panel: rgba(22, 31, 66, 0.55);
    --panel-2: #121A38;
    --line: rgba(150, 172, 255, 0.10);
    --line-strong: rgba(150, 172, 255, 0.22);
    --rule: rgba(150, 172, 255, 0.30);
    --text: #EEF2FF;
    --muted: #A3AECF;
    --dim: #7682AB;
    --signal: #4C6FFF;
    --signal-text: #8DA6FF;
    --signal-soft: rgba(76, 111, 255, 0.16);
    --ok: #3DD68C;
    --warn: #F2B53A;
    --crit: #FF5D6C;
    --glass-edge: rgba(160, 182, 255, 0.16);
    --glass-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.07), 0 1px 2px rgba(0, 0, 0, 0.35), 0 18px 40px -18px rgba(0, 0, 0, 0.7);

    --serif: 'Plus Jakarta Sans', 'Helvetica Neue', sans-serif;
    --display: 'Plus Jakarta Sans', 'Helvetica Neue', sans-serif;
    --sans: 'Plus Jakarta Sans', 'Helvetica Neue', sans-serif;
    --mono: 'Plus Jakarta Sans', 'Helvetica Neue', sans-serif;
    --code: 'DM Mono', ui-monospace, monospace;
    --ease: cubic-bezier(.2, .8, .2, 1);

    --t-12: 12px; --t-14: 14px; --t-16: 16px; --t-20: 20px;
    --t-28: 28px; --t-40: 40px; --t-64: 64px; --t-96: 96px;

    --r-sm: 8px;
    --r: 16px;
    --r-pill: 999px;
}

.stApp {
    color: var(--text);
    background-color: var(--ink);
    background-image:
        radial-gradient(1100px 600px at 75% -12%, rgba(76,111,255,0.24), rgba(76,111,255,0) 70%),
        radial-gradient(900px 600px at -5% 105%, rgba(76,111,255,0.10), rgba(76,111,255,0) 70%),
        linear-gradient(180deg, #080D20 0%, #050814 100%);
    background-attachment: fixed;
}
.stApp::before {
    content: "";
    position: fixed;
    inset: 0;
    pointer-events: none;
    background-image:
        linear-gradient(rgba(130,155,255,0.07) 1px, transparent 1px),
        linear-gradient(90deg, rgba(130,155,255,0.07) 1px, transparent 1px);
    background-size: 72px 72px;
    -webkit-mask-image: radial-gradient(900px 520px at 70% 0%, #000 0%, transparent 75%);
    mask-image: radial-gradient(900px 520px at 70% 0%, #000 0%, transparent 75%);
}
.spec, .tile, .note, .card, .comp-list, .arch .legend, .risk-card, .incident-card,
[data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"], [data-testid="stFileUploaderDropzone"] {
    border-color: var(--glass-edge) !important;
    box-shadow: var(--glass-shadow);
    -webkit-backdrop-filter: blur(14px) saturate(1.2);
    backdrop-filter: blur(14px) saturate(1.2);
}
::selection { background: rgba(76, 111, 255, 0.35); }
/* the grid lights up and a soft cobalt glow follows the cursor (vars set by the pointer script) */
.stApp::after {
    content: "";
    position: fixed;
    inset: 0;
    z-index: 0;
    pointer-events: none;
    background-image:
        radial-gradient(420px circle at var(--cg-x, -999px) var(--cg-y, -999px), rgba(76,111,255,0.16), rgba(76,111,255,0) 70%),
        linear-gradient(rgba(140,165,255,0.28) 1px, transparent 1px),
        linear-gradient(90deg, rgba(140,165,255,0.28) 1px, transparent 1px);
    background-size: 100% 100%, 72px 72px, 72px 72px;
    -webkit-mask-image: radial-gradient(260px circle at var(--cg-x, -999px) var(--cg-y, -999px), #000 0%, transparent 100%);
    mask-image: radial-gradient(260px circle at var(--cg-x, -999px) var(--cg-y, -999px), #000 0%, transparent 100%);
}
.stApp::before { z-index: 0; }
[data-testid="stAppViewContainer"] { position: relative; z-index: 1; background: transparent !important; }
/* cards catch a little light where the cursor is */
.tile, .card, .note, .spec, .comp-list, .arch .legend {
    background-image: radial-gradient(360px circle at var(--cg-x, -999px) var(--cg-y, -999px), rgba(120,148,255,0.10), transparent 60%);
    background-attachment: fixed;
}
/* labels: uppercase, tracked */
.kicker, .spec .k, .section-title .n, .section-title .aside, .tag, .badge, .chip, .stats .cap, .tile .where, .site-foot .brandline {
    text-transform: uppercase;
    letter-spacing: .09em;
    font-weight: 600;
}

/* =====================================================================
   Home: the control deck (full-bleed 3D glass tile grid in an iframe)
   ===================================================================== */
.st-key-deck { width: 100vw !important; max-width: none !important; margin-left: calc(50% - 50vw); margin-top: -24px; flex: 0 0 auto !important; }
.st-key-deck, .st-key-deck [data-testid="stElementContainer"], .st-key-deck iframe { height: max(560px, calc(100vh - 84px)) !important; }
.st-key-deck iframe { display: block; width: 100% !important; border: 0; }
.stApp:has(.st-key-chat_panel_container) .st-key-deck { width: calc(100vw - 400px) !important; }
.shelf-intro { display: flex; justify-content: space-between; align-items: flex-end; gap: 32px; padding: 56px 0 8px; border-top: 1px solid var(--line); }
.shelf-intro h2 { font-family: var(--serif) !important; font-weight: 750 !important; font-size: var(--t-40) !important; line-height: 1.05 !important; letter-spacing: -0.04em; max-width: 18ch; margin: 0 !important; padding: 0 !important; }
.shelf-intro h2 em { font-style: normal; color: var(--signal-text); }
.shelf-intro p { color: var(--muted); max-width: 52ch; margin: 0; font-size: var(--t-16); line-height: 1.55; }
@media (max-width: 900px) {
    .shelf-intro { flex-direction: column; align-items: flex-start; }
}

/* Sidebar + Streamlit chrome are replaced by the top bar */
[data-testid="stSidebar"], [data-testid="stSidebarCollapsedControl"], [data-testid="stExpandSidebarButton"],
[data-testid="stHeader"], [data-testid="stDecoration"] { display: none !important; }
[data-testid="stMain"], [data-testid="stAppViewContainer"] { overflow-x: clip; }

.block-container {
    padding: 0 2.5rem 6rem 2.5rem !important;
    max-width: 1280px;
    transition: padding-right 0.25s ease;
}

h1, h2, h3, [data-testid="stHeading"] h2, [data-testid="stHeading"] h3 {
    font-family: var(--display) !important;
    font-weight: 600 !important;
    letter-spacing: -0.02em;
    color: var(--text);
}
[data-testid="stHeading"] h3 { font-size: var(--t-28); }
[data-testid="stCaptionContainer"], .stCaption { color: var(--muted) !important; font-size: var(--t-14); }

h1, h2, h3, .hero h1, .brand .word, .section-title .t, .stats .num, .tile .name, .tile .metric,
.index .nm, .card .value, .spec .head .name, .spec .v.big, .arch .legend .nm, #chat-drag-handle {
    font-variation-settings: normal;
}

@keyframes rise {
    from { opacity: 0; transform: translateY(6px); }
    to { opacity: 1; transform: translateY(0); }
}

/* =====================================================================
   Top bar
   ===================================================================== */
.st-key-topbar {
    position: sticky;
    top: 0;
    z-index: 1000;
    padding: 12px 0;
    background: rgba(7, 11, 28, 0.72);
    backdrop-filter: blur(18px) saturate(1.3);
    -webkit-backdrop-filter: blur(18px) saturate(1.3);
    box-shadow: 0 0 0 100vmax rgba(7, 11, 28, 0.72), 0 1px 0 100vmax rgba(150, 172, 255, 0.10);
    clip-path: inset(0 -100vmax -1px -100vmax);
}
.brand { display: flex; align-items: center; gap: 10px; white-space: nowrap; }
.brand .mark {
    flex: 0 0 22px;
    width: 22px;
    height: 22px;
    border-radius: 7px;
    background: linear-gradient(145deg, #4A6CFF, #2B4FE0 60%, #1E3BB8);
    box-shadow: inset 0 1px 0 rgba(255,255,255,.45), 0 4px 10px -3px rgba(43,79,224,.55);
    display: grid;
    place-items: center;
}
.brand .mark::after { content: ""; width: 8px; height: 8px; background: #FFFFFF; border-radius: 2px; }
.brand .word { font-family: var(--display); font-weight: 800; font-size: var(--t-20); letter-spacing: -0.02em; color: var(--text); }
.brand .sys-pill { display: none; }

.st-key-navrow { align-items: center !important; gap: 2px !important; flex-wrap: nowrap !important; }
.st-key-navrow [data-testid="stElementContainer"] { width: auto !important; flex-shrink: 0; }
.navsep { display: block; width: 1px; height: 18px; margin: 0 8px; background: var(--line-strong); }
.st-key-navrow .stButton > button {
    background: transparent !important;
    border: none !important;
    color: var(--muted) !important;
    font-family: var(--sans) !important;
    font-size: var(--t-14) !important;
    font-weight: 500 !important;
    text-transform: none !important;
    letter-spacing: 0 !important;
    padding: 6px 9px !important;
    min-height: 34px !important;
    border-radius: 0 !important;
    box-shadow: none !important;
    transition: color 0.15s ease, box-shadow 0.15s ease;
}
.st-key-navrow .stButton > button p { font-family: var(--sans) !important; font-size: var(--t-14) !important; font-weight: 500 !important; }
.st-key-navrow .stButton > button:hover { color: var(--text) !important; background: rgba(255,255,255,0.06) !important; border-radius: var(--r-pill) !important; }
.st-key-navrow .stButton > button[kind="primary"],
.st-key-navrow [data-testid="stBaseButton-primary"] {
    color: var(--text) !important;
    background: rgba(76, 111, 255, 0.20) !important;
    border-radius: var(--r-pill) !important;
    box-shadow: inset 0 0 0 1px rgba(127, 155, 255, 0.40), 0 0 18px -4px rgba(76, 111, 255, 0.55) !important;
}

.sys-pill {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 5px 10px;
    border: 1px solid var(--line-strong);
    border-radius: var(--r-pill);
    font-family: var(--mono);
    font-size: var(--t-12);
    color: var(--muted);
    white-space: nowrap;
}
.sys-pill .dot { width: 7px; height: 7px; border-radius: 50%; background: var(--ok); }
.sys-pill { background: rgba(255,255,255,0.04); border-color: var(--glass-edge) !important; box-shadow: var(--glass-shadow); }
.sys-pill.alert { color: var(--text); border-color: rgba(255,93,108,0.4) !important; }
.sys-pill.alert .dot { background: var(--crit); }

/* =====================================================================
   Page header (split hero)
   ===================================================================== */
.hero {
    display: grid;
    grid-template-columns: minmax(0, 1.65fr) minmax(260px, 1fr);
    gap: 56px;
    align-items: end;
    padding: 56px 0 36px 0;
    margin-bottom: 32px;
    border-bottom: 1px solid var(--line);
    animation: rise 0.35s ease both;
}
.hero.solo { grid-template-columns: 1fr; }
.hero .kicker {
    font-family: var(--mono);
    font-size: var(--t-12);
    letter-spacing: 0.14em;
    text-transform: uppercase;
    color: var(--dim);
    margin-bottom: 16px;
}
.hero .kicker b { color: var(--text); font-weight: 500; }
.hero h1 {
    font-family: var(--serif) !important;
    font-weight: 750 !important;
    font-size: var(--t-64) !important;
    line-height: 1 !important;
    letter-spacing: -0.045em;
    color: var(--text);
    margin: 0 0 16px 0;
    padding: 0 !important;
}
.hero h1 em { font-style: normal; color: var(--signal); }
.hero.big h1 { font-size: var(--t-64) !important; max-width: 12ch; }
.hero.big h1 em { color: var(--signal); }
.hero p.lede {
    color: var(--muted);
    font-size: var(--t-20);
    line-height: 1.5;
    max-width: 620px;
    margin: 0;
}
.hero.big p.lede { font-size: var(--t-16); line-height: 1.6; }

.spec {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: var(--r);
    overflow: hidden;
}
.spec .row {
    display: flex;
    justify-content: space-between;
    align-items: baseline;
    gap: 16px;
    padding: 11px 16px;
    border-bottom: 1px solid var(--line);
    font-size: var(--t-14);
}
.spec .row:last-child { border-bottom: none; }
.spec .k { font-family: var(--mono); font-size: var(--t-12); color: var(--dim); }
.spec .v { color: var(--text); text-align: right; font-variant-numeric: tabular-nums; }
.spec .v.live { color: var(--ok); }
.spec .v.big { font-family: var(--display); font-weight: 600; font-size: var(--t-20); }
.spec .head { padding: 16px; border-bottom: 1px solid var(--line); }
.spec .head .name { font-family: var(--display); font-weight: 600; font-size: var(--t-28); line-height: 1.1; letter-spacing: -0.02em; }
.spec .head .role { font-family: var(--mono); font-size: var(--t-12); color: var(--muted); margin-top: 6px; }
.spec .links { display: grid; grid-template-columns: 1fr 1fr; border-top: 1px solid var(--line); }
.spec .links a {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 8px;
    padding: 12px;
    font-family: var(--mono);
    font-size: var(--t-12);
    color: var(--text) !important;
    text-decoration: none !important;
    transition: background 0.15s ease, color 0.15s ease;
}
.spec .links a + a { border-left: 1px solid var(--line); }
.spec .links a:hover { background: var(--signal); color: #FFFFFF !important; }
.spec .links svg { width: 14px; height: 14px; fill: currentColor; }

/* =====================================================================
   Section headings
   ===================================================================== */
.section-title { display: flex; align-items: baseline; gap: 16px; margin: 64px 0 20px 0; }
.section-title .n { font-family: var(--mono); font-size: var(--t-12); color: var(--dim); }
.section-title .t { font-family: var(--display); font-weight: 600; font-size: var(--t-28); letter-spacing: -0.02em; line-height: 1; color: var(--text); }
.section-title .rule { flex: 1; height: 1px; background: var(--line); transform: translateY(-6px); }
.section-title .aside { font-family: var(--mono); font-size: var(--t-12); color: var(--dim); }

/* =====================================================================
   About: stats strip, bento, module index, notes
   ===================================================================== */
.stats { display: grid; grid-template-columns: repeat(4, 1fr); border-top: 1px solid var(--line); border-bottom: 1px solid var(--line); }
.stats .s { padding: 22px 24px; border-right: 1px solid var(--line); }
.stats .s:last-child { border-right: none; }
.stats .num { font-family: var(--display); font-weight: 750; font-size: var(--t-64); line-height: 1; letter-spacing: -0.04em; color: var(--text); }
.stats .num sup { font-family: var(--mono); font-size: var(--t-12); font-weight: 400; letter-spacing: 0; color: var(--dim); vertical-align: top; margin-left: 6px; }
.stats .cap { font-size: var(--t-14); color: var(--muted); margin-top: 10px; }

.bento { display: grid; grid-template-columns: repeat(6, 1fr); gap: 12px; }
.tile {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: var(--r);
    padding: 22px;
    position: relative;
    overflow: hidden;
    transition: border-color 0.2s ease;
}
.tile:hover { border-color: var(--line-strong); }
.tile.w2 { grid-column: span 2; }
.tile.w3 { grid-column: span 3; }
.tile.w4 { grid-column: span 4; }
.tile.w6 { grid-column: span 6; }
.tile.accent { background-color: rgba(22,31,66,0.55); background-image: linear-gradient(150deg, rgba(76,111,255,0.28), rgba(76,111,255,0) 60%); border-color: rgba(127,155,255,0.35) !important; }
.tile .where { font-family: var(--mono); font-size: var(--t-12); color: var(--dim); }
.tile .name { font-family: var(--display); font-weight: 600; font-size: var(--t-28); letter-spacing: -0.02em; line-height: 1.1; color: var(--text); margin: 8px 0 18px 0; }
.tile .glyph { position: absolute; right: 18px; top: 18px; font-family: var(--mono); font-size: var(--t-12); color: var(--dim); }
.tile .metric { font-family: var(--display); font-weight: 600; font-size: var(--t-40); letter-spacing: -0.03em; line-height: 1; margin-top: 16px; font-variant-numeric: tabular-nums; }
.tile .metric.empty { color: var(--dim); }
.tile .hint { font-size: var(--t-14); color: var(--muted); margin-top: 12px; }

.chips { display: flex; flex-wrap: wrap; gap: 6px; }
.chip {
    font-family: var(--mono);
    font-size: var(--t-12);
    color: var(--text);
    padding: 6px 10px;
    border: 1px solid var(--line-strong);
    border-radius: var(--r-sm);
    background: rgba(255,255,255,0.04);
}

.index { border-top: 1px solid var(--line); }
.index .r {
    display: grid;
    grid-template-columns: 48px 220px 1fr 100px;
    align-items: center;
    gap: 16px;
    padding: 16px 8px;
    border-bottom: 1px solid var(--line);
    transition: background 0.15s ease;
}
.index .r:hover { background: rgba(255,255,255,0.04); }
.index .no { font-family: var(--mono); font-size: var(--t-12); color: var(--dim); }
.index .nm { font-family: var(--display); font-weight: 600; font-size: var(--t-20); letter-spacing: -0.01em; color: var(--text); }
.index .ds { color: var(--muted); font-size: var(--t-14); line-height: 1.5; }
.tag {
    justify-self: end;
    font-family: var(--mono);
    font-size: var(--t-12);
    padding: 3px 8px;
    border-radius: var(--r-sm);
    border: 1px solid var(--line-strong);
    color: var(--muted);
    white-space: nowrap;
}
.tag.ai { color: var(--signal-text); border-color: rgba(127,155,255,0.35); background: var(--signal-soft); }
.tag.live { color: var(--ok); border-color: rgba(61,214,140,0.35); }

.notes { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
.note { background: var(--panel); border: 1px solid var(--line); border-radius: var(--r); padding: 24px; }
.note h4 { font-family: var(--mono) !important; font-size: var(--t-12) !important; font-weight: 500 !important; color: var(--dim) !important; margin: 0 0 12px 0 !important; padding: 0 !important; letter-spacing: 0 !important; }
.note p { color: var(--muted); font-size: var(--t-16); line-height: 1.6; margin: 0; }
.note p b { color: var(--text); font-weight: 600; }

/* =====================================================================
   Metrics, meters, checklists
   ===================================================================== */
.card-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; }
.card {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: var(--r);
    padding: 22px;
    position: relative;
    overflow: hidden;
}
.card .label { font-family: var(--mono); color: var(--dim); font-size: var(--t-12); }
.card .value { font-family: var(--display); font-weight: 600; color: var(--text); font-size: var(--t-40); letter-spacing: -0.03em; line-height: 1.05; margin-top: 14px; font-variant-numeric: tabular-nums; }
.card .value.sm { font-size: var(--t-28); }
.card .glow { color: var(--text); }
.card .desc { color: var(--muted); margin-top: 10px; font-size: var(--t-14); line-height: 1.5; }

.meter { height: 4px; background: var(--line); border-radius: var(--r-pill); margin-top: 18px; overflow: hidden; }
.meter i { display: block; height: 100%; background: linear-gradient(90deg, #7F9BFF, #4C6FFF); box-shadow: 0 0 12px rgba(76,111,255,0.7); border-radius: var(--r-pill); }

.checklist { list-style: none; padding: 0; margin: 12px 0 0 0; }
.checklist li { display: flex; align-items: center; gap: 12px; padding: 10px 0; border-bottom: 1px solid var(--line); color: var(--muted); font-size: var(--t-14); margin: 0; }
.checklist li:last-child { border-bottom: none; }
.checklist .box { width: 16px; height: 16px; border-radius: var(--r-sm); border: 1px solid var(--line-strong); flex-shrink: 0; display: grid; place-items: center; }
.checklist li.done { color: var(--text); }
.checklist li.done .box { background: var(--ok); border-color: var(--ok); }
.checklist li.done .box::after { content: ""; width: 6px; height: 3px; border-left: 2px solid #FFFFFF; border-bottom: 2px solid #FFFFFF; transform: rotate(-45deg) translate(1px, -1px); }

/* Status dots (replace emoji) */
.sdot { display: inline-block; width: 8px; height: 8px; border-radius: 50%; margin-right: 10px; vertical-align: middle; background: var(--ok); }
.sdot.warn { background: var(--warn); }
.sdot.crit { background: var(--crit); }
.sdot.lg { width: 14px; height: 14px; margin-right: 14px; box-shadow: 0 0 0 5px rgba(61,214,140,0.16), 0 0 16px rgba(61,214,140,0.5); }
.sdot.lg.warn { box-shadow: 0 0 0 5px rgba(242,181,58,0.16), 0 0 16px rgba(242,181,58,0.5); }

/* =====================================================================
   Findings / incidents / component rows
   ===================================================================== */
.risk-card, .incident-card {
    background: var(--panel);
    border: 1px solid var(--line);
    border-left: 3px solid;
    border-radius: var(--r-sm) var(--r) var(--r) var(--r-sm);
    padding: 14px 20px;
    margin-bottom: 8px;
}
.risk-card { line-height: 1.55; }
.risk-card .sev { font-family: var(--mono); font-size: var(--t-12); margin-right: 8px; }
.risk-high { border-left-color: var(--crit); }
.risk-high .sev { color: var(--crit); }
.risk-med { border-left-color: var(--warn); }
.risk-med .sev { color: var(--warn); }
.risk-low { border-left-color: var(--ok); }
.risk-low .sev { color: var(--ok); }
.incident-card { display: flex; justify-content: space-between; align-items: center; gap: 16px; }
.incident-open { border-left-color: var(--crit); }
.incident-resolved { border-left-color: var(--line-strong); }
.incident-resolved b { color: var(--muted); }
.incident-card .when { font-family: var(--mono); font-size: var(--t-12); color: var(--dim); }

.comp-list { background: var(--panel); border: 1px solid var(--line); border-radius: var(--r); overflow: hidden; }
.comp-list .c { display: flex; justify-content: space-between; align-items: center; padding: 14px 20px; border-bottom: 1px solid var(--line); font-size: var(--t-16); }
.comp-list .c:last-child { border-bottom: none; }

.badge {
    font-family: var(--mono);
    padding: 3px 8px;
    border-radius: var(--r-sm);
    font-size: var(--t-12);
    border: 1px solid currentColor;
    white-space: nowrap;
}
.badge-open { color: var(--crit); }
.badge-resolved { color: var(--ok); }

/* =====================================================================
   Architecture
   ===================================================================== */
.arch { display: grid; grid-template-columns: minmax(0, 1.5fr) minmax(260px, 1fr); gap: 12px; align-items: stretch; }
.arch .diagram { padding: 24px; display: flex; align-items: center; }
.arch svg { width: 100%; height: auto; max-height: 440px; }
.arch .flow { stroke-dasharray: 5 7; animation: flow 1.4s linear infinite; }
@keyframes flow { to { stroke-dashoffset: -24; } }
.arch .legend { background: var(--panel); border: 1px solid var(--line); border-radius: var(--r); overflow: hidden; }
.arch .legend .li { display: grid; grid-template-columns: 28px 1fr; gap: 4px 12px; padding: 18px 20px; border-bottom: 1px solid var(--line); }
.arch .legend .li:last-child { border-bottom: none; }
.arch .legend .no { grid-row: span 2; font-family: var(--mono); font-size: var(--t-12); color: var(--dim); padding-top: 3px; }
.arch .legend .nm { font-family: var(--display); font-weight: 600; font-size: var(--t-20); letter-spacing: -0.01em; }
.arch .legend .ds { color: var(--muted); font-size: var(--t-14); line-height: 1.5; }

/* =====================================================================
   Buttons
   ===================================================================== */
.block-container .stButton > button,
[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(180deg, #6A88FF, #4C6FFF);
    color: #FFFFFF;
    border: 1px solid #6A88FF;
    border-radius: var(--r-pill);
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.35), 0 10px 26px -10px rgba(76,111,255,0.9);
    font-family: var(--mono);
    font-weight: 700;
    font-size: var(--t-12);
    letter-spacing: 0.02em;
    padding: 0.6em 1.2em;
    white-space: nowrap;
    transition: background 0.15s ease, color 0.15s ease, border-color 0.15s ease;
}
.block-container .stButton > button p,
[data-testid="stFormSubmitButton"] button p { font-family: var(--mono); font-size: var(--t-12); font-weight: 700; }
.block-container .stButton > button:hover,
[data-testid="stFormSubmitButton"] button:hover { background: #7F9BFF; border-color: #7F9BFF; color: #FFFFFF; }

/* Secondary buttons (quick actions) */
.st-key-quickrow .stButton > button {
    background: rgba(255,255,255,0.05);
    color: var(--text);
    border: 1px solid var(--glass-edge);
    box-shadow: var(--glass-shadow);
}
.st-key-quickrow .stButton > button:hover { border-color: var(--signal); background: rgba(76,111,255,0.16); color: #FFFFFF; }

/* =====================================================================
   Native widgets
   ===================================================================== */
[data-testid="stFileUploaderDropzone"] { background: var(--panel); border: 1px dashed var(--line-strong); border-radius: var(--r); }
[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--signal); }
[data-testid="stFileUploaderDropzoneInstructions"] * { color: var(--muted) !important; }
[data-baseweb="select"] > div, [data-baseweb="input"], .stTextInput input {
    background: rgba(10,16,40,0.7) !important;
    border-color: var(--line-strong) !important;
    border-radius: var(--r-sm) !important;
}
[data-baseweb="popover"] [role="listbox"], [data-baseweb="popover"] ul { background: #10183A !important; box-shadow: var(--glass-shadow); border: 1px solid var(--line-strong); border-radius: var(--r-sm); }
[data-baseweb="popover"] li[role="option"] { font-size: var(--t-14); }
[data-baseweb="popover"] li[role="option"]:hover, [data-baseweb="popover"] li[aria-selected="true"] { background: var(--signal-soft) !important; }
[data-testid="stSpinner"] { font-family: var(--mono); font-size: var(--t-12); color: var(--muted); }
[data-testid="stSpinner"] i { border-top-color: var(--signal) !important; }
[data-testid="stCode"] pre, .stCode pre { background: var(--panel) !important; border: 1px solid var(--line); border-radius: var(--r) !important; }
[data-testid="stAlertContainer"] {
    background: var(--panel) !important;
    border: 1px solid var(--line);
    border-left: 3px solid var(--dim);
    border-radius: var(--r-sm) var(--r) var(--r) var(--r-sm);
}
[data-testid="stAlertContainer"] * { color: var(--text) !important; }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentSuccess"]) { border-left-color: var(--ok); }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentWarning"]) { border-left-color: var(--warn); }
[data-testid="stAlertContainer"]:has([data-testid="stAlertContentError"]) { border-left-color: var(--crit); }
[data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"] {
    background: var(--panel);
    border: 1px solid var(--line);
    border-radius: var(--r);
    padding: 16px;
}

/* =====================================================================
   Chat: launcher + right-hand drawer
   ===================================================================== */
.st-key-syscol { flex-wrap: nowrap !important; }
.st-key-syscol [data-testid="stElementContainer"] { width: auto !important; }
.st-key-theme_toggle button {
    width: 34px !important;
    height: 34px !important;
    min-height: 34px !important;
    padding: 0 !important;
    border-radius: 50% !important;
    background: rgba(255, 255, 255, 0.06) !important;
    border: 1px solid var(--glass-edge) !important;
    color: var(--text) !important;
    box-shadow: var(--glass-shadow) !important;
    transition: transform .25s ease, border-color .2s ease !important;
}
.st-key-theme_toggle button:hover { transform: rotate(-18deg); border-color: var(--signal) !important; color: var(--signal-text) !important; }
.st-key-theme_toggle button p { display: none; }
.stApp:has(.st-key-deck) .st-key-floating_chat_btn { display: none !important; }

/* =====================================================================
   Genie: the robot assistant (opens the chat)
   ===================================================================== */
.st-key-floating_chat_btn {
    position: fixed;
    right: 18px;
    bottom: 10px;
    z-index: 9999;
    width: 230px !important;
    height: 222px;
    gap: 0 !important;
    pointer-events: none;
}
.st-key-floating_chat_btn [data-testid="stElementContainer"], .st-key-floating_chat_btn [data-testid="stMarkdown"],
.st-key-floating_chat_btn [data-testid="stMarkdownContainer"] { position: static !important; }
.st-key-floating_chat_btn .stButton {
    position: absolute;
    right: 0;
    bottom: 0;
    width: 170px;
    height: 150px;
    pointer-events: auto;
}
.st-key-floating_chat_btn .stButton button {
    width: 100% !important;
    height: 100% !important;
    opacity: 0 !important;
    cursor: pointer;
}
.cg-genie { position: absolute; inset: 0; pointer-events: none; }
.cg-bubble {
    position: absolute;
    right: 34px;
    top: 0;
    width: 196px;
    min-height: 54px;
    padding: 11px 14px;
    box-sizing: border-box;
    border-radius: 16px 16px 4px 16px;
    background: rgba(14, 21, 50, 0.92);
    border: 1px solid rgba(127, 155, 255, 0.35);
    box-shadow: 0 14px 30px -12px rgba(0, 0, 0, 0.7), 0 0 24px -8px rgba(76, 111, 255, 0.55);
    color: var(--text);
    font-family: var(--sans);
    font-size: 13px;
    font-weight: 600;
    line-height: 1.35;
    backdrop-filter: blur(12px);
    animation: cg-bubble-in 0.6s cubic-bezier(.34,1.4,.5,1) both 0.8s;
}
.cg-bubble span { position: absolute; left: 14px; right: 14px; top: 11px; opacity: 0; animation: cg-say 15s infinite; }
.cg-bubble span:nth-child(2) { animation-delay: 5s; }
.cg-bubble span:nth-child(3) { animation-delay: 10s; }
.cg-bubble span b { color: var(--signal-text); }
.cg-bubble .hover-say { animation: none; transition: opacity .2s ease; }
.st-key-floating_chat_btn:hover .cg-bubble span { animation-play-state: paused; opacity: 0 !important; }
.st-key-floating_chat_btn:hover .cg-bubble .hover-say { opacity: 1 !important; }
@keyframes cg-bubble-in { from { transform: translateY(8px) scale(.8); opacity: 0; } to { transform: none; opacity: 1; } }
@keyframes cg-say {
    0% { opacity: 0; transform: translateY(6px); }
    3%, 30% { opacity: 1; transform: none; }
    33%, 100% { opacity: 0; transform: translateY(-6px); }
}
.cg-walker { position: absolute; right: 18px; bottom: 0; width: 112px; height: 146px; animation: cg-walk 16s ease-in-out infinite; }
.cg-bot { width: 100%; height: 100%; overflow: visible; animation: cg-breathe 3.2s ease-in-out infinite; transform-origin: 50% 100%; }
.cg-bot * { transform-box: fill-box; }
.cg-bot .head { transform-origin: 50% 100%; transform: rotate(calc(var(--cg-ex, 0) * 7deg)); transition: transform .35s ease; }
.cg-bot .pupil { transform: translate(calc(var(--cg-ex, 0) * 4px), calc(var(--cg-ey, 0) * 3px)); transition: transform .12s linear; }
.cg-bot .eyes { transform-origin: 50% 50%; animation: cg-blink 4.6s infinite; }
.cg-bot .arm-r { transform-origin: 50% 8%; animation: cg-wave 16s ease-in-out infinite; }
.cg-bot .arm-l { transform-origin: 50% 8%; animation: cg-arm-l 16s ease-in-out infinite; }
.cg-bot .leg-l { transform-origin: 50% 0; animation: cg-leg-l 16s linear infinite; }
.cg-bot .leg-r { transform-origin: 50% 0; animation: cg-leg-r 16s linear infinite; }
.cg-bot .core { animation: cg-core 2.2s ease-in-out infinite; }
.cg-bot .tip { animation: cg-core 1.6s ease-in-out infinite; }
.cg-bot .shadow { transform-origin: 50% 50%; animation: cg-breathe-shadow 3.2s ease-in-out infinite; }
.st-key-floating_chat_btn:hover .cg-walker { animation-play-state: paused; }
.st-key-floating_chat_btn:hover .cg-bot { animation: cg-hop .6s cubic-bezier(.34,1.6,.5,1) infinite alternate; }
.st-key-floating_chat_btn:hover .cg-bot .arm-r { animation: cg-wave-fast .5s ease-in-out infinite alternate; }
@keyframes cg-walk {
    0%, 25% { transform: translateX(0) rotate(0); }
    31% { transform: translateX(-38px) rotate(-3deg); }
    37.5%, 62.5% { transform: translateX(-76px) rotate(0); }
    68% { transform: translateX(-38px) rotate(3deg); }
    75%, 100% { transform: translateX(0) rotate(0); }
}
@keyframes cg-breathe { 0%, 100% { transform: translateY(0); } 50% { transform: translateY(-3px); } }
@keyframes cg-breathe-shadow { 0%, 100% { transform: scaleX(1); opacity: .55; } 50% { transform: scaleX(.88); opacity: .4; } }
@keyframes cg-hop { from { transform: translateY(0); } to { transform: translateY(-9px); } }
@keyframes cg-blink { 0%, 93%, 100% { transform: scaleY(1); } 95% { transform: scaleY(.08); } }
@keyframes cg-core { 0%, 100% { opacity: 1; } 50% { opacity: .45; } }
@keyframes cg-wave {
    0%, 3% { transform: rotate(0deg); }
    6% { transform: rotate(-150deg); }
    8% { transform: rotate(-115deg); }
    10% { transform: rotate(-150deg); }
    12% { transform: rotate(-115deg); }
    14% { transform: rotate(-150deg); }
    17%, 49% { transform: rotate(0deg); }
    52% { transform: rotate(-150deg); }
    54% { transform: rotate(-115deg); }
    56% { transform: rotate(-150deg); }
    58% { transform: rotate(-115deg); }
    61%, 100% { transform: rotate(0deg); }
}
@keyframes cg-wave-fast { from { transform: rotate(-150deg); } to { transform: rotate(-110deg); } }
@keyframes cg-arm-l { 0%, 25% { transform: rotate(0); } 29%, 33% { transform: rotate(14deg); } 31%, 35% { transform: rotate(-14deg); } 37.5%, 62.5% { transform: rotate(0); } 66%, 70% { transform: rotate(14deg); } 68%, 72% { transform: rotate(-14deg); } 75%, 100% { transform: rotate(0); } }
@keyframes cg-leg-l { 0% { transform: rotate(0deg); } 25.00% { transform: rotate(0deg); } 26.56% { transform: rotate(18deg); } 28.12% { transform: rotate(-18deg); } 29.69% { transform: rotate(18deg); } 31.25% { transform: rotate(-18deg); } 32.81% { transform: rotate(18deg); } 34.38% { transform: rotate(-18deg); } 35.94% { transform: rotate(18deg); } 37.50% { transform: rotate(0deg); } 62.50% { transform: rotate(0deg); } 64.06% { transform: rotate(18deg); } 65.62% { transform: rotate(-18deg); } 67.19% { transform: rotate(18deg); } 68.75% { transform: rotate(-18deg); } 70.31% { transform: rotate(18deg); } 71.88% { transform: rotate(-18deg); } 73.44% { transform: rotate(18deg); } 75.00% { transform: rotate(0deg); } 100% { transform: rotate(0deg); } }
@keyframes cg-leg-r { 0% { transform: rotate(0deg); } 25.00% { transform: rotate(0deg); } 26.56% { transform: rotate(-18deg); } 28.12% { transform: rotate(18deg); } 29.69% { transform: rotate(-18deg); } 31.25% { transform: rotate(18deg); } 32.81% { transform: rotate(-18deg); } 34.38% { transform: rotate(18deg); } 35.94% { transform: rotate(-18deg); } 37.50% { transform: rotate(0deg); } 62.50% { transform: rotate(0deg); } 64.06% { transform: rotate(-18deg); } 65.62% { transform: rotate(18deg); } 67.19% { transform: rotate(-18deg); } 68.75% { transform: rotate(18deg); } 70.31% { transform: rotate(-18deg); } 71.88% { transform: rotate(18deg); } 73.44% { transform: rotate(-18deg); } 75.00% { transform: rotate(0deg); } 100% { transform: rotate(0deg); } }
@media (max-width: 900px) {
    .st-key-floating_chat_btn { transform: scale(.8); transform-origin: 100% 100%; right: 6px; bottom: 4px; }
}
@media (prefers-reduced-motion: reduce) {
    .cg-walker, .cg-bot, .cg-bot * { animation: none !important; }
    .cg-bubble span:first-child { opacity: 1; animation: none; }
}

.st-key-chat_panel_container {
    position: fixed;
    top: 75px;
    right: 0;
    bottom: 0;
    width: 400px;
    z-index: 999;
    background: rgba(8, 13, 32, 0.9);
    backdrop-filter: blur(20px) saturate(1.2);
    -webkit-backdrop-filter: blur(20px) saturate(1.2);
    border-left: 1px solid var(--glass-edge);
    box-shadow: -24px 0 60px rgba(0,0,0,0.5);
    padding: 18px 20px;
    display: flex;
    flex-direction: column;
    overflow-y: auto;
}
/* Page reflows instead of being covered; launcher hides (panel has its own close) */
.stApp:has(.st-key-chat_panel_container) .block-container { padding-right: calc(400px + 2.5rem) !important; }
.stApp:has(.st-key-chat_panel_container) .st-key-topbar { width: calc(100% + 400px) !important; max-width: none !important; flex: 0 0 auto !important; margin-right: -400px; }
.stApp:has(.st-key-chat_panel_container) .st-key-floating_chat_btn { display: none; }

#chat-drag-handle {
    font-family: var(--display) !important;
    font-weight: 600 !important;
    font-size: var(--t-20);
    color: var(--text);
    padding-top: 6px;
}
#chat-drag-handle:active { cursor: grabbing; }
.chat-messages-scroll { max-height: calc(100vh - 260px); overflow-y: auto; padding-right: 4px; margin-bottom: 10px; }
.chat-messages-scroll::-webkit-scrollbar { width: 5px; }
.chat-messages-scroll::-webkit-scrollbar-thumb { background: var(--line-strong); border-radius: var(--r-pill); }
.chat-container { display: flex; flex-direction: column; }
.chat-bubble-user {
    background: linear-gradient(180deg, #6A88FF, #4C6FFF);
    color: #FFFFFF;
    border-radius: var(--r) var(--r) var(--r-sm) var(--r);
    padding: 9px 13px;
    margin: 6px 0;
    max-width: 85%;
    width: fit-content;
    margin-left: auto;
    font-size: var(--t-14);
    font-weight: 500;
}
.chat-bubble-ai {
    background: #141D42;
    color: var(--text);
    border: 1px solid var(--line);
    box-shadow: none;
    border-radius: var(--r) var(--r) var(--r) var(--r-sm);
    padding: 9px 13px;
    margin: 6px 0;
    max-width: 90%;
    width: fit-content;
    align-self: flex-start;
    font-size: var(--t-14);
    line-height: 1.55;
}
.st-key-close_chat_btn button {
    background: transparent !important;
    color: var(--muted) !important;
    border: 1px solid var(--line-strong) !important;
    border-radius: var(--r-sm) !important;
    padding: 0.3em 0.7em !important;
}
.st-key-close_chat_btn button:hover { color: var(--text) !important; border-color: var(--text) !important; }
.st-key-chat_panel_container [data-testid="stFormSubmitButton"] button { padding: 0.55em 0.6em !important; width: 100%; }

.site-foot {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 16px;
    margin-top: 96px;
    padding: 24px 0 8px 0;
    border-top: 1px solid var(--line);
    font-family: var(--mono);
    font-size: var(--t-12);
    color: var(--dim);
}
.site-foot .brandline { display: flex; align-items: center; gap: 10px; color: var(--muted); }
.site-foot .brandline i { width: 10px; height: 10px; border-radius: 3px; background: var(--signal); display: inline-block; }

/* =====================================================================
   Responsive
   ===================================================================== */
@media (max-width: 1100px) {
    .st-key-navrow { overflow-x: auto; scrollbar-width: none; }
    .st-key-navrow::-webkit-scrollbar { display: none; }
}
@media (max-width: 640px) {
    .brand .sys-pill { display: inline-flex; }
    .st-key-syscol { position: absolute; top: 6px; right: 112px; width: auto !important; z-index: 2; }
    .st-key-syscol .sys-pill { display: none; }
}
@media (max-width: 900px) {
    .block-container { padding: 0 1.1rem 6rem 1.1rem !important; }
    .stApp:has(.st-key-chat_panel_container) .block-container { padding-right: 1.1rem !important; }
    .st-key-topbar { position: relative; padding: 10px 0 0 0; }
    .st-key-topbar [data-testid="stHorizontalBlock"] { gap: 6px !important; }
    .brand { justify-content: space-between; }
    .st-key-navrow { padding-bottom: 4px; mask-image: linear-gradient(90deg, #000 85%, transparent); -webkit-mask-image: linear-gradient(90deg, #000 85%, transparent); }
    .hero { grid-template-columns: 1fr; gap: 24px; padding: 28px 0 24px 0; margin-bottom: 24px; }
    .hero h1 { font-size: var(--t-40) !important; }
    .hero.big h1 { font-size: var(--t-64) !important; }
    .hero p.lede { font-size: var(--t-16); }
    .stats { grid-template-columns: repeat(2, 1fr); }
    .stats .s:nth-child(2) { border-right: none; }
    .stats .s:nth-child(-n+2) { border-bottom: 1px solid var(--line); }
    .stats .num { font-size: var(--t-40); }
    .bento { grid-template-columns: 1fr; }
    .tile.w2, .tile.w3, .tile.w4, .tile.w6 { grid-column: span 1; }
    .index .r { grid-template-columns: 32px 1fr; gap: 6px 12px; }
    .index .ds, .index .tag { grid-column: 2; justify-self: start; }
    .notes, .arch { grid-template-columns: 1fr; }
    .section-title { margin-top: 44px; }
    .section-title .aside { display: none; }
    .st-key-chat_panel_container { width: 100vw; border-left: none; top: 0; z-index: 10000; }
    .stApp:has(.st-key-chat_panel_container) .st-key-topbar { width: 100% !important; margin-right: 0; }
}
@media (prefers-reduced-motion: reduce) {
    *, *::before, *::after { animation: none !important; transition: none !important; }
}

.st-key-quickrow { margin-top: 12px; }

</style>
""", unsafe_allow_html=True)


if "page" not in st.session_state:
    st.session_state.page = "Home"
if "theme" not in st.session_state:
    st.session_state.theme = "light" if st.query_params.get("theme") == "light" else "dark"


def toggle_theme():
    st.session_state.theme = "light" if st.session_state.theme == "dark" else "dark"
    if st.session_state.theme == "light":
        st.query_params["theme"] = "light"
    elif "theme" in st.query_params:
        del st.query_params["theme"]


if "page" not in st.session_state:
    st.session_state.page = "Home"

@st.cache_data
def load_deck_html():
    return (Path(__file__).parent / "assets" / "deck.html").read_text(encoding="utf-8")


def deck_state():
    """Session data shown live on the Home control deck (read-only)."""
    ss = st.session_state
    incidents = ss.get("incidents", [])
    cpu = None
    hist = ss.get("metrics_history")
    if isinstance(hist, pd.DataFrame) and not hist.empty and "CPU (%)" in hist.columns:
        cpu = round(float(hist["CPU (%)"].iloc[-1]), 1)
    findings = ss.get("secops_findings")
    recs = ss.get("finops_recommendations")
    return {
        "open": len([i for i in incidents if i.get("status") == "Open"]),
        "incidents": len(incidents),
        "cpu": cpu,
        "findings": len(findings) if isinstance(findings, list) else None,
        "recs": len(recs) if isinstance(recs, list) else None,
        "runbook": bool(ss.get("runbook_data")),
        "chat": len(ss.get("chat_history", [])),
        "theme": ss.get("theme", "dark"),
    }

GENIE_HTML = """<div class="cg-genie" aria-hidden="true">
<div class="cg-bubble"><span>Hi, I'm <b>Genie</b>! Your cloud ops sidekick.</span><span>Need a hand? Ask me about <b>AWS, DevOps</b> or <b>security</b>.</span><span>Looking to cut costs? I can help with <b>FinOps</b> too.</span><span class="hover-say">Click me to start chatting!</span></div>
<div class="cg-walker"><svg class="cg-bot" viewBox="0 0 112 146" xmlns="http://www.w3.org/2000/svg">
<defs>
<linearGradient id="cgShell" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#C9D5FF"/></linearGradient>
<linearGradient id="cgLimb" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E4EAFF"/><stop offset="1" stop-color="#9FB2F5"/></linearGradient>
<radialGradient id="cgGlow"><stop offset="0" stop-color="#9DB4FF"/><stop offset="1" stop-color="#4C6FFF" stop-opacity="0"/></radialGradient>
</defs>
<ellipse class="shadow" cx="56" cy="141" rx="30" ry="4.5" fill="#000" opacity=".55"/>
<g class="leg-l"><rect x="40" y="108" width="12" height="24" rx="6" fill="url(#cgLimb)"/><rect x="37" y="128" width="17" height="9" rx="4.5" fill="#4C6FFF"/></g>
<g class="leg-r"><rect x="60" y="108" width="12" height="24" rx="6" fill="url(#cgLimb)"/><rect x="58" y="128" width="17" height="9" rx="4.5" fill="#4C6FFF"/></g>
<g class="arm-l"><rect x="17" y="76" width="12" height="30" rx="6" fill="url(#cgLimb)"/><circle cx="23" cy="106" r="6.5" fill="#FFFFFF"/></g>
<rect x="30" y="72" width="52" height="42" rx="18" fill="url(#cgShell)"/>
<rect x="44" y="84" width="24" height="14" rx="7" fill="#0B1233"/>
<circle class="core" cx="56" cy="91" r="4" fill="#7F9BFF"/>
<circle cx="56" cy="91" r="11" fill="url(#cgGlow)" class="core" opacity=".7"/>
<g class="arm-r"><rect x="83" y="76" width="12" height="30" rx="6" fill="url(#cgLimb)"/><circle cx="89" cy="106" r="6.5" fill="#FFFFFF"/></g>
<rect x="50" y="64" width="12" height="10" rx="4" fill="#9FB2F5"/>
<g class="head">
<line x1="56" y1="14" x2="56" y2="5" stroke="#C9D5FF" stroke-width="3" stroke-linecap="round"/>
<circle class="tip" cx="56" cy="5" r="5" fill="#4C6FFF"/>
<circle cx="56" cy="5" r="10" fill="url(#cgGlow)" class="tip"/>
<rect x="11" y="30" width="9" height="20" rx="4.5" fill="#9FB2F5"/>
<rect x="92" y="30" width="9" height="20" rx="4.5" fill="#9FB2F5"/>
<rect x="16" y="13" width="80" height="56" rx="26" fill="url(#cgShell)"/>
<rect x="24" y="23" width="64" height="36" rx="17" fill="#0B1233"/>
<path d="M30 28 Q56 20 82 28" stroke="#FFFFFF" stroke-opacity=".12" stroke-width="3" fill="none" stroke-linecap="round"/>
<g class="eyes">
<g class="pupil">
<ellipse cx="44" cy="40" rx="6" ry="7.5" fill="#8DA6FF"/><ellipse cx="68" cy="40" rx="6" ry="7.5" fill="#8DA6FF"/>
<circle cx="46" cy="37" r="2" fill="#FFFFFF"/><circle cx="70" cy="37" r="2" fill="#FFFFFF"/>
</g>
</g>
<path d="M50 51 Q56 55.5 62 51" stroke="#8DA6FF" stroke-width="2.4" fill="none" stroke-linecap="round"/>
<ellipse cx="31" cy="50" rx="4" ry="2.5" fill="#7F9BFF" opacity=".45"/><ellipse cx="81" cy="50" rx="4" ry="2.5" fill="#7F9BFF" opacity=".45"/>
</g>
</svg></div>
</div>"""

# Light "Frost" theme: overrides layered on top of the dark default when the toggle is set to light.
LIGHT_CSS = """<style>
:root {
    --ink: #EEF0F3;
    --panel: rgba(255, 255, 255, 0.62);
    --panel-2: #FFFFFF;
    --line: rgba(22, 24, 29, 0.08);
    --line-strong: rgba(22, 24, 29, 0.16);
    --rule: rgba(22, 24, 29, 0.22);
    --text: #16181D;
    --muted: #5E6474;
    --dim: #8A90A0;
    --signal: #2B4FE0;
    --signal-text: #2B4FE0;
    --signal-soft: rgba(43, 79, 224, 0.10);
    --ok: #1E9E6A;
    --warn: #C98A12;
    --crit: #D93A3A;
    --glass-edge: rgba(255, 255, 255, 0.9);
    --glass-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.95), 0 1px 2px rgba(20, 32, 90, 0.04), 0 14px 36px -14px rgba(20, 32, 90, 0.14);
}
.stApp {
    color: var(--text) !important;
    background-color: #EEF0F3 !important;
    background-image: radial-gradient(1200px 600px at 50% -10%, #FFFFFF 0%, rgba(255,255,255,0) 70%), linear-gradient(180deg, #F4F5F8 0%, #E9ECF1 100%) !important;
}
.stApp::before {
    background-image: linear-gradient(rgba(255,255,255,0.85) 1.5px, transparent 1.5px), linear-gradient(90deg, rgba(255,255,255,0.85) 1.5px, transparent 1.5px);
}
.stApp::after {
    background-image:
        radial-gradient(420px circle at var(--cg-x, -999px) var(--cg-y, -999px), rgba(43,79,224,0.10), rgba(43,79,224,0) 70%),
        linear-gradient(rgba(43,79,224,0.16) 1px, transparent 1px),
        linear-gradient(90deg, rgba(43,79,224,0.16) 1px, transparent 1px);
}
.tile, .card, .note, .spec, .comp-list, .arch .legend {
    background-image: radial-gradient(360px circle at var(--cg-x, -999px) var(--cg-y, -999px), rgba(43,79,224,0.06), transparent 60%);
}
[data-testid="stMarkdownContainer"], [data-testid="stWidgetLabel"] *, [data-testid="stCaptionContainer"] { color: inherit; }
.stApp p, .stApp li, .stApp label { color: var(--text); }
.st-key-topbar {
    background: rgba(246, 247, 249, 0.78) !important;
    box-shadow: 0 0 0 100vmax rgba(246, 247, 249, 0.78), 0 1px 0 100vmax rgba(22, 24, 29, 0.07) !important;
}
.st-key-navrow .stButton > button:hover { background: rgba(255,255,255,0.55) !important; }
.st-key-navrow .stButton > button[kind="primary"],
.st-key-navrow [data-testid="stBaseButton-primary"] {
    background: rgba(255, 255, 255, 0.9) !important;
    box-shadow: var(--glass-shadow) !important;
}
.sys-pill { background: rgba(255,255,255,0.7); }
.tile.accent { background-color: rgba(255,255,255,0.62); background-image: linear-gradient(150deg, rgba(43,79,224,0.14), rgba(255,255,255,0) 60%); border-color: rgba(43,79,224,0.22) !important; }
.chip { background: rgba(255,255,255,0.7); }
.tag.ai { color: #2B4FE0; border-color: rgba(43,79,224,0.35); }
.tag.live { border-color: rgba(30,158,106,0.35); }
.sdot.lg { box-shadow: 0 0 0 5px rgba(30,158,106,0.14); }
.sdot.lg.warn { box-shadow: 0 0 0 5px rgba(201,138,18,0.16); }
.meter i { background: linear-gradient(90deg, #4A6CFF, #2B4FE0); box-shadow: none; }
.block-container .stButton > button,
[data-testid="stFormSubmitButton"] button {
    background: linear-gradient(180deg, #4A6CFF, #2B4FE0);
    border-color: #2B4FE0;
    box-shadow: inset 0 1px 0 rgba(255,255,255,0.35), 0 8px 18px -8px rgba(43,79,224,0.6);
}
.block-container .stButton > button:hover,
[data-testid="stFormSubmitButton"] button:hover { background: #1E3BB8; border-color: #1E3BB8; }
.st-key-quickrow .stButton > button { background: rgba(255,255,255,0.7); color: var(--text); }
.st-key-quickrow .stButton > button:hover { background: #FFFFFF; color: var(--signal); }
[data-baseweb="select"] > div, [data-baseweb="input"], .stTextInput input, [data-baseweb="base-input"] { background: rgba(255,255,255,0.85) !important; }
.stApp input, .stApp textarea, [data-baseweb="select"] div { color: var(--text) !important; -webkit-text-fill-color: var(--text); }
.stApp input::placeholder { color: var(--dim) !important; -webkit-text-fill-color: var(--dim); }
[data-baseweb="popover"] [role="listbox"], [data-baseweb="popover"] ul { background: #FFFFFF !important; }
[data-baseweb="popover"] li[role="option"] { color: #16181D !important; }
[data-testid="stFileUploaderDropzone"] button { background: #FFFFFF !important; color: #16181D !important; border: 1px solid var(--line-strong) !important; }
[data-testid="stFileUploaderFile"] * { color: var(--text) !important; }
/* charts and code stay as dark "screens" so their dark-theme text stays readable */
[data-testid="stVegaLiteChart"], [data-testid="stArrowVegaLiteChart"] { background: #0E1530 !important; border-color: #0E1530 !important; }
[data-testid="stCode"] pre, .stCode pre { background: #0E1530 !important; }
.st-key-chat_panel_container { background: rgba(248, 249, 251, 0.92) !important; box-shadow: -24px 0 60px rgba(20,32,90,0.12) !important; }
.chat-bubble-ai { background: #FFFFFF !important; box-shadow: 0 6px 16px -10px rgba(20,32,90,0.2) !important; }
.cg-bubble { background: rgba(255,255,255,0.96); border-color: rgba(43,79,224,0.22); color: #16181D; box-shadow: 0 14px 30px -12px rgba(20,32,90,0.35); }
.cg-bubble span b { color: #2B4FE0; }
.arch svg [fill="#121A38"] { fill: #FFFFFF; }
.arch svg [fill="#EEF2FF"] { fill: #16181D; }
.arch svg [fill="#8A96C0"] { fill: #8A90A0; }
.arch svg [fill="rgba(150,172,255,0.55)"] { fill: rgba(22,24,29,0.5); }
.arch svg [stroke="rgba(150,172,255,0.28)"] { stroke: rgba(22,24,29,0.14); }
.arch svg [stroke="rgba(127,155,255,0.8)"] { stroke: rgba(43,79,224,0.6); }
.st-key-theme_toggle button { background: rgba(255,255,255,0.75) !important; }
</style>"""

if st.session_state.theme == "light":
    st.markdown(LIGHT_CSS, unsafe_allow_html=True)

NAV_ITEMS = [
    [("Home", "Home")],
    [("Dashboard", "Dashboard"), ("Monitoring", "Monitoring"), ("Incidents", "Incidents"),
     ("Status", "Status"), ("Architecture", "Architecture"), ("Live Deployments", "Deployments")],
    [("SecOps Auditor", "SecOps"), ("FinOps Optimizer", "FinOps"), ("Runbooks", "Runbooks")],
]


def go_to(target):
    # on_click runs before the rerun, so the active tab is highlighted on the same click
    st.session_state.page = target


def hero(num, group, title, lede, rows=None):
    """Split page header. rows = [(label, value, css_class)] shown in the right-hand spec card."""
    spec = ""
    if rows:
        spec = '<div class="spec">' + "".join(
            f'<div class="row"><span class="k">{k}</span><span class="v {cls}">{v}</span></div>' for k, v, cls in rows
        ) + "</div>"
    cls = "hero" if rows else "hero solo"
    st.markdown(
        f'<div class="{cls}"><div><div class="kicker">{num} / <b>{group}</b></div>'
        f'<h1>{title}</h1><p class="lede">{lede}</p></div>{spec}</div>',
        unsafe_allow_html=True,
    )


_open_now = len([i for i in st.session_state.get("incidents", []) if i["status"] == "Open"])
_pill = (f'<span class="sys-pill alert"><span class="dot"></span>{_open_now} open</span>' if _open_now
         else '<span class="sys-pill"><span class="dot"></span>Nominal</span>')
with st.container(key="topbar"):
    col_brand, col_nav, col_sys = st.columns([1.45, 8.15, 1.25], vertical_alignment="center")
    with col_brand:
        st.markdown(f'<div class="brand"><span style="display:flex; align-items:center; gap:10px;"><span class="mark"></span><span class="word">CloudGenie</span></span>{_pill}</div>', unsafe_allow_html=True)
    with col_nav:
        with st.container(horizontal=True, key="navrow", vertical_alignment="center", gap="small"):
            for group_index, items in enumerate(NAV_ITEMS):
                if group_index:
                    st.markdown('<span class="navsep"></span>', unsafe_allow_html=True, width="content")
                for target, short in items:
                    st.button(short, key=f"navbtn_{target}", on_click=go_to, args=(target,),
                              type="primary" if st.session_state.page == target else "tertiary")
    with col_sys:
        with st.container(key="syscol", horizontal=True, horizontal_alignment="right", vertical_alignment="center", gap="small"):
            _dark = st.session_state.theme == "dark"
            st.button("Theme", key="theme_toggle", on_click=toggle_theme,
                      icon=":material/light_mode:" if _dark else ":material/dark_mode:",
                      help="Switch to the light theme" if _dark else "Switch to the dark theme")
            st.markdown(_pill, unsafe_allow_html=True, width="content")

page = st.session_state.page

if "show_chat" not in st.session_state:
    st.session_state.show_chat = False
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if st.session_state.show_chat:
    with st.container(key="chat_panel_container"):
        header_col1, header_col2 = st.columns([5, 1])
        with header_col1:
            st.markdown('<div id="chat-drag-handle" style="cursor:move; ">Ask CloudGenie</div>', unsafe_allow_html=True)
        with header_col2:
            with st.container(key="close_chat_btn"):
                closed = st.button("✕")

        if len(st.session_state.chat_history) == 0:
            st.info("I'm specialized in cloud engineering, DevOps, security, and cost optimization topics only.")

        chat_html = '<div class="chat-messages-scroll"><div class="chat-container">'
        for msg in st.session_state.chat_history:
            css_class = "chat-bubble-user" if msg["role"] == "user" else "chat-bubble-ai"
            chat_html += f'<div class="{css_class}">{msg["content"]}</div>'
        chat_html += '</div></div>'
        st.markdown(chat_html, unsafe_allow_html=True)

        with st.form(key="chat_form", clear_on_submit=True):
            col_input, col_send = st.columns([4, 1])
            with col_input:
                user_question = st.text_input("Type your question...", label_visibility="collapsed")
            with col_send:
                submitted = st.form_submit_button("Send")

        if submitted and user_question.strip():
            st.session_state.chat_history.append({"role": "user", "content": user_question})
            with st.spinner("Thinking..."):
                chat_prompt = f"""You are CloudGenie, a friendly AI assistant specialized in cloud engineering, DevOps, security operations, and cost optimization. Answer clearly and concisely (2-4 sentences unless more detail is genuinely needed). If the question is unrelated to cloud/DevOps/tech topics, politely redirect the user back to cloud-related topics instead of answering.

User question: {user_question}
"""
                try:
                    response = model.generate_content(chat_prompt)
                    answer = response.text.strip()
                except Exception as e:
                    answer = "Rate limit reached — please wait about 30-60 seconds and try again."
            st.session_state.chat_history.append({"role": "ai", "content": answer})
            st.rerun()

        if closed:
            st.session_state.show_chat = False
            st.rerun()


# --- Runbooks ---
if page == "Runbooks":
    hero("09", "AI Tools", "Runbook <em>Generator</em>", "AI-generated incident response runbooks.",
         [("Templates", "6 + custom", ""), ("Engine", "Gemini · live", "live"), ("Output", "Detection · steps · prevention", "")])

    common_incidents = [
        "Database connection timeout",
        "High memory usage",
        "Failed deployment rollback",
        "SSL certificate expiration",
        "API rate limit exceeded",
        "Disk space exhaustion",
        "Custom (type your own)"
    ]

    selected = st.selectbox("Select an incident type", common_incidents)

    if selected == "Custom (type your own)":
        incident_type = st.text_input("Describe the incident type")
    else:
        incident_type = selected

    if st.button("Generate runbook") and incident_type.strip():
        with st.spinner("Generating runbook..."):
            runbook_prompt = f"""You are a senior SRE creating an incident response runbook for a team's internal documentation. Create a structured runbook for this incident type: "{incident_type}"

Return ONLY a valid JSON object with this exact structure (no markdown, no extra text):
{{
  "title": "runbook title",
  "severity": "High/Medium/Low",
  "detection": "how this incident is typically detected",
  "steps": ["step 1", "step 2", "step 3", "..."],
  "prevention": "brief note on preventing recurrence"
}}
"""
            try:
                response = model.generate_content(runbook_prompt)
                raw_text = response.text.strip().replace("```json", "").replace("```", "").strip()
                st.session_state.runbook_data = json.loads(raw_text)
            except Exception as e:
                st.session_state.runbook_data = None
                st.warning("Rate limit reached or couldn't parse response — please wait 30-60 seconds and try again.")

    if st.session_state.get("runbook_data") is not None:
        rb = st.session_state.runbook_data
        severity_color = {"High": "risk-high", "Medium": "risk-med", "Low": "risk-low"}.get(rb.get("severity", "Medium"), "risk-med")

        steps_html = "".join([f"<li style='margin-bottom:8px;'>{step}</li>" for step in rb.get("steps", [])])

        runbook_html = f"""
<div class="risk-card {severity_color}" style="padding:24px;">
<h3 style="margin-top:0; color:var(--text);">{rb.get('title','')}</h3>
<p><b>Severity:</b> {rb.get('severity','')}</p>
<p><b>Detection:</b> {rb.get('detection','')}</p>
<p><b>Response Steps:</b></p>
<ol style="color:var(--muted);">{steps_html}</ol>
<p><b>Prevention:</b> <span style="color:var(--muted);">{rb.get('prevention','')}</span></p>
</div>
"""
        st.markdown(runbook_html, unsafe_allow_html=True)

with st.container(key="floating_chat_btn"):
    st.markdown(GENIE_HTML, unsafe_allow_html=True)
    if st.button("Ask CloudGenie"):
        st.session_state.show_chat = not st.session_state.show_chat
        st.rerun()


# --- Home ---
if page == "Home":
    with st.container(key="deck"):
        components.html(load_deck_html().replace("__CG_STATE__", json.dumps(deck_state()).replace("</", "<\\/")), height=720)

    st.markdown("""<div class="shelf-intro"><h2>Cloud ops, with an <em>AI co-pilot</em>.</h2><p>CloudGenie is a working cloud operations platform: live monitoring, an incident timeline, a public status page, and three AI tools — a security auditor, a cost optimizer and a runbook generator — all answering with real Gemini responses. Select any tile above to see its live status, then open the module.</p></div>""", unsafe_allow_html=True)

    st.markdown("""<div class="stats" style="margin-top:48px;">
<div class="s"><div class="num">9</div><div class="cap">Modules</div></div>
<div class="s"><div class="num">4<sup>AI</sup></div><div class="cap">Live Gemini features</div></div>
<div class="s"><div class="num">2</div><div class="cap">Deploy targets</div></div>
<div class="s"><div class="num">1</div><div class="cap">Terraform stack on AWS</div></div>
</div>""", unsafe_allow_html=True)

    st.markdown("""<div class="section-title"><span class="n">01</span><span class="t">Tech stack</span><span class="rule"></span><span class="aside">What powers it</span></div>
<div class="bento">
<div class="tile w3 accent"><span class="glyph">01</span><div class="where">Live Deployments</div><div class="name">Cloud &amp; Infrastructure</div><div class="chips"><span class="chip">AWS EC2</span><span class="chip">VPC &amp; Security Groups</span><span class="chip">EBS</span><span class="chip">Terraform (IaC)</span></div></div>
<div class="tile w3"><span class="glyph">02</span><div class="where">The app itself</div><div class="name">Application</div><div class="chips"><span class="chip">Python</span><span class="chip">Streamlit</span><span class="chip">pandas</span><span class="chip">Git / GitHub</span></div></div>
<div class="tile w2"><span class="glyph">03</span><div class="where">SecOps · FinOps · Runbooks</div><div class="name">AI</div><div class="chips"><span class="chip">Gemini API</span><span class="chip">Prompt design</span><span class="chip">Structured JSON</span></div></div>
<div class="tile w2"><span class="glyph">04</span><div class="where">Monitoring · Incidents · Status</div><div class="name">Operations</div><div class="chips"><span class="chip">Security auditing</span><span class="chip">Cost optimization</span><span class="chip">Incident response</span></div></div>
<div class="tile w2"><span class="glyph">05</span><div class="where">Every page</div><div class="name">Interface</div><div class="chips"><span class="chip">Custom design system</span><span class="chip">Responsive layout</span></div></div>
</div>""", unsafe_allow_html=True)

    st.markdown("""<div class="section-title"><span class="n">02</span><span class="t">Notes</span><span class="rule"></span></div>
<div class="notes">
<div class="note"><h4>How it's built</h4><p>Coded in <b>Python</b>, integrated with Google's <b>Gemini API</b> for real AI analysis, version-controlled with <b>Git/GitHub</b>, and deployed on both Streamlit Community Cloud and real <b>AWS infrastructure</b> (EC2, VPC, Security Groups) provisioned with <b>Terraform</b> — a full working deployment pipeline, not just a design mockup.</p></div>
<div class="note"><h4>Real vs. simulated</h4><p>All AI-powered features (SecOps, FinOps, Ask CloudGenie, Runbooks) use <b>real, live Gemini API responses</b>. Some supporting data — like the 6-month billing history and live system metrics — is simulated by design. The Live Deployments page links to a genuinely separate, real AWS deployment of this same app, provisioned entirely through Infrastructure-as-Code.</p></div>
</div>""", unsafe_allow_html=True)

# --- Dashboard ---
elif page == "Dashboard":
    _incidents = st.session_state.get("incidents", [])
    hero("01", "Overview", "Dashboard", "Welcome to CloudGenie — your AI-powered cloud engineering portfolio.",
         [("Security scan", "Done" if st.session_state.get("secops_findings") is not None else "Not yet", ""),
          ("FinOps analysis", "Done" if st.session_state.get("finops_recommendations") is not None else "Not yet", ""),
          ("Incidents logged", str(len(_incidents)), "")])

    secops_findings = st.session_state.get("secops_findings")
    if secops_findings is not None:
        score = 100
        for f in secops_findings:
            risk = f.get("risk", "Low")
            score -= {"High": 20, "Medium": 10, "Low": 5}.get(risk, 5)
        score = max(score, 0)
        security_value = f"{score}/100"
    else:
        security_value = "Run a scan first"

    finops_recs = st.session_state.get("finops_recommendations")
    if finops_recs is not None:
        total = 0
        for r in finops_recs:
            digits = "".join(c for c in r.get("estimated_savings", "") if c.isdigit())
            if digits:
                total += int(digits)
        savings_value = f"${total}/month" if total > 0 else "No savings found"
    else:
        savings_value = "Run FinOps analysis first"

    open_count = len([i for i in st.session_state.get("incidents", []) if i["status"] == "Open"])
    if secops_findings is not None:
        sec_html = (f'<div class="metric">{score}<span style="color:var(--dim); font-size:var(--t-20);"> /100</span></div>'
                    f'<div class="meter"><i style="width:{score}%"></i></div>'
                    f'<div class="hint">{len(secops_findings)} finding(s) in the last scan</div>')
    else:
        sec_html = '<div class="metric empty">—</div><div class="hint">No scan yet. Upload a config in SecOps Auditor.</div>'
    if finops_recs is not None:
        sav_html = f'<div class="metric">{savings_value}</div><div class="hint">{len(finops_recs)} recommendation(s)</div>'
    else:
        sav_html = '<div class="metric empty">—</div><div class="hint">No analysis yet. Run it in FinOps Optimizer.</div>'
    inc_hint = "Review them on the Incidents page." if open_count else "Nothing needs attention."
    steps = [
        ("Run a SecOps scan", secops_findings is not None),
        ("Get FinOps recommendations", finops_recs is not None),
        ("Refresh metrics on Monitoring", len(st.session_state.get("metrics_history", [])) > 0),
    ]
    steps_html = "".join(f'<li class="{"done" if ok else ""}"><span class="box"></span>{label}</li>' for label, ok in steps)
    st.markdown(f"""<div class="bento">
<div class="tile w3"><div class="where">Security score</div>{sec_html}</div>
<div class="tile w3"><div class="where">Monthly savings found</div>{sav_html}</div>
<div class="tile w2"><div class="where">Open incidents</div><div class="metric{'' if open_count else ' empty'}">{open_count}</div><div class="hint">{inc_hint}</div></div>
<div class="tile w4"><div class="where">Get started</div><ul class="checklist">{steps_html}</ul></div>
</div>""", unsafe_allow_html=True)
    with st.container(horizontal=True, key="quickrow"):
        st.button("Open SecOps Auditor", key="qa_secops", on_click=go_to, args=("SecOps Auditor",))
        st.button("Open FinOps Optimizer", key="qa_finops", on_click=go_to, args=("FinOps Optimizer",))
        st.button("Open Monitoring", key="qa_monitoring", on_click=go_to, args=("Monitoring",))

# --- Monitoring ---
elif page == "Monitoring":
    hero("02", "Overview", "Monitoring", "Live system health metrics (simulated).",
         [("Data", "Simulated", ""), ("Window", "Last 20 samples", ""), ("Alert at", "CPU > 85%", "")])

    if "metrics_history" not in st.session_state:
        st.session_state.metrics_history = pd.DataFrame({
            "Time": [], "CPU (%)": [], "Memory (%)": [], "Network (Mbps)": []
        })

    if st.button("Refresh metrics"):
        new_row = pd.DataFrame({
            "Time": [datetime.datetime.now().strftime("%H:%M:%S")],
            "CPU (%)": [random.randint(20, 95)],
            "Memory (%)": [random.randint(30, 90)],
            "Network (Mbps)": [random.randint(10, 500)],
        })
        st.session_state.metrics_history = pd.concat(
            [st.session_state.metrics_history, new_row], ignore_index=True
        ).tail(20)

    if len(st.session_state.metrics_history) == 0:
        st.info("Click 'Refresh metrics' to start monitoring.")
    else:
        latest = st.session_state.metrics_history.iloc[-1]
        st.markdown(f"""
        <div class="card-grid">
            <div class="card"><div class="label">CPU Usage</div><div class="value glow">{latest['CPU (%)']}%</div></div>
            <div class="card"><div class="label">Memory Usage</div><div class="value glow">{latest['Memory (%)']}%</div></div>
            <div class="card"><div class="label">Network Throughput</div><div class="value glow">{latest['Network (Mbps)']} Mbps</div></div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        chart_df = st.session_state.metrics_history.set_index("Time")
        st.line_chart(chart_df)

        if latest["CPU (%)"] > 85:
            st.warning("High CPU usage detected — potential scaling event.")
            if "incidents" not in st.session_state:
                st.session_state.incidents = []
            already_logged = any(
                inc["time"] == latest["Time"] for inc in st.session_state.incidents
            )
            if not already_logged:
                st.session_state.incidents.append({
                    "time": latest["Time"],
                    "description": f"High CPU usage detected ({latest['CPU (%)']}%)",
                    "status": "Open"
                })

# --- Incidents ---
elif page == "Incidents":
    _incidents = st.session_state.get("incidents", [])
    hero("03", "Overview", "Incident <em>Timeline</em>", "Auto-logged incidents from live monitoring.",
         [("Logged", str(len(_incidents)), ""),
          ("Open", str(len([i for i in _incidents if i["status"] == "Open"])), ""),
          ("Source", "Monitoring alerts", "")])

    if "incidents" not in st.session_state:
        st.session_state.incidents = []

    if len(st.session_state.incidents) == 0:
        st.info("No incidents logged yet. Trigger high CPU usage on the Monitoring page to generate one.")
    else:
        for i, incident in enumerate(reversed(st.session_state.incidents)):
            real_index = len(st.session_state.incidents) - 1 - i
            status_class = "incident-open" if incident["status"] == "Open" else "incident-resolved"
            badge_class = "badge-open" if incident["status"] == "Open" else "badge-resolved"

            col1, col2 = st.columns([5, 1])
            with col1:
                st.markdown(f"""
                <div class="incident-card {status_class}">
                    <div>
                        <b>{incident['description']}</b><br>
                        <span class="when">{incident['time']}</span>
                    </div>
                    <span class="badge {badge_class}">{incident['status']}</span>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                if incident["status"] == "Open":
                    if st.button("Resolve", key=f"resolve_{real_index}"):
                        st.session_state.incidents[real_index]["status"] = "Resolved"
                        st.rerun()

# --- Status ---
elif page == "Status":
    hero("04", "Overview", "System <em>Status</em>", "Live operational status overview.",
         [("Components", "4", ""), ("Source", "Incident tracker", ""), ("Refresh", "Every page load", "")])

    open_incidents = [i for i in st.session_state.get("incidents", []) if i["status"] == "Open"]
    degraded = bool(open_incidents)
    overall_label = "Degraded performance" if degraded else "All systems operational"
    st.markdown(f"""<div class="card-grid">
<div class="card" style="grid-column: span 2;"><div class="label">Overall status</div><div class="value sm" style="margin-top:18px;"><span class="sdot lg {'warn' if degraded else ''}"></span>{overall_label}</div></div>
<div class="card"><div class="label">Open incidents</div><div class="value">{len(open_incidents)}</div></div>
</div>""", unsafe_allow_html=True)

    status_components = [
        ("SecOps Auditor", "Operational"),
        ("FinOps Optimizer", "Operational"),
        ("Monitoring Engine", "Degraded" if open_incidents else "Operational"),
        ("Incident Tracker", "Operational"),
    ]
    comp_rows = "".join(
        f'<div class="c"><span><span class="sdot {"" if status == "Operational" else "warn"}"></span>{name}</span>'
        f'<span class="badge {"badge-resolved" if status == "Operational" else "badge-open"}">{status}</span></div>'
        for name, status in status_components
    )
    st.markdown(f'<div class="section-title"><span class="n">A</span><span class="t">Components</span><span class="rule"></span></div><div class="comp-list">{comp_rows}</div>', unsafe_allow_html=True)

    if open_incidents:
        st.markdown('<div class="section-title"><span class="n">B</span><span class="t">Active incidents</span><span class="rule"></span></div>', unsafe_allow_html=True)
        for inc in open_incidents:
            st.markdown(f"""<div class="incident-card incident-open"><div><b>{inc['description']}</b><br><span class="when">{inc['time']}</span></div><span class="badge badge-open">Open</span></div>""", unsafe_allow_html=True)

# --- Architecture ---
elif page == "Architecture":
    hero("05", "Overview", "Architecture", "How CloudGenie's fictional system is structured.",
         [("Tiers", "4", ""), ("Web servers", "2, load-balanced", ""), ("Type", "Reference design", "")])

    st.markdown("""<div class="arch"><div class="card diagram"><svg viewBox="0 0 700 420" xmlns="http://www.w3.org/2000/svg"><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="3" orient="auto" markerUnits="strokeWidth"><path d="M0,0 L0,6 L8,3 z" fill="rgba(150,172,255,0.55)"/></marker></defs><line class="flow" x1="350" y1="66" x2="350" y2="112" stroke="rgba(127,155,255,0.8)" stroke-width="1.5" marker-end="url(#arrow)"/><line class="flow" x1="350" y1="168" x2="190" y2="226" stroke="rgba(127,155,255,0.8)" stroke-width="1.5" marker-end="url(#arrow)"/><line class="flow" x1="350" y1="168" x2="510" y2="226" stroke="rgba(127,155,255,0.8)" stroke-width="1.5" marker-end="url(#arrow)"/><line class="flow" x1="190" y1="282" x2="340" y2="340" stroke="rgba(127,155,255,0.8)" stroke-width="1.5" marker-end="url(#arrow)"/><line class="flow" x1="510" y1="282" x2="360" y2="340" stroke="rgba(127,155,255,0.8)" stroke-width="1.5" marker-end="url(#arrow)"/><rect x="250" y="10" width="200" height="56" rx="10" fill="#121A38" stroke="rgba(150,172,255,0.28)"/><text x="264" y="30" fill="#8A96C0" font-size="11" font-family="Plus Jakarta Sans, sans-serif">01</text><text x="350" y="44" fill="#EEF2FF" font-size="18" font-family="Plus Jakarta Sans, sans-serif" font-weight="600" text-anchor="middle">Users / CDN</text><rect x="250" y="112" width="200" height="56" rx="10" fill="#121A38" stroke="rgba(150,172,255,0.28)"/><text x="264" y="132" fill="#8A96C0" font-size="11" font-family="Plus Jakarta Sans, sans-serif">02</text><text x="350" y="146" fill="#EEF2FF" font-size="18" font-family="Plus Jakarta Sans, sans-serif" font-weight="600" text-anchor="middle">Load Balancer</text><rect x="90" y="226" width="200" height="56" rx="10" fill="#121A38" stroke="rgba(150,172,255,0.28)"/><text x="104" y="246" fill="#8A96C0" font-size="11" font-family="Plus Jakarta Sans, sans-serif">03</text><text x="190" y="260" fill="#EEF2FF" font-size="18" font-family="Plus Jakarta Sans, sans-serif" font-weight="600" text-anchor="middle">Web Server 1</text><rect x="410" y="226" width="200" height="56" rx="10" fill="#121A38" stroke="rgba(150,172,255,0.28)"/><text x="424" y="246" fill="#8A96C0" font-size="11" font-family="Plus Jakarta Sans, sans-serif">03</text><text x="510" y="260" fill="#EEF2FF" font-size="18" font-family="Plus Jakarta Sans, sans-serif" font-weight="600" text-anchor="middle">Web Server 2</text><rect x="250" y="344" width="200" height="56" rx="10" fill="#121A38" stroke="rgba(150,172,255,0.28)"/><text x="264" y="364" fill="#8A96C0" font-size="11" font-family="Plus Jakarta Sans, sans-serif">04</text><text x="350" y="378" fill="#EEF2FF" font-size="18" font-family="Plus Jakarta Sans, sans-serif" font-weight="600" text-anchor="middle">Database</text></svg></div><div class="legend"><div class="li"><span class="no">01</span><span class="nm">Users / CDN</span><span class="ds">Entry point for traffic; caches static content close to users for speed.</span></div><div class="li"><span class="no">02</span><span class="nm">Load Balancer</span><span class="ds">Distributes incoming requests evenly across available web servers.</span></div><div class="li"><span class="no">03</span><span class="nm">Web Servers</span><span class="ds">Run the application logic; multiple instances allow redundancy and scaling.</span></div><div class="li"><span class="no">04</span><span class="nm">Database</span><span class="ds">Stores and retrieves persistent application data.</span></div></div></div>""", unsafe_allow_html=True)

# --- Live Deployments ---
elif page == "Live Deployments":
    hero("06", "Overview", "Live <em>Deployments</em>", "Real cloud infrastructure projects I've built and deployed.",
         [("Provider", "AWS", ""), ("Provisioning", "Terraform", ""), ("Status", "Live", "live")])

    deployments = [
        {
            "name": "CloudGenie — Live AWS Deployment",
            "provider": "AWS",
            "description": "This same CloudGenie app, self-provisioned on real AWS infrastructure rather than a managed platform — built entirely with Terraform (Infrastructure as Code).",
            "services": "EC2 (t3.micro), VPC, Internet Gateway, Security Groups, EBS — provisioned via Terraform",
            "link": "http://32.195.126.106"
        },
    ]

    for d in deployments:
        link_html = f'<a href="{d["link"]}" target="_blank" style="color:var(--signal); text-decoration:none; font-weight:600;">Visit live project →</a>' if d["link"] else '<span style="color:var(--dim); font-size:13px;">Not deployed yet</span>'

        card_html = f"""
<div class="card" style="margin-bottom:16px; max-width:100%;">
<div style="display:flex; justify-content:space-between; align-items:center;">
<div class="label">{d['name']}</div>
<span class="tag">{d['provider']}</span>
</div>
<div style="color:var(--muted); margin-top:10px; font-size:14px;">{d['description']}</div>
<div style="color:var(--dim); margin-top:6px; font-size:12px;"><b>Services used:</b> {d['services']}</div>
<div style="margin-top:12px;">{link_html}</div>
</div>
"""
        st.markdown(card_html, unsafe_allow_html=True)

    st.info("This is a placeholder example. More real deployments will be added here as I build and ship them on AWS, GCP, and Azure.")        

# --- SecOps Auditor ---
elif page == "SecOps Auditor":
    hero("07", "AI Tools", "SecOps <em>Auditor</em>", "Upload a config or log file to scan for vulnerabilities.",
         [("Accepts", ".txt · .json · .log", ""), ("Engine", "Gemini · live", "live"), ("Fixes", "Terraform / AWS CLI", "")])
    uploaded_file = st.file_uploader("Upload a file for AI security analysis", type=["txt", "json", "log"])

    if uploaded_file is not None:
        st.write(f"File received: **{uploaded_file.name}**")
        file_content = uploaded_file.read().decode("utf-8", errors="ignore")

        if st.button("Scan with AI"):
            with st.spinner("Analyzing file for security risks..."):
                prompt = f"""This is a classroom exercise for a student's cloud security course. Below is a made-up, non-functional example configuration (all values are placeholders, not real credentials or systems). Your task is purely educational: identify which configuration PATTERNS would be considered risky in a real system, for teaching purposes. Do not repeat literal values back — describe the pattern category only (e.g. "hardcoded weak password" not the actual string).
Return ONLY a valid JSON array (no markdown, no extra text) where each item has this exact structure:
{{"risk": "High" or "Medium" or "Low", "title": "short title", "description": "1-2 sentence explanation and recommendation"}}

If there are no notable risks, return an empty array: []

File content:
{file_content[:4000]}
"""
                try:
                    response = model.generate_content(prompt)
                    raw_text = response.text.strip()
                    raw_text = raw_text.replace("```json", "").replace("```", "").strip()
                    st.session_state.secops_findings = json.loads(raw_text)
                except Exception as e:
                    st.session_state.secops_findings = None
                    st.error("Couldn't parse AI response. Raw output shown below.")
                    st.code(response.text if 'response' in dir() else str(e))

        if st.session_state.get("secops_findings") is not None:
            findings = st.session_state.secops_findings
            if len(findings) == 0:
                st.success("No significant risks detected in this file.")
            else:
                risk_class_map = {"High": "risk-high", "Medium": "risk-med", "Low": "risk-low"}
                for idx, finding in enumerate(findings):
                    risk = finding.get("risk", "Low")
                    css_class = risk_class_map.get(risk, "risk-low")
                    card_html = f"""
<div class="risk-card {css_class}"><span class="sev">{risk.upper()}</span><b>{finding.get('title','')}</b><br><span style="color:var(--muted);">{finding.get('description','')}</span></div>
"""
                    st.markdown(card_html, unsafe_allow_html=True)
                    if st.button("Fix with AI", key=f"fix_{idx}"):
                        with st.spinner("Generating fix..."):
                            fix_prompt = f"""You are a cloud infrastructure engineer. Given this security risk, provide a specific fix as a Terraform resource block or AWS CLI command (whichever is more appropriate). Return ONLY the code, no explanation, no markdown code fences.

Risk: {finding.get('title','')}
Details: {finding.get('description','')}
"""
                            try:
                                fix_response = model.generate_content(fix_prompt)
                                fix_code = fix_response.text.strip().replace("```hcl", "").replace("```bash", "").replace("```", "").strip()
                                st.code(fix_code, language="hcl")
                            except Exception as e:
                                st.warning("Rate limit reached — please wait about 30-60 seconds and click 'Fix with AI' again.")                   

                    Details: {finding.get('description','')}
    else:
        st.caption("No file uploaded yet.")

# --- FinOps Optimizer ---
elif page == "FinOps Optimizer":
    months = ["Apr", "May", "Jun", "Jul", "Aug", "Sep"]
    monthly_cost = [1450, 1580, 1390, 1240, 1180, 1020]
    hero("08", "AI Tools", "FinOps <em>Optimizer</em>", "Analyze cloud billing to find savings opportunities.",
         [("Current spend", f"${monthly_cost[-1]:,}/mo", "big"),
          ("Since " + months[0], f"−{round((monthly_cost[0] - monthly_cost[-1]) / monthly_cost[0] * 100, 1)}%", ""),
          ("Engine", "Gemini · live", "live")])

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("6-Month Cost Trend")
    st.caption("Monthly cloud spend before optimization recommendations were applied.")

    trend_df = pd.DataFrame({
        "Month": months,
        "Cloud Spend ($)": monthly_cost
    })
    st.line_chart(trend_df.set_index("Month"))

    total_saved = monthly_cost[0] - monthly_cost[-1]
    pct_saved = round((total_saved / monthly_cost[0]) * 100, 1)
    st.success(f"Spend down **{pct_saved}%** since April — roughly **${total_saved}/month** saved through ongoing optimization.")

    st.markdown("<br>", unsafe_allow_html=True)
    st.subheader("AI Cost Optimization Recommendations")

    mock_billing_data = """
Monthly Cloud Billing Summary (September):
- EC2 instance web-prod-02: running 24/7 at m5.xlarge, average CPU utilization 8%
- RDS database db-main: db.r5.2xlarge, average connections 12, storage 500GB (200GB used)
- S3 bucket 'old-backups-2023': 800GB, no access in 90+ days, no lifecycle policy
- Elastic IP allocated but unattached: 3 addresses
- EBS volumes: 5 unattached volumes totaling 200GB
Total monthly spend: $1,020
"""

    if st.button("Get AI recommendations"):
        with st.spinner("Analyzing billing data for cost savings..."):
            prompt = f"""You are a FinOps cost optimization specialist. Analyze this mock cloud billing data and identify specific cost-saving opportunities.

Return ONLY a valid JSON array (no markdown, no extra text) where each item has this exact structure:
{{"title": "short title", "description": "1-2 sentence explanation of the issue and fix", "estimated_savings": "$XX/month"}}

Billing data:
{mock_billing_data}
"""
            try:
                response = model.generate_content(prompt)
                raw_text = response.text.strip()
                raw_text = raw_text.replace("```json", "").replace("```", "").strip()
                st.session_state.finops_recommendations = json.loads(raw_text)
            except Exception as e:
                st.session_state.finops_recommendations = None
                st.error("Couldn't parse AI response. Raw output shown below.")
                st.code(response.text if 'response' in dir() else str(e))

    if st.session_state.get("finops_recommendations") is not None:
        recommendations = st.session_state.finops_recommendations
        if len(recommendations) == 0:
            st.info("No additional optimization opportunities found.")
        else:
            cards_html = '<div class="card-grid">'
            for rec in recommendations:
                cards_html += f"""
<div class="card">
<div class="label">{rec.get('title','')}</div>
<div class="value sm">{rec.get('estimated_savings','')}</div>
<div style="color:var(--muted); margin-top:8px; font-size:14px;">{rec.get('description','')}</div>
</div>
"""
            cards_html += '</div>'
            st.markdown(cards_html, unsafe_allow_html=True)

st.markdown(
    f'<footer class="site-foot"><span class="brandline"><i></i>CloudGenie</span>'
    f'<span>© {datetime.date.today().year} @DignosCarlito</span></footer>',
    unsafe_allow_html=True,
)

# Cursor tracking for the glow, the grid and Genie's eyes. Injected into the page once.
components.html("""
<script>
(function () {
    const P = window.parent, D = P.document;
    if (D.getElementById("cg-pointer")) return;
    const s = D.createElement("script");
    s.id = "cg-pointer";
    s.textContent = `(function () {
        const R = document.documentElement;
        let x = -999, y = -999, queued = false;
        function apply() {
            queued = false;
            R.style.setProperty("--cg-x", x + "px");
            R.style.setProperty("--cg-y", y + "px");
            const head = document.querySelector(".cg-bot .head");
            if (head) {
                const b = head.getBoundingClientRect();
                const ex = Math.max(-1, Math.min(1, (x - (b.left + b.width / 2)) / 260));
                const ey = Math.max(-1, Math.min(1, (y - (b.top + b.height / 2)) / 260));
                R.style.setProperty("--cg-ex", ex.toFixed(3));
                R.style.setProperty("--cg-ey", ey.toFixed(3));
            }
        }
        window.cgPoint = function (nx, ny) { x = nx; y = ny; if (!queued) { queued = true; requestAnimationFrame(apply); } };
        addEventListener("pointermove", e => window.cgPoint(e.clientX, e.clientY), { passive: true });
    })();`;
    D.head.appendChild(s);
})();
</script>
""", height=0)

components.html("""
<script>
(function() {
    const doc = window.parent.document;
    console.log("DRAG SCRIPT LOADED");
    let isDragging = false;
    let offsetX = 0, offsetY = 0;

    doc.addEventListener('mousedown', function(e) {
        const handle = e.target.closest('#chat-drag-handle');
        if (!handle) return;

        const panel = doc.querySelector('.st-key-chat_panel_container');
        if (!panel) return;

        isDragging = true;
        const rect = panel.getBoundingClientRect();
        offsetX = e.clientX - rect.left;
        offsetY = e.clientY - rect.top;

        panel.style.right = 'auto';
        panel.style.bottom = 'auto';
        panel.style.left = rect.left + 'px';
        panel.style.top = rect.top + 'px';

        e.preventDefault();
    });

    doc.addEventListener('mousemove', function(e) {
        if (!isDragging) return;
        const panel = doc.querySelector('.st-key-chat_panel_container');
        if (!panel) return;

        let newX = e.clientX - offsetX;
        let newY = e.clientY - offsetY;

        newX = Math.max(0, Math.min(newX, window.parent.innerWidth - panel.offsetWidth));
        newY = Math.max(0, Math.min(newY, window.parent.innerHeight - panel.offsetHeight));

        panel.style.left = newX + 'px';
        panel.style.top = newY + 'px';
    });

    doc.addEventListener('mouseup', function() {
        isDragging = false;
    });
})();
</script>
""", height=0)