# chatbot.py
import os
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_KEY:
    raise RuntimeError("You must set OPENAI_API_KEY in the .env file")

client = OpenAI(api_key=OPENAI_KEY)
app = FastAPI(title="Spectra — Elite Business + AI")

# ---------------------------
# Q&A endpoint (kept simple & solid)
# ---------------------------
@app.post("/ask")
async def ask(request: Request):
    body = await request.json()
    question = (body.get("question") or "").strip()
    if not question:
        raise HTTPException(status_code=400, detail="Missing 'question' field")

    try:
        completion = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[{"role": "user", "content": question}],
            temperature=0.7,
        )
        answer = completion.choices[0].message.content.strip()
        return JSONResponse({"answer": answer})
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

# ---------------------------
# Image generation (now supports size + n images)
# ---------------------------
@app.post("/generate-image")
async def generate_image(request: Request):
    body = await request.json()
    prompt = (body.get("prompt") or "").strip()
    size = (body.get("size") or "1024x1024").strip()
    n = body.get("n", 1)
    try:
        n = int(n)
    except Exception:
        n = 1
    n = max(1, min(4, n))  # safety clamp 1–4

    if not prompt:
        raise HTTPException(status_code=400, detail="Missing 'prompt'")

    try:
        img = client.images.generate(
            model="gpt-image-1",
            prompt=prompt,
            size=size,          # "1024x1024" or "512x512"
            quality="high",
            n=n,
        )
        data_urls = [f"data:image/png;base64,{d.b64_json}" for d in img.data]
        return JSONResponse({"data_urls": data_urls})
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))

# ---------------------------
# Page (elite, multilingual, spectacular)
# ---------------------------
@app.get("/", response_class=HTMLResponse)
async def root():
    return HTMLResponse(content="""
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>Spectra — Elite Business + AI</title>
<meta name="theme-color" content="#0c1028"/>
<meta name="description" content="An elite, multilingual business site with AI chat and image generation.">
<meta property="og:title" content="Spectra — Elite Business + AI">
<meta property="og:description" content="Elite design. Multilingual. AI chat + image generation.">
<meta property="og:type" content="website">

<!-- Fonts -->
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=Inter:wght@400;600;800&display=swap" rel="stylesheet">

<style>
:root{
  --bg:#0b0f23; --bg2:#0f1331; --glass:rgba(255,255,255,.06); --glass-2:rgba(255,255,255,.1);
  --ink:#eef1ff; --muted:#9aa3ff; --ink-d:#0c1028;
  --accent:#73b7ff; --accent2:#43e4df; /* Tech Blue */
  --ring:#365fce;
}
[data-theme="neon"]{
  --accent:#ff77e1; --accent2:#6fffd0; --ring:#ad2db0;
}
*{box-sizing:border-box}
html,body{height:100%}
body{
  margin:0; background:radial-gradient(1200px 800px at 80% -10%, #1a1e46 0%, transparent 60%),
           radial-gradient(900px 700px at -10% 110%, #14183a 0%, transparent 60%),
           linear-gradient(120deg, var(--bg), var(--bg2));
  color:var(--ink); font-family:"Inter",system-ui,Segoe UI,Roboto,Arial,sans-serif;
  overflow-x:hidden;
}
a{color:inherit}
#stars{position:fixed; inset:0; z-index:-2}
#nebula{position:fixed; inset:0; z-index:-1; opacity:.7; pointer-events:none}

/* Nav */
.nav{position:sticky;top:0;z-index:40;backdrop-filter:blur(12px);
     background:linear-gradient(180deg, rgba(11,15,35,.82), rgba(11,15,35,.52)); border-bottom:1px solid rgba(255,255,255,.08);}
.nav-inner{max-width:1320px;margin:0 auto;padding:1rem 1.25rem;display:flex;gap:1rem;align-items:center}
.brand{font-family:"Space Grotesk",system-ui; font-weight:700; letter-spacing:.4px; font-size:1.4rem}
.nav-links{display:flex;gap:.6rem;flex-wrap:wrap}
.pill{padding:.55rem .85rem;border:1px solid rgba(255,255,255,.14);border-radius:999px;background:var(--glass);color:#dfe4ff;text-decoration:none}
.pill:hover{border-color:var(--accent2)}
.spacer{flex:1}
.lang{display:flex;align-items:center;gap:.5rem}
.lang select{background:var(--glass);color:var(--ink);border:1px solid rgba(255,255,255,.18);border-radius:10px;padding:.45rem .6rem}
.toggle{margin-left:.4rem;cursor:pointer;border:1px solid rgba(255,255,255,.2);border-radius:999px;padding:.4rem .7rem;background:var(--glass)}
.toggle span{font-weight:700}

/* Grid layout */
.grid{max-width:1320px;margin:1.1rem auto;padding:0 1rem;display:grid;grid-template-columns:380px 1fr 420px;gap:1rem}
@media (max-width:1220px){.grid{grid-template-columns:340px 1fr}.right{grid-column:1/-1}}
@media (max-width:840px){.grid{grid-template-columns:1fr}.left{order:2}.main{order:1}.right{order:3}}

.card{
  background:linear-gradient(180deg, rgba(255,255,255,.07), rgba(255,255,255,.02));
  border:1px solid rgba(255,255,255,.12); border-radius:18px; padding:1rem; box-shadow:0 16px 60px rgba(0,0,0,.35)
}
h1,h2,h3{margin:.2rem 0 .6rem}
.muted{color:var(--muted)}
.btn{
  display:inline-flex;align-items:center;gap:.5rem;border:none;cursor:pointer;font-weight:700;letter-spacing:.2px;
  color:var(--ink-d); background:linear-gradient(135deg, var(--accent), var(--accent2));
  border-radius:12px;padding:.7rem 1rem;box-shadow:0 8px 30px rgba(67,228,223,.25), 0 6px 26px rgba(115,183,255,.25);
  transition:transform .12s ease, box-shadow .2s ease
}
.btn:hover{transform:translateY(-1px); box-shadow:0 12px 38px rgba(67,228,223,.3), 0 10px 34px rgba(115,183,255,.3)}

/* Hero */
.hero{
  position:relative; overflow:hidden; border-radius:18px; padding:2.2rem; min-height:300px;
  display:flex; align-items:center; justify-content:space-between; gap:1rem;
  background:linear-gradient(120deg, rgba(115,183,255,.16), rgba(67,228,223,.12));
  border:1px solid rgba(255,255,255,.14)
}
.hero h1{font-family:"Space Grotesk",system-ui; font-weight:700; font-size:clamp(2rem,2.9vw,3.4rem)}
.hero .cta{display:flex;gap:.6rem;flex-wrap:wrap;margin-top:.8rem}
.kpi{display:flex;gap:1rem;flex-wrap:wrap;margin-top:.8rem}
.kpi .chip{padding:.45rem .7rem;border:1px solid rgba(255,255,255,.16);border-radius:999px;background:rgba(0,0,0,.15)}
.subtitles{margin-top:.6rem}
.subtitle{font-weight:700;text-decoration:none;border-bottom:2px solid transparent;padding:.18rem 0}
.subtitle:hover{border-color:var(--accent2)}

/* Cards / sections */
.section{margin-top:1rem}
.cards{display:grid;grid-template-columns:repeat(3,1fr);gap:1rem;margin-top:.75rem}
@media (max-width:980px){.cards{grid-template-columns:repeat(2,1fr)}}
@media (max-width:640px){.cards{grid-template-columns:1fr}}
.tile{border:1px solid rgba(255,255,255,.12);border-radius:14px;overflow:hidden;background:rgba(255,255,255,.04);transition:transform .12s ease, box-shadow .2s ease}
.tile:hover{transform:translateY(-2px); box-shadow:0 12px 30px rgba(0,0,0,.28)}
.tile img{width:100%;height:210px;object-fit:cover;display:block}
.tile .body{padding:.8rem 1rem}
.tile h4{margin:.15rem 0 .25rem}
.strip{display:flex;gap:1rem;overflow:auto;scroll-snap-type:x mandatory;padding-bottom:.4rem}
.strip .tile{min-width:320px;scroll-snap-align:start}

/* Chat (left) */
.chat-header{display:flex;align-items:center;justify-content:space-between}
.chat-log{height:58vh;overflow:auto;padding:.5rem;border-radius:12px;background:rgba(7,8,16,.5);border:1px solid rgba(255,255,255,.08)}
.bubble{max-width:86%;margin:.45rem 0;padding:.65rem .9rem;border-radius:14px;line-height:1.38;white-space:pre-wrap;word-wrap:break-word}
.me{margin-left:auto;background:rgba(115,183,255,.24);border:1px solid rgba(115,183,255,.5)}
.bot{background:rgba(255,255,255,.08);border:1px solid rgba(255,255,255,.16)}
.row{display:flex;gap:.5rem;margin-top:.65rem}
.row textarea{flex:1;min-height:42px;max-height:140px;resize:vertical;padding:.7rem .85rem;border-radius:12px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.06);color:var(--ink);outline:none}

/* Right: Image generator */
.right .field{display:flex;gap:.5rem;flex-wrap:wrap}
.right textarea{flex:1;min-height:56px;max-height:160px;resize:vertical;padding:.6rem .8rem;border-radius:12px;border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.06);color:var(--ink)}
.controls{display:flex;gap:.5rem;flex-wrap:wrap;margin-top:.5rem}
.select{background:rgba(255,255,255,.06);color:var(--ink);border:1px solid rgba(255,255,255,.18);border-radius:10px;padding:.5rem .6rem}
.thumbs{display:grid;grid-template-columns:repeat(2,1fr);gap:.6rem;margin-top:.8rem}
.thumbs img{width:100%;height:180px;object-fit:cover;border-radius:12px;border:1px solid rgba(255,255,255,.12)}

/* Footer */
footer{max-width:1320px;margin:2rem auto;padding:1.2rem;border-top:1px solid rgba(255,255,255,.1);color:var(--muted)}

/* Command palette */
.kbar{position:fixed;inset:0;display:none;align-items:flex-start;justify-content:center;background:rgba(0,0,0,.35);backdrop-filter:blur(4px);z-index:50}
.kbar.show{display:flex}
.kbar .panel{margin-top:10vh;max-width:680px;width:92%;background:linear-gradient(180deg, rgba(255,255,255,.08), rgba(255,255,255,.02));border:1px solid rgba(255,255,255,.14);border-radius:14px;box-shadow:0 24px 80px rgba(0,0,0,.45)}
.kbar input{width:100%;padding:1rem;border:none;outline:none;background:transparent;color:var(--ink);font-size:1rem}
.kbar ul{list-style:none;margin:0;padding:.2rem .6rem .8rem}
.kbar li{padding:.6rem;border-radius:10px;cursor:pointer}
.kbar li:hover{background:rgba(255,255,255,.06)}

/* Reveal animations */
.reveal{opacity:0;transform:translateY(8px);transition:opacity .6s ease, transform .6s ease}
.reveal.show{opacity:1;transform:none}

/* Scrollbar */
*{scrollbar-width:thin;scrollbar-color:#4f53a8 transparent}
*::-webkit-scrollbar{width:10px;height:10px}
*::-webkit-scrollbar-thumb{background:#4f53a8;border-radius:10px}
</style>
</head>
<body>
<canvas id="stars"></canvas>
<canvas id="nebula"></canvas>

<header class="nav">
  <div class="nav-inner">
    <div class="brand">Spectra</div>
    <nav class="nav-links" aria-label="Primary">
      <a class="pill" href="#services" data-i18n="nav_services">Services</a>
      <a class="pill" href="#portfolio" data-i18n="nav_portfolio">Portfolio</a>
      <a class="pill" href="#about" data-i18n="nav_about">About</a>
      <a class="pill" href="#contact" data-i18n="nav_contact">Contact</a>
    </nav>
    <div class="spacer"></div>
    <div class="lang">
      <label class="muted" for="langSel" data-i18n="language">Language</label>
      <select id="langSel" aria-label="Language">
        <option value="en">EN</option><option value="es">ES</option><option value="fr">FR</option>
      </select>
      <button class="toggle" id="themeBtn" title="Toggle accent">
        <span>◐</span>
      </button>
      <button class="toggle" id="kbarBtn" title="Command palette (Ctrl/⌘+K)">
        <span>⌘K</span>
      </button>
    </div>
  </div>
</header>

<div class="grid">
  <!-- LEFT: AI Assistant -->
  <aside class="left card" id="assistant">
    <div class="chat-header">
      <h3 data-i18n="assistant_title">💬 AI Assistant</h3>
      <span class="muted" data-i18n="assistant_hint">Ask anything • Press / to focus</span>
    </div>
    <div id="log" class="chat-log" aria-live="polite"></div>
    <div class="row">
      <textarea id="q" placeholder="Ask me anything…" data-i18n-placeholder="ask_placeholder"></textarea>
      <button id="send" class="btn" data-i18n="send">Send</button>
    </div>
    <div class="muted" style="margin-top:.6rem" data-i18n="tips">Shift+Enter for newline • Enter to send</div>
  </aside>

  <!-- MAIN -->
  <main class="main">
    <!-- HERO -->
    <section class="hero card reveal" id="home">
      <div>
        <h1 data-i18n="hero_title">Engineering the Impossible.</h1>
        <p class="muted" data-i18n="hero_sub">Cinematic design, multilingual UX, and built-in AI tools—crafted for teams who move fast.</p>
        <div class="cta">
          <a class="btn" href="#services" data-i18n="cta_services">Explore Services</a>
          <a class="btn" href="#portfolio" data-i18n="cta_portfolio">See Case Studies</a>
        </div>
        <div class="kpi">
          <div class="chip">99.9% uptime</div>
          <div class="chip">TTV ↓ 60%</div>
          <div class="chip">NPS 72</div>
        </div>
        <div class="subtitles">
          <a class="subtitle" href="#services" data-i18n="sub_services">What we do</a> ·
          <a class="subtitle" href="#portfolio" data-i18n="sub_portfolio">Work we’ve done</a> ·
          <a class="subtitle" href="#contact" data-i18n="sub_contact">Let’s talk</a>
        </div>
      </div>
    </section>

    <!-- SERVICES -->
    <section class="section card reveal" id="services">
      <h2 data-i18n="services_title">Services</h2>
      <p class="muted" data-i18n="services_desc">From vision to velocity: strategy, design, and engineering.</p>
      <div class="cards">
        <div class="tile">
          <img loading="lazy" src="https://images.unsplash.com/photo-1518779578993-ec3579fee39f?w=1600&q=80" alt="AI & Automation" />
          <div class="body">
            <h4 data-i18n="svc_ai">AI & Automation</h4>
            <p class="muted" data-i18n="svc_ai_desc">Chatbots, agents, and workflow orchestration built on your data.</p>
          </div>
        </div>
        <div class="tile">
          <img loading="lazy" src="https://images.unsplash.com/photo-1487058792275-0ad4aaf24ca7?w=1600&q=80" alt="Design & Product" />
          <div class="body">
            <h4 data-i18n="svc_prod">Design & Product</h4>
            <p class="muted" data-i18n="svc_prod_desc">Premium UX/UI systems with impeccable typography and motion.</p>
          </div>
        </div>
        <div class="tile">
          <img loading="lazy" src="https://images.unsplash.com/photo-1473280025148-643f9b0cbac6?w=1600&q=80" alt="Platforms" />
          <div class="body">
            <h4 data-i18n="svc_platforms">Platforms</h4>
            <p class="muted" data-i18n="svc_platforms_desc">FastAPI microservices, infra-as-code, and zero-downtime deploys.</p>
          </div>
        </div>
      </div>
    </section>

    <!-- PORTFOLIO STRIP -->
    <section class="section card reveal" id="portfolio">
      <h2 data-i18n="portfolio_title">Case Studies</h2>
      <p class="muted" data-i18n="portfolio_desc">Swipe through highlights (replace with your images or links).</p>
      <div class="strip" aria-label="Portfolio items">
        <div class="tile">
          <img loading="lazy" src="https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?w=1600&q=80" alt="Project A">
          <div class="body"><h4>Orbital Launch UI</h4><p class="muted">Telemetry, dark-ops dashboard.</p></div>
        </div>
        <div class="tile">
          <img loading="lazy" src="https://images.unsplash.com/photo-1531297484001-80022131f5a1?w=1600&q=80" alt="Project B">
          <div class="body"><h4>Gigafactory Ops</h4><p class="muted">Predictive maintenance suite.</p></div>
        </div>
        <div class="tile">
          <img loading="lazy" src="https://images.unsplash.com/photo-1518779578993-ec3579fee39f?w=1600&q=80" alt="Project C">
          <div class="body"><h4>Autonomy Tools</h4><p class="muted">Realtime fleet coordination.</p></div>
        </div>
        <div class="tile">
          <img loading="lazy" src="https://images.unsplash.com/photo-1501854140801-50d01698950b?w=1600&q=80" alt="Project D">
          <div class="body"><h4>Solar Analytics</h4><p class="muted">Energy yield optimization.</p></div>
        </div>
      </div>
    </section>

    <!-- ABOUT -->
    <section class="section card reveal" id="about">
      <h2 data-i18n="about_title">About</h2>
      <p class="muted" data-i18n="about_desc">We operate at the intersection of engineering and elegance. Small team, outsized outcomes.</p>
    </section>

    <!-- CONTACT -->
    <section class="section card reveal" id="contact">
      <h2 data-i18n="contact_title">Contact</h2>
      <p class="muted" data-i18n="contact_desc">Have a mission-critical project? Start with the assistant (left) or email hello@yourbrand.com.</p>
    </section>
  </main>

  <!-- RIGHT: Image Generator -->
  <aside class="right card" id="generator">
    <h3 data-i18n="generator_title">🖼️ AI Image Generator</h3>
    <div class="field">
      <textarea id="imgPrompt" placeholder="Describe the image to create" data-i18n-placeholder="img_placeholder"></textarea>
      <button id="gen" class="btn" data-i18n="generate">Generate</button>
    </div>
    <div class="controls">
      <select id="sizeSel" class="select" aria-label="Image size">
        <option value="1024x1024">1024×1024</option>
        <option value="512x512">512×512</option>
      </select>
      <select id="countSel" class="select" aria-label="Number of images">
        <option value="1">1 ×</option>
        <option value="2">2 ×</option>
        <option value="3">3 ×</option>
        <option value="4">4 ×</option>
      </select>
    </div>
    <div class="muted" style="margin-top:.45rem" data-i18n="img_hint">PNG • High quality</div>
    <div id="thumbs" class="thumbs" style="margin-top:.5rem"></div>
  </aside>
</div>

<footer>
  <div>&copy; <span id="yr"></span> Spectra • <span class="muted" data-i18n="footer_note">Built with FastAPI, OpenAI, and care.</span></div>
</footer>

<!-- Command palette -->
<div class="kbar" id="kbar" role="dialog" aria-modal="true" aria-label="Command palette">
  <div class="panel">
    <input id="kbarInput" type="text" placeholder="Jump to… (e.g., services)" />
    <ul id="kbarList">
      <li data-target="#home">Home</li>
      <li data-target="#services">Services</li>
      <li data-target="#portfolio">Portfolio</li>
      <li data-target="#about">About</li>
      <li data-target="#contact">Contact</li>
      <li data-target="#assistant">AI Assistant</li>
      <li data-target="#generator">Image Generator</li>
    </ul>
  </div>
</div>

<script>
/* ========= STARFIELD + NEBULA ========= */
const S = document.getElementById('stars'), Ns = S.getContext('2d');
const N = document.getElementById('nebula'), Nn = N.getContext('2d');
let W,H,stars=[];
function rs(){ W=S.width=innerWidth; H=S.height=innerHeight; N.width=W; N.height=H; }
addEventListener('resize', rs); rs();
function makeStars(){
  stars = Array.from({length: 320}, ()=>({
    x: Math.random()*W, y: Math.random()*H, z: Math.random()*1+0.2, s: Math.random()*1.5+0.2
  }));
}
makeStars();
let mx=0,my=0; addEventListener('mousemove', e=>{ mx=(e.clientX/W-.5); my=(e.clientY/H-.5); });
function drawNebula(t){
  const g=Nn.createLinearGradient(0,0,W,H);
  g.addColorStop(0,"rgba(67,228,223,.08)"); g.addColorStop(1,"rgba(115,183,255,.06)");
  Nn.fillStyle=g; Nn.fillRect(0,0,W,H);
  Nn.globalCompositeOperation="lighter";
  for(let i=0;i<18;i++){
    const x=(Math.sin(t*.0007+i)*.5+.5)*W + mx*120, y=(Math.cos(t*.0006+i)*.5+.5)*H + my*120;
    const r=180+Math.sin(t*.001+i)*40;
    const rg=Nn.createRadialGradient(x,y,0,x,y,r);
    rg.addColorStop(0,"rgba(115,183,255,.14)"); rg.addColorStop(1,"rgba(115,183,255,0)");
    Nn.fillStyle=rg; Nn.beginPath(); Nn.arc(x,y,r,0,Math.PI*2); Nn.fill();
  }
  Nn.globalCompositeOperation="source-over";
}
function drawStars(t){
  Ns.clearRect(0,0,W,H);
  Ns.fillStyle="#0b0f23"; Ns.fillRect(0,0,W,H);
  Ns.fillStyle="#fff";
  for(const st of stars){
    const px = st.x + mx*80*st.z, py = st.y + my*80*st.z;
    Ns.globalAlpha = .5 + st.z*.5;
    Ns.fillRect(px, py, st.s, st.s);
  }
}
let t0=0; (function loop(ts=0){ const dt=ts-t0; t0=ts; drawStars(ts); drawNebula(ts); requestAnimationFrame(loop) })();

/* ========= i18n ========= */
const STR = {
  en:{
    nav_services:"Services", nav_portfolio:"Portfolio", nav_about:"About", nav_contact:"Contact", language:"Language",
    assistant_title:"💬 AI Assistant", assistant_hint:"Ask anything • Press / to focus", ask_placeholder:"Ask me anything…", send:"Send",
    tips:"Shift+Enter for newline • Enter to send",
    hero_title:"Engineering the Impossible.", hero_sub:"Cinematic design, multilingual UX, and built-in AI tools—crafted for teams who move fast.",
    cta_services:"Explore Services", cta_portfolio:"See Case Studies",
    sub_services:"What we do", sub_portfolio:"Work we’ve done", sub_contact:"Let’s talk",
    services_title:"Services", services_desc:"From vision to velocity: strategy, design, and engineering.",
    svc_ai:"AI & Automation", svc_ai_desc:"Chatbots, agents, and workflow orchestration built on your data.",
    svc_prod:"Design & Product", svc_prod_desc:"Premium UX/UI systems with impeccable typography and motion.",
    svc_platforms:"Platforms", svc_platforms_desc:"FastAPI microservices, infra-as-code, and zero-downtime deploys.",
    portfolio_title:"Case Studies", portfolio_desc:"Swipe through highlights (replace with your images or links).",
    about_title:"About", about_desc:"We operate at the intersection of engineering and elegance. Small team, outsized outcomes.",
    contact_title:"Contact", contact_desc:"Have a mission-critical project? Start with the assistant (left) or email hello@yourbrand.com.",
    generator_title:"🖼️ AI Image Generator", img_placeholder:"Describe the image to create", generate:"Generate", img_hint:"PNG • High quality",
    footer_note:"Built with FastAPI, OpenAI, and care."
  },
  es:{
    nav_services:"Servicios", nav_portfolio:"Portafolio", nav_about:"Acerca de", nav_contact:"Contacto", language:"Idioma",
    assistant_title:"💬 Asistente de IA", assistant_hint:"Pregunta lo que sea • Pulsa / para enfocar", ask_placeholder:"Pregúntame lo que sea…", send:"Enviar",
    tips:"Shift+Enter: nueva línea • Enter: enviar",
    hero_title:"Ingeniería de lo imposible.", hero_sub:"Diseño cinematográfico, UX multilingüe y herramientas de IA integradas para equipos veloces.",
    cta_services:"Ver servicios", cta_portfolio:"Ver casos de estudio",
    sub_services:"Qué hacemos", sub_portfolio:"Trabajos", sub_contact:"Hablemos",
    services_title:"Servicios", services_desc:"De la visión a la velocidad: estrategia, diseño e ingeniería.",
    svc_ai:"IA y Automatización", svc_ai_desc:"Chatbots, agentes y flujos sobre tus datos.",
    svc_prod:"Diseño y Producto", svc_prod_desc:"UX/UI premium con tipografía y motion impecables.",
    svc_platforms:"Plataformas", svc_platforms_desc:"Microservicios FastAPI, IaC y despliegues sin corte.",
    portfolio_title:"Casos", portfolio_desc:"Desliza destacados (reemplaza con tus imágenes).",
    about_title:"Acerca de", about_desc:"Trabajamos en la intersección de la ingeniería y la elegancia.",
    contact_title:"Contacto", contact_desc:"¿Proyecto crítico? Empieza con el asistente o escribe a hello@yourbrand.com.",
    generator_title:"🖼️ Generador de Imágenes IA", img_placeholder:"Describe la imagen a crear", generate:"Generar", img_hint:"PNG • Alta calidad",
    footer_note:"Hecho con FastAPI, OpenAI y dedicación."
  },
  fr:{
    nav_services:"Services", nav_portfolio:"Portfolio", nav_about:"À propos", nav_contact:"Contact", language:"Langue",
    assistant_title:"💬 Assistant IA", assistant_hint:"Demandez tout • Appuyez sur /", ask_placeholder:"Demandez-moi n’importe quoi…", send:"Envoyer",
    tips:"Maj+Entrée : nouvelle ligne • Entrée : envoyer",
    hero_title:"Ingénierie de l’impossible.", hero_sub:"Design cinématographique, UX multilingue et IA intégrée pour les équipes rapides.",
    cta_services:"Découvrir les services", cta_portfolio:"Voir les études de cas",
    sub_services:"Ce que nous faisons", sub_portfolio:"Nos réalisations", sub_contact:"Contactons-nous",
    services_title:"Services", services_desc:"De la vision à la vitesse : stratégie, design et ingénierie.",
    svc_ai:"IA & Automatisation", svc_ai_desc:"Chatbots, agents et flux basés sur vos données.",
    svc_prod:"Design & Produit", svc_prod_desc:"UX/UI premium avec typographie et motion impeccables.",
    svc_platforms:"Plateformes", svc_platforms_desc:"Microservices FastAPI, IaC et déploiements sans interruption.",
    portfolio_title:"Études de cas", portfolio_desc:"Faites défiler les points forts (remplacez par vos images).",
    about_title:"À propos", about_desc:"À l’intersection de l’ingénierie et de l’élégance. Petite équipe, grands résultats.",
    contact_title:"Contact", contact_desc:"Projet critique ? Commencez avec l’assistant ou écrivez à hello@yourbrand.com.",
    generator_title:"🖼️ Générateur d’images IA", img_placeholder:"Décrivez l’image à créer", generate:"Générer", img_hint:"PNG • Haute qualité",
    footer_note:"Réalisé avec FastAPI, OpenAI et soin."
  }
};
function applyI18n(lang){
  const dict = STR[lang] || STR.en;
  document.querySelectorAll("[data-i18n]").forEach(el=>{
    const key = el.getAttribute("data-i18n");
    if(dict[key]) el.textContent = dict[key];
  });
  document.querySelectorAll("[data-i18n-placeholder]").forEach(el=>{
    const key = el.getAttribute("data-i18n-placeholder");
    if(dict[key]) el.setAttribute("placeholder", dict[key]);
  });
}
const langSel = document.getElementById("langSel");
const savedLang = localStorage.getItem("lang") || (navigator.language||"en").slice(0,2);
langSel.value = ["en","es","fr"].includes(savedLang) ? savedLang : "en";
applyI18n(langSel.value);
langSel.addEventListener("change",(e)=>{ localStorage.setItem("lang", e.target.value); applyI18n(e.target.value) });

/* ========= Theme accent toggle ========= */
const themeBtn = document.getElementById("themeBtn");
const savedTheme = localStorage.getItem("theme") || "tech";
if(savedTheme==="neon") document.documentElement.setAttribute("data-theme","neon");
themeBtn.addEventListener("click", ()=>{
  const cur = document.documentElement.getAttribute("data-theme")==="neon" ? "tech" : "neon";
  if(cur==="neon") document.documentElement.setAttribute("data-theme","neon"); else document.documentElement.removeAttribute("data-theme");
  localStorage.setItem("theme", cur);
});

/* ========= Smooth scroll + active link highlighting ========= */
document.querySelectorAll('a[href^="#"]').forEach(a=>{
  a.addEventListener('click', (e)=>{
    const id = a.getAttribute('href');
    const el = document.querySelector(id);
    if(el){ e.preventDefault(); el.scrollIntoView({behavior:"smooth", block:"start"}); }
  });
});
const spySections=["#services","#portfolio","#about","#contact"].map(s=>document.querySelector(s));
const navLinks=[...document.querySelectorAll('.nav-links a')];
const io = new IntersectionObserver((entries)=>{
  entries.forEach(en=>{
    if(en.isIntersecting){
      const id = "#"+en.target.id;
      navLinks.forEach(n=>n.classList.toggle("active", n.getAttribute("href")==id));
    }
  });
},{threshold:.4});
spySections.forEach(s=>io.observe(s));

/* ========= Section reveal ========= */
const io2 = new IntersectionObserver((entries)=>entries.forEach(en=>{ if(en.isIntersecting){ en.target.classList.add("show"); io2.unobserve(en.target); }}),{threshold:.2});
document.querySelectorAll('.reveal').forEach(el=>io2.observe(el));

/* ========= Command palette (Ctrl/⌘+K) ========= */
const kbar=document.getElementById("kbar"), kbarBtn=document.getElementById("kbarBtn"), kbarInput=document.getElementById("kbarInput");
function openK(){kbar.classList.add("show");kbarInput.value="";kbarInput.focus()}
function closeK(){kbar.classList.remove("show")}
kbarBtn.addEventListener("click", openK);
kbar.addEventListener("click", (e)=>{ if(e.target===kbar) closeK() });
document.addEventListener("keydown",(e)=>{
  if((e.ctrlKey||e.metaKey)&&e.key.toLowerCase()==="k"){ e.preventDefault(); openK(); }
  if(e.key==="Escape") closeK();
});
document.getElementById("kbarList").addEventListener("click",(e)=>{
  const li = e.target.closest("li"); if(!li) return;
  const id = li.getAttribute("data-target"); const el = document.querySelector(id); if(el){ closeK(); el.scrollIntoView({behavior:"smooth"}) }
});
kbarInput.addEventListener("input", ()=>{
  const q=kbarInput.value.toLowerCase();
  document.querySelectorAll("#kbarList li").forEach(li=>{
    const show = li.textContent.toLowerCase().includes(q);
    li.style.display = show? "block":"none";
  });
});

/* ========= Chat ========= */
const log = document.getElementById('log');
const q   = document.getElementById('q');
const send= document.getElementById('send');
function addBubble(text, who='bot'){
  const b = document.createElement('div'); b.className = `bubble ${who}`; b.textContent = text;
  log.appendChild(b); log.scrollTop = log.scrollHeight;
}
async function ask(){
  const text = q.value.trim(); if(!text) return;
  addBubble(text, 'me'); q.value=''; send.disabled = true;
  try{
    const r = await fetch('/ask', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({question: text})
    });
    const data = await r.json();
    addBubble(data.answer || data.detail || 'Error', 'bot');
  }catch(err){
    console.error(err); addBubble('⚠️ Network error.', 'bot');
  }finally{
    send.disabled = false; q.focus();
  }
}
q.addEventListener('keydown', e=>{
  if(e.key==='Enter' && !e.shiftKey){ e.preventDefault(); ask(); }
  if(e.key==='/'){ e.preventDefault(); q.focus(); }
});
send.addEventListener('click', ask);

/* ========= Image generation ========= */
const genBtn   = document.getElementById('gen');
const imgInput = document.getElementById('imgPrompt');
const thumbs   = document.getElementById('thumbs');
const sizeSel  = document.getElementById('sizeSel');
const countSel = document.getElementById('countSel');

async function generateImage(){
  const prompt = imgInput.value.trim() || 'ultra-detailed product hero, cinematic light, reflective surface, premium';
  const size = sizeSel.value;
  const n = parseInt(countSel.value,10);
  genBtn.disabled = true; genBtn.textContent = (STR[langSel.value]||STR.en).generate;
  try{
    const r = await fetch('/generate-image', {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({ prompt, size, n })
    });
    const data = await r.json();
    if(Array.isArray(data.data_urls)){
      for(const url of data.data_urls){
        const img = document.createElement('img');
        img.loading = "lazy";
        img.src = url; img.alt = 'AI image';
        thumbs.prepend(img);
      }
    }else{
      alert(data.detail || 'Failed to generate image.');
    }
  }catch(err){
    console.error(err); alert('Network error while generating image.');
  }finally{
    genBtn.disabled = false; genBtn.textContent = (STR[langSel.value]||STR.en).generate;
  }
}
genBtn.addEventListener('click', generateImage);

/* ========= Footer year ========= */
document.getElementById('yr').textContent = new Date().getFullYear();
</script>
</body>
</html>
""")

if __name__ == "__main__":
    import uvicorn
    print("🚀 Launching Spectra server on http://localhost:8000")
    uvicorn.run("chatbot:app", host="0.0.0.0", port=8000, reload=True)
