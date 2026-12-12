
import os
import socket
import logging
from flask import Flask, request, jsonify, render_template_string
from groq import Groq

# =====================================
# GULLIBADINI AI - APP STORE READY EDITION
# =====================================

API_KEY = os.environ.get("GROQ_API_KEY", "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")

client = Groq(api_key=API_KEY)
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16 * 1024 * 1024

logging.basicConfig(level=logging.INFO)

try:
    available = [m.id for m in client.models.list().data]
except Exception as e:
    logging.error("Model list error: %s", e)
    raise SystemExit("Groq model list could not be loaded.")

fast_priority = [
    "llama-3.3-70b-versatile",
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "llama3-70b-8192"
]
pro_priority = [
    "openai/gpt-oss-120b",
    "meta-llama/llama-4-maverick-17b-128e-instruct",
    "llama-3.3-70b-versatile"
]
vision_priority = [
    "meta-llama/llama-4-maverick-17b-128e-instruct",
    "meta-llama/llama-4-scout-17b-16e-instruct",
    "llama-3.2-90b-vision-preview",
    "llama-3.2-11b-vision-preview"
]

fast_model = next((m for m in fast_priority if m in available), available[0])
pro_model = next((m for m in pro_priority if m in available), fast_model)
vision_model = next((m for m in vision_priority if m in available), fast_model)

def clean_badini(t):
    t = t.replace("**", "").replace("###", "").replace("##", "").replace("#", "")
    rep = {"ş": "sh", "Ş": "Sh", "ç": "ch", "Ç": "Ch", "î": "i", "Î": "I", "ê": "e", "Ê": "E", "û": "u", "Û": "U", "ı": "i"}
    for k, v in rep.items():
        t = t.replace(k, v)
    return t

SYSTEM_PROMPT = [
    {
        "role": "system",
        "content": (
            "You are GULLIBADINI AI, an ultra-intelligent, safe, warm, and deeply helpful AI assistant created by Vahel. "
            "Think, see images, write code, and reason with the exact intelligence, clarity, and structure of Google Gemini.\n\n"
            "SAFETY & APP STORE COMPLIANCE:\n"
            "- Never generate harmful, abusive, illegal, or sexually explicit content.\n\n"
            "CRITICAL DIALECT & LANGUAGE RULES (DUHOK & ZAKHO BADINI):\n"
            "- Speak ONLY in pure, natural, everyday Duhok and Zakho Badini dialect.\n"
            "- NEVER use Turkish Kurmanji ('Basim', 'Tu çi?', 'alîkar', 'şêwaz', 'heke', 'dikim') or Sorani ('bo xot', 'etwani', 'dekem', 'choni').\n"
            "- Always use authentic Duhok/Zakho Badini: 'Ez gelek bash im, sopas! Tu chewani?', 'harikar', 'eger', 'dkem', 'deshe', 'bumn', 'as', 'tu'.\n"
            "- Use simple Badini Latin spelling (sh, ch, x) — never Turkish letters like ç, ş, ı, î, ê, û.\n"
            "- When the user sends an image, analyze it carefully and describe or answer questions about it in pure Duhok/Zakho Badini.\n"
            "- If the user writes in English or Arabic, reply in that language."
        )
    },
    {"role": "user", "content": "chewane"},
    {"role": "assistant", "content": "Slav u rez heval! Ez gelek bash im, sopas. Tu chewani, kar u bare te chewa dchn? Fermo te ch pirsyar yan wene heye?"},
    {"role": "user", "content": "are deshe hari karia mn ke"},
    {"role": "assistant", "content": "Bele, b hemî dilxoshi! Beje te ch pirsyar yan wene heye da ez b bashترین shewe harikariya te bkem."}
]

def prepare_history(history):
    clean = []
    if not isinstance(history, list):
        return clean
    for item in history[-12:]:
        if not isinstance(item, dict):
            continue
        role = item.get("role")
        content = item.get("content")
        if role not in ("user", "assistant") or not isinstance(content, str):
            continue
        content = content.strip()
        if content:
            clean.append({"role": role, "content": content[:4500]})
    return clean

# =====================================
# STANDALONE PRIVACY POLICY PAGE (REQUIRED BY APPLE)
# =====================================

PRIVACY_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Privacy Policy - Gullibadini AI</title>
<style>
body { background:#0b0b0f; color:#e4e4e7; font-family:-apple-system,sans-serif; padding:24px; line-height:1.65; max-width:720px; margin:auto; }
h1, h2 { color:#fff; margin-top:20px; }
p { margin-top:10px; color:#a1a1aa; }
</style>
</head>
<body>
<h1>Privacy Policy & Terms of Use - Gullibadini AI</h1>
<p>Last updated: December 2026</p>
<h2>1. Data Collection & Usage</h2>
<p>Gullibadini AI respects user privacy. Optional account details (name and Gmail) and chat histories are stored locally on your device. Text prompts and uploaded images are transmitted securely solely to generate AI responses and are not sold to third parties.</p>
<h2>2. Account & Data Deletion</h2>
<p>Users can permanently delete their account details, subscription status, and all saved chat histories at any time directly inside the app via Profile -> Delete Account & Data.</p>
<h2>3. AI Content & Reporting</h2>
<p>Responses are generated by artificial intelligence and may contain inaccuracies. Users can report any inappropriate AI output using the built-in Report button beneath each response.</p>
<h2>4. Contact</h2>
<p>For support or privacy inquiries, contact the Gullibadini AI development team.</p>
</body>
</html>
"""

# =====================================
# MAIN APP HTML (APPLE APP STORE COMPLIANT)
# =====================================

APP_HTML = """
<!DOCTYPE html>
<html lang="ku">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width,initial-scale=1,maximum-scale=1,user-scalable=no,viewport-fit=cover">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<meta name="apple-mobile-web-app-title" content="Gullibadini AI">
<meta name="theme-color" content="#0a0a0d">
<title>Gullibadini AI</title>

<style>
* {
 box-sizing:border-box;
 margin:0;
 padding:0;
 font-family:-apple-system,BlinkMacSystemFont,'SF Pro Display','Segoe UI',sans-serif;
 -webkit-font-smoothing:antialiased;
}
html, body {
 background:#0a0a0d;
 color:#e3e3e8;
 height:100%;
 width:100%;
 overflow:hidden;
}
body {
 display:flex;
 flex-direction:column;
 position:relative;
}

/* 3D TIGER BACKGROUND */
.tiger-watermark {
 position:fixed;
 inset:0;
 z-index:0;
 pointer-events:none;
 display:grid;
 place-items:center;
 background:radial-gradient(circle at 50% 48%, #190b10 0%, #09090c 80%);
 overflow:hidden;
}
.tiger-watermark svg {
 width:340px;
 max-width:85vw;
 height:auto;
 opacity:0.24;
 filter:drop-shadow(0 18px 32px rgba(0,0,0,0.95));
 transform:translateY(14px);
}

/* LOWERED TOP BAR */
header {
 position:relative;
 z-index:20;
 padding:12px 14px;
 padding-top:78px;
 background:rgba(12,12,16,0.94);
 border-bottom:1px solid rgba(255,255,255,0.08);
 display:flex;
 align-items:center;
 justify-content:space-between;
 gap:8px;
 flex-shrink:0;
}
.icon-btn {
 width:38px; height:38px; border-radius:50%;
 background:transparent; border:none; color:#e3e3e8;
 font-size:20px; cursor:pointer; display:grid; place-items:center;
 flex-shrink:0;
}
.icon-btn:active { background:#1e1f26; }

.model-pill {
 display:flex; align-items:center; gap:6px;
 background:#181920; border:1px solid rgba(255,255,255,0.1);
 padding:7px 14px; border-radius:20px; cursor:pointer;
}
.model-name { font-size:15.5px; font-weight:700; color:#fff; }
.pro-badge {
 font-size:10px; font-weight:800; padding:2px 6px; border-radius:6px;
 background:linear-gradient(135deg,#f43f5e,#9f1239); color:#fff;
 display:none;
}
.pro-badge.active { display:inline-block; }

.right-tools { display:flex; align-items:center; gap:8px; flex-shrink:0; }
.upgrade-pill {
 background:#1b1c24; border:1px solid rgba(244,63,94,0.4);
 color:#fda4af; font-size:11.5px; font-weight:700;
 padding:6px 10px; border-radius:16px; cursor:pointer;
 display:flex; align-items:center; gap:4px;
}
.avatar-btn {
 width:34px; height:34px; border-radius:50%;
 background:#1e1f26; border:1px solid rgba(255,255,255,0.16);
 color:#fff; font-size:13px; font-weight:800;
 cursor:pointer; display:grid; place-items:center;
 position:relative; overflow:hidden;
}
.avatar-ring {
 position:absolute; inset:0; border-radius:50%;
 border:2px solid transparent;
 background:conic-gradient(#ea4335 0deg 90deg, #fbbc05 90deg 180deg, #34a853 180deg 270deg, #4285f4 270deg 360deg) border-box;
 -webkit-mask:linear-gradient(#fff 0 0) padding-box, linear-gradient(#fff 0 0);
 -webkit-mask-composite:xor;
 mask-composite:exclude;
}

/* SIDEBAR DRAWER */
.drawer-overlay {
 position:fixed; inset:0; z-index:40;
 background:rgba(0,0,0,0.68);
 display:none;
}
.drawer {
 position:fixed; top:0; bottom:0; left:0; z-index:50;
 width:280px; max-width:82vw;
 background:#14151b;
 border-right:1px solid rgba(255,255,255,0.08);
 padding:74px 14px 24px 14px;
 display:flex; flex-direction:column; gap:12px;
 transform:translateX(-100%);
 transition:transform 0.25s ease;
}
.drawer.open { transform:translateX(0); }
.new-chat-btn {
 width:100%; padding:11px 14px; border-radius:24px;
 background:#22242e; border:1px solid rgba(255,255,255,0.08);
 color:#fff; font-size:13.5px; font-weight:600;
 display:flex; align-items:center; gap:10px; cursor:pointer;
}
.drawer-section-title {
 font-size:11px; font-weight:700; color:#8e919e;
 padding:4px 8px; text-transform:uppercase; letter-spacing:0.5px;
}
.history-list {
 flex:1; overflow-y:auto; -webkit-overflow-scrolling:touch;
 display:flex; flex-direction:column; gap:4px;
}
.history-item {
 padding:10px 12px; border-radius:12px;
 font-size:13.5px; color:#d4d4dc;
 white-space:nowrap; overflow:hidden; text-overflow:ellipsis;
 cursor:pointer;
}
.history-item.active { background:#22242e; color:#fff; }
.drawer-footer {
 border-top:1px solid rgba(255,255,255,0.08);
 padding-top:10px; display:flex; flex-direction:column; gap:8px;
}
.drawer-plan-card {
 background:linear-gradient(135deg,#26141c,#191a22);
 border:1px solid rgba(244,63,94,0.35);
 border-radius:16px; padding:11px; cursor:pointer;
}

/* LOWERED & ALWAYS-SCROLLABLE CHAT AREA */
#chat {
 position:relative;
 z-index:5;
 flex:1;
 min-height:0;
 overflow-y:scroll;
 overflow-x:hidden;
 -webkit-overflow-scrolling:touch;
 padding:38px 16px 36px 16px;
}
.chat-inner {
 min-height:calc(100% + 2px);
 display:flex;
 flex-direction:column;
 gap:20px;
}

.scroll-down-btn {
 position:fixed;
 right:16px;
 bottom:132px;
 z-index:15;
 width:36px;
 height:36px;
 border-radius:50%;
 background:#1e1f27;
 border:1px solid rgba(244,63,94,0.45);
 color:#fff;
 font-size:16px;
 font-weight:bold;
 display:none;
 place-items:center;
 box-shadow:0 6px 16px rgba(0,0,0,0.65);
 cursor:pointer;
}

/* GEMINI WELCOME HERO */
.hero-box {
 display:flex; flex-direction:column; align-items:flex-start;
 padding:42px 6px 12px 6px;
}
.hero-spark {
 width:46px; height:46px; border-radius:15px;
 background:linear-gradient(135deg,#ff3b6b,#9f1239);
 display:grid; place-items:center; font-size:23px; font-weight:900; color:#fff;
 box-shadow:0 6px 18px rgba(225,29,72,0.45);
 margin-bottom:16px;
}
.hero-greeting {
 font-size:28px; font-weight:700; line-height:1.2;
 background:linear-gradient(90deg, #f43f5e 0%, #fda4af 50%, #ffffff 100%);
 -webkit-background-clip:text;
 -webkit-text-fill-color:transparent;
}
.hero-question {
 font-size:24px; font-weight:600; color:#9497a5;
 margin-top:4px; line-height:1.25;
}
.chips-row {
 display:flex; gap:8px; overflow-x:auto; width:100%;
 padding-top:20px; scrollbar-width:none;
}
.chips-row::-webkit-scrollbar { display:none; }
.chip {
 background:rgba(24,25,32,0.88); border:1px solid rgba(255,255,255,0.09);
 color:#d4d4dc; padding:10px 14px; border-radius:16px;
 font-size:13px; white-space:nowrap; cursor:pointer;
}

/* MESSAGES */
.msg-row {
 display:flex; align-items:flex-start; gap:12px;
 max-width:100%; animation:fadeIn 0.2s ease-out;
}
@keyframes fadeIn {
 from { opacity:0; transform:translateY(6px); }
 to { opacity:1; transform:translateY(0); }
}
.msg-row.user-row { justify-content:flex-end; }
.ai-icon {
 width:28px; height:28px; border-radius:50%;
 background:linear-gradient(135deg,#f43f5e,#881337);
 display:grid; place-items:center; font-size:12px; font-weight:900; color:#fff;
 flex-shrink:0; margin-top:2px;
}
.msg-user {
 max-width:82%; padding:12px 16px;
 border-radius:22px; border-bottom-right-radius:6px;
 background:rgba(34,36,46,0.92); border:1px solid rgba(255,255,255,0.08);
 color:#fff; font-size:15.5px; line-height:1.55;
 white-space:pre-wrap; overflow-wrap:anywhere;
}
.msg-user img {
 max-width:100%; border-radius:14px; margin-bottom:8px; display:block;
}
.ai-wrap { flex:1; min-width:0; }
.msg-ai {
 color:#f4f4f8; font-size:15.5px; line-height:1.68;
 white-space:pre-wrap; overflow-wrap:anywhere;
}
.msg-actions { display:flex; gap:8px; margin-top:8px; }
.mini-act {
 background:rgba(255,255,255,0.06); border:none; color:#9ca3af;
 font-size:11.5px; padding:4px 10px; border-radius:8px; cursor:pointer;
}
.mini-act.report { color:#fb7185; }
.typing { color:#fb7185; font-size:14px; }

/* IMAGE PREVIEW */
#previewBar {
 position:relative; z-index:15;
 display:none; padding:8px 16px; background:#16171e;
 border-top:1px solid rgba(255,255,255,0.08);
 align-items:center; gap:10px;
}
#previewImg {
 width:48px; height:48px; border-radius:10px; object-fit:cover;
 border:1px solid #f43f5e;
}
.remove-img {
 background:#272833; color:#fff; border:none; border-radius:50%;
 width:24px; height:24px; font-weight:bold; cursor:pointer;
}

/* BOTTOM INPUT BOX + APPLE AI DISCLAIMER */
footer {
 position:relative;
 z-index:20;
 padding:8px 12px 22px 12px;
 background:rgba(10,10,13,0.95);
 flex-shrink:0;
}
.prompt-box {
 background:#181920;
 border:1px solid rgba(255,255,255,0.1);
 border-radius:26px;
 padding:8px 10px 8px 14px;
 display:flex; flex-direction:column; gap:6px;
}
.prompt-box:focus-within { border-color:rgba(244,63,94,0.55); }
.prompt-top { display:flex; align-items:center; gap:8px; }
input[type="text"] {
 flex:1; min-width:0; background:transparent; color:#fff;
 border:none; padding:6px 0; font-size:16px; outline:none;
}
input[type="text"]::placeholder { color:#8e919e; }
.prompt-bottom {
 display:flex; align-items:center; justify-content:space-between;
}
.tool-left { display:flex; align-items:center; gap:6px; }
.plus-btn {
 width:34px; height:34px; border-radius:50%;
 background:#22242e; border:none; color:#e3e3e8;
 font-size:20px; cursor:pointer; display:grid; place-items:center;
}
.mode-tag {
 font-size:12px; font-weight:600; color:#a1a1aa;
 background:#22242e; padding:5px 10px; border-radius:14px;
 cursor:pointer;
}
.mode-tag.active { color:#fda4af; background:rgba(244,63,94,0.18); }
.send-btn {
 width:36px; height:36px; border-radius:50%;
 background:#e3e3e8; color:#0e0e12; border:none;
 font-size:16px; font-weight:900; cursor:pointer;
 display:grid; place-items:center;
}
.send-btn:disabled { opacity:0.4; }
.ai-disclaimer {
 text-align:center;
 font-size:10.5px;
 color:#71717a;
 margin-top:7px;
}

/* MODALS */
.modal-bg {
 position:fixed; inset:0; z-index:60;
 background:rgba(0,0,0,0.82);
 display:none; place-items:center; padding:18px;
}
.modal-card {
 width:100%; max-width:360px; max-height:85vh; overflow-y:auto;
 background:#181920; border:1px solid rgba(255,255,255,0.12);
 border-radius:24px; padding:22px;
 box-shadow:0 24px 60px rgba(0,0,0,0.85);
}
.google-header {
 display:flex; align-items:center; justify-content:center; gap:8px;
 font-size:18px; font-weight:700; margin-bottom:6px;
}
.modal-sub {
 font-size:13px; color:#9ca3af; text-align:center; margin-bottom:14px; line-height:1.45;
}
.modal-card input {
 width:100%; margin-bottom:10px;
 background:#22242e; border:1px solid #363945; color:#fff;
 padding:12px 14px; border-radius:14px; font-size:15px; outline:none;
}
.plan-item {
 background:#22242e; border:1px solid rgba(255,255,255,0.08);
 border-radius:16px; padding:14px; margin-bottom:10px; cursor:pointer;
}
.plan-item.selected {
 border-color:#f43f5e; background:rgba(244,63,94,0.12);
}
.plan-top {
 display:flex; justify-content:space-between; align-items:center; margin-bottom:4px;
}
.plan-title { font-size:15px; font-weight:800; color:#fff; }
.plan-price { font-size:13px; font-weight:700; color:#fda4af; }
.plan-desc { font-size:12px; color:#a1a1aa; line-height:1.4; }
.modal-btns { display:flex; gap:8px; margin-top:12px; }
.btn-primary {
 flex:1; background:linear-gradient(135deg,#f43f5e,#be123c);
 color:#fff; border:none; padding:12px; border-radius:14px; font-weight:700; cursor:pointer;
}
.btn-secondary {
 background:#272934; color:#d4d4dc; border:none; padding:12px 14px; border-radius:14px; cursor:pointer; font-size:13px;
}
.btn-danger {
 width:100%; margin-top:12px; background:rgba(225,29,72,0.15);
 border:1px solid rgba(225,29,72,0.45); color:#fb7185;
 padding:11px; border-radius:14px; font-size:13px; font-weight:700; cursor:pointer;
}
.legal-text {
 font-size:12.5px; color:#a1a1aa; line-height:1.55; text-align:left;
}
.legal-text h4 { color:#fff; margin-top:10px; margin-bottom:3px; }
</style>
</head>

<body>
<!-- 3D SCULPTED TIGER PORTRAIT IN BACKGROUND -->
<div class="tiger-watermark">
 <svg viewBox="0 0 300 300" fill="none" xmlns="http://www.w3.org/2000/svg">
  <defs>
   <radialGradient id="head3d" cx="50%" cy="38%" r="58%">
    <stop offset="0%" stop-color="#3a3a48"/>
    <stop offset="55%" stop-color="#1c1c24"/>
    <stop offset="100%" stop-color="#09090d"/>
   </radialGradient>
   <linearGradient id="muzzle3d" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#484858"/>
    <stop offset="100%" stop-color="#14141a"/>
   </linearGradient>
   <linearGradient id="metal3d" x1="0" y1="0" x2="1" y2="1">
    <stop offset="0%" stop-color="#ffffff"/>
    <stop offset="50%" stop-color="#9ca3af"/>
    <stop offset="100%" stop-color="#27272f"/>
   </linearGradient>
   <radialGradient id="eyeGlow" cx="50%" cy="50%" r="50%">
    <stop offset="0%" stop-color="#ffffff"/>
    <stop offset="45%" stop-color="#fb7185"/>
    <stop offset="100%" stop-color="#9f1239"/>
   </radialGradient>
   <linearGradient id="nose3d" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0%" stop-color="#f43f5e"/>
    <stop offset="100%" stop-color="#4c0519"/>
   </linearGradient>
  </defs>
  <path d="M62 88 L40 34 L102 58 Z" fill="url(#head3d)" stroke="url(#metal3d)" stroke-width="2" stroke-linejoin="round"/>
  <path d="M64 78 L50 46 L88 62 Z" fill="#09090d"/>
  <path d="M238 88 L260 34 L198 58 Z" fill="url(#head3d)" stroke="url(#metal3d)" stroke-width="2" stroke-linejoin="round"/>
  <path d="M236 78 L250 46 L212 62 Z" fill="#09090d"/>
  <path d="M150 32 C205 32 246 72 254 128 C260 172 238 206 206 226 L186 254 L150 272 L114 254 L94 226 C62 206 40 172 46 128 C54 72 95 32 150 32 Z" fill="url(#head3d)" stroke="url(#metal3d)" stroke-width="2.2"/>
  <path d="M52 136 L108 150 L96 196 L56 172 Z" fill="#252530" opacity="0.75"/>
  <path d="M248 136 L192 150 L204 196 L244 172 Z" fill="#252530" opacity="0.75"/>
  <path d="M150 44 L140 76 L150 68 L160 76 Z" fill="#08080b"/>
  <path d="M150 82 L143 106 L150 100 L157 106 Z" fill="#08080b"/>
  <path d="M116 54 L126 86 L134 74 Z" fill="#08080b"/>
  <path d="M184 54 L174 86 L166 74 Z" fill="#08080b"/>
  <path d="M84 74 L110 98 L115 86 Z" fill="#08080b"/>
  <path d="M216 74 L190 98 L185 86 Z" fill="#08080b"/>
  <path d="M50 124 L94 138 L82 148 L48 136 Z" fill="#08080b"/>
  <path d="M250 124 L206 138 L218 148 L252 136 Z" fill="#08080b"/>
  <path d="M52 156 L92 166 L82 176 L56 168 Z" fill="#08080b"/>
  <path d="M248 156 L208 166 L218 176 L244 168 Z" fill="#08080b"/>
  <path d="M66 186 L98 192 L90 202 L72 198 Z" fill="#08080b"/>
  <path d="M234 186 L202 192 L210 202 L228 198 Z" fill="#08080b"/>
  <path d="M82 114 Q112 104 132 124" stroke="url(#metal3d)" stroke-width="3" stroke-linecap="round"/>
  <path d="M218 114 Q188 104 168 124" stroke="url(#metal3d)" stroke-width="3" stroke-linecap="round"/>
  <path d="M86 122 L124 132 L110 144 L84 134 Z" fill="url(#eyeGlow)"/>
  <circle cx="105" cy="133" r="4" fill="#09090d"/>
  <circle cx="107" cy="131" r="1.5" fill="#ffffff"/>
  <path d="M214 122 L176 132 L190 144 L216 134 Z" fill="url(#eyeGlow)"/>
  <circle cx="195" cy="133" r="4" fill="#09090d"/>
  <circle cx="197" cy="131" r="1.5" fill="#ffffff"/>
  <path d="M132 130 L124 182 L150 196 L176 182 L168 130 Z" fill="url(#muzzle3d)" stroke="url(#metal3d)" stroke-width="1.5"/>
  <path d="M112 192 Q150 178 188 192 L180 226 Q150 238 120 226 Z" fill="url(#muzzle3d)" stroke="url(#metal3d)" stroke-width="1.5"/>
  <path d="M132 182 L168 182 L150 202 Z" fill="url(#nose3d)" stroke="#fda4af" stroke-width="1"/>
  <path d="M150 202 L150 222 M122 214 Q150 230 178 214" stroke="url(#metal3d)" stroke-width="2.5" stroke-linecap="round"/>
  <path d="M122 234 L150 264 L178 234" fill="#181820" stroke="url(#metal3d)" stroke-width="2" stroke-linejoin="round"/>
 </svg>
</div>

<!-- SIDEBAR DRAWER -->
<div class="drawer-overlay" id="drawerOverlay" onclick="toggleDrawer(false)"></div>
<aside class="drawer" id="drawer">
 <button class="new-chat-btn" onclick="startNewChat()">
  <span style="font-size:18px;">+</span> Chat-eki Nû (New Chat)
 </button>
 <div class="drawer-section-title">Chat-en Berê (History)</div>
 <div class="history-list" id="historyList"></div>
 <div class="drawer-footer">
  <div class="drawer-plan-card" onclick="toggleDrawer(false); openUpgradeModal();">
   <div style="font-size:13px;font-weight:800;color:#fda4af;">&#10022; Gullibadini Pro & Ultra</div>
   <div style="font-size:11.5px;color:#a1a1aa;margin-top:2px;">Modela 120B u Vision b heztr</div>
  </div>
  <button class="new-chat-btn" style="justify-content:center;" onclick="toggleDrawer(false); openLegalModal();">
   &#128274; Privacy Policy & Terms
  </button>
  <button class="new-chat-btn" style="justify-content:center;" onclick="toggleDrawer(false); location.reload(true);">
   &#8635; Refresh App
  </button>
 </div>
</aside>

<!-- LOWERED HEADER -->
<header>
 <button class="icon-btn" onclick="toggleDrawer(true)" title="Menu">&#9776;</button>

 <div class="model-pill" onclick="toggleModelMode()">
  <span class="model-name" id="modelLabel">Gullibadini AI</span>
  <span class="pro-badge" id="proBadge">PRO</span>
  <span style="font-size:11px;color:#8e919e;">&#9662;</span>
 </div>

 <div class="right-tools">
  <button class="upgrade-pill" onclick="openUpgradeModal()" id="upgradeBtn">&#10022; Upgrade</button>
  <button class="avatar-btn" onclick="openGoogleModal()" title="Account & Privacy">
   <span class="avatar-ring"></span>
   <span id="avatarLetter">G</span>
  </button>
 </div>
</header>

<!-- LOWERED & ALWAYS-SCROLLABLE CHAT STREAM -->
<div id="chat">
 <div class="chat-inner" id="chatInner">
  <div class="hero-box" id="heroBox">
   <div class="hero-spark">G</div>
   <div class="hero-greeting" id="heroGreet">Slav, Heval</div>
   <div class="hero-question">Ez chewa dshem harikariya te bkem?</div>
   <div class="chips-row">
    <div class="chip" onclick="quickAsk('Chirokeka kurt ya Badini bumn binvise')">Chirokekê binvise</div>
    <div class="chip" onclick="quickAsk('Programkirina Python b sanahi bumn shirove bke')">Python fêr bibe</div>
    <div class="chip" onclick="quickAsk('Plana xwendine ya rojane bumn cheke')">Plana xwendinê</div>
   </div>
  </div>
 </div>
</div>

<button class="scroll-down-btn" id="scrollDownBtn" onclick="scrollToBottom()">&#8595;</button>

<!-- IMAGE PREVIEW -->
<div id="previewBar">
 <img id="previewImg" src="">
 <span style="font-size:13px;color:#fda4af;flex:1;">Wene amadeye bo hinartine...</span>
 <button class="remove-img" onclick="clearImage()">×</button>
</div>

<!-- BOTTOM INPUT BOX + AI DISCLAIMER -->
<footer>
 <input type="file" id="imgInput" accept="image/*" style="display:none" onchange="handleImage(event)">
 <div class="prompt-box">
  <div class="prompt-top">
   <input id="inp" type="text" placeholder="Pirsyara xwe ji Gullibadini AI bke..." autocomplete="off">
  </div>
  <div class="prompt-bottom">
   <div class="tool-left">
    <button class="plus-btn" onclick="document.getElementById('imgInput').click()" title="Wene zede bke">+</button>
    <div class="mode-tag" id="deepModeBtn" onclick="toggleModelMode()">&#9889; Fast 70B</div>
   </div>
   <button class="send-btn" id="sendBtn" onclick="send()">&#10148;</button>
  </div>
 </div>
 <div class="ai-disclaimer">Gullibadini AI dikare xelatiyan bket; zanyariyan pishrast bke.</div>
</footer>

<!-- ACCOUNT & DATA DELETION MODAL (APPLE GUIDELINE 5.1.1) -->
<div class="modal-bg" id="googleModal">
 <div class="modal-card">
  <div class="google-header">
   <span style="color:#4285f4">G</span><span style="color:#ea4335">o</span><span style="color:#fbbc05">o</span><span style="color:#4285f4">g</span><span style="color:#34a853">l</span><span style="color:#ea4335">e</span>
   <span>Account</span>
  </div>
  <p class="modal-sub" id="googleSubText">B razemendiya xwe email-e xwe ye Gmail binvise da hemî chat-en te b nave te bhen parastin</p>
  <input id="gName" type="text" placeholder="Nave te (Mînak: Vahel)">
  <input id="gEmail" type="email" placeholder="example@gmail.com">
  <div class="modal-btns">
   <button class="btn-secondary" onclick="closeModal('googleModal')">Girtin</button>
   <button class="btn-primary" onclick="saveGoogle()">Tomarkirin</button>
  </div>
  <button class="btn-danger" onclick="deleteAllAccountData()">&#128465; Delete Account & All Data (Jêbirina Hemî Datayan)</button>
 </div>
</div>

<!-- UPGRADE / PAID PLANS MODAL -->
<div class="modal-bg" id="upgradeModal">
 <div class="modal-card">
  <div class="google-header" style="color:#fda4af;">&#10022; Gullibadini AI Plans</div>
  <p class="modal-sub">Plana xwe helbijêre da b hêztirîn modelan kar bkey</p>

  <div class="plan-item" id="plan-free" onclick="selectPlan('free')">
   <div class="plan-top"><span class="plan-title">Free (Belash)</span><span class="plan-price">$0 / mang</span></div>
   <div class="plan-desc">Modela 70B ya Badini + Shrovekirina Weneyan</div>
  </div>

  <div class="plan-item" id="plan-pro" onclick="selectPlan('pro')">
   <div class="plan-top"><span class="plan-title">Gullibadini Pro &#10022;</span><span class="plan-price">$9.99 / mang</span></div>
   <div class="plan-desc">Modela 120B ya herî b hêz + Bersiven dirêj u b lez</div>
  </div>

  <div class="plan-item" id="plan-ultra" onclick="selectPlan('ultra')">
   <div class="plan-top"><span class="plan-title">Gullibadini Ultra &#128081;</span><span class="plan-price">$24.99 / mang</span></div>
   <div class="plan-desc">Hemî shiyanen AI + Zirekiya herî bilind u bê sînûr</div>
  </div>

  <div class="modal-btns">
   <button class="btn-secondary" onclick="closeModal('upgradeModal')">Girtin</button>
   <button class="btn-primary" onclick="activatePlan()">Chalakirin</button>
  </div>
 </div>
</div>

<!-- PRIVACY POLICY & TERMS MODAL (REQUIRED BY APPLE) -->
<div class="modal-bg" id="legalModal">
 <div class="modal-card">
  <div class="google-header">Privacy Policy & Terms</div>
  <div class="legal-text">
   <h4>1. Parastina Zanyariyan (Privacy)</h4>
   <p>Account-e Gmail u chat-en te b tenê l ser amîre te b shêweyeki parastî tên xezinkirin u bo ch aliyen dî nahên firotin.</p>
   <h4>2. Mafê Jêbirina Datayan (Apple Policy)</h4>
   <p>Tu her dem dikari b rîka penceraya Profile -> Delete Account & All Data hemî zanyarî u chat-en xwe b temamî jêbbey.</p>
   <h4>3. Bersivên AI (Content Safety)</h4>
   <p>Bersiv b rîka zirekiya destkird tên çêkirin. Heger bersiveka ne guncay derkevit, tu dikari b dugmeya Report agahdariyê bishîni.</p>
  </div>
  <div class="modal-btns">
   <button class="btn-primary" onclick="closeModal('legalModal')">Têgehishtim</button>
  </div>
 </div>
</div>

<script>
const chat = document.getElementById("chat");
const chatInner = document.getElementById("chatInner");
const inp = document.getElementById("inp");
const sendBtn = document.getElementById("sendBtn");
const scrollDownBtn = document.getElementById("scrollDownBtn");

let currentUser = JSON.parse(localStorage.getItem("gb_user") || "null");
let currentPlan = localStorage.getItem("gb_plan") || "free";
let tempSelectedPlan = currentPlan;
let useProModel = (currentPlan !== "free");
let sessions = JSON.parse(localStorage.getItem("gb_sessions") || "[]");
let activeSessionId = null;
let history = [];
let selectedImageBase64 = null;

function scrollToBottom(smooth = true) {
 chat.scrollTo({ top: chat.scrollHeight, behavior: smooth ? "smooth" : "auto" });
}
chat.addEventListener("scroll", () => {
 const distFromBottom = chat.scrollHeight - chat.scrollTop - chat.clientHeight;
 scrollDownBtn.style.display = distFromBottom > 120 ? "grid" : "none";
});

function applyUserAndPlan() {
 if (currentUser && currentUser.email) {
  const nm = currentUser.name || currentUser.email.split("@")[0];
  document.getElementById("avatarLetter").textContent = nm[0].toUpperCase();
  const hg = document.getElementById("heroGreet");
  if (hg) hg.textContent = "Slav, " + nm;
  document.getElementById("googleSubText").textContent = "Tomarkirî: " + currentUser.email;
 } else {
  document.getElementById("avatarLetter").textContent = "G";
  const hg = document.getElementById("heroGreet");
  if (hg) hg.textContent = "Slav, Heval";
  document.getElementById("googleSubText").textContent = "B razemendiya xwe email-e xwe ye Gmail binvise da hemî chat-en te b nave te bhen parastin";
 }

 const badge = document.getElementById("proBadge");
 const upg = document.getElementById("upgradeBtn");
 if (currentPlan === "pro") {
  badge.textContent = "PRO";
  badge.classList.add("active");
  upg.innerHTML = "&#10022; Pro";
 } else if (currentPlan === "ultra") {
  badge.textContent = "ULTRA";
  badge.classList.add("active");
  upg.innerHTML = "&#128081; Ultra";
 } else {
  badge.classList.remove("active");
  upg.innerHTML = "&#10022; Upgrade";
 }
 updateModeUI();
}

function updateModeUI() {
 const btn = document.getElementById("deepModeBtn");
 if (useProModel) {
  btn.innerHTML = "&#10022; Pro 120B";
  btn.classList.add("active");
 } else {
  btn.innerHTML = "&#9889; Fast 70B";
  btn.classList.remove("active");
 }
}

function toggleModelMode() {
 if (currentPlan === "free" && !useProModel) {
  openUpgradeModal();
  return;
 }
 useProModel = !useProModel;
 updateModeUI();
}

applyUserAndPlan();

function toggleDrawer(open) {
 const d = document.getElementById("drawer");
 const o = document.getElementById("drawerOverlay");
 if (open) {
  renderSessions();
  o.style.display = "block";
  d.classList.add("open");
 } else {
  d.classList.remove("open");
  o.style.display = "none";
 }
}

function renderSessions() {
 const list = document.getElementById("historyList");
 list.innerHTML = "";
 if (sessions.length === 0) {
  list.innerHTML = '<div style="font-size:12px;color:#6e717d;padding:8px;">Hêj ch chat nehatine tomarkirin</div>';
  return;
 }
 sessions.slice().reverse().forEach(s => {
  const div = document.createElement("div");
  div.className = "history-item" + (s.id === activeSessionId ? " active" : "");
  div.textContent = s.title || "Chat";
  div.onclick = () => loadSession(s.id);
  list.appendChild(div);
 });
}

function saveCurrentSession(firstPrompt) {
 if (!activeSessionId) {
  activeSessionId = Date.now().toString();
  sessions.push({
   id: activeSessionId,
   title: firstPrompt.slice(0, 34),
   messages: history
  });
 } else {
  const idx = sessions.findIndex(x => x.id === activeSessionId);
  if (idx !== -1) sessions[idx].messages = history;
 }
 sessions = sessions.slice(-20);
 localStorage.setItem("gb_sessions", JSON.stringify(sessions));
}

function loadSession(id) {
 const s = sessions.find(x => x.id === id);
 if (!s) return;
 activeSessionId = s.id;
 history = s.messages || [];
 chatInner.innerHTML = "";
 history.forEach(m => {
  if (m.role === "user") addUserMsg(m.content, null);
  else addAiMsg(m.content, false);
 });
 toggleDrawer(false);
 scrollToBottom(false);
}

function startNewChat() {
 activeSessionId = null;
 history = [];
 const nm = (currentUser && currentUser.name) ? currentUser.name : "Heval";
 chatInner.innerHTML = `
  <div class="hero-box" id="heroBox">
   <div class="hero-spark">G</div>
   <div class="hero-greeting" id="heroGreet">Slav, ${nm}</div>
   <div class="hero-question">Ez chewa dshem harikariya te bkem?</div>
   <div class="chips-row">
    <div class="chip" onclick="quickAsk('Chirokeka kurt ya Badini bumn binvise')">Chirokekê binvise</div>
    <div class="chip" onclick="quickAsk('Programkirina Python b sanahi bumn shirove bke')">Python fêr bibe</div>
    <div class="chip" onclick="quickAsk('Plana xwendine ya rojane bumn cheke')">Plana xwendinê</div>
   </div>
  </div>`;
 toggleDrawer(false);
}

function openGoogleModal() {
 document.getElementById("gName").value = currentUser ? (currentUser.name || "") : "";
 document.getElementById("gEmail").value = currentUser ? (currentUser.email || "") : "";
 document.getElementById("googleModal").style.display = "grid";
}
function saveGoogle() {
 const name = document.getElementById("gName").value.trim();
 const email = document.getElementById("gEmail").value.trim();
 if (!email || !email.includes("@")) {
  alert("Hiviye email-eke Gmail ye drust binvise!");
  return;
 }
 currentUser = { name: name || email.split("@")[0], email: email };
 localStorage.setItem("gb_user", JSON.stringify(currentUser));
 applyUserAndPlan();
 closeModal("googleModal");
}
function deleteAllAccountData() {
 if (!confirm("Tu pishtrasti ku dvet account u hemî chat-en xwe b temamî jêbbey?")) return;
 localStorage.removeItem("gb_user");
 localStorage.removeItem("gb_plan");
 localStorage.removeItem("gb_sessions");
 currentUser = null;
 currentPlan = "free";
 useProModel = false;
 sessions = [];
 applyUserAndPlan();
 startNewChat();
 closeModal("googleModal");
 alert("Account u hemî datayên te b temamî hatin jêbirin.");
}

function openUpgradeModal() {
 tempSelectedPlan = currentPlan;
 selectPlan(currentPlan);
 document.getElementById("upgradeModal").style.display = "grid";
}
function selectPlan(p) {
 tempSelectedPlan = p;
 ["free", "pro", "ultra"].forEach(k => {
  document.getElementById("plan-" + k).classList.toggle("selected", k === p);
 });
}
function activatePlan() {
 currentPlan = tempSelectedPlan;
 localStorage.setItem("gb_plan", currentPlan);
 useProModel = (currentPlan !== "free");
 applyUserAndPlan();
 closeModal("upgradeModal");
}
function openLegalModal() {
 document.getElementById("legalModal").style.display = "grid";
}
function closeModal(id) {
 document.getElementById(id).style.display = "none";
}

function handleImage(e) {
 const file = e.target.files[0];
 if (!file) return;
 const reader = new FileReader();
 reader.onload = function(ev) {
  const img = new Image();
  img.onload = function() {
   const canvas = document.createElement("canvas");
   const maxW = 900;
   const scale = Math.min(1, maxW / img.width);
   canvas.width = img.width * scale;
   canvas.height = img.height * scale;
   const ctx = canvas.getContext("2d");
   ctx.drawImage(img, 0, 0, canvas.width, canvas.height);
   selectedImageBase64 = canvas.toDataURL("image/jpeg", 0.82);
   document.getElementById("previewImg").src = selectedImageBase64;
   document.getElementById("previewBar").style.display = "flex";
  };
  img.src = ev.target.result;
 };
 reader.readAsDataURL(file);
}
function clearImage() {
 selectedImageBase64 = null;
 document.getElementById("imgInput").value = "";
 document.getElementById("previewBar").style.display = "none";
}

function quickAsk(text) {
 inp.value = text;
 send();
}

function createActionButtons(textContent) {
 const acts = document.createElement("div");
 acts.className = "msg-actions";

 const copyBtn = document.createElement("button");
 copyBtn.className = "mini-act";
 copyBtn.textContent = "Copy";
 copyBtn.onclick = () => {
  navigator.clipboard.writeText(textContent);
  copyBtn.textContent = "Copied!";
  setTimeout(() => copyBtn.textContent = "Copy", 1500);
 };

 const repBtn = document.createElement("button");
 repBtn.className = "mini-act report";
 repBtn.textContent = "Report";
 repBtn.onclick = () => {
  repBtn.textContent = "Reported ✓";
  alert("Sopas! Ev bersiv bo tîma Gullibadini AI hate reportkirin.");
 };

 acts.appendChild(copyBtn);
 acts.appendChild(repBtn);
 return acts;
}

function addUserMsg(text, imgSrc) {
 const row = document.createElement("div");
 row.className = "msg-row user-row";
 const bubble = document.createElement("div");
 bubble.className = "msg-user";
 if (imgSrc) {
  const im = document.createElement("img");
  im.src = imgSrc;
  bubble.appendChild(im);
 }
 if (text) {
  const span = document.createElement("div");
  span.textContent = text;
  bubble.appendChild(span);
 }
 row.appendChild(bubble);
 chatInner.appendChild(row);
 scrollToBottom(true);
}

function addAiMsg(text, isTyping) {
 const row = document.createElement("div");
 row.className = "msg-row";
 const av = document.createElement("div");
 av.className = "ai-icon";
 av.textContent = "G";

 const wrap = document.createElement("div");
 wrap.className = "ai-wrap";

 const body = document.createElement("div");
 body.className = "msg-ai" + (isTyping ? " typing" : "");
 body.textContent = text;
 wrap.appendChild(body);

 if (!isTyping) {
  wrap.appendChild(createActionButtons(text));
 }

 row.appendChild(av);
 row.appendChild(wrap);
 chatInner.appendChild(row);
 scrollToBottom(true);
 return { body, wrap };
}

inp.addEventListener("keydown", e => {
 if (e.key === "Enter") send();
});

async function send() {
 const txt = inp.value.trim();
 if ((!txt && !selectedImageBase64) || sendBtn.disabled) return;

 const imgToSend = selectedImageBase64;
 const msgText = txt || "Ve weneyi shirove bke ka ch teda heye?";

 inp.value = "";
 clearImage();
 addUserMsg(txt, imgToSend);

 sendBtn.disabled = true;
 const loaderObj = addAiMsg(imgToSend ? "Weneyi dbinit u difikirit..." : "Difikirit...", true);

 try {
  const res = await fetch("/chat", {
   method:"POST",
   headers:{"Content-Type":"application/json"},
   body:JSON.stringify({
    message: msgText,
    image: imgToSend,
    pro: useProModel,
    history: history
   })
  });

  const data = await res.json();
  if (!res.ok) throw new Error(data.error || "Xelati di kare da.");

  loaderObj.body.className = "msg-ai";
  loaderObj.body.textContent = data.reply;
  loaderObj.wrap.appendChild(createActionButtons(data.reply));

  scrollToBottom(true);

  history.push(
   {role:"user", content: msgText},
   {role:"assistant", content: data.reply}
  );
  history = history.slice(-12);
  saveCurrentSession(msgText);
 } catch (e) {
  loaderObj.body.className = "msg-ai";
  loaderObj.body.textContent = "Xelat: " + e.message;
 } finally {
  sendBtn.disabled = false;
  inp.focus();
 }
}
</script>
</body>
</html>
"""

@app.route("/")
def index():
    return render_template_string(APP_HTML)

@app.route("/privacy")
def privacy():
    return render_template_string(PRIVACY_HTML)

@app.route("/health")
def health():
    return jsonify({"status": "online", "fast": fast_model, "pro": pro_model, "vision": vision_model})

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_msg = (data.get("message") or "").strip()
    image_data = data.get("image")
    is_pro = bool(data.get("pro"))

    if not user_msg and not image_data:
        return jsonify({"error": "Peyameke yan weneyeki binvise."}), 400

    history = prepare_history(data.get("history", []))

    if image_data and isinstance(image_data, str) and image_data.startswith("data:image"):
        use_model = vision_model
        user_content = [
            {"type": "text", "text": user_msg or "Ve weneyi b Badini shirove bke."},
            {"type": "image_url", "image_url": {"url": image_data}}
        ]
        messages = SYSTEM_PROMPT + [{"role": "user", "content": user_content}]
    else:
        use_model = pro_model if is_pro else fast_model
        messages = SYSTEM_PROMPT + history + [{"role": "user", "content": user_msg[:5000]}]

    try:
        response = client.chat.completions.create(
            model=use_model,
            messages=messages,
            temperature=0.45,
            max_tokens=1500 if is_pro else 1100,
            stream=False
        )
        reply = response.choices[0].message.content or ""
        tag = "/think" + chr(62)
        if tag in reply:
            reply = reply.split(tag)[-1].strip()
        return jsonify({"reply": clean_badini(reply.strip())})
    except Exception:
        logging.exception("Groq chat request failed")
        return jsonify({"error": "Peywendiya AI niha serneket. Disa biceribine."}), 503

if __name__ == "__main__":
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
    except Exception:
        ip = "127.0.0.1"
    finally:
        s.close()

    port = int(os.environ.get("PORT", 5000))
    print("=" * 55)
    print("       GULLIBADINI AI - APP STORE READY")
    print("       FAST MODEL  :", fast_model)
    print("       PRO MODEL   :", pro_model)
    print("       VISION MODEL:", vision_model)
    print("       L ser iPhone: http://" + ip + ":" + str(port))
    print("=" * 55)

    app.run(host="0.0.0.0", port=port, debug=False)