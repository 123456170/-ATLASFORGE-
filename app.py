# ============================================================================
# ATLASFORGE — Autonomous Humanoid Assembly · Simulation & Control Platform
# Single-file Streamlit application. Simulated actuators, ROS 2-ready schemas.
# Run:  streamlit run app.py
# ============================================================================
import math, time, json, hashlib, inspect
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.io as pio
import streamlit as st

st.set_page_config(page_title="ATLASFORGE · Humanoid Assembly OS", page_icon="🦾",
                   layout="wide", initial_sidebar_state="expanded")

# ---------------------------------------------------------------- palette ---
BG='#07090F'; PANEL='#0D1320'; LINE='#1E2A3E'; LINE2='#27374F'
TEXT='#E8EDF6'; SUB='#8B96AB'; DIM='#5A6B85'
AMBER='#FFB020'; CYAN='#29D8FF'; GREEN='#2FE08D'; RED='#FF4757'; MAG='#FF3DA6'
BLUE='#4D7CFE'; LIME='#C6F432'; STEEL='#9AA7BD'
COLORWAY=[AMBER,CYAN,GREEN,MAG,BLUE,LIME,RED,STEEL]

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@500;600;700&family=IBM+Plex+Mono:wght@400;500;600&family=Inter:wght@400;500;600;700&display=swap');
html,body,[class*="css"]{font-family:'Inter',sans-serif;}
.stApp{background:
 radial-gradient(1100px 750px at 88% -10%, rgba(41,216,255,.075), transparent 60%),
 radial-gradient(950px 700px at -8% 108%, rgba(255,61,166,.055), transparent 60%),
 radial-gradient(900px 620px at 50% -18%, rgba(255,176,32,.06), transparent 55%), #07090F;}
.stApp::before{content:"";position:fixed;inset:0;z-index:0;pointer-events:none;
 background-image:linear-gradient(rgba(139,150,171,.045) 1px,transparent 1px),
 linear-gradient(90deg,rgba(139,150,171,.045) 1px,transparent 1px);
 background-size:44px 44px,44px 44px;}
[data-testid="stMain"]{position:relative;z-index:1;}
[data-testid="stMain"] .block-container{padding-top:1.1rem;padding-bottom:2rem;max-width:1560px;}
[data-testid="stHeader"]{background:transparent;}
[data-testid="stToolbar"]{display:none;}
[data-testid="stDecoration"]{background:linear-gradient(90deg,#FFB020,#FF3DA6,#29D8FF);height:3px;}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#0B101B,#090D15);border-right:1px solid #1E2A3E;min-width:308px;max-width:330px;}
[data-testid="stSidebar"] .block-container{padding-top:1rem;}
h1,h2,h3{font-family:'Chakra Petch',sans-serif!important;color:#E8EDF6!important;letter-spacing:.04em;}
p,li,span{color:#C7D3E8;}
[data-testid="stCaptionContainer"] p, .stCaption{color:#7C8AA5!important;font-family:'IBM Plex Mono',monospace;font-size:11px!important;}
::-webkit-scrollbar{width:10px;height:10px;}
::-webkit-scrollbar-track{background:#0A0E16;}
::-webkit-scrollbar-thumb{background:linear-gradient(180deg,#FFB020,#B87400);border-radius:8px;border:2px solid #0A0E16;}
*{scrollbar-color:#FFB020 #0A0E16;scrollbar-width:thin;}
.stButton>button,[data-testid="stBaseButton-secondary"],[data-testid="stDownloadButton"] button{
 background:#111A2C;color:#C7D3E8;border:1px solid #27374F;border-radius:9px;
 font-family:'Chakra Petch',sans-serif;font-weight:600;letter-spacing:.05em;font-size:12px;
 transition:all .18s ease;width:100%;}
.stButton>button:hover,[data-testid="stBaseButton-secondary"]:hover,[data-testid="stDownloadButton"] button:hover{
 border-color:#FFB020;color:#FFB020;box-shadow:0 0 14px rgba(255,176,32,.25);transform:translateY(-1px);}
[data-testid="stBaseButton-primary"]{background:linear-gradient(135deg,#FFB020,#FF8A00)!important;color:#0A0E16!important;border:none!important;font-weight:700!important;}
[class*="st-key-estop"] button{background:linear-gradient(135deg,#FF4757,#C2182B)!important;color:#fff!important;border:1px solid #FF6B7A!important;font-weight:700!important;}
[class*="st-key-estop"] button:hover{box-shadow:0 0 20px rgba(255,71,87,.6)!important;color:#fff!important;}
[class*="st-key-runbtn"] button{border-color:#2FE08D!important;color:#2FE08D!important;}
[class*="st-key-fault"] button{border-color:#FF3DA6!important;color:#FF9AD1!important;font-size:11px!important;}
[data-testid="stRadio"] div[role="radiogroup"]{gap:7px;flex-wrap:wrap;}
[data-testid="stRadio"] div[role="radiogroup"] label{background:#0D1320;border:1px solid #1E2A3E;border-radius:9px;padding:7px 16px;margin:0;transition:all .15s;}
[data-testid="stRadio"] div[role="radiogroup"] label>div:first-child{display:none;}
[data-testid="stRadio"] div[role="radiogroup"] label p{font-family:'Chakra Petch',sans-serif;font-size:12px;font-weight:600;letter-spacing:.09em;color:#8B96AB;}
[data-testid="stRadio"] div[role="radiogroup"] label:hover{border-color:#FFB020;}
[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked){background:linear-gradient(135deg,#FFB020,#FF8A00);border-color:#FFB020;box-shadow:0 0 16px rgba(255,176,32,.35);}
[data-testid="stRadio"] div[role="radiogroup"] label:has(input:checked) p{color:#0A0E16;}
[data-testid="stSlider"] [role="slider"]{background:#FFB020!important;border:none!important;box-shadow:0 0 0 4px rgba(255,176,32,.15),0 0 12px rgba(255,176,32,.55)!important;}
[data-testid="stSlider"] div[style*="background-color"]{background-color:#FFB020!important;}
[data-testid="stSliderThumbValue"]{color:#FFB020!important;font-family:'IBM Plex Mono',monospace!important;font-size:11px!important;}
[data-testid="stToggle"] input:checked+div{background:#2FE08D!important;}
[data-testid="stToggle"] label p{font-size:12px;color:#C7D3E8;}
[data-testid="stSelectbox"] [data-baseweb="select"]>div{background:#0D1320;border-color:#27374F;color:#E8EDF6;}
[data-baseweb="popover"] ul{background:#0D1320!important;border:1px solid #27374F;}
[data-baseweb="popover"] li{color:#C7D3E8!important;background:transparent!important;}
[data-baseweb="popover"] li:hover{background:#16203A!important;}
[data-baseweb="popover"] li[aria-selected="true"]{background:#1A2440!important;color:#FFB020!important;}
[data-testid="stNumberInput"] input{background:#0D1320;color:#E8EDF6;border-color:#27374F;font-family:'IBM Plex Mono',monospace;}
[data-testid="stNumberInput"] button{background:#111A2C;color:#FFB020;border-color:#27374F;}
[data-testid="stWidgetLabel"] p{font-family:'Chakra Petch',sans-serif;font-size:11px!important;letter-spacing:.08em;color:#8B96AB!important;text-transform:uppercase;}
[data-testid="stCodeBlock"]{border:1px solid #1E2A3E;border-radius:10px;}
[data-testid="stCodeBlock"] pre{background:#0A0F1A!important;}
[data-testid="stCodeBlock"] code{font-family:'IBM Plex Mono',monospace!important;font-size:12px!important;}
[data-testid="stExpander"] details{background:#0D1320;border:1px solid #1E2A3E;border-radius:12px;}
[data-testid="stExpander"] summary p{font-family:'Chakra Petch',sans-serif;color:#E8EDF6;font-weight:600;letter-spacing:.05em;}
[data-testid="stProgress"]>div>div{background:#16203A;}
[data-testid="stProgress"] div[role="progressbar"]{background:linear-gradient(90deg,#FFB020,#FF3DA6)!important;}
hr{border-color:#1E2A3E;}
.af-head{display:flex;align-items:center;gap:16px;padding:6px 2px 10px 2px;}
.af-logo{width:46px;height:46px;flex:none;filter:drop-shadow(0 0 10px rgba(255,176,32,.45));}
.af-title{font-family:'Chakra Petch',sans-serif;font-size:27px;font-weight:700;letter-spacing:.14em;color:#E8EDF6;line-height:1;}
.af-title b{color:#FFB020;}
.af-sub{font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:#5A6B85;letter-spacing:.22em;margin-top:5px;}
.af-rule{height:2px;background:linear-gradient(90deg,#FFB020,#FF3DA6 40%,#29D8FF 75%,transparent);border-radius:2px;margin:2px 0 12px 0;}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:2px 0 10px 0;}
.chip{display:inline-flex;align-items:center;gap:7px;background:#0D1320;border:1px solid #1E2A3E;border-radius:999px;padding:5px 13px;font-family:'IBM Plex Mono',monospace;font-size:11px;color:#C7D3E8;}
.chip b{color:#E8EDF6;font-weight:600;}
.led{width:8px;height:8px;border-radius:50%;flex:none;}
.led.g{background:#2FE08D;box-shadow:0 0 8px #2FE08D;animation:pulse 1.6s infinite;}
.led.a{background:#FFB020;box-shadow:0 0 8px #FFB020;animation:pulse 1.2s infinite;}
.led.r{background:#FF4757;box-shadow:0 0 9px #FF4757;animation:pulse .7s infinite;}
.led.c{background:#29D8FF;box-shadow:0 0 8px #29D8FF;}
.led.m{background:#FF3DA6;box-shadow:0 0 8px #FF3DA6;animation:pulse 1s infinite;}
@keyframes pulse{0%,100%{opacity:1;}50%{opacity:.35;}}
.cards{display:grid;grid-template-columns:repeat(6,1fr);gap:10px;margin:4px 0 14px 0;}
.card{position:relative;background:linear-gradient(160deg,#0F1626,#0B111D);border:1px solid #1E2A3E;border-radius:12px;padding:12px 14px;overflow:hidden;}
.card::before,.card::after{content:"";position:absolute;width:11px;height:11px;border-color:#27374F;border-style:solid;}
.card::before{top:5px;left:5px;border-width:2px 0 0 2px;}
.card::after{bottom:5px;right:5px;border-width:0 2px 2px 0;}
.card .k{font-family:'Chakra Petch',sans-serif;font-size:9.5px;letter-spacing:.18em;color:#5A6B85;}
.card .v{font-family:'Chakra Petch',sans-serif;font-size:25px;font-weight:700;line-height:1.15;margin-top:3px;}
.card .s{font-family:'IBM Plex Mono',monospace;font-size:10px;color:#7C8AA5;margin-top:2px;}
.panel{background:linear-gradient(165deg,#0E1524,#0B101C);border:1px solid #1E2A3E;border-radius:14px;padding:14px 16px;margin-bottom:12px;}
.panel h4{font-family:'Chakra Petch',sans-serif;font-size:12px;letter-spacing:.16em;color:#8B96AB;margin:0 0 10px 0;font-weight:600;}
.panel h4 b{color:#FFB020;}
.jgrid{display:grid;grid-template-columns:repeat(4,1fr);gap:8px;}
.jcard{background:#0B111D;border:1px solid #1A2438;border-radius:10px;padding:8px 9px;}
.jcard .jn{font-family:'IBM Plex Mono',monospace;font-size:9px;color:#5A6B85;letter-spacing:.06em;display:flex;justify-content:space-between;align-items:center;}
.jcard .jv{font-family:'Chakra Petch',sans-serif;font-size:17px;font-weight:600;color:#E8EDF6;margin:2px 0 4px 0;}
.jcard .jv small{font-size:9px;color:#5A6B85;font-family:'IBM Plex Mono',monospace;}
.jbar{position:relative;height:5px;background:#16203A;border-radius:3px;margin:4px 0 5px 0;}
.jfill{position:absolute;top:0;bottom:0;left:0;border-radius:3px;background:linear-gradient(90deg,#29D8FF,#FFB020);}
.jtgt{position:absolute;top:-3px;width:2px;height:11px;background:#FF3DA6;border-radius:1px;}
.jmeta{display:flex;justify-content:space-between;font-family:'IBM Plex Mono',monospace;font-size:9px;color:#7C8AA5;}
.log{max-height:305px;overflow-y:auto;font-family:'IBM Plex Mono',monospace;font-size:11px;line-height:1.5;padding-right:4px;}
.logrow{display:flex;gap:8px;padding:3px 0;border-bottom:1px dashed #131C2E;align-items:baseline;}
.logt{color:#5A6B85;flex:none;}
.sev{flex:none;font-size:9px;font-weight:600;padding:1px 7px;border-radius:4px;letter-spacing:.08em;}
.sev.INFO{background:#14213A;color:#7FB3FF;}
.sev.OK{background:#0E2A1E;color:#2FE08D;}
.sev.WARN{background:#2E2208;color:#FFB020;}
.sev.ERR{background:#33101A;color:#FF6B7A;}
.sev.ROS{background:#0D2830;color:#29D8FF;}
.logm{color:#B9C6DC;}
.tbl{width:100%;border-collapse:collapse;font-family:'IBM Plex Mono',monospace;font-size:11px;}
.tbl th{font-family:'Chakra Petch',sans-serif;font-size:9.5px;letter-spacing:.14em;color:#5A6B85;text-align:left;padding:5px 8px;border-bottom:1px solid #1E2A3E;}
.tbl td{padding:5px 8px;border-bottom:1px solid #121B2C;color:#C7D3E8;}
.tbl tr:hover td{background:#0F1728;}
.tag{display:inline-block;padding:1px 8px;border-radius:5px;font-size:9.5px;font-weight:600;letter-spacing:.06em;}
.sb-h{font-family:'Chakra Petch',sans-serif;font-size:10px;letter-spacing:.24em;color:#FFB020;margin:14px 0 6px 0;padding-bottom:4px;border-bottom:1px solid #1E2A3E;}
.pipe{display:flex;flex-wrap:wrap;gap:6px;align-items:center;margin:6px 0;}
.pstep{font-family:'Chakra Petch',sans-serif;font-size:10px;letter-spacing:.1em;padding:5px 11px;border-radius:7px;background:#0B111D;border:1px solid #1A2438;color:#5A6B85;}
.pstep.on{background:linear-gradient(135deg,#FFB020,#FF8A00);color:#0A0E16;border-color:#FFB020;box-shadow:0 0 12px rgba(255,176,32,.4);font-weight:700;}
.pstep.done{color:#2FE08D;border-color:#1C4534;}
.parr{color:#27374F;font-size:11px;}
.flow{display:flex;gap:14px;align-items:stretch;flex-wrap:wrap;}
.fcol{flex:1;min-width:180px;display:flex;flex-direction:column;gap:7px;}
.fcol-h{font-family:'Chakra Petch',sans-serif;font-size:9px;letter-spacing:.2em;color:#5A6B85;text-align:center;margin-bottom:2px;}
.node{background:#0B111D;border:1px solid #1A2438;border-left:3px solid #27374F;border-radius:9px;padding:8px 11px;font-family:'IBM Plex Mono',monospace;font-size:10.5px;color:#B9C6DC;display:flex;justify-content:space-between;align-items:center;gap:8px;}
.node.on{border-left-color:#FFB020;background:#141A2C;box-shadow:0 0 14px rgba(255,176,32,.18);color:#FFD37A;}
.node small{color:#5A6B85;font-size:9px;}
.farrow{display:flex;align-items:center;color:#27374F;font-size:20px;font-family:'Chakra Petch',sans-serif;}
.check{display:flex;align-items:center;gap:10px;padding:7px 10px;background:#0B111D;border:1px solid #1A2438;border-radius:9px;margin-bottom:6px;font-family:'IBM Plex Mono',monospace;font-size:11.5px;color:#C7D3E8;}
.check .ic{font-size:14px;width:20px;text-align:center;}
.estop-banner{background:linear-gradient(90deg,rgba(255,71,87,.22),rgba(255,71,87,.06));border:1px solid #FF4757;border-radius:12px;padding:12px 18px;font-family:'Chakra Petch',sans-serif;color:#FF8A95;font-weight:700;letter-spacing:.1em;margin-bottom:12px;animation:pulse 1.1s infinite;}
.note{background:#0D1626;border:1px solid #1C3050;border-left:3px solid #29D8FF;border-radius:10px;padding:10px 14px;font-size:12px;color:#9FB6D8;margin:8px 0;}
.foot{font-family:'IBM Plex Mono',monospace;font-size:10px;color:#42506A;text-align:center;padding:18px 0 4px 0;letter-spacing:.12em;}
.big{font-family:'Chakra Petch',sans-serif;font-size:34px;font-weight:700;}
@media(max-width:1100px){.cards{grid-template-columns:repeat(3,1fr);}.jgrid{grid-template-columns:repeat(3,1fr);}}
@media(max-width:760px){.cards{grid-template-columns:repeat(2,1fr);}.jgrid{grid-template-columns:repeat(2,1fr);}.af-title{font-size:20px;}}
"""
st.markdown(f"<style>{CSS}</style>", unsafe_allow_html=True)

# ------------------------------------------------------------- plot theme ---
tpl = go.layout.Template()
_ax = dict(gridcolor='#141E33', zerolinecolor='#1E2A3E', linecolor='#1E2A3E',
           tickfont=dict(size=10, color='#7C8AA5'), title_font=dict(size=11, color='#8B96AB'))
tpl.layout = go.Layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
    font=dict(family='Inter, sans-serif', color='#C7D3E8', size=12), colorway=COLORWAY,
    margin=dict(l=10, r=10, t=12, b=10), xaxis=_ax, yaxis=_ax,
    legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(size=10)),
    hoverlabel=dict(bgcolor='#111A2C', bordercolor='#27374F',
                    font=dict(family='IBM Plex Mono', size=11, color='#E8EDF6')),
    scene=dict(xaxis=dict(**_ax, backgroundcolor='#0A0F1A', showbackground=True),
               yaxis=dict(**_ax, backgroundcolor='#0A0F1A', showbackground=True),
               zaxis=dict(**_ax, backgroundcolor='#0A0F1A', showbackground=True)))
pio.templates['atlasforge'] = tpl
pio.templates.default = 'atlasforge'

_PSIG = inspect.signature(st.plotly_chart).parameters
WIDTH_KW = {"width": "stretch"} if "width" in _PSIG else {"use_container_width": True}
HAS_FRAG = hasattr(st, "fragment")

def show(fig, key):
    st.plotly_chart(fig, key=key, config={"displayModeBar": False, "scrollZoom": True,
                    "doubleClick": "reset", "responsive": True}, **WIDTH_KW)

def kcontainer(k):
    try: return st.container(key=k)
    except TypeError: return st.container()

def rerun_local():
    if HAS_FRAG: st.rerun(scope="fragment")
    else: st.rerun()

# --------------------------------------------------------------- scenarios --
SCENARIOS = {
 "S1 · Gearbox Standard": dict(id="S1", seed=7, noise=2.0, conf=0.62, tol=3.0,
    margin=0.06, flimit=18.0, vscale=1.0, faults=[], torque=False,
    desc="Clean baseline cell. 5-part gearbox sub-assembly, nominal noise, no injected faults. Reference scenario for determinism checks."),
 "S2 · Precision / High Noise": dict(id="S2", seed=21, noise=4.5, conf=0.70, tol=1.6,
    margin=0.08, flimit=20.0, vscale=0.9, faults=["drift"], torque=False,
    desc="Tight 1.6 mm verification tolerance with a noisy RGB-D pipeline. Drift bias on the cover plate; spiral-search re-centering expected."),
 "S3 · Torque + Recovery Drill": dict(id="S3", seed=42, noise=2.5, conf=0.65, tol=2.5,
    margin=0.07, flimit=16.0, vscale=1.0, faults=["slip","obstacle","drift"], torque=True,
    desc="Full drill: grip slip on the gear, AGV crossing during cover transfer, pose drift on the cover, forced first-pass verification failure, then torque fastening with the rack driver."),
}
PART_SEQ = ["bearing","gear","cover","bolt_a","bolt_b"]
PART_DEFS = dict(
 bearing=dict(label="Bearing 6204", w=0.084, h=0.028, mass=0.32, grip=0.080, color=AMBER,
              src="belt", slot=(-0.075,0.045), recess=0.010, strategy="TOP-PINCH"),
 gear=dict(label="Gear Z24", w=0.100, h=0.024, mass=0.41, grip=0.032, color=CYAN,
              src="belt", slot=(0.062,0.045), recess=0.006, strategy="HUB-PINCH"),
 cover=dict(label="Cover Plate", w=0.150, h=0.014, mass=0.18, grip=0.068, color=BLUE,
              src="belt", slot=(0.0,-0.062), recess=-0.007, strategy="EDGE-PINCH"),
 bolt_a=dict(label="M8 Bolt A", w=0.022, h=0.052, mass=0.06, grip=0.020, color=STEEL,
              src="bin", slot=(-0.118,-0.062), recess=-0.026, strategy="SHANK-PINCH"),
 bolt_b=dict(label="M8 Bolt B", w=0.022, h=0.052, mass=0.06, grip=0.020, color=STEEL,
              src="bin", slot=(0.118,-0.062), recess=-0.026, strategy="SHANK-PINCH"),
 driver=dict(label="Torque Driver", w=0.036, h=0.160, mass=0.45, grip=0.034, color=MAG,
              src="rack", slot=None, recess=0, strategy="HANDLE-PINCH"),
)
JOINT_NAMES = ["TORSO·YAW","TORSO·PITCH","HEAD·PAN","HEAD·TILT",
 "R·SHO·PITCH","R·SHO·ROLL","R·SHO·YAW","R·ELBOW","R·WRI·PITCH","R·WRI·ROLL","R·WRI·YAW",
 "L·SHO·PITCH","L·SHO·ROLL","L·SHO·YAW","L·ELBOW","L·WRI·PITCH","L·WRI·ROLL","L·WRI·YAW",
 "R·GRIP","L·GRIP"]
JLIMITS = [(-1.6,1.6),(-0.15,0.75),(-1.5,1.5),(-0.7,0.7)] + \
          [(-2.9,1.3),(-1.9,1.9),(-2.6,2.6),(0.02,2.75),(-1.6,1.6),(-1.4,1.4),(-2.9,2.9)]*2 + \
          [(0.0,0.085),(0.0,0.085)]
VLIM = np.array([1.5,1.2,2.6,2.2]+[2.3,2.3,2.6,2.4,3.0,3.0,3.2]*2+[0.30,0.30])
STATION_TORSO = dict(HOME=(0.0,0.06), PICK=(-0.06,0.42), FIX=(-0.45,0.40),
                     BIN=(-0.75,0.52), RACK=(-1.05,0.22))
BELT_X=0.46; BELT_TOP=0.72; PICK_Y=-0.06
FIX_X=0.44; FIX_Y=-0.42; HOUSE_TOP=0.90
BIN_POS=np.array([0.30,-0.68,0.80]); RACK_POS=np.array([0.14,-0.58,1.04])
L1=0.34; L2=0.33; PALM=0.075; FING=0.075; WRIST_OFF=0.13
DT=1/60
OBSTACLES = dict(
 CONVEYOR=(0.30,-1.70,0.0, 0.62,1.70,0.70),
 TABLE=(0.28,-0.58,0.0, 0.60,-0.26,0.78),
 HOUSING=(0.29,-0.54,0.78, 0.59,-0.30,0.90),
 BIN=(0.22,-0.76,0.0, 0.38,-0.60,0.80),
 RACK=(0.05,-0.66,0.0, 0.23,-0.50,1.10),
)
TOPICS = [
 ("/atlas/joint_states","sensor_msgs/JointState",60,"PUB"),
 ("/atlas/cmd_joint","atlas_msgs/JointCommand",60,"SUB"),
 ("/atlas/rgbd/image_raw","sensor_msgs/Image",15,"PUB"),
 ("/atlas/rgbd/depth","sensor_msgs/Image",15,"PUB"),
 ("/atlas/detections","vision_msgs/Detection3DArray",5,"PUB"),
 ("/atlas/tactile","atlas_msgs/TactileArray",100,"PUB"),
 ("/atlas/task_status","atlas_msgs/TaskStatus",10,"PUB"),
 ("/atlas/safety","atlas_msgs/SafetyState",20,"PUB"),
 ("/tf","tf2_msgs/TFMessage",60,"PUB"),
 ("/atlas/metrics","atlas_msgs/CellMetrics",1,"PUB"),
]

# ------------------------------------------------------------------ math ----
def v(x,y,z): return np.array([x,y,z],dtype=float)
def Rz(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def Ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def Rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def nrm(x): return float(np.linalg.norm(x))
def unit(x):
    n=nrm(x); return x/n if n>1e-9 else v(1,0,0)
def clamp(x,a,b): return max(a,min(b,x))
def smooth(u): return u*u*(3-2*u)
def fmt_t(t): return f"{int(t//60):02d}:{t%60:04.1f}"

def fk(q):
    Rt = Rz(q[0])@Ry(q[1]); B = v(0,0,1.0)
    o = dict(B=B, chest=B+Rt@v(0,0,0.36), neck=B+Rt@v(0,0,0.52),
             head=B+Rt@v(0,0,0.64), Rt=Rt, Rh=Rt@Rz(q[2])@Ry(q[3]))
    for side, idx, gi in (("R",4,18),("L",11,19)):
        sgn = -1 if side=="R" else 1
        S = B+Rt@v(0,sgn*0.245,0.46)
        Rsh = Rt@Ry(q[idx])@Rx(q[idx+1])@Rz(q[idx+2])
        E = S+Rsh@v(0,0,-L1)
        Rf = Rsh@Ry(q[idx+3]); W = E+Rf@v(0,0,-L2)
        Rp = Rf@Ry(q[idx+4])@Rx(q[idx+5])@Rz(q[idx+6])
        g = q[gi]
        o[side]=dict(S=S,E=E,W=W,Rp=Rp,palm=W+Rp@v(0,0,-PALM),
            grip_pt=W+Rp@v(0,0,-WRIST_OFF),
            fb1=W+Rp@v(0,g/2+0.012,-PALM), ft1=W+Rp@v(0,g/2+0.004,-PALM-FING),
            fb2=W+Rp@v(0,-(g/2+0.012),-PALM), ft2=W+Rp@v(0,-(g/2+0.004),-PALM-FING))
    return o

def ik(side, W_target, palm_dir, finger_yaw, torso):
    sgn = -1 if side=="R" else 1
    Rt = Rz(torso[0])@Ry(torso[1]); B=v(0,0,1.0)
    S = B+Rt@v(0,sgn*0.245,0.46)
    d = W_target-S; dist = nrm(d)
    if dist<1e-6: d=v(0,0,-0.3); dist=0.3
    dh = d/dist; dc = min(dist, L1+L2-0.004); short = max(0.0, dist-(L1+L2-0.004))
    e = math.acos(clamp((dc*dc-L1*L1-L2*L2)/(2*L1*L2),-1,1))
    alpha = math.atan2(L2*math.sin(e), L1+L2*math.cos(e))
    pref = Rt@v(-0.35,sgn*0.85,0.25)
    n = np.cross(dh,pref)
    if nrm(n)<1e-6: n=np.cross(dh,v(0,0,1))
    n = unit(n)
    du = dh*math.cos(alpha)+np.cross(n,dh)*math.sin(alpha)
    dul = Rt.T@du
    p = math.atan2(-dul[0],-dul[2]); r = math.asin(clamp(dul[1],-1,1))
    Rpr = Rt@Ry(p)@Rx(r); dloc = Rpr.T@dh
    sy = math.atan2(-dloc[1],-dloc[0])
    Rf = Rpr@Rz(sy)@Ry(e); aloc = Rf.T@unit(palm_dir)
    wp = math.atan2(-aloc[0],-aloc[2]); wr = math.asin(clamp(aloc[1],-1,1))
    wy = finger_yaw - torso[0] - sy
    return [p,r,sy,e,wp,wr,wy], short

def box_pts(c, size, R=None):
    R = np.eye(3) if R is None else R
    sx,sy,sz = size[0]/2,size[1]/2,size[2]/2
    loc = np.array([[-sx,-sy,-sz],[sx,-sy,-sz],[sx,sy,-sz],[-sx,sy,-sz],
                    [-sx,-sy,sz],[sx,-sy,sz],[sx,sy,sz],[-sx,sy,sz]])
    return (loc@R.T)+c
FACES = [(0,1,2,3),(4,5,6,7),(0,1,5,4),(2,3,7,6),(1,2,6,5),(0,3,7,4)]
FACE_N = [v(0,0,-1),v(0,0,1),v(0,-1,0),v(0,1,0),v(1,0,0),v(-1,0,0)]

def aabb_clearance(pts, boxes):
    if len(boxes)==0: return np.array([])
    lo = boxes[:,:3]; hi = boxes[:,3:]
    gap = np.maximum(lo[None,:,:]-pts[:,None,:], pts[:,None,:]-hi[None,:,:])
    outside = np.linalg.norm(np.maximum(gap,0),axis=2)
    inside = np.all(gap<0,axis=2)
    d = np.where(inside, np.max(gap,axis=2), outside)
    return d.min(axis=0)

# ================================================================== ENGINE ==
class Engine:
    def __init__(self, sc_name, seed, override=None):
        self.param_override = override
        self.reset(sc_name, seed)

    def reset(self, sc_name, seed):
        self.sc_name=sc_name; self.sc=SCENARIOS[sc_name]; self.seed=int(seed)
        self.rng=np.random.default_rng(self.seed)
        self.t=0.0; self.step_i=0; self.acc=0.0; self.last_wall=time.monotonic()
        self.running=True; self.estop=False; self.estop_hist=[]
        self.phase="SCAN"; self.phase_t=0.0; self.timer=1.15; self.seg=None
        self.unit=1; self.part_i=0; self.torque_done=False; self.rs_tries=0
        self.verify_fails=0; self.retries=0; self.adapted=False
        q=np.zeros(20)
        q[1]=0.06; q[3]=0.05
        for idx,sgn in ((4,-1),(11,1)):
            q[idx]=-0.10; q[idx+1]=sgn*0.08; q[idx+3]=0.30; q[idx+4]=0.10
        q[18]=0.08; q[19]=0.08
        self.q=q; self.qprev=q.copy(); self.qvel=np.zeros(20)
        self.temps=np.full(20,34.0); self.tactile=np.zeros(16)
        self.force_req=0.0; self.force_meas=0.0; self.slip_t=0.0; self.slip_on=False
        self.armed=set(); self.faults_done=set()
        self.cart=dict(active=False,y=1.6,vy=-0.28)
        self.hold=False; self.hold_logged=False; self.near_flag=False
        self.min_clear=999.0; self.box_min={k:999.0 for k in list(OBSTACLES)+["AGV"]}
        self.clear_hist=[]; self.force_hist=[]; self.energy_hist=[]; self.trail=[]
        self.events=[]; self.tl=[]; self.unit_rows=[]
        self.m=dict(units_ok=0,units_rej=0,grasp_att=0,grasp_ok=0,ins_att=0,ins_ok=0,
                    recov=0,drops=0,coll=0,near=0,waits=0,clamps=0,env=0,peak=0.0,wh=0.0)
        self.cycle_start=0.0; self.det=[]; self.det_timer=0.0
        self.bus={tp[0]:0.0 for tp in TOPICS}; self.payloads={}; self.pay_timer=0.0
        self.digest=hashlib.sha1(); self.ik_err=0.0; self.reach_short=0.0
        self.view_rev=0; self.belt_phase=0.0; self.sweep=0.0
        self.focus=v(BELT_X,PICK_Y,BELT_TOP); self.ctx=None
        self.spawned=set(); self.housing=dict(state="PRESENT",y=FIX_Y,seats={},seat_err={})
        self.parts={}; self._spawn_bolts(); self._spawn_belt("bearing")
        self._static=None; self._static_key=None
        self.fk=fk(self.q)
        self._log("ROS","BUS","Simulated ROS 2 bus up · 10 topics · schemas rclpy-compatible")
        self._log("INFO","CELL",f"Scenario {self.sc['id']} armed · seed {self.seed} · deterministic replay enabled")
        self._log("INFO","SAFETY","Envelope R=1.05 m · joint limits active · E-STOP chain healthy")
        self._refresh_dets()

    # -- helpers ------------------------------------------------------------
    def P(self,k,default):
        if self.param_override is not None and k in self.param_override:
            return self.param_override[k]
        return st.session_state.get(k,default)

    def _log(self, sev, topic, msg):
        self.events.append(dict(t=self.t,sev=sev,topic=topic,msg=msg))
        if len(self.events)>260: self.events.pop(0)
        self.digest.update(f"{self.t:.2f}|{sev}|{msg}".encode())

    def _spawn_belt(self, key):
        d=PART_DEFS[key]
        self.parts[key]=dict(key=key,d=d,state="BELT",pos=v(BELT_X,-1.55,BELT_TOP+d["h"]/2),
                             R=np.eye(3),fall_t=0.0)
        self.spawned.add(key)

    def _spawn_bolts(self):
        for k,dy in (("bolt_a",0.03),("bolt_b",-0.03)):
            d=PART_DEFS[k]
            self.parts[k]=dict(key=k,d=d,state="BIN",pos=BIN_POS+v(0,dy,d["h"]/2+0.005),R=np.eye(3))

    def _spawn_driver(self):
        d=PART_DEFS["driver"]
        self.parts["driver"]=dict(key="driver",d=d,state="RACK",pos=RACK_POS.copy(),R=np.eye(3))

    def slot_world(self, key):
        d=PART_DEFS[key]
        return v(FIX_X+d["slot"][0], self.housing["y"]+d["slot"][1],
                 HOUSE_TOP+d["h"]/2-d["recess"])

    def need_key(self):
        if self.part_i < len(PART_SEQ): return PART_SEQ[self.part_i]
        return None

    def _refresh_dets(self):
        self.det=[]
        for k,p in self.parts.items():
            if p["state"] not in ("BELT","AT_PICKUP","BIN","RACK"): continue
            noise=self.noise_eff()/1000.0
            est=p["pos"]+self.rng.normal(0,noise,3)
            dist=nrm(est-self.fk["head"])
            conf=clamp(0.99-0.10*dist-0.012*self.noise_eff()+float(self.rng.normal(0,0.01)),0.05,0.99)
            rpy=self.rng.normal(0,noise*8,3)
            self.det.append(dict(key=k,label=p["d"]["label"],est=est,rpy=rpy,conf=conf,
                                 color=p["d"]["color"],truth=p["pos"]))
        self.det.sort(key=lambda d:-d["conf"])

    def noise_eff(self):
        n=float(self.P("noise",self.sc["noise"]))
        return n*0.5 if self.adapted else n

    # -- motion -------------------------------------------------------------
    def _station_of(self,ph):
        c=self.ctx
        if c is None: return "HOME"
        if ph in ("APPROACH","DESCEND","GRASP","LIFT"):
            return {"belt":"PICK","bin":"BIN","rack":"RACK"}[c["defn"]["src"]]
        if ph in ("PREINSERT","INSERT","RELEASE","RETRACT","RS_APPROACH","RS_GRASP",
                  "RS_LIFT","RS_INSERT","RS_REL","OR_LIFT","OR_INSERT","TQ_A","TQ_B"):
            return "FIX"
        if ph in ("TQ_RET","TQ_REL"): return "RACK"
        if ph=="TRANSIT": return "FIX"
        return "HOME"

    def _qto(self, ph, dur_scale=1.0, fixed_dur=None):
        c=self.ctx; q=self.q.copy()
        stn=self._station_of(ph); torso=STATION_TORSO[stn]
        q[0],q[1]=torso
        target=None; palm=v(0,0,-1); fyaw=0.0; grip=q[18]
        if c is not None:
            pickW=c["pick_pose"][1]+v(0,0,WRIST_OFF)
            seatW=c["seat_pose"][1]+v(0,0,WRIST_OFF) if c["seat_pose"] is not None else None
            fyaw=c.get("fyaw",0.0)
            if ph=="APPROACH": target=pickW+v(0,0,0.20)
            elif ph in ("DESCEND","GRASP"): target=pickW
            elif ph=="LIFT": target=pickW+v(0,0,0.26)
            elif ph=="TRANSIT":
                a=pickW; b=seatW if seatW is not None else c["tq_a"]
                mid=(a+b)/2; target=v(mid[0],mid[1],c["corridor_z"])
            elif ph=="PREINSERT": target=seatW+v(0,0,0.17)
            elif ph in ("INSERT","RELEASE"): target=seatW
            elif ph=="RETRACT": target=(seatW+v(0,0,0.22)) if seatW is not None else pickW+v(0,0,0.26)
            elif ph=="RS_APPROACH": target=seatW+v(0,0,0.16)
            elif ph in ("RS_GRASP","RS_LIFT"): target=seatW+(v(0,0,0.07) if ph=="RS_LIFT" else v(0,0,0))
            elif ph in ("RS_INSERT","RS_REL","OR_INSERT"): target=seatW
            elif ph=="OR_LIFT": target=seatW+v(0,0,0.12)
            elif ph in ("TQ_A","TQ_B"): target=c["tq_a" if ph=="TQ_A" else "tq_b"]
            elif ph in ("TQ_RET","TQ_REL"): target=RACK_POS+v(0,0,WRIST_OFF)
            if ph in ("GRASP","RS_GRASP"): grip=max(0.004,c["defn"]["grip"]-0.003)
            if ph in ("RELEASE","RS_REL","TQ_REL","D_FALL"): grip=0.08
        q[18]=grip
        if target is not None:
            sol,short=ik("R",target,palm,fyaw,torso)
            q[4:11]=sol; self.reach_short=max(self.reach_short,short)
        brace = ph in ("PREINSERT","INSERT","RELEASE","RS_APPROACH","RS_GRASP","RS_LIFT",
                       "RS_INSERT","RS_REL","OR_LIFT","OR_INSERT","TQ_A","TQ_B")
        if brace and self.ctx and self.ctx.get("qbrace") is not None:
            q[11:18]=self.ctx["qbrace"]
        else:
            q[11:18]=[-0.10,0.08,0,0.30,0.10,0,0]
        q[19]=0.08
        for j in range(20):
            lo,hi=JLIMITS[j]
            if q[j]<lo-1e-6 or q[j]>hi+1e-6: self.m["clamps"]+=1
            q[j]=clamp(q[j],lo,hi)
        dq=np.abs(q-self.q)
        if fixed_dur is not None: dur=fixed_dur
        else:
            dur=max(0.30, 1.5*float(np.max(dq/VLIM)))/max(0.2,float(self.P("vscale",1.0)))
            dur*=dur_scale
        self.seg=dict(q0=self.q.copy(),q1=q,t=0.0,dur=dur,tag=ph,target=target)
        if target is not None:
            test=fk(q); err=nrm(test["R"]["W"]-target)
            self.ik_err=max(self.ik_err,err)

    def _track_kind(self, ph):
        kind=None
        if ph in ("SCAN","WAIT_PART","LOCALIZE","PLAN"): kind="PERCEIVE"
        elif ph in ("APPROACH","DESCEND"): kind="REACH"
        elif ph in ("GRASP","LIFT"): kind="GRASP"
        elif ph in ("TRANSIT","PREINSERT"): kind="TRANSFER"
        elif ph in ("INSERT","RELEASE","RETRACT"): kind="INSERT"
        elif ph.startswith("RS_") or ph.startswith("OR_") or ph=="D_FALL": kind="RECOVER"
        elif ph.startswith("TQ_"): kind="TORQUE"
        elif ph=="UNIT_VERIFY": kind="VERIFY"
        elif ph in ("COMPLETE","SWAP"): kind="SWAP"
        if kind is None: return
        label=f"{self.part_i+1:02d}·{self.ctx['defn']['label']}" if self.ctx else f"UNIT {self.unit:03d}"
        if self.tl and self.tl[-1]["t1"] is None:
            if self.tl[-1]["kind"]==kind and self.tl[-1]["label"]==label: return
            self.tl[-1]["t1"]=self.t
        self.tl.append(dict(label=label,kind=kind,t0=self.t,t1=None))
        if len(self.tl)>60: self.tl.pop(0)

    def _close_tl(self):
        if self.tl and self.tl[-1]["t1"] is None: self.tl[-1]["t1"]=self.t

    # -- FSM ----------------------------------------------------------------
    def _enter(self, ph):
        self._close_tl()
        self.phase=ph; self.phase_t=0.0; self.seg=None; self.timer=None
        self._track_kind(ph)
        c=self.ctx
        if ph=="SCAN":
            self.timer=1.15; self.focus=v(BELT_X,PICK_Y,BELT_TOP)
        elif ph=="WAIT_PART":
            self.focus=v(BELT_X,PICK_Y,BELT_TOP)
        elif ph=="LOCALIZE": self.timer=0.5
        elif ph=="PLAN": self.timer=0.55
        elif ph in ("APPROACH","LIFT","PREINSERT","RETRACT","RS_APPROACH","RS_LIFT",
                    "OR_LIFT","TQ_RET"):
            self._qto(ph)
        elif ph=="DESCEND": self._qto(ph,dur_scale=1.15)
        elif ph=="GRASP":
            self.m["grasp_att"]+=1; self._qto(ph,fixed_dur=0.45)
            d=c["defn"]
            self._log("OK","GRASP",f"{d['strategy']} {d['grip']*1000:.0f} mm · F_req {c['req']:.1f} N · μ 0.35 · score {c['score']:.2f}")
        elif ph=="RS_GRASP":
            self.m["grasp_att"]+=1; self._qto(ph,fixed_dur=0.45)
        elif ph=="TRANSIT":
            self._qto(ph)
            key=c["key"]
            if "slip" in self.armed or ("slip" in self.sc["faults"] and self.unit==1
                                        and key=="gear" and "slip" not in self.faults_done):
                self.armed.discard("slip"); self.faults_done.add("slip")
                self.slip_on=True; self.slip_t=0.0
                self._log("WARN","TACTILE","Grip efficiency degraded — taxel variance rising on R fingers")
            if "obstacle" in self.armed or ("obstacle" in self.sc["faults"] and self.unit==1
                                            and key=="cover" and "obstacle" not in self.faults_done):
                self.armed.discard("obstacle"); self.faults_done.add("obstacle")
                self.cart=dict(active=True,y=0.79,vy=-0.28)
                self._log("WARN","SAFETY","AGV-03 entered transit corridor — collision monitor tracking")
            nxt=PART_SEQ[self.part_i+1] if self.part_i+1<len(PART_SEQ) else None
            if nxt and PART_DEFS[nxt]["src"]=="belt" and nxt not in self.spawned:
                self._spawn_belt(nxt)
        elif ph=="INSERT":
            self.m["ins_att"]+=1; self._qto(ph,dur_scale=1.5)
        elif ph in ("RS_INSERT","OR_INSERT"):
            self.m["ins_att"]+=1; self._qto(ph,dur_scale=1.4)
        elif ph in ("RELEASE","RS_REL","TQ_REL"):
            self._qto(ph,fixed_dur=0.4)
        elif ph=="UNIT_VERIFY":
            self.timer=1.4
            self._log("INFO","VERIFY","Head-cam sweep: checking seated poses against CAD tolerances")
        elif ph=="COMPLETE":
            self.timer=0.9
            cyc=self.t-self.cycle_start
            ok = len(self.housing["seats"])==len(PART_SEQ)
            if ok: self.m["units_ok"]+=1; res="PASS"
            else: self.m["units_rej"]+=1; res="REJECT"
            self.unit_rows.append(dict(unit=self.unit,result=res,cycle=cyc,
                recov=self.m["recov"],digest=self.digest.hexdigest()[:8]))
            self._log("OK" if ok else "ERR","CELL",
                f"UNIT {self.unit:03d} {res} · cycle {cyc:.1f}s · seats {len(self.housing['seats'])}/5")
            self.digest.update(f"U{self.unit}{res}{cyc:.1f}".encode())
            self.housing["state"]="DEPART"
        elif ph=="SWAP": self.timer=4.4
        elif ph in ("TQ_A","TQ_B"): self._qto(ph)
        elif ph in ("TQ_A_SPIN","TQ_B_SPIN"): self.timer=1.1
        elif ph=="D_FALL":
            self.timer=0.5; self._qto(ph,fixed_dur=0.4)
            c["part"]["state"]="FALLEN"; c["part"]["fall_t"]=0.0
        self._update_focus()

    def _plan(self):
        key=self.need_key()
        if key is None:
            if self.sc["torque"] and not self.torque_done:
                self._spawn_driver(); self.ctx=None; self._begin_part("driver"); return
            self._enter("UNIT_VERIFY"); return
        self._begin_part(key)

    def _begin_part(self, key):
        part=self.parts[key]; d=part["d"]
        est=part["pos"].copy(); bias=np.zeros(3)
        drift = ("drift" in self.armed) or ("drift" in self.sc["faults"] and key=="cover")
        if drift:
            self.armed.discard("drift")
            ang=float(self.rng.uniform(0,2*math.pi))
            mag=0.008 if self.sc["id"]=="S3" else 0.006
            bias=v(mag*math.cos(ang),mag*math.sin(ang),0)
        est=est+bias
        req=d["mass"]*9.81*2.2/(2*0.35)
        strategy=d["strategy"]
        score=clamp(0.97-abs(d["grip"]-0.05)*0.8-float(self.rng.uniform(0,0.04)),0.5,0.99)
        flimit=float(self.P("flimit",self.sc["flimit"]))
        if req>flimit:
            req*=0.6; strategy+="+WRAP"
            self._log("WARN","GRASP",f"F_req exceeds {flimit:.0f} N envelope — wide-wrap strategy engaged")
            if req>flimit:
                part["state"]="DEFERRED"
                self._log("ERR","GRASP",f"{d['label']} deferred: cannot grasp within force envelope")
                self.part_i+=1; self.ctx=None; self._enter("SCAN"); return
        seat_pose=None; corridor=1.30; qbrace=None; fyaw=0.0; tq_a=None; tq_b=None
        if d["slot"] is not None:
            seat_t=self.slot_world(key)+bias
            seat_pose=(np.eye(3),seat_t)
            torsoF=STATION_TORSO["FIX"]
            qb,_=ik("L",v(0.40,-0.22,0.97),v(0,0,-1),0.0,torsoF)
            qbrace=qb
            margin=float(self.P("margin",self.sc["margin"]))
            boxes=np.array([OBSTACLES[k] for k in OBSTACLES])
            a=part["pos"]+v(0,0,WRIST_OFF); b=seat_t+v(0,0,WRIST_OFF)
            for _ in range(6):
                mid=(a+b)/2; wz=corridor
                pts=np.array([v(mid[0],mid[1],wz),v(mid[0],mid[1],wz-0.15),
                              v(mid[0],mid[1],wz-0.21)])
                if float(aabb_clearance(pts,boxes).min())>=margin: break
                corridor+=0.06
        else:
            tq_a=self.slot_world("bolt_a")+v(0,0,0.21)
            tq_b=self.slot_world("bolt_b")+v(0,0,0.21)
        self.ctx=dict(key=key,defn=d,part=part,pick_pose=(np.eye(3),est),
            seat_pose=seat_pose,bias=bias,req=req,score=score,strategy=strategy,
            corridor_z=corridor,qbrace=qbrace,fyaw=fyaw,tq_a=tq_a,tq_b=tq_b,
            searched=False,seated=False)
        nwp=9 if d["slot"] is not None else 7
        self._log("INFO","PLAN",f"{d['label']}: {nwp} waypoints · corridor z={corridor:.2f} m · est Δ{np.linalg.norm(bias)*1000:.1f} mm")
        self._enter("APPROACH")

    def _attach(self):
        c=self.ctx; p=c["part"]
        p["state"]="GRASPED"; self.m["grasp_ok"]+=1
        self.force_req=c["req"]
        self._log("OK","TACTILE",f"Contact 8/8 taxels · load {c['req']:.1f} N · {p['d']['label']} secured")

    def _seat(self):
        c=self.ctx; p=c["part"]; key=c["key"]
        err=nrm(c["bias"])*0.15+float(abs(self.rng.normal(0,0.0003)))
        if self.sc["id"]=="S3" and self.unit==1 and key=="cover" and "vfail" not in self.faults_done:
            self.faults_done.add("vfail"); err=self.sc["tol"]/1000+0.0012
        p["state"]="INSERTED"; p["pos"]=self.slot_world(key); p["R"]=np.eye(3)
        self.housing["seats"][key]=True; self.housing["seat_err"][key]=err
        self.m["ins_ok"]+=1; c["seated"]=True
        self._log("OK","INSERT",f"{p['d']['label']} seated · Δ{err*1000:.1f} mm · compliance nominal")

    def _update_focus(self):
        ph=self.phase; c=self.ctx
        if ph in ("SCAN","WAIT_PART","LOCALIZE","PLAN"):
            k=self.need_key() or "driver"
            p=self.parts.get(k)
            self.focus=p["pos"] if p else v(BELT_X,PICK_Y,BELT_TOP)
        elif ph in ("APPROACH","DESCEND","GRASP","LIFT") and c: self.focus=c["part"]["pos"]
        elif ph=="TRANSIT": self.focus=self.fk["R"]["palm"]
        elif ph in ("PREINSERT","INSERT","RELEASE","RETRACT") and c and c["seat_pose"] is not None:
            self.focus=c["seat_pose"][1]
        elif ph.startswith("RS_") or ph.startswith("OR_"):
            if c and c["seat_pose"] is not None: self.focus=c["seat_pose"][1]
        elif ph.startswith("TQ_") and c:
            self.focus=c["tq_b"] if "B" in ph else (c["tq_a"] if c["tq_a"] is not None else RACK_POS)
        elif ph in ("UNIT_VERIFY","COMPLETE","SWAP"): self.focus=v(FIX_X,self.housing["y"],HOUSE_TOP)
        else: self.focus=v(0.8,0,1.1)

    def _next(self):
        ph=self.phase; c=self.ctx
        if ph=="SCAN":
            k=self.need_key()
            if k is None: self._plan(); return
            p=self.parts.get(k)
            if p is None:
                if PART_DEFS[k]["src"]=="belt": self._spawn_belt(k)
                self._enter("WAIT_PART"); return
            if p["state"]=="BELT": self._enter("WAIT_PART")
            elif p["state"]=="DEFERRED": self.part_i+=1; self._enter("SCAN")
            elif p["state"] in ("AT_PICKUP","BIN","RACK"): self._enter("LOCALIZE")
            else: self._enter("WAIT_PART")
        elif ph=="WAIT_PART":
            k=self.need_key(); p=self.parts.get(k)
            if p and p["state"]=="AT_PICKUP": self._enter("LOCALIZE")
        elif ph=="LOCALIZE":
            k=self.need_key() or "driver"; p=self.parts[k]
            gate=float(self.P("conf",self.sc["conf"]))
            det=next((d for d in self.det if d["key"]==k),None)
            conf=det["conf"] if det else 0.9
            if conf<gate and self.retries<3:
                self.retries+=1
                self._log("WARN","PERCEPT",f"{p['d']['label']} conf {conf:.2f} < gate {gate:.2f} — rescanning")
                self._enter("SCAN"); return
            if conf<gate and not self.adapted:
                self.adapted=True
                self._log("WARN","PERCEPT","Auto-exposure adapted: σ halved to acquire lock")
            self._log("OK","PERCEPT",f"6-DoF lock {p['d']['label']} · conf {conf:.2f} · σ {self.noise_eff():.1f} mm")
            self._plan()
        elif ph=="PLAN": self._plan()
        elif ph=="APPROACH": self._enter("DESCEND")
        elif ph=="DESCEND": self._enter("GRASP")
        elif ph=="GRASP": self._attach(); self._enter("LIFT")
        elif ph=="LIFT":
            if c["key"]=="driver": self._enter("TQ_A")
            else: self._enter("TRANSIT")
        elif ph=="TRANSIT": self._enter("PREINSERT")
        elif ph=="PREINSERT": self._enter("INSERT")
        elif ph=="INSERT": self._seat(); self._enter("RELEASE")
        elif ph=="RELEASE": self._enter("RETRACT")
        elif ph=="RETRACT": self.part_i+=1; self.ctx=None; self._enter("SCAN")
        elif ph=="TQ_A": self._enter("TQ_A_SPIN")
        elif ph=="TQ_A_SPIN":
            self._log("OK","TORQUE",f"Bolt A fastened · {12.3+float(self.rng.uniform(0,0.4)):.1f} Nm ✓")
            self._enter("TQ_B")
        elif ph=="TQ_B": self._enter("TQ_B_SPIN")
        elif ph=="TQ_B_SPIN":
            self._log("OK","TORQUE",f"Bolt B fastened · {12.3+float(self.rng.uniform(0,0.4)):.1f} Nm ✓")
            self._enter("TQ_RET")
        elif ph=="TQ_RET": self._enter("TQ_REL")
        elif ph=="TQ_REL":
            self.parts["driver"]["state"]="RACK"; self.parts["driver"]["pos"]=RACK_POS.copy()
            self.torque_done=True; self.ctx=None; self._enter("UNIT_VERIFY")
        elif ph=="UNIT_VERIFY":
            fails=[k for k,e in self.housing["seat_err"].items() if e*1000>self.sc["tol"]]
            missing=[k for k in PART_SEQ if k not in self.housing["seats"]]
            if missing:
                self._log("ERR","VERIFY",f"Missing seats: {', '.join(missing)} — unit will be rejected")
                self._enter("COMPLETE"); return
            if fails and self.rs_tries<2:
                self.rs_tries+=1; self.m["recov"]+=1; self.verify_fails+=1
                k=fails[0]
                self._log("ERR","VERIFY",f"{PART_DEFS[k]['label']} Δ{self.housing['seat_err'][k]*1000:.1f} mm > tol {self.sc['tol']:.1f} mm — RESEAT recovery")
                p=self.parts[k]; d=p["d"]
                seat_t=self.slot_world(k)
                qb,_=ik("L",v(0.40,-0.22,0.97),v(0,0,-1),0,STATION_TORSO["FIX"])
                self.ctx=dict(key=k,defn=d,part=p,pick_pose=(np.eye(3),seat_t),
                    seat_pose=(np.eye(3),seat_t),bias=self.rng.normal(0,0.0004,3),
                    req=d["mass"]*9.81*2.2/0.7,score=0.9,strategy="RESEAT",
                    corridor_z=1.30,qbrace=qb,fyaw=0,tq_a=None,tq_b=None,
                    searched=True,seated=False)
                del self.housing["seats"][k]
                self._enter("RS_APPROACH"); return
            if fails:
                self._log("ERR","VERIFY","Reseat budget exhausted — rejecting unit")
                for k in fails: self.housing["seats"].pop(k,None)
            else:
                self._log("OK","VERIFY",f"All 5 seats within {self.sc['tol']:.1f} mm — assembly VERIFIED ✓")
            self._enter("COMPLETE")
        elif ph=="RS_APPROACH": self._enter("RS_GRASP")
        elif ph=="RS_GRASP":
            c["part"]["state"]="GRASPED"; self.m["grasp_ok"]+=1; self._enter("RS_LIFT")
        elif ph=="RS_LIFT": self._enter("RS_INSERT")
        elif ph=="RS_INSERT": self._seat(); self._enter("RS_REL")
        elif ph=="RS_REL": self.ctx=None; self._enter("UNIT_VERIFY")
        elif ph=="OR_LIFT":
            c["bias"]=self.rng.normal(0,0.0005,3)
            c["seat_pose"]=(np.eye(3),self.slot_world(c["key"])+c["bias"])
            self._log("WARN","INSERT","Re-localized seat from tactile frame — retrying insertion")
            self._enter("OR_INSERT")
        elif ph=="OR_INSERT": self._seat(); self._enter("RELEASE")
        elif ph=="D_FALL":
            p=c["part"]; p["state"]="AT_PICKUP"
            p["pos"]=v(BELT_X,PICK_Y,BELT_TOP+p["d"]["h"]/2); p["R"]=np.eye(3)
            self.m["drops"]+=1; self.m["recov"]+=1
            self._log("ERR","GRASP",f"{p['d']['label']} dropped onto infeed belt — re-localizing for recovery pick")
            self.force_req=0.0; self.slip_on=False
            self._enter("SCAN")
        elif ph=="COMPLETE": self._enter("SWAP")
        elif ph=="SWAP":
            self.unit+=1; self.part_i=0; self.torque_done=False; self.rs_tries=0
            self.housing=dict(state="PRESENT",y=FIX_Y,seats={},seat_err={})
            self.parts={k:p for k,p in self.parts.items() if k=="driver"}
            self.spawned=set(); self._spawn_bolts(); self._spawn_belt("bearing")
            self.cycle_start=self.t; self.tl=[]
            self._log("INFO","CELL",f"UNIT {self.unit:03d} started · fresh housing fixtured · belt queue reset")
            self._enter("SCAN")

    # -- per-step -----------------------------------------------------------
    def step(self, dt):
        if self.estop:
            self.temps+=(34-self.temps)*0.02*dt
            self.last_wall=time.monotonic()
            return
        self.t+=dt; self.step_i+=1; self.phase_t+=dt
        self.belt_phase=(self.belt_phase+0.28*dt)%3.3
        for p in self.parts.values():
            if p["state"]=="BELT":
                p["pos"][1]+=0.28*dt
                if p["pos"][1]>=PICK_Y:
                    p["pos"][1]=PICK_Y; p["state"]="AT_PICKUP"
                    self._log("ROS","PLC",f"{p['d']['label']} at pickup station · presence sensor TRUE")
            elif p["state"]=="FALLEN":
                p["fall_t"]+=dt
            elif p["state"]=="INSERTED" and p["d"]["slot"] is not None:
                p["pos"]=self.slot_world(p["key"])
        h=self.housing
        if h["state"]=="DEPART": h["y"]-=0.65*dt
        elif h["state"]=="ARRIVE":
            h["y"]=min(FIX_Y,h["y"]+0.65*dt)
            if h["y"]>=FIX_Y-1e-6: h["state"]="PRESENT"
        if self.phase=="SWAP" and self.phase_t>2.2 and h["state"]=="DEPART":
            h["state"]="ARRIVE"; h["y"]=FIX_Y+1.45
            for k in PART_SEQ: self.parts.pop(k,None)
        if self.cart["active"]:
            self.cart["y"]+=self.cart["vy"]*dt
            if self.cart["y"]<-1.7: self.cart["active"]=False
        # head / torso idle tracking
        self._update_focus()
        H=self.fk["head"]; f=self.focus-H
        pan_t=clamp(math.atan2(f[1],f[0])-self.q[0],-1.4,1.4)
        tilt_t=clamp(math.atan2(-f[2],max(0.05,math.hypot(f[0],f[1]))),-0.65,0.65)
        if self.phase in ("SCAN","UNIT_VERIFY"):
            self.sweep+=dt; pan_t+=0.35*math.sin(self.sweep*5.0)
        rate=1-min(1,4*dt)
        self.q[2]=self.q[2]*rate+pan_t*(1-rate)
        self.q[3]=self.q[3]*rate+tilt_t*(1-rate)
        if self.seg is None and self.phase in ("SCAN","WAIT_PART","LOCALIZE","PLAN","SWAP","COMPLETE","UNIT_VERIFY"):
            br=0.015*math.sin(self.t*1.1)
            self.q[1]=self.q[1]*rate+(0.10+br)*(1-rate)
            self.q[0]=self.q[0]*rate
        # segment motion
        if self.seg is not None:
            s=self.seg; hold=False
            if self.cart["active"]:
                pts=self._sample_pts()
                cb=np.array([[0.33,self.cart["y"]-0.14,0.0,0.57,self.cart["y"]+0.14,1.18]])
                clr=float(aabb_clearance(pts,cb)[0])
                margin=float(self.P("margin",self.sc["margin"]))
                if clr<margin and self.P("avoid",True):
                    hold=True; self.hold=True
                    if not self.hold_logged:
                        self.hold_logged=True; self.m["waits"]+=1
                        self._log("WARN","SAFETY",f"Transit HOLD · AGV clearance {clr*1000:.0f} mm < margin {margin*1000:.0f} mm — replan pending")
                elif clr<=0 and not self.P("avoid",True):
                    self._collision("AGV-03")
            if not hold:
                if self.hold:
                    self.hold=False; self.hold_logged=False
                    self._log("OK","SAFETY","Corridor clear — motion resumed")
                s["t"]+=dt
                u=clamp(s["t"]/s["dur"],0,1)
                self.q=s["q0"]+(s["q1"]-s["q0"])*smooth(u)
                if s["tag"] in ("INSERT","RS_INSERT") and self.ctx and not self.ctx["searched"]:
                    bias_mm=nrm(self.ctx["bias"])*1000
                    if u>0.55 and bias_mm>4.0:
                        self.ctx["searched"]=True; self.m["recov"]+=1
                        self._log("WARN","INSERT",f"Force spike — spiral search {bias_mm:.1f} mm → tactile re-center")
                        self.ctx["bias"]*=0.15
                        self.ctx["seat_pose"]=(np.eye(3),self.slot_world(self.ctx["key"])+self.ctx["bias"])
                        self._qto(s["tag"],dur_scale=1.2)
                if u>=1.0:
                    self.seg=None; self._next()
        else:
            if self.timer is not None:
                if self.phase_t>=self.timer: self.timer=None; self._next()
            elif self.phase=="WAIT_PART":
                self._next()
        if self.phase in ("TQ_A_SPIN","TQ_B_SPIN"):
            self.q[10]+=8.0*dt
        # velocities + FK
        self.qvel=(self.q-self.qprev)/dt
        self.qprev=self.q.copy()
        self.fk=fk(self.q)
        for p in self.parts.values():
            if p["state"]=="GRASPED":
                p["R"]=self.fk["R"]["Rp"]@Rx(math.pi); p["pos"]=self.fk["R"]["grip_pt"]
            elif p["state"]=="FALLEN":
                u=clamp(p["fall_t"]/0.45,0,1)
                p["pos"]=p["pos"]*(1-u)+v(BELT_X,PICK_Y,BELT_TOP+p["d"]["h"]/2)*u
        self._forces(dt)
        self._safety()
        act=np.abs(self.qvel)
        self.temps+=(act*2.2-(self.temps-34)*0.02)*dt
        self.temps=np.clip(self.temps,33,72)
        power=90+float(np.sum(act[:18]))*14
        self.m["wh"]+=power*dt/3600
        self.det_timer+=dt
        if self.det_timer>=0.4: self.det_timer=0; self._refresh_dets()
        for name,typ,rate,dirn in TOPICS: self.bus[name]+=rate*dt
        self.pay_timer+=dt
        if self.pay_timer>=0.2: self.pay_timer=0; self._payloads(power)
        if self.step_i%6==0:
            self.force_hist.append((self.t,self.force_req,self.force_meas))
            self.clear_hist.append((self.t,self.min_clear*1000))
            self.energy_hist.append((self.t,power))
            for buf in (self.force_hist,self.clear_hist,self.energy_hist):
                if len(buf)>460: buf.pop(0)
        if self.step_i%4==0:
            self.trail.append(self.fk["R"]["palm"].copy())
            if len(self.trail)>110: self.trail.pop(0)

    def _sample_pts(self):
        f=self.fk
        return np.array([f["head"],f["chest"],f["R"]["E"],f["R"]["W"],f["R"]["palm"],
                         f["R"]["ft1"],f["R"]["ft2"],f["L"]["E"],f["L"]["W"],f["L"]["palm"]])

    def _collision(self, what):
        self.m["coll"]+=1; self.estop=True; self.estop_hist.append(self.t)
        self._log("ERR","SAFETY",f"COLLISION with {what} — EMERGENCY STOP engaged · reset required")

    def _safety(self):
        pts=self._sample_pts()
        names=list(OBSTACLES); boxes=[OBSTACLES[k] for k in names]
        excl=set(); ph=self.phase
        if ph in ("APPROACH","DESCEND","GRASP","LIFT","D_FALL"): excl.add("CONVEYOR")
        if ph in ("PREINSERT","INSERT","RELEASE","RETRACT") or ph.startswith("RS_") or ph.startswith("OR_") or ph.startswith("TQ_"):
            excl.update(["TABLE","HOUSING"])
        if self.ctx and self.ctx["defn"]["src"]=="bin" and ph in ("APPROACH","DESCEND","GRASP","LIFT"): excl.add("BIN")
        if self.ctx and self.ctx["defn"]["src"]=="rack": excl.add("RACK")
        if self.cart["active"]:
            names.append("AGV"); boxes.append([0.33,self.cart["y"]-0.14,0.0,0.57,self.cart["y"]+0.14,1.18])
        clr=aabb_clearance(pts,np.array(boxes))
        margin=float(self.P("margin",self.sc["margin"]))
        mn=999.0; near=False
        for nm,c in zip(names,clr):
            self.box_min[nm]=min(self.box_min.get(nm,999.0),float(c))
            if nm in excl: continue
            mn=min(mn,float(c))
            if c<=0: self._collision(nm); return
            if c<margin: near=True
        self.min_clear=mn if mn<999 else 0.999
        if near and not self.near_flag:
            self.near_flag=True; self.m["near"]+=1
        if not near: self.near_flag=False
        r=np.linalg.norm(self.fk["R"]["palm"][:2])
        if r>1.06 or self.fk["R"]["palm"][2]<0.02:
            self.m["env"]+=1
            self._log("ERR","SAFETY","Workspace envelope violation — target clamped")

    def _forces(self, dt):
        c=self.ctx
        carrying = c is not None and c["part"]["state"]=="GRASPED"
        req=c["req"] if carrying else 0.0
        if self.phase in ("INSERT","RS_INSERT","OR_INSERT") and self.seg:
            u=clamp(self.seg["t"]/self.seg["dur"],0,1)
            bias_mm=nrm(c["bias"])*1000 if c else 0
            req=2.0+u*(6.0+bias_mm*2.2)
        self.force_req=req
        flimit=float(self.P("flimit",self.sc["flimit"]))
        meas=req*(1+0.05*math.sin(self.t*6))+float(self.rng.normal(0,0.06))
        if self.slip_on:
            self.slip_t+=dt
            meas=req*(0.55+0.45*abs(math.sin(self.t*9)))+float(self.rng.normal(0,0.3))
            if 0.5<self.slip_t<=0.5+dt:
                self._log("WARN","TACTILE","SLIP RISK — taxel σF rising · grip command +30%")
            if self.slip_t>1.4:
                if flimit>=req*1.3:
                    self.slip_on=False
                    self._log("OK","TACTILE","Grip re-tensioned — load stable")
                elif self.slip_t>1.6 and self.phase in ("TRANSIT","LIFT","PREINSERT"):
                    self.slip_on=False; self._enter("D_FALL"); return
        self.force_meas=max(0.0,meas)
        self.m["peak"]=max(self.m["peak"],self.force_meas)
        if self.phase in ("INSERT","RS_INSERT","OR_INSERT") and self.force_meas>flimit:
            self.m["recov"]+=1
            self._log("ERR","INSERT",f"Overforce {self.force_meas:.1f} N > {flimit:.1f} N — abort & reseat")
            self._enter("OR_LIFT"); return
        tac=np.abs(self.rng.normal(0,0.05,16))
        if carrying or self.phase in ("INSERT","RS_INSERT","OR_INSERT"):
            load=self.force_meas/8
            tac[8:16]=np.abs(load+self.rng.normal(0,load*0.12+0.05,8))
        if self.phase in ("PREINSERT","INSERT","RELEASE") or self.phase.startswith("RS_"):
            tac[0:4]=np.abs(1.2+self.rng.normal(0,0.15,4))
        self.tactile=np.clip(tac,0,flimit*1.2)

    def _payloads(self,power):
        q=self.q
        self.payloads["/atlas/joint_states"]=dict(header=dict(stamp=round(self.t,3),frame_id="atlas_base"),
            name=JOINT_NAMES,position=[round(float(x),4) for x in q],
            velocity=[round(float(x),3) for x in self.qvel],effort=[round(float(x),2) for x in self.temps-34])
        self.payloads["/atlas/cmd_joint"]=dict(mode="POSITION",
            target=[round(float(x),4) for x in (self.seg["q1"] if self.seg else q)],
            velocity_scale=float(self.P("vscale",1.0)))
        self.payloads["/atlas/rgbd/image_raw"]=dict(height=96,width=128,encoding="rgb8",step=384,
            header=dict(stamp=round(self.t,3),frame_id="head_rgbd_optical"),data="<binary 36864 B · live in viewport>")
        self.payloads["/atlas/rgbd/depth"]=dict(height=96,width=128,encoding="16UC1",units="mm",
            header=dict(stamp=round(self.t,3),frame_id="head_rgbd_optical"),data="<binary 24576 B>")
        self.payloads["/atlas/detections"]=dict(detections=[dict(id=d["key"],class_id=d["label"],
            pose=dict(position=[round(float(x),4) for x in d["est"]],rpy_deg=[round(float(x),2) for x in d["rpy"]]),
            confidence=round(d["conf"],3)) for d in self.det])
        self.payloads["/atlas/tactile"]=dict(right_finger1=[round(float(x),2) for x in self.tactile[8:12]],
            right_finger2=[round(float(x),2) for x in self.tactile[12:16]],
            left_finger1=[round(float(x),2) for x in self.tactile[0:4]],
            left_finger2=[round(float(x),2) for x in self.tactile[4:8]],
            peak_N=round(float(self.tactile.max()),2))
        self.payloads["/atlas/task_status"]=dict(unit=self.unit,phase=self.phase,
            part=self.ctx["key"] if self.ctx else None,seats=len(self.housing["seats"]),
            queue=PART_SEQ[self.part_i:])
        self.payloads["/atlas/safety"]=dict(estop=self.estop,min_clearance_mm=round(self.min_clear*1000,1),
            margin_mm=round(float(self.P("margin",0.06))*1000,1),near_misses=self.m["near"],
            collisions=self.m["coll"],envelope_violations=self.m["env"])
        self.payloads["/tf"]=dict(transforms=["world→atlas_base","atlas_base→torso","torso→head_rgbd",
            "torso→r_shoulder","r_wrist→r_gripper","world→fixture_01","world→conveyor_a"])
        self.payloads["/atlas/metrics"]=dict(**{k:round(float(x),3) if isinstance(x,float) else x for k,x in self.m.items()},
            power_W=round(power,1),sim_t=round(self.t,2))

# ------------------------------------------------------------ html builders -
def chip(led,label,val=""):
    return f'<span class="chip"><span class="led {led}"></span>{label}{" <b>"+val+"</b>" if val else ""}</span>'

def metric_cards(eng):
    m=eng.m; cyc=[r["cycle"] for r in eng.unit_rows]
    avg=f"{np.mean(cyc):.1f}s" if cyc else "—"
    gr=f"{100*m['grasp_ok']/m['grasp_att']:.0f}%" if m["grasp_att"] else "—"
    ins=f"{100*m['ins_ok']/m['ins_att']:.0f}%" if m["ins_att"] else "—"
    clr=f"{eng.min_clear*1000:.0f}mm" if eng.min_clear<9 else "—"
    cards=[("UNITS VERIFIED",str(m["units_ok"]),f"rejected {m['units_rej']}",GREEN),
           ("AVG CYCLE",avg,f"last {cyc[-1]:.1f}s" if cyc else "first unit running",CYAN),
           ("GRASP SUCCESS",gr,f"{m['grasp_ok']}/{m['grasp_att']} attempts",AMBER),
           ("INSERT SUCCESS",ins,f"{m['ins_ok']}/{m['ins_att']} attempts",BLUE),
           ("RECOVERIES",str(m["recov"]),f"drops {m['drops']} · waits {m['waits']}",MAG),
           ("MIN CLEARANCE",clr,f"near-miss {m['near']} · collisions {m['coll']}",LIME)]
    h='<div class="cards">'
    for k,vv,s,c in cards:
        h+=f'<div class="card"><div class="k">{k}</div><div class="v" style="color:{c}">{vv}</div><div class="s">{s}</div></div>'
    return h+"</div>"

def joint_grid(eng):
    h='<div class="jgrid">'
    for j in range(20):
        lo,hi=JLIMITS[j]; q=eng.q[j]
        grip=j>=18
        val=f"{q*1000:.0f}<small> mm</small>" if grip else f"{math.degrees(q):.1f}<small>°</small>"
        pct=clamp((q-lo)/(hi-lo),0,1)*100
        tgt=eng.seg["q1"][j] if eng.seg else q
        tpct=clamp((tgt-lo)/(hi-lo),0,1)*100
        temp=eng.temps[j]; tc=GREEN if temp<50 else (AMBER if temp<62 else RED)
        led="a" if (pct>88 or pct<12) else "g"
        meta=f"{eng.force_meas:.1f} N" if grip else f"{abs(math.sin(q))*3.2+abs(eng.qvel[j])*1.1:.1f} Nm"
        h+=(f'<div class="jcard"><div class="jn"><span>{JOINT_NAMES[j]}</span><span class="led {led}" style="width:6px;height:6px"></span></div>'
            f'<div class="jv">{val}</div>'
            f'<div class="jbar"><div class="jfill" style="width:{pct:.0f}%"></div><div class="jtgt" style="left:{tpct:.0f}%"></div></div>'
            f'<div class="jmeta"><span>{meta}</span><span style="color:{tc}">{temp:.0f}°C</span></div></div>')
    return h+"</div>"

def log_html(eng,n=40):
    h='<div class="log">'
    for e in reversed(eng.events[-n:]):
        h+=(f'<div class="logrow"><span class="logt">[{fmt_t(e["t"])}]</span>'
            f'<span class="sev {e["sev"]}">{e["sev"]}</span>'
            f'<span class="logt">{e["topic"]}</span><span class="logm">{e["msg"]}</span></div>')
    return h+"</div>"

def det_table(eng):
    gate=float(eng.P("conf",eng.sc["conf"]))
    h='<table class="tbl"><tr><th>COMPONENT</th><th>X·Y·Z mm</th><th>RPY °</th><th>CONF</th></tr>'
    for d in eng.det[:5]:
        lock=d["conf"]>=gate
        tag=f'<span class="tag" style="background:#0E2A1E;color:{GREEN}">LOCK</span>' if lock else f'<span class="tag" style="background:#2E2208;color:{AMBER}">LOW</span>'
        p=d["est"]*1000; r=d["rpy"]
        h+=(f'<tr><td style="color:{d["color"]}">{d["label"]}</td>'
            f'<td>{p[0]:.0f}·{p[1]:.0f}·{p[2]:.0f}</td><td>{r[0]:.1f}·{r[1]:.1f}·{r[2]:.1f}</td>'
            f'<td>{d["conf"]:.2f} {tag}</td></tr>')
    if not eng.det: h+='<tr><td colspan="4" style="color:#5A6B85">scanning…</td></tr>'
    return h+"</table>"

def checklist_html(eng):
    h=""
    for i,k in enumerate(PART_SEQ):
        p=eng.parts.get(k); s=p["state"] if p else "QUEUED"
        if s=="INSERTED": ic,col="✓",GREEN
        elif s=="GRASPED": ic,col="◐",AMBER
        elif s=="DEFERRED": ic,col="✕",RED
        elif i==eng.part_i: ic,col="▶",CYAN
        else: ic,col="○",DIM
        seat=eng.housing["seat_err"].get(k)
        extra=f' · Δ{seat*1000:.1f}mm' if seat is not None else ""
        h+=f'<div class="check"><span class="ic" style="color:{col}">{ic}</span><span style="flex:1">{i+1:02d} · {PART_DEFS[k]["label"]}{extra}</span><span class="tag" style="background:#141A2C;color:{col}">{s}</span></div>'
    if eng.sc["torque"]:
        stt="DONE" if eng.torque_done else ("ACTIVE" if eng.phase.startswith("TQ_") else "QUEUED")
        col=GREEN if eng.torque_done else (AMBER if stt=="ACTIVE" else DIM)
        h+=f'<div class="check"><span class="ic" style="color:{col}">⚙</span><span style="flex:1">06 · Torque fastening (driver)</span><span class="tag" style="background:#141A2C;color:{col}">{stt}</span></div>'
    return h

PIPE_STEPS=["PERCEIVE","LOCALIZE","PLAN","REACH","GRASP","TRANSFER","INSERT","VERIFY"]
def pipe_html(eng):
    kind=eng.tl[-1]["kind"] if eng.tl else "PERCEIVE"
    mapping={"PERCEIVE":0,"REACH":3,"GRASP":4,"TRANSFER":5,"INSERT":6,"RECOVER":6,"TORQUE":6,"VERIFY":7,"SWAP":7}
    cur=mapping.get(kind,0)
    if eng.phase=="LOCALIZE": cur=1
    if eng.phase=="PLAN": cur=2
    h='<div class="pipe">'
    for i,s in enumerate(PIPE_STEPS):
        cls="pstep on" if i==cur else ("pstep done" if i<cur else "pstep")
        h+=f'<span class="{cls}">{s}</span>'
        if i<len(PIPE_STEPS)-1: h+='<span class="parr">▸</span>'
    return h+"</div>"

# ------------------------------------------------------------- 3D scene -----
def line_acc(): return dict(x=[],y=[],z=[])
def seg(acc,pts):
    for p in pts: acc["x"].append(float(p[0])); acc["y"].append(float(p[1])); acc["z"].append(float(p[2]))
    acc["x"].append(None); acc["y"].append(None); acc["z"].append(None)
def circle(acc,c,r,R=None,n=26):
    R=np.eye(3) if R is None else R
    pts=[c+R@v(r*math.cos(a),r*math.sin(a),0) for a in np.linspace(0,2*math.pi,n)]
    seg(acc,pts)
def ltrace(acc,color,width,dash=None,name="",opacity=1.0):
    return go.Scatter3d(x=acc["x"],y=acc["y"],z=acc["z"],mode="lines",
        line=dict(color=color,width=width,dash=dash),name=name,opacity=opacity,hoverinfo="skip")
def mesh_acc(): return dict(x=[],y=[],z=[],i=[],j=[],k=[],c=[])
def add_box(acc,c,size,color,R=None):
    pts=box_pts(c,size,R); o=len(acc["x"])
    for p in pts: acc["x"].append(p[0]); acc["y"].append(p[1]); acc["z"].append(p[2])
    for a,b,cc,d in FACES:
        acc["i"]+=[o+a,o+a]; acc["j"]+=[o+b,o+cc]; acc["k"]+=[o+cc,o+d]
        acc["c"]+=[color,color]
def mtrace(acc,opacity=1.0,name=""):
    return go.Mesh3d(x=acc["x"],y=acc["y"],z=acc["z"],i=acc["i"],j=acc["j"],k=acc["k"],
        facecolor=acc["c"],flatshading=True,opacity=opacity,name=name,hoverinfo="skip",
        lighting=dict(ambient=0.55,diffuse=0.85,specular=0.5,roughness=0.55,fresnel=0.15),
        lightposition=dict(x=120,y=-80,z=90))

def part_traces(p):
    d=p["d"]; R=p["R"]; t=p["pos"]; out=[]
    acc=line_acc()
    if p["key"]=="bearing":
        circle(acc,t,d["w"]/2,R); circle(acc,t,d["w"]/4,R)
        out.append(ltrace(acc,d["color"],9))
    elif p["key"]=="gear":
        circle(acc,t,d["w"]/2,R); circle(acc,t,0.016,R)
        for a in np.linspace(0,2*math.pi,12,endpoint=False):
            seg(acc,[t+R@v(0.05*math.cos(a),0.05*math.sin(a),0),
                     t+R@v(0.058*math.cos(a),0.058*math.sin(a),0)])
        out.append(ltrace(acc,d["color"],6))
    elif p["key"]=="cover":
        m=mesh_acc(); add_box(m,t,(d["w"],0.07,d["h"]),d["color"],R); out.append(mtrace(m))
    elif p["key"].startswith("bolt"):
        seg(acc,[t+R@v(0,0,-d["h"]/2),t+R@v(0,0,d["h"]/2)])
        circle(acc,t+R@v(0,0,d["h"]/2),0.011,R)
        out.append(ltrace(acc,d["color"],7))
    elif p["key"]=="driver":
        m=mesh_acc(); add_box(m,t,(0.036,0.036,0.06),d["color"],R); out.append(mtrace(m))
        seg(acc,[t+R@v(0,0,-0.03),t+R@v(0,0,-0.11)])
        out.append(ltrace(acc,STEEL,6))
    return out

def static_traces(eng,quality):
    key=(quality,eng.P("env",True),eng.P("labels",True),eng.P("boxes",False))
    if eng._static is not None and eng._static_key==key: return eng._static
    tr=[]
    g=line_acc(); n=21 if quality=="High" else 11
    for x in np.linspace(-1.2,1.4,n): seg(g,[v(x,-1.9,0),v(x,1.9,0)])
    for y in np.linspace(-1.9,1.9,n): seg(g,[v(-1.2,y,0),v(1.4,y,0)])
    tr.append(ltrace(g,'#141E33',1))
    floor=mesh_acc(); add_box(floor,v(0.1,0,-0.02),(2.7,3.9,0.03),'#0C1120')
    tr.append(mtrace(floor))
    m=mesh_acc()
    add_box(m,v(0.46,0,0.36),(0.34,3.4,0.68),'#131B2C')
    add_box(m,v(0.46,0,0.71),(0.30,3.4,0.025),'#1A2438')
    for y in (-1.5,-0.5,0.5,1.5):
        add_box(m,v(0.36,y,0.17),(0.04,0.04,0.34),'#1E2A3E')
        add_box(m,v(0.56,y,0.17),(0.04,0.04,0.34),'#1E2A3E')
    tr.append(mtrace(m))
    rail=line_acc()
    seg(rail,[v(0.31,-1.7,0.73),v(0.31,1.7,0.73)]); seg(rail,[v(0.61,-1.7,0.73),v(0.61,1.7,0.73)])
    tr.append(ltrace(rail,AMBER,2,opacity=0.55))
    m=mesh_acc()
    add_box(m,v(0.44,-0.42,0.39),(0.32,0.32,0.78),'#131B2C')
    add_box(m,v(0.44,-0.42,0.775),(0.34,0.34,0.02),'#1E2A3E')
    add_box(m,v(0.30,-0.68,0.40),(0.16,0.16,0.79),'#111A2C')
    add_box(m,v(0.30,-0.68,0.795),(0.17,0.17,0.015),'#27374F')
    add_box(m,v(0.14,-0.58,0.55),(0.05,0.05,1.10),'#131B2C')
    add_box(m,v(0.14,-0.58,1.10),(0.16,0.10,0.02),'#1E2A3E')
    tr.append(mtrace(m))
    if eng.P("env",True):
        e=line_acc()
        circle(e,v(0,0,0.02),1.05); circle(e,v(0,0,1.9),1.05)
        for a in np.linspace(0,2*math.pi,8,endpoint=False):
            seg(e,[v(1.05*math.cos(a),1.05*math.sin(a),0.02),v(1.05*math.cos(a),1.05*math.sin(a),1.9)])
        tr.append(ltrace(e,AMBER,1.5,dash="dash",opacity=0.4))
    if eng.P("boxes",False):
        b=line_acc(); margin=float(eng.P("margin",0.06))
        for nm,(x0,y0,z0,x1,y1,z1) in OBSTACLES.items():
            x0-=margin;y0-=margin;z1+=margin;x1+=margin;y1+=margin
            pts=box_pts(v((x0+x1)/2,(y0+y1)/2,(z0+z1)/2),(x1-x0,y1-y0,z1-z0))
            for a,bb,cc,d in FACES: seg(b,[pts[a],pts[bb],pts[cc],pts[d],pts[a]])
        tr.append(ltrace(b,RED,1,dash="dot",opacity=0.5))
    if eng.P("labels",True):
        tr.append(go.Scatter3d(x=[0.46,0.44,0.30,0.14,0],y=[1.55,-0.42,-0.68,-0.58,-1.05],
            z=[0.95,1.12,0.98,1.28,0.06],mode="text",
            text=["CONVEYOR A","FIXTURE 01","PARTS BIN","TOOL RACK","SAFETY ZONE R1.05"],
            textfont=dict(family="Chakra Petch",size=10,color="#5A6B85"),hoverinfo="skip"))
    eng._static=tr; eng._static_key=key
    return tr

CAM_PRESETS={"Overview":dict(eye=dict(x=1.7,y=-1.7,z=1.05),center=dict(x=0.1,y=-0.1,z=-0.15)),
 "Operator":dict(eye=dict(x=2.3,y=-0.5,z=0.5),center=dict(x=0,y=0,z=-0.1)),
 "Fixture":dict(eye=dict(x=1.2,y=-2.0,z=0.7),center=dict(x=0.1,y=-0.25,z=-0.2)),
 "Top":dict(eye=dict(x=0.02,y=-0.02,z=2.6),center=dict(x=0,y=0,z=0)),
 "Head Cam":None}

def scene_fig(eng):
    quality=eng.P("quality","High")
    tr=list(static_traces(eng,quality))
    f=eng.fk; t=eng.t
    ch=line_acc()
    for k in range(12):
        y=-1.65+((k*0.28+eng.belt_phase)%3.3)
        seg(ch,[v(0.38,y-0.05,0.727),v(0.46,y,0.727),v(0.54,y-0.05,0.727)])
    tr.append(ltrace(ch,'#2A3A58',3))
    hy=eng.housing["y"]
    hm=mesh_acc(); add_box(hm,v(FIX_X,hy,0.84),(0.30,0.24,0.12),'#232F47')
    tr.append(mtrace(hm))
    sl=line_acc(); sld=line_acc()
    for k in PART_SEQ:
        d=PART_DEFS[k]; c=v(FIX_X+d["slot"][0],hy+d["slot"][1],HOUSE_TOP+0.002)
        r=0.014 if k.startswith("bolt") else max(0.02,d["w"]/2*0.8)
        if k in eng.housing["seats"]:
            err=eng.housing["seat_err"].get(k,0)*1000
            circle(sld if err<=eng.sc["tol"] else sl,c,r)
        else: circle(sl,c,r)
    tr.append(ltrace(sl,AMBER,2,dash="dot",opacity=0.8))
    tr.append(ltrace(sld,GREEN,3))
    for p in eng.parts.values():
        if p["state"]=="DEFERRED": continue
        tr+=part_traces(p)
    if eng.cart["active"]:
        cm=mesh_acc(); add_box(cm,v(0.45,eng.cart["y"],0.59),(0.24,0.28,1.18),'#4A2430')
        tr.append(mtrace(cm))
        hz=line_acc()
        for zz in np.linspace(0.15,1.1,5):
            seg(hz,[v(0.33,eng.cart["y"]-0.145,zz),v(0.57,eng.cart["y"]-0.145,zz+0.08)])
        tr.append(ltrace(hz,AMBER,4))
        tr.append(go.Scatter3d(x=[0.45],y=[eng.cart["y"]],z=[1.32],mode="text",text=["AGV-03"],
            textfont=dict(family="Chakra Petch",size=11,color=RED),hoverinfo="skip"))
    bm=mesh_acc()
    add_box(bm,f["B"]+v(0,0,-0.03),(0.26,0.30,0.16),'#1A2438',f["Rt"])
    add_box(bm,f["chest"]+f["Rt"]@v(0,0,-0.02),(0.30,0.34,0.34),'#232F47',f["Rt"])
    add_box(bm,f["head"],(0.16,0.20,0.18),'#1E2A3E',f["Rh"])
    tr.append(mtrace(bm))
    lg=line_acc(); sway=0.012*math.sin(t*0.6)
    for sgn in (-1,1):
        hip=v(0.0,sgn*0.11,0.96); knee=v(0.03+sway,sgn*0.12,0.54)
        ankle=v(-0.02,sgn*0.125,0.10); toe=v(0.15,sgn*0.125,0.035); heel=v(-0.07,sgn*0.125,0.035)
        seg(lg,[hip,knee,ankle]); seg(lg,[heel,ankle,toe])
    tr.append(ltrace(lg,'#3A4A68',10))
    sk=line_acc()
    for side in ("R","L"):
        a=f[side]; seg(sk,[a["S"],a["E"],a["W"],a["palm"]])
    seg(sk,[f["B"],f["chest"],f["neck"],f["head"]])
    tr.append(ltrace(sk,'#8B96AB',11))
    fg=line_acc()
    for side in ("R","L"):
        a=f[side]; seg(fg,[a["fb1"],a["ft1"]]); seg(fg,[a["fb2"],a["ft2"]])
    tr.append(ltrace(fg,AMBER,5))
    jp=[f["R"]["S"],f["R"]["E"],f["R"]["W"],f["L"]["S"],f["L"]["E"],f["L"]["W"],f["neck"]]
    tr.append(go.Scatter3d(x=[p[0] for p in jp],y=[p[1] for p in jp],z=[p[2] for p in jp],
        mode="markers",marker=dict(size=5,color=AMBER if eng.seg else STEEL,
        line=dict(color='#0A0E16',width=1)),hoverinfo="skip"))
    vi=line_acc(); seg(vi,[f["head"]+f["Rh"]@v(0.085,-0.06,0.02),f["head"]+f["Rh"]@v(0.085,0.06,0.02)])
    tr.append(ltrace(vi,CYAN,6))
    led_col=RED if eng.estop else (AMBER if eng.hold else GREEN)
    cp=f["chest"]+f["Rt"]@v(0.16,0,0.05)
    tr.append(go.Scatter3d(x=[cp[0]],y=[cp[1]],z=[cp[2]],mode="markers",
        marker=dict(size=6,color=led_col),hoverinfo="skip"))
    tp=[]; ts=[]
    for side in ("R","L"):
        for ft in ("ft1","ft2"):
            tp.append(f[side][ft]); ts.append(4+float(eng.tactile.max())*0.5)
    tr.append(go.Scatter3d(x=[p[0] for p in tp],y=[p[1] for p in tp],z=[p[2] for p in tp],
        mode="markers",marker=dict(size=ts,color=MAG,opacity=0.85),hoverinfo="skip"))
    if eng.P("trail",True) and len(eng.trail)>2:
        trl=eng.trail if quality=="High" else eng.trail[-45:]
        tr.append(go.Scatter3d(x=[p[0] for p in trl],y=[p[1] for p in trl],z=[p[2] for p in trl],
            mode="lines",line=dict(color=CYAN,width=3),opacity=0.45,hoverinfo="skip"))
    if eng.P("frus",True):
        eye=f["head"]+f["Rh"]@v(0.10,0,0.03)
        fw=unit(eng.focus-eye); rr=unit(np.cross(fw,v(0,0,1))); uu=np.cross(rr,fw)
        fc=eye+fw*min(1.2,nrm(eng.focus-eye))
        fr=line_acc()
        for sx,sy in ((-1,-1),(1,-1),(1,1),(-1,1)):
            seg(fr,[eye,fc+rr*(0.30*sx)+uu*(0.22*sy)])
        tr.append(ltrace(fr,CYAN,1.5,opacity=0.55))
        tr.append(go.Scatter3d(x=[eng.focus[0]],y=[eng.focus[1]],z=[eng.focus[2]],mode="markers",
            marker=dict(size=4,color=CYAN,symbol="diamond"),hoverinfo="skip"))
    if eng.P("ghost",True) and eng.ctx:
        gp=eng.ctx["seat_pose"][1] if eng.phase in ("PREINSERT","INSERT","RELEASE","TRANSIT") and eng.ctx["seat_pose"] is not None else eng.ctx["pick_pose"][1]
        gh=line_acc()
        for ax in (v(0.07,0,0),v(0,0.07,0),v(0,0,0.07)): seg(gh,[gp,gp+ax])
        tr.append(ltrace(gh,RED,3))
        gc=line_acc(); circle(gc,gp,0.05)
        tr.append(ltrace(gc,MAG,2,dash="dash",opacity=0.8))
    preset=eng.P("cam","Overview")
    cam=CAM_PRESETS.get(preset)
    uirev=f"{preset}-{eng.view_rev}"
    if preset=="Head Cam":
        fw=f["Rh"]@v(1,0,0)
        cam=dict(eye=dict(x=float(fw[0]*2.2),y=float(fw[1]*2.2),z=float(fw[2]*2.2+0.35)),
                 center=dict(x=0.15,y=-0.1,z=-0.2))
        uirev=f"hc-{eng.step_i}"
    fig=go.Figure(data=tr)
    fig.update_layout(height=560,margin=dict(l=0,r=0,t=0,b=0),showlegend=False,
        uirevision=uirev,
        scene=dict(xaxis=dict(range=[-1.2,1.4],title=""),yaxis=dict(range=[-1.9,1.9],title=""),
            zaxis=dict(range=[0,2.0],title=""),aspectmode="manual",aspectratio=dict(x=1.3,y=1.9,z=1.0),
            camera=cam,dragmode="orbit",bgcolor="#0A0F1A"))
    return fig

# ------------------------------------------------------- synthetic RGB-D ----
def render_rgbd(eng):
    quality=eng.P("quality","High")
    W,H=(128,96) if quality=="High" else (96,72)
    f=eng.fk
    eye=f["head"]+f["Rh"]@v(0.10,0,0.03)
    fw=unit(eng.focus-eye)
    if abs(fw[2])>0.98: fw=unit(fw+v(0.01,0,0))
    rr=unit(np.cross(fw,v(0,0,1))); uu=np.cross(rr,fw)
    fx=0.95*W; cx=W/2; cy=H/2
    zb=np.full((H,W),np.inf)
    cb=np.zeros((H,W,3))
    for yy in range(H):
        cb[yy,:,:]=np.array([10,14,26])*(1-yy/H)+np.array([5,7,13])*(yy/H)
    light=unit(v(0.5,-0.6,0.8))
    rng=np.random.default_rng(eng.step_i+7)
    def proj(Pt):
        d=Pt-eye; z=float(d@fw)
        if z<0.06: return None
        return (cx+fx*float(d@rr)/z, cy-fx*float(d@uu)/z, z)
    def tri(p0,p1,p2,col):
        xs=[p0[0],p1[0],p2[0]]; ys=[p0[1],p1[1],p2[1]]
        x0=max(0,int(min(xs))); x1=min(W-1,int(max(xs))+1)
        y0=max(0,int(min(ys))); y1=min(H-1,int(max(ys))+1)
        if x1<=x0 or y1<=y0: return
        gx,gy=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        d=(p1[1]-p2[1])*(p0[0]-p2[0])+(p2[0]-p1[0])*(p0[1]-p2[1])
        if abs(d)<1e-9: return
        w0=((p1[1]-p2[1])*(gx-p2[0])+(p2[0]-p1[0])*(gy-p2[1]))/d
        w1=((p2[1]-p0[1])*(gx-p2[0])+(p0[0]-p2[0])*(gy-p2[1]))/d
        w2=1-w0-w1
        mask=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)
        z=w0*p0[2]+w1*p1[2]+w2*p2[2]
        sub=zb[y0:y1+1,x0:x1+1]
        upd=mask&(z<sub)
        sub[upd]=z[upd]
        cb[y0:y1+1,x0:x1+1][upd]=col
    def paint_box(c,size,R,hexcol):
        col=np.array([int(hexcol[i:i+2],16) for i in (1,3,5)],dtype=float)
        pts=box_pts(c,size,R)
        pr=[proj(p) for p in pts]
        for (a,b,cc,d),nloc in zip(FACES,FACE_N):
            n=(R@nloc) if R is not None else nloc
            fcen=(pts[a]+pts[b]+pts[cc]+pts[d])/4
            if float(n@(fcen-eye))>=0: continue
            if any(pr[i] is None for i in (a,b,cc,d)): continue
            shade=0.40+0.60*max(0.0,float(n@light))
            colS=np.clip(col*shade,0,255)
            tri(pr[a],pr[b],pr[cc],colS); tri(pr[a],pr[cc],pr[d],colS)
    paint_box(v(0.46,0,0.36),(0.34,3.4,0.70),None,'#1A2438')
    paint_box(v(0.44,-0.42,0.39),(0.32,0.32,0.78),None,'#1E2A3E')
    paint_box(v(FIX_X,eng.housing["y"],0.84),(0.30,0.24,0.12),None,'#3A4A68')
    paint_box(v(0.30,-0.68,0.40),(0.16,0.16,0.79),None,'#16203A')
    if eng.cart["active"]:
        paint_box(v(0.45,eng.cart["y"],0.59),(0.24,0.28,1.18),None,'#7A3040')
    for p in eng.parts.values():
        if p["state"]=="DEFERRED": continue
        d=p["d"]; size=(d["w"],d["w"] if p["key"]!="cover" else 0.07,d["h"])
        paint_box(p["pos"],size,p["R"],d["color"])
    valid=np.isfinite(zb)
    depth=np.where(valid,zb,0.0)
    sigma=eng.noise_eff()/1000
    depth[valid]+=rng.normal(0,sigma*0.6,int(valid.sum()))
    drop=rng.random((H,W))<0.02
    depth[drop]=0
    rgb=cb.copy()
    rgb+=rng.normal(0,4,(H,W,3))
    rgb[::2]*=0.88
    rgb[drop]*=0.3
    rgb=np.clip(rgb,0,255).astype(np.uint8)
    depth=np.clip(depth*1000,0,2600)
    dets=[]; gate=float(eng.P("conf",eng.sc["conf"]))
    for d in eng.det:
        p=eng.parts.get(d["key"])
        if p is None: continue
        dd=p["d"]; pts=box_pts(d["est"],(dd["w"],dd["w"],dd["h"]),p["R"])
        pr=[proj(pp) for pp in pts]; pr=[q for q in pr if q is not None]
        if len(pr)<4: continue
        xs=[q[0] for q in pr]; ys=[q[1] for q in pr]
        x0,y0,x1,y1=max(0,min(xs)),max(0,min(ys)),min(W-1,max(xs)),min(H-1,max(ys))
        if x1-x0<3 or y1-y0<3: continue
        dets.append(dict(x0=x0,y0=y0,x1=x1,y1=y1,label=f'{d["key"]} {d["conf"]:.2f}',
                         color=d["color"] if d["conf"]>=gate else AMBER))
    return rgb,depth,dets,W,H

def rgb_fig(eng):
    rgb,depth,dets,W,H=render_rgbd(eng)
    fig=go.Figure(go.Image(z=rgb))
    shapes=[]
    for d in dets:
        shapes.append(dict(type="rect",x0=d["x0"],y0=d["y0"],x1=d["x1"],y1=d["y1"],
            line=dict(color=d["color"],width=1.4)))
    for cx,cy,dx,dy in ((3,3,1,1),(W-3,3,-1,1),(3,H-3,1,-1),(W-3,H-3,-1,-1)):
        shapes.append(dict(type="line",x0=cx,y0=cy,x1=cx+8*dx,y1=cy,line=dict(color=CYAN,width=1.5)))
        shapes.append(dict(type="line",x0=cx,y0=cy,x1=cx,y1=cy+8*dy,line=dict(color=CYAN,width=1.5)))
    shapes.append(dict(type="line",x0=W/2-5,y0=H/2,x1=W/2+5,y1=H/2,line=dict(color=CYAN,width=1)))
    shapes.append(dict(type="line",x0=W/2,y0=H/2-5,x1=W/2,y1=H/2+5,line=dict(color=CYAN,width=1)))
    if eng.phase in ("SCAN","UNIT_VERIFY"):
        sx=(0.5+0.5*math.sin(eng.sweep*5))*W
        shapes.append(dict(type="line",x0=sx,y0=0,x1=sx,y1=H,line=dict(color=AMBER,width=1.5)))
    fig.update_layout(height=205,margin=dict(l=0,r=0,t=0,b=0),shapes=shapes,
        xaxis=dict(visible=False,range=[0,W]),yaxis=dict(visible=False,range=[H,0]),
        annotations=[dict(x=4,y=6,xref="x",yref="y",text=f"HEAD-CAM · RGB8 {W}×{H}",showarrow=False,
            font=dict(family="IBM Plex Mono",size=9,color=CYAN),xanchor="left",yanchor="top"),
            dict(x=W-4,y=H-4,xref="x",yref="y",text=f"t={fmt_t(eng.t)}",showarrow=False,
            font=dict(family="IBM Plex Mono",size=9,color="#7C8AA5"),xanchor="right",yanchor="bottom")])
    return fig,depth,W,H

def depth_fig(depth,W,H):
    fig=go.Figure(go.Heatmap(z=depth,showscale=False,
        colorscale=[[0,'#0A0F1A'],[0.18,'#12305C'],[0.42,'#0E7C8C'],[0.66,'#2FE08D'],[0.85,'#FFB020'],[1,'#FFF3C4']],
        zmin=0,zmax=2400,hovertemplate="%{z:.0f} mm<extra></extra>"))
    fig.update_layout(height=205,margin=dict(l=0,r=0,t=0,b=0),
        xaxis=dict(visible=False),yaxis=dict(visible=False,autorange="reversed"),
        annotations=[dict(x=4,y=6,xref="x",yref="y",text="DEPTH · 16UC1 · mm",showarrow=False,
            font=dict(family="IBM Plex Mono",size=9,color=AMBER),xanchor="left",yanchor="top")])
    return fig

# ----------------------------------------------------------------- charts ---
KIND_COL=dict(PERCEIVE=BLUE,REACH=CYAN,GRASP=AMBER,TRANSFER=STEEL,INSERT=GREEN,RECOVER=MAG,TORQUE=LIME,VERIFY=GREEN,SWAP=STEEL)
def gantt_fig(eng):
    fig=go.Figure()
    rows=eng.tl if eng.tl else [dict(label="UNIT 001",kind="PERCEIVE",t0=0,t1=eng.t)]
    for s in rows:
        t1=s["t1"] if s["t1"] is not None else eng.t
        fig.add_trace(go.Bar(y=[s["label"]],x=[max(0.05,t1-s["t0"])],base=[s["t0"]],orientation="h",
            marker=dict(color=KIND_COL.get(s["kind"],STEEL),line=dict(color='#0A0E16',width=1)),
            name=s["kind"],hovertemplate=f"{s['label']} · {s['kind']}<br>%{{base:.1f}}s → %{{x:.1f}}s<extra></extra>",
            showlegend=False))
    fig.update_layout(barmode="stack",height=max(230,min(430,26*len(set(s['label'] for s in rows))+120)),
        margin=dict(l=10,r=10,t=26,b=10),xaxis=dict(title="sim time · s"),
        yaxis=dict(autorange="reversed",tickfont=dict(size=9,family="IBM Plex Mono")),
        title=dict(text=f"UNIT {eng.unit:03d} · EXECUTION TIMELINE",font=dict(size=11,family="Chakra Petch",color=SUB)))
    return fig

def force_fig(eng,big=False):
    fig=go.Figure()
    if eng.force_hist:
        ts=[r[0] for r in eng.force_hist]; rq=[r[1] for r in eng.force_hist]; ms=[r[2] for r in eng.force_hist]
        fig.add_trace(go.Scatter(x=ts,y=ms,name="measured",line=dict(color=MAG,width=2),
            fill="tozeroy",fillcolor="rgba(255,61,166,0.08)"))
        fig.add_trace(go.Scatter(x=ts,y=rq,name="required",line=dict(color=CYAN,width=1.5,dash="dash")))
    lim=float(eng.P("flimit",eng.sc["flimit"]))
    fig.add_hline(y=lim,line=dict(color=RED,width=1.5,dash="dot"),
        annotation_text=f"limit {lim:.0f} N",annotation_font=dict(size=9,color=RED))
    fig.update_layout(height=250 if big else 185,margin=dict(l=10,r=10,t=26,b=10),
        title=dict(text="GRIP / INSERTION FORCE · N",font=dict(size=11,family="Chakra Petch",color=SUB)),
        legend=dict(orientation="h",y=1.12),yaxis=dict(rangemode="tozero"))
    return fig

def clear_fig(eng):
    fig=go.Figure()
    if eng.clear_hist:
        ts=[r[0] for r in eng.clear_hist]; cs=[min(r[1],400) for r in eng.clear_hist]
        fig.add_trace(go.Scatter(x=ts,y=cs,name="min clearance",line=dict(color=AMBER,width=2),
            fill="tozeroy",fillcolor="rgba(255,176,32,0.07)"))
    margin=float(eng.P("margin",0.06))*1000
    fig.add_hline(y=margin,line=dict(color=MAG,width=1.5,dash="dot"),
        annotation_text=f"margin {margin:.0f} mm",annotation_font=dict(size=9,color=MAG))
    fig.update_layout(height=210,margin=dict(l=10,r=10,t=26,b=10),
        title=dict(text="COLLISION CLEARANCE · mm",font=dict(size=11,family="Chakra Petch",color=SUB)),
        yaxis=dict(rangemode="tozero"))
    return fig

def tactile_fig(eng):
    z=eng.tactile.reshape(4,4)
    fig=go.Figure(go.Heatmap(z=z,showscale=False,zmin=0,zmax=max(4,float(eng.P("flimit",18))),
        colorscale=[[0,'#160B1E'],[0.4,'#7A1E5C'],[0.75,'#FF3DA6'],[1,'#FFD1E8']],
        texttemplate="%{z:.1f}",textfont=dict(size=9,family="IBM Plex Mono"),
        hovertemplate="%{y} · taxel %{x}<br>%{z:.2f} N<extra></extra>",xgap=3,ygap=3))
    fig.update_layout(height=200,margin=dict(l=10,r=10,t=26,b=10),
        title=dict(text="TACTILE ARRAYS · N",font=dict(size=11,family="Chakra Petch",color=SUB)),
        xaxis=dict(tickvals=[0,1,2,3],ticktext=["T1","T2","T3","T4"],side="bottom"),
        yaxis=dict(tickvals=[0,1,2,3],ticktext=["L·F1","L·F2","R·F1","R·F2"],autorange="reversed",
            tickfont=dict(size=9,family="IBM Plex Mono")))
    return fig

def cycle_fig(eng):
    fig=go.Figure()
    if eng.unit_rows:
        u=[f"U{r['unit']:03d}" for r in eng.unit_rows]; c=[r["cycle"] for r in eng.unit_rows]
        cols=[GREEN if r["result"]=="PASS" else RED for r in eng.unit_rows]
        fig.add_trace(go.Bar(x=u,y=c,marker=dict(color=cols,line=dict(color='#0A0E16',width=1)),
            text=[f"{x:.1f}s" for x in c],textposition="outside",textfont=dict(size=9,color=SUB)))
    fig.add_hline(y=60,line=dict(color=STEEL,width=1,dash="dot"),annotation_text="target 60s",
        annotation_font=dict(size=9,color=STEEL))
    fig.update_layout(height=230,margin=dict(l=10,r=10,t=26,b=10),
        title=dict(text="CYCLE TIME PER UNIT · s",font=dict(size=11,family="Chakra Petch",color=SUB)),
        yaxis=dict(rangemode="tozero"))
    return fig

def outcomes_fig(eng):
    m=eng.m
    labels=["Grasp OK","Insert OK","Recoveries","Drops","Near-miss","Collisions"]
    vals=[m["grasp_ok"],m["ins_ok"],m["recov"],m["drops"],m["near"],m["coll"]]
    fig=go.Figure(go.Pie(labels=labels,values=[max(x,0.001) for x in vals],hole=0.62,
        marker=dict(colors=[AMBER,GREEN,MAG,RED,LIME,'#FF8A95'],line=dict(color='#0A0E16',width=2)),
        textinfo="label+value",textfont=dict(size=10,family="IBM Plex Mono"),
        hovertemplate="%{label}: %{value}<extra></extra>"))
    fig.update_layout(height=230,margin=dict(l=10,r=10,t=26,b=10),showlegend=False,
        title=dict(text="MANIPULATION OUTCOMES",font=dict(size=11,family="Chakra Petch",color=SUB)),
        annotations=[dict(text=f"{m['units_ok']}<br>units",showarrow=False,
            font=dict(size=16,family="Chakra Petch",color=GREEN))])
    return fig

def energy_fig(eng):
    fig=go.Figure()
    if eng.energy_hist:
        ts=[r[0] for r in eng.energy_hist]; ps=[r[1] for r in eng.energy_hist]
        fig.add_trace(go.Scatter(x=ts,y=ps,name="power",line=dict(color=BLUE,width=2),
            fill="tozeroy",fillcolor="rgba(77,124,254,0.10)"))
    fig.update_layout(height=190,margin=dict(l=10,r=10,t=26,b=10),
        title=dict(text=f"CELL POWER · W  (Σ {eng.m['wh']:.1f} Wh)",font=dict(size=11,family="Chakra Petch",color=SUB)),
        yaxis=dict(rangemode="tozero"))
    return fig

def collision_table(eng):
    h='<table class="tbl"><tr><th>OBSTACLE</th><th>CLEARANCE</th><th>SESSION MIN</th><th>STATUS</th></tr>'
    pts=eng._sample_pts()
    names=list(OBSTACLES); boxes=[OBSTACLES[k] for k in names]
    if eng.cart["active"]:
        names.append("AGV"); boxes.append([0.33,eng.cart["y"]-0.14,0,0.57,eng.cart["y"]+0.14,1.18])
    clr=aabb_clearance(pts,np.array(boxes))
    margin=float(eng.P("margin",0.06))
    for nm,c in zip(names,clr):
        c=float(c); mm=eng.box_min.get(nm,999)
        if c<=0: tag=f'<span class="tag" style="background:#33101A;color:{RED}">CONTACT</span>'
        elif c<margin: tag=f'<span class="tag" style="background:#2E2208;color:{AMBER}">NEAR</span>'
        else: tag=f'<span class="tag" style="background:#0E2A1E;color:{GREEN}">CLEAR</span>'
        mms=f"{mm*1000:.0f} mm" if mm<9 else "—"
        h+=f'<tr><td>{nm}</td><td>{c*1000:.0f} mm</td><td>{mms}</td><td>{tag}</td></tr>'
    if not eng.cart["active"]:
        mm=eng.box_min.get("AGV",999); mms=f"{mm*1000:.0f} mm" if mm<9 else "—"
        h+=f'<tr><td style="color:{DIM}">AGV-03</td><td style="color:{DIM}">off-route</td><td>{mms}</td><td><span class="tag" style="background:#141A2C;color:{DIM}">IDLE</span></td></tr>'
    self_clr=nrm(eng.fk["R"]["W"]-eng.fk["chest"])
    h+=f'<tr><td>SELF R·W↔TORSO</td><td>{self_clr*1000:.0f} mm</td><td>—</td><td><span class="tag" style="background:#0E2A1E;color:{GREEN}">OK</span></td></tr>'
    return h+"</table>"

def safety_chips(eng):
    m=eng.m
    h='<div class="chips">'
    h+=chip("r" if eng.estop else "g","E-STOP","ACTIVE" if eng.estop else "READY")
    h+=chip("g" if m["env"]==0 else "r","ENVELOPE",f"{m['env']} viol")
    h+=chip("g" if m["clamps"]<8 else "a","JOINT LIMITS",f"{m['clamps']} clamps")
    h+=chip("g" if m["peak"]<=float(eng.P("flimit",18)) else "a","FORCE PEAK",f"{m['peak']:.1f} N")
    h+=chip("c","IK ERR",f"{eng.ik_err*1000:.2f} mm")
    return h+"</div>"

# ------------------------------------------------------------ ROS 2 page ----
NODE_MAP=dict(perception=["SCAN","LOCALIZE","WAIT_PART"],planner=["PLAN"],
    motion=["APPROACH","DESCEND","LIFT","TRANSIT","PREINSERT","RETRACT"],
    grasp=["GRASP","INSERT","RELEASE"])
def node_graph(eng):
    ph=eng.phase
    def on(node):
        if node in ("safety","bridge"): return True
        lst=NODE_MAP.get(node,[])
        manip=any(ph.startswith(p) for p in ("RS_","OR_","TQ_","D_"))
        return ph in lst or (manip and node in ("motion","grasp"))
    src=[("HEAD RGB-D","15 Hz"),("JOINT ENCODERS","60 Hz"),("TACTILE ARRAYS","100 Hz"),("BELT PLC","10 Hz")]
    core=[("atlas_perception_node","perception"),("atlas_planner_node","planner"),
          ("atlas_motion_node","motion"),("atlas_grasp_node","grasp"),
          ("atlas_safety_node","safety"),("atlas_bridge_node","bridge")]
    out=[("SIM ACTUATORS","60 Hz"),("/atlas/cmd_joint","rclpy"),("TASK TIMELINE","10 Hz"),("CELL METRICS","1 Hz")]
    h='<div class="flow"><div class="fcol"><div class="fcol-h">SENSORS</div>'
    for n,r in src: h+=f'<div class="node"><span>{n}</span><small>{r}</small></div>'
    h+='</div><div class="farrow">⟶</div><div class="fcol"><div class="fcol-h">ROS 2 NODES (EMULATED BUS)</div>'
    for n,k in core:
        cls="node on" if on(k) else "node"
        led="a" if on(k) else "c"
        h+=f'<div class="{cls}"><span>{n}</span><span class="led {led}" style="width:6px;height:6px"></span></div>'
    h+='</div><div class="farrow">⟶</div><div class="fcol"><div class="fcol-h">ACTUATION / TELEMETRY</div>'
    for n,r in out: h+=f'<div class="node"><span>{n}</span><small>{r}</small></div>'
    return h+"</div></div>"

def topic_table(eng):
    h='<table class="tbl"><tr><th>TOPIC</th><th>TYPE</th><th>Hz</th><th>MSGS</th><th>DIR</th></tr>'
    live=eng.running and not eng.estop
    for name,typ,rate,dirn in TOPICS:
        cnt=int(eng.bus[name]); dc=GREEN if dirn=="PUB" else AMBER
        h+=f'<tr><td style="color:{CYAN}">{name}</td><td style="color:{SUB}">{typ}</td><td>{rate if live else 0}</td><td>{cnt:,}</td><td><span class="tag" style="background:#141A2C;color:{dc}">{dirn}</span></td></tr>'
    return h+"</table>"

# --------------------------------------------------------------- exports ----
BRIDGE_PY = '''#!/usr/bin/env python3
"""AtlasForge hardware bridge (rclpy) — drop-in replacement for the emulated bus.
Publishes real /atlas/joint_states from your actuator driver and forwards
/atlas/cmd_joint to ros2_control. Schemas match the simulation exactly.
"""
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from sensor_msgs.msg import JointState
from atlas_msgs.msg import JointCommand, SafetyState

JOINTS = ["torso_yaw","torso_pitch","head_pan","head_tilt",
          "r_sho_pitch","r_sho_roll","r_sho_yaw","r_elbow","r_wri_pitch","r_wri_roll","r_wri_yaw",
          "l_sho_pitch","l_sho_roll","l_sho_yaw","l_elbow","l_wri_pitch","l_wri_roll","l_wri_yaw",
          "r_grip","l_grip"]

class AtlasBridge(Node):
    def __init__(self):
        super().__init__("atlas_bridge_node")
        qos = QoSProfile(reliability=ReliabilityPolicy.BEST_EFFORT,
                         history=HistoryPolicy.KEEP_LAST, depth=5)
        self.pub = self.create_publisher(JointState, "/atlas/joint_states", qos)
        self.safety = self.create_publisher(SafetyState, "/atlas/safety", 10)
        self.create_subscription(JointCommand, "/atlas/cmd_joint", self.on_cmd, 10)
        self.hw = None  # attach your ros2_control / vendor SDK handle here
        self.create_timer(1.0/60.0, self.tick)
        self.get_logger().info("AtlasForge bridge up @60 Hz — hardware mode")

    def read_hardware(self):
        # TODO: replace with real encoder / F-T reads from your driver
        return [0.0]*20, [0.0]*20, [0.0]*20

    def tick(self):
        pos, vel, eff = self.read_hardware()
        m = JointState()
        m.header.stamp = self.get_clock().now().to_msg()
        m.name = JOINTS; m.position = pos; m.velocity = vel; m.effort = eff
        self.pub.publish(m)

    def on_cmd(self, msg):
        if self.hw is not None:
            self.hw.write_positions(msg.target, msg.velocity_scale)

def main():
    rclpy.init(); rclpy.spin(AtlasBridge()); rclpy.shutdown()

if __name__ == "__main__":
    main()
'''
DRIVER_CPP = '''// AtlasForge actuator driver skeleton (ros2_control hardware_interface).
// Implements the same 20-joint contract used by the simulation core.
#include "hardware_interface/system_interface.hpp"
#include "hardware_interface/types/hardware_interface_return_values.hpp"
#include "rclcpp/rclcpp.hpp"

namespace atlasforge {
class AtlasActuatorSystem : public hardware_interface::SystemInterface {
public:
  static constexpr size_t N = 20;  // torso(2) head(2) arms(14) grippers(2)
  hardware_interface::CallbackReturn on_init(const hardware_interface::HardwareInfo& info) override {
    if (SystemInterface::on_init(info) != hardware_interface::CallbackReturn::SUCCESS)
      return hardware_interface::CallbackReturn::ERROR;
    pos_.fill(0.0); vel_.fill(0.0); eff_.fill(0.0); cmd_.fill(0.0);
    return hardware_interface::CallbackReturn::SUCCESS;
  }
  std::vector<hardware_interface::StateInterface> export_state_interfaces() override {
    std::vector<hardware_interface::StateInterface> si;
    for (size_t j = 0; j < N; ++j) {
      si.emplace_back(info_.joints[j].name, "position", &pos_[j]);
      si.emplace_back(info_.joints[j].name, "velocity", &vel_[j]);
      si.emplace_back(info_.joints[j].name, "effort",   &eff_[j]);
    }
    return si;
  }
  std::vector<hardware_interface::CommandInterface> export_command_interfaces() override {
    std::vector<hardware_interface::CommandInterface> ci;
    for (size_t j = 0; j < N; ++j)
      ci.emplace_back(info_.joints[j].name, "position", &cmd_[j]);
    return ci;
  }
  hardware_interface::return_type read(const rclcpp::Time&, const rclcpp::Duration&) override {
    // TODO: bus read (EtherCAT / CAN) -> pos_, vel_, eff_
    return hardware_interface::return_type::OK;
  }
  hardware_interface::return_type write(const rclcpp::Time&, const rclcpp::Duration&) override {
    // TODO: cmd_ -> drive targets; enforce joint limits & velocity caps in firmware
    return hardware_interface::return_type::OK;
  }
private:
  std::array<double, N> pos_{}, vel_{}, eff_{}, cmd_{};
};
}  // namespace atlasforge
'''
SAFETY_YAML = """# AtlasForge safety configuration — mirrors the live cell parameters
safety:
  workspace_envelope: {shape: cylinder, radius_m: 1.05, z_min_m: 0.02, z_max_m: 1.95}
  collision_margin_m: 0.06
  avoidance: {dynamic_obstacles: hold_and_replan, static_obstacles: corridor_raise}
  gripper: {force_limit_n: 18.0, slip_sigma_threshold_n: 1.2, mu: 0.35, safety_factor: 2.2}
  insertion: {compliance: spiral_search, capture_radius_mm: 4.0, overforce_action: abort_reseat}
  verification: {pose_tol_mm: 3.0, reseat_budget: 2, reject_on_budget_exhausted: true}
  estop: {topic: /atlas/safety, latching: true, reset: manual_only}
joint_limits_file: atlas_urdf_limits.yaml
"""
MUJOCO_SNIPPET = '''# MuJoCo / Isaac adapter contract.
# The Engine exposes exactly this interface, so the NumPy core can be swapped
# for a physics backend without touching the dashboard or the ROS 2 layer.
class PhysicsAdapter:
    def reset(self, seed: int, scenario: dict): ...
    def step(self, dt: float, q_cmd): ...          # advance physics one tick
    def read_state(self):                          # -> dict
        return {"q": ..., "qvel": ..., "contacts": ..., "tactile": ...}
    def set_estop(self, active: bool): ...

# MuJoCo: load MJCF humanoid + cell, map q_cmd to position actuators,
#         read qpos/qvel + sensordata (touch sites) in read_state().
# Isaac Sim: drive ArticulationView joint targets, read contact reports,
#            stream RGB-D from the head Camera prim into /atlas/rgbd/*.
'''

def scenario_json(eng):
    return json.dumps(dict(scenario=eng.sc_name,seed=eng.seed,
        params=dict(noise_mm=eng.P("noise",eng.sc["noise"]),conf_gate=eng.P("conf",eng.sc["conf"]),
            margin_m=eng.P("margin",eng.sc["margin"]),force_limit_n=eng.P("flimit",eng.sc["flimit"]),
            speed=eng.P("speed",1.25),vscale=eng.P("vscale",1.0),avoidance=eng.P("avoid",True)),
        fault_schedule=eng.sc["faults"],part_sequence=PART_SEQ,torque_step=eng.sc["torque"],
        layout=dict(belt_x=BELT_X,belt_top=BELT_TOP,pick_y=PICK_Y,fixture=[FIX_X,FIX_Y]),
        digest=eng.digest.hexdigest()[:12]),indent=2)

def report_json(eng):
    return json.dumps(dict(scenario=eng.sc_name,seed=eng.seed,sim_t=round(eng.t,2),
        metrics=eng.m,units=eng.unit_rows,
        events=[dict(t=round(e["t"],2),sev=e["sev"],topic=e["topic"],msg=e["msg"]) for e in eng.events],
        digest=eng.digest.hexdigest()[:12]),indent=2)

# ------------------------------------------------------------- validation ---
def run_headless(sc_name, seed, max_steps=4200):
    sc=SCENARIOS[sc_name]
    override=dict(noise=sc["noise"],conf=sc["conf"],margin=sc["margin"],
                  flimit=sc["flimit"],vscale=sc["vscale"],avoid=True,speed=1.25)
    e=Engine(sc_name,seed,override=override)
    dt=1/30
    for _ in range(max_steps):
        e.step(dt)
        if e.estop: break
        if len(e.unit_rows)>=1 and e.phase=="SWAP" and e.phase_t>0.5: break
    return e

def run_suite():
    results=[]; digests={}
    prog=st.progress(0.0); status=st.empty()
    runs=[("S1 · Gearbox Standard",None),("S2 · Precision / High Noise",None),
          ("S3 · Torque + Recovery Drill",None),("S1 · Gearbox Standard","determinism re-run")]
    for i,(sc,tag) in enumerate(runs):
        status.markdown(f'<div class="note">⚙ Running <b>{sc}</b> {tag or ""} — headless @30 Hz, fixed seed…</div>',unsafe_allow_html=True)
        e=run_headless(sc,SCENARIOS[sc]["seed"])
        dg=e.digest.hexdigest()[:12]
        def add(check,val,bound,ok):
            results.append(dict(scenario=SCENARIOS[sc]["id"]+("·rep" if tag else ""),check=check,
                value=val,bound=bound,status="PASS" if ok else "FAIL"))
        if tag is None:
            add("Unit completed",len(e.unit_rows),"≥1",len(e.unit_rows)>=1)
            add("Collisions",e.m["coll"],"0",e.m["coll"]==0)
            add("Envelope violations",e.m["env"],"0",e.m["env"]==0)
            add("Peak force (N)",round(e.m["peak"],1),f"≤{SCENARIOS[sc]['flimit']+0.6:.1f}",e.m["peak"]<=SCENARIOS[sc]["flimit"]+0.6)
            add("IK round-trip (mm)",round(e.ik_err*1000,3),"<2.0",e.ik_err<0.002)
            add("Reach shortfall (mm)",round(e.reach_short*1000,2),"<5.0",e.reach_short<0.005)
            cyc=e.unit_rows[0]["cycle"] if e.unit_rows else 999
            bound={"S1":75,"S2":85,"S3":125}[SCENARIOS[sc]["id"]]
            add("Cycle time (s)",round(cyc,1),f"<{bound}",cyc<bound)
            if SCENARIOS[sc]["id"]=="S3":
                add("Recovery events",e.m["recov"],"≥2",e.m["recov"]>=2)
                add("AGV hold events",e.m["waits"],"≥1",e.m["waits"]>=1)
            digests[SCENARIOS[sc]["id"]]=dg
        else:
            same=dg==digests.get("S1")
            add("Determinism digest match",dg,digests.get("S1","?"),same)
        prog.progress((i+1)/len(runs))
    status.empty(); prog.empty()
    return results,digests

# ============================================================== FRAGMENT ====
def get_engine():
    if "eng" not in st.session_state:
        sc="S1 · Gearbox Standard"
        e=Engine(sc,SCENARIOS[sc]["seed"])
        for _ in range(4200):
            e.step(DT)
            if e.estop: break
        e.last_wall=time.monotonic()
        st.session_state["eng"]=e
    return st.session_state["eng"]

def advance(eng):
    now=time.monotonic()
    el=min(now-eng.last_wall,1.2); eng.last_wall=now
    if eng.running and not eng.estop:
        eng.acc+=el*float(st.session_state.get("speed",1.25))
        n=min(int(eng.acc/DT),240); eng.acc-=n*DT
        for _ in range(n):
            eng.step(DT)
            if eng.estop: break

LOGO='<svg class="af-logo" viewBox="0 0 40 40"><polygon points="20,2 36,11 36,29 20,38 4,29 4,11" fill="none" stroke="#FFB020" stroke-width="2.4"/><path d="M12 27 L18 18 L24 22 L29 12" fill="none" stroke="#29D8FF" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/><circle cx="29" cy="12" r="2.6" fill="#FF3DA6"/><circle cx="12" cy="27" r="2.2" fill="#FFB020"/></svg>'

def render_fragment_body():
    eng=get_engine()
    advance(eng)
    hc=st.columns([5.2,1.05,1.05,1.25],gap="small")
    with hc[0]:
        st.markdown(f'<div class="af-head">{LOGO}<div><div class="af-title">ATLAS<b>FORGE</b></div><div class="af-sub">HUMANOID ASSEMBLY OS · CELL AF-07 · AUTOMOTIVE DRIVETRAIN</div></div></div>',unsafe_allow_html=True)
    with hc[1]:
        with kcontainer("runbtn"):
            if st.button("⏸ HOLD" if eng.running else "▶ RESUME",key="btn_run"):
                eng.running=not eng.running
                eng._log("INFO","CELL","Operator HOLD — all axes frozen" if not eng.running else "Operator RESUME — cycle continues")
                rerun_local()
    with hc[2]:
        if st.button("⟲ RESET",key="btn_reset"):
            e2=Engine(eng.sc_name,eng.seed); e2.view_rev=eng.view_rev+1
            st.session_state["eng"]=e2
            st.toast("Cell reset · scenario reseeded · deterministic replay from t=0")
            rerun_local()
    with hc[3]:
        with kcontainer("estop"):
            if st.button("⛔ E-STOP",key="btn_estop"):
                if not eng.estop:
                    eng.estop=True; eng.estop_hist.append(eng.t)
                    eng._log("ERR","SAFETY","Manual EMERGENCY STOP — latched · reset required")
                rerun_local()
    st.markdown('<div class="af-rule"></div>',unsafe_allow_html=True)
    if eng.estop:
        st.markdown('<div class="estop-banner">⛔ EMERGENCY STOP LATCHED — ALL ACTUATORS DISABLED · PRESS ⟲ RESET TO RE-ARM THE CELL</div>',unsafe_allow_html=True)
    m=eng.m; total_bus=int(sum(eng.bus.values()))
    chips='<div class="chips">'
    chips+=chip("r" if eng.estop else ("a" if not eng.running else "g"),
                "SIM","E-STOP" if eng.estop else ("HOLD" if not eng.running else "LIVE"))
    chips+=chip("c","T",fmt_t(eng.t))
    chips+=chip("c","SPEED",f"×{eng.P('speed',1.25):.2f}")
    chips+=chip("c","ROS 2 BUS",f"{total_bus/1000:.1f}k msgs")
    chips+=chip("g" if m["coll"]==0 else "r","SAFETY",f"{m['coll']} coll · {m['near']} near")
    chips+=chip("a",f"UNIT {eng.unit:03d}",eng.phase)
    for f in sorted(eng.armed): chips+=chip("m","ARMED",f.upper())
    if eng.hold: chips+=chip("a","TRANSIT","HOLD · AGV")
    chips+="</div>"
    st.markdown(chips,unsafe_allow_html=True)
    nav=st.radio("nav",["LIVE CELL","MISSION","DIAGNOSTICS","ROS 2 BUS","VALIDATION","DEPLOY"],
                 horizontal=True,key="nav",label_visibility="collapsed")
    st.markdown("<div style='height:6px'></div>",unsafe_allow_html=True)

    if nav=="LIVE CELL":
        st.markdown(metric_cards(eng),unsafe_allow_html=True)
        c1,c2=st.columns([3.1,1.15],gap="medium")
        with c1:
            show(scene_fig(eng),"scene")
            st.caption("DRAG TO ORBIT · WHEEL TO ZOOM · DOUBLE-CLICK TO RE-CENTER · 60 Hz KINEMATIC CORE, SIMULATED ACTUATORS")
        with c2:
            rf,depth,W,H=rgb_fig(eng)
            show(rf,"rgbd")
            show(depth_fig(depth,W,H),"depth")
            st.markdown('<div class="panel"><h4>RGB-D <b>DETECTIONS</b> · 6-DoF</h4>'+det_table(eng)+"</div>",unsafe_allow_html=True)
        j1,j2,j3=st.columns([1.62,1.0,1.05],gap="medium")
        with j1:
            st.markdown('<div class="panel"><h4>JOINT STATE <b>· 20 DOF</b> · position ▸ target tick</h4>'+joint_grid(eng)+"</div>",unsafe_allow_html=True)
        with j2:
            show(tactile_fig(eng),"tactile")
            show(force_fig(eng),"force")
            grip_state="OVERFORCE" if eng.force_meas>float(eng.P("flimit",18)) else ("SLIP RISK" if eng.slip_on else ("LOADED" if eng.force_meas>1 else "NO CONTACT"))
            gc={"OVERFORCE":"r","SLIP RISK":"m","LOADED":"a","NO CONTACT":"c"}[grip_state]
            st.markdown('<div class="chips">'+chip(gc,"GRIP",grip_state)+chip("m","PEAK TAXEL",f"{eng.tactile.max():.1f} N")+"</div>",unsafe_allow_html=True)
        with j3:
            st.markdown('<div class="panel"><h4>COLLISION <b>MONITOR</b></h4>'+collision_table(eng)+safety_chips(eng)+"</div>",unsafe_allow_html=True)
            st.markdown('<div class="panel"><h4>EVENT <b>STREAM</b></h4>'+log_html(eng,9)+"</div>",unsafe_allow_html=True)

    elif nav=="MISSION":
        st.markdown(metric_cards(eng),unsafe_allow_html=True)
        c1,c2=st.columns([1.05,1.6],gap="medium")
        with c1:
            sc=eng.sc
            st.markdown(f'<div class="panel"><h4>SCENARIO <b>{sc["id"]}</b> · SEED {eng.seed}</h4><p style="font-size:12px;color:#9FB0C8;margin:0 0 8px 0">{sc["desc"]}</p><div class="chips">'+chip("c","VERIFY TOL",f'{sc["tol"]:.1f} mm')+chip("c","σ NOISE",f'{eng.noise_eff():.1f} mm')+chip("m","FAULTS",", ".join(sc["faults"]) or "none")+chip("a","TORQUE STEP","ON" if sc["torque"] else "OFF")+"</div></div>",unsafe_allow_html=True)
            st.markdown('<div class="panel"><h4>UNIT <b>CHECKLIST</b></h4>'+checklist_html(eng)+"</div>",unsafe_allow_html=True)
            prog=(eng.part_i+(0.5 if eng.ctx else 0))/5
            st.progress(min(1.0,prog),text=f"Unit {eng.unit:03d} · phase {eng.phase}")
            st.markdown('<div class="panel"><h4>PLANNER <b>PIPELINE</b></h4>'+pipe_html(eng)+"</div>",unsafe_allow_html=True)
        with c2:
            show(gantt_fig(eng),"gantt")
            legend='<div class="chips">'
            for k,c in KIND_COL.items(): legend+=f'<span class="chip"><span class="led" style="background:{c};box-shadow:0 0 6px {c}"></span>{k}</span>'
            st.markdown(legend+"</div>",unsafe_allow_html=True)
            st.markdown('<div class="panel"><h4>FULL <b>EVENT LOG</b> · ROS-style</h4>'+log_html(eng,80)+"</div>",unsafe_allow_html=True)
        rows=[dict(shift="prior (seeded)",unit=f"A-{i}",result=r,cycle=c,recov=rc,digest=dg)
              for i,(r,c,rc,dg) in enumerate([("PASS",41.2,0,"a3f9c2e1"),("PASS",43.8,1,"b71d04aa"),("PASS",39.6,0,"c9e22f10")],1)]
        rows+=[dict(shift="live",unit=f"{r['unit']:03d}",result=r["result"],cycle=round(r["cycle"],1),recov=r["recov"],digest=r["digest"]) for r in eng.unit_rows]
        st.markdown('<div class="panel"><h4>UNIT <b>HISTORY</b></h4></div>',unsafe_allow_html=True)
        h='<table class="tbl"><tr><th>SHIFT</th><th>UNIT</th><th>RESULT</th><th>CYCLE s</th><th>RECOVERIES</th><th>DIGEST</th></tr>'
        for r in rows:
            col=GREEN if r["result"]=="PASS" else RED
            dim=' style="color:#5A6B85"' if r["shift"].startswith("prior") else ""
            h+=f'<tr><td{dim}>{r["shift"]}</td><td>{r["unit"]}</td><td><span class="tag" style="background:#141A2C;color:{col}">{r["result"]}</span></td><td>{r["cycle"]}</td><td>{r["recov"]}</td><td style="color:{CYAN}">{r["digest"]}</td></tr>'
        st.markdown(h+"</table>",unsafe_allow_html=True)

    elif nav=="DIAGNOSTICS":
        st.markdown(metric_cards(eng),unsafe_allow_html=True)
        c1,c2=st.columns(2,gap="medium")
        with c1:
            show(force_fig(eng,big=True),"force_big")
            show(cycle_fig(eng),"cycles")
            show(energy_fig(eng),"energy")
        with c2:
            show(clear_fig(eng),"clear")
            show(outcomes_fig(eng),"outcomes")
            st.markdown('<div class="panel"><h4>COLLISION <b>MATRIX</b></h4>'+collision_table(eng)+"</div>",unsafe_allow_html=True)
        st.markdown('<div class="panel"><h4>SAFETY <b>BOUNDARIES</b> & INTERLOCKS</h4>'+safety_chips(eng)+
            f'<p style="font-size:12px;color:#9FB0C8">Workspace cylinder R=1.05 m · z ∈ [0.02, 1.95] · per-joint software limits with clamp counters · velocity caps via smoothstep profiles · gripper force envelope with slip detection · latching E-STOP (manual reset only). E-STOP history: {", ".join(fmt_t(x) for x in eng.estop_hist) or "clean session"}.</p></div>',unsafe_allow_html=True)
        st.caption("PRIOR SHIFT A (SEEDED BASELINE): 27 UNITS · 96.3% FIRST-PASS · 41.2 s AVG CYCLE — LIVE COUNTERS ABOVE ARE THIS SESSION")

    elif nav=="ROS 2 BUS":
        total=int(sum(eng.bus.values()))
        st.markdown('<div class="cards">'+
            f'<div class="card"><div class="k">BUS MODE</div><div class="v" style="color:{CYAN};font-size:19px">EMULATED</div><div class="s">rclpy-compatible schemas</div></div>'
            f'<div class="card"><div class="k">TOPICS</div><div class="v" style="color:{AMBER}">{len(TOPICS)}</div><div class="s">6 nodes · QoS best-effort</div></div>'
            f'<div class="card"><div class="k">MESSAGES</div><div class="v" style="color:{GREEN}">{total:,}</div><div class="s">since cell start</div></div>'
            f'<div class="card"><div class="k">CORE RATE</div><div class="v" style="color:{MAG}">60 Hz</div><div class="s">fixed-step determinism</div></div>'
            f'<div class="card"><div class="k">HARDWARE</div><div class="v" style="color:{BLUE};font-size:19px">READY</div><div class="s">bridge + driver exports below</div></div>'
            f'<div class="card"><div class="k">TF FRAMES</div><div class="v" style="color:{LIME}">7</div><div class="s">world → gripper chain</div></div></div>',unsafe_allow_html=True)
        st.markdown('<div class="panel"><h4>NODE <b>GRAPH</b> · live activity highlight</h4>'+node_graph(eng)+"</div>",unsafe_allow_html=True)
        c1,c2=st.columns([1.5,1],gap="medium")
        with c1:
            st.markdown('<div class="panel"><h4>TOPIC <b>REGISTRY</b></h4>'+topic_table(eng)+"</div>",unsafe_allow_html=True)
        with c2:
            sel=st.selectbox("Message inspector",list(eng.payloads.keys()) or [t[0] for t in TOPICS],key="topic_sel")
            payload=eng.payloads.get(sel,{"info":"bus warming up…"})
            st.code(json.dumps(payload,indent=2),language="json")
        st.markdown('<div class="note">The in-app bus is <b>emulated</b> for zero-dependency simulation. Message schemas mirror real ROS 2 interfaces — export the bridge and driver below to run the identical contract on hardware via <b>rclpy</b> / <b>ros2_control</b>.</div>',unsafe_allow_html=True)
        d1,d2,d3=st.columns(3,gap="small")
        d1.download_button("⬇ ros2_bridge.py (rclpy)",BRIDGE_PY,file_name="ros2_bridge.py",mime="text/x-python",key="dl_bridge")
        d2.download_button("⬇ actuator_driver.cpp",DRIVER_CPP,file_name="atlas_actuator_driver.cpp",mime="text/x-c++src",key="dl_cpp")
        d3.download_button("⬇ atlas_safety.yaml",SAFETY_YAML,file_name="atlas_safety.yaml",mime="text/yaml",key="dl_yaml")

    elif nav=="VALIDATION":
        st.markdown(f'<div class="panel"><h4>REPRODUCIBLE <b>TEST HARNESS</b></h4><p style="font-size:12.5px;color:#9FB0C8">Every scenario is a fixed seed driving a fixed-step (Δt = 1/30 s headless) engine: perception noise, fault schedules, grasp scores and recovery outcomes are consumed from one seeded RNG in a fixed order. Wall-clock timing never enters the state machine — the event-stream SHA-1 digest is identical across machines and reruns. The suite below executes real headless simulations with scenario-default parameters and asserts physical invariants.</p><div class="chips">'+chip("c","S1 SEED","7")+chip("c","S2 SEED","21")+chip("c","S3 SEED","42")+chip("a","CURRENT DIGEST",eng.digest.hexdigest()[:12])+"</div></div>",unsafe_allow_html=True)
        if st.button("▶ RUN REPRODUCIBLE TEST SUITE",type="primary",key="btn_suite"):
            with st.spinner("Executing headless scenarios…"):
                results,digests=run_suite()
            st.session_state["suite"]=(results,digests)
        if "suite" in st.session_state:
            results,digests=st.session_state["suite"]
            npass=sum(1 for r in results if r["status"]=="PASS")
            ok=npass==len(results)
            st.markdown(f'<div class="panel" style="border-color:{GREEN if ok else RED}"><h4>SUITE <b>RESULT</b></h4><div class="big" style="color:{GREEN if ok else RED}">{npass}/{len(results)} CHECKS PASS</div><div class="chips">'+"".join(chip("c",f"{k} DIGEST",vv) for k,vv in digests.items())+"</div></div>",unsafe_allow_html=True)
            h='<table class="tbl"><tr><th>SCENARIO</th><th>CHECK</th><th>VALUE</th><th>BOUND</th><th>STATUS</th></tr>'
            for r in results:
                col=GREEN if r["status"]=="PASS" else RED
                h+=f'<tr><td style="color:{CYAN}">{r["scenario"]}</td><td>{r["check"]}</td><td>{r["value"]}</td><td style="color:{SUB}">{r["bound"]}</td><td><span class="tag" style="background:#141A2C;color:{col}">{r["status"]}</span></td></tr>'
            st.markdown(h+"</table>",unsafe_allow_html=True)
            df=pd.DataFrame(results)
            st.download_button("⬇ test_report.csv",df.to_csv(index=False),file_name="atlas_test_report.csv",mime="text/csv",key="dl_suite")
        else:
            st.markdown('<div class="note">Checks per scenario: unit completion · zero collisions · zero envelope violations · peak force ≤ limit · IK round-trip &lt; 2 mm · reach shortfall &lt; 5 mm · cycle-time bound. S3 additionally asserts ≥ 2 recovery events and ≥ 1 AGV hold. A second S1 run asserts <b>digest-identical determinism</b>.</div>',unsafe_allow_html=True)

    elif nav=="DEPLOY":
        c1,c2=st.columns([1.25,1],gap="medium")
        with c1:
            st.markdown('<div class="panel"><h4>QUICK<b>START</b></h4></div>',unsafe_allow_html=True)
            st.code("python -m venv .venv\nsource .venv/bin/activate   # Windows: .venv\\Scripts\\activate\npip install -r requirements.txt\nstreamlit run app.py",language="bash")
            st.markdown('<div class="panel"><h4>SYSTEM <b>ARCHITECTURE</b></h4></div>',unsafe_allow_html=True)
            st.code("""┌────────────────── ATLASFORGE CELL AF-07 ──────────────────┐
│ RGB-D head ──▶ perception ──▶ 6-DoF pose graph            │
│ encoders ────▶ state est ───▶ task planner (FSM/BT)       │
│ tactile ─────▶ grasp ctrl ──▶ motion: corridor + joint    │
│                             profiles, avoidance           │
│ safety ──────▶ envelope / joint limits / force / E-STOP   │
└────────▲───────────────────────────────┬──────────────────┘
         │ simulated actuators (60 Hz)   │ ROS 2 bridge (export)
   NumPy kinematic/dynamics core     rclpy + ros2_control
   MuJoCo / Isaac adapter contract   hardware bring-up""",language="text")
            with st.expander("MuJoCo / Isaac Sim migration"):
                st.code(MUJOCO_SNIPPET,language="python")
                st.markdown("The dashboard, planner, safety layer and ROS 2 schemas are backend-agnostic. Implement `PhysicsAdapter` against MuJoCo (`mujoco.mj_step`, touch-site `sensordata`) or Isaac Sim (`ArticulationView` joint targets, contact reports, head Camera prim) and the entire platform carries over unchanged.")
            with st.expander("ROS 2 hardware bring-up"):
                st.code("ros2 launch atlas_bringup atlas_cell.launch.py sim:=false\nros2 topic echo /atlas/joint_states\nros2 topic hz /atlas/tactile\nros2 run atlas_bridge ros2_bridge.py",language="bash")
                st.markdown("Export `ros2_bridge.py` and `atlas_actuator_driver.cpp` from the **ROS 2 BUS** page. The bridge publishes real `sensor_msgs/JointState` at 60 Hz and forwards `/atlas/cmd_joint` into `ros2_control`; the C++ skeleton implements the matching 20-joint `SystemInterface`. For sampling-based motion planning, replace the corridor planner with MoveIt 2 behind the same waypoint contract.")
        with c2:
            st.markdown('<div class="panel"><h4>HARDWARE <b>CHECKLIST</b></h4>'+
                "".join(f'<div class="check"><span class="ic" style="color:{CYAN}">▣</span>{x}</div>' for x in [
                "20-DoF actuator chain mapped to atlas URDF limits",
                "Wrist 6-axis F/T + 16-taxel fingertip arrays calibrated",
                "Head RGB-D intrinsics published on /atlas/rgbd/camera_info",
                "Hardware E-STOP chain wired to /atlas/safety latch",
                "ros2_control controller manager @ 60 Hz, BEST_EFFORT QoS",
                "Fixture & conveyor PLC handshake (presence sensors)",
                "Force envelope validated against payload datasheets"])+"</div>",unsafe_allow_html=True)
            st.markdown('<div class="panel"><h4>SCENARIO <b>SEEDS</b></h4><table class="tbl"><tr><th>ID</th><th>SEED</th><th>FOCUS</th></tr><tr><td style="color:'+CYAN+'">S1</td><td>7</td><td>baseline · determinism reference</td></tr><tr><td style="color:'+CYAN+'">S2</td><td>21</td><td>1.6 mm tolerance · noisy perception</td></tr><tr><td style="color:'+CYAN+'">S3</td><td>42</td><td>AGV + slip + drift + torque drill</td></tr></table></div>',unsafe_allow_html=True)
            st.download_button("⬇ scenario.json (current config)",scenario_json(eng),file_name="atlasforge_scenario.json",mime="application/json",key="dl_sc")
            st.download_button("⬇ run_report.json (metrics + events)",report_json(eng),file_name="atlasforge_report.json",mime="application/json",key="dl_rep")
            st.download_button("⬇ atlas_safety.yaml",SAFETY_YAML,file_name="atlas_safety.yaml",mime="text/yaml",key="dl_yaml2")
        st.markdown('<div class="note"><b>Safety boundaries:</b> workspace cylinder R = 1.05 m · per-joint software limits · velocity-capped profiles · dynamic-obstacle hold & replan · static-obstacle corridor raise · gripper force envelope with slip detection · insertion overforce abort & reseat · verification tolerance with reseat budget and unit rejection · latching E-STOP with manual reset only.</div>',unsafe_allow_html=True)

    st.markdown(f'<div class="foot">ATLASFORGE · CELL AF-07 · SEED {eng.seed} · DIGEST {eng.digest.hexdigest()[:12]} · SIMULATED ACTUATORS · ROS 2 BRIDGE EXPORT-READY · 60 Hz FIXED-STEP CORE</div>',unsafe_allow_html=True)
    if not HAS_FRAG:
        st.info("Live auto-tick requires a recent Streamlit (st.fragment). Use the button below to advance the simulation.")
        if st.button("↻ ADVANCE / REFRESH"): st.rerun()

if HAS_FRAG:
    @st.fragment(run_every=0.2)
    def live_console():
        render_fragment_body()
else:
    def live_console():
        render_fragment_body()

# =============================================================== SIDEBAR ====
def ensure_defaults(eng):
    sc=eng.sc
    d=dict(scenario=eng.sc_name,seed=eng.seed,speed=1.25,vscale=sc["vscale"],
           noise=sc["noise"],conf=sc["conf"],margin=sc["margin"],flimit=sc["flimit"],
           avoid=True,cam="Overview",quality="High",env=True,frus=True,trail=True,
           ghost=True,boxes=False,labels=True)
    for k,vv in d.items():
        if k not in st.session_state: st.session_state[k]=vv

def sidebar():
    eng=get_engine()
    with st.sidebar:
        st.markdown(f'<div class="af-head" style="padding:0 0 4px 0">{LOGO}<div><div class="af-title" style="font-size:18px">MISSION<b>CONTROL</b></div><div class="af-sub" style="font-size:9px">OPERATOR CONSOLE</div></div></div>',unsafe_allow_html=True)
        if getattr(eng,"_pending_seed",None) is not None:
            st.session_state["seed"]=int(eng._pending_seed); eng._pending_seed=None
        if getattr(eng,"_pending_defaults",False):
            sc=SCENARIOS[st.session_state.get("scenario",eng.sc_name)]
            for k,vv in dict(noise=sc["noise"],conf=sc["conf"],margin=sc["margin"],
                             flimit=sc["flimit"],vscale=sc["vscale"],speed=1.25,
                             avoid=True,seed=sc["seed"]).items():
                st.session_state[k]=vv
            eng._pending_defaults=False
        ensure_defaults(eng)
        st.markdown('<div class="sb-h">SCENARIO</div>',unsafe_allow_html=True)
        sc_name=st.selectbox("Test scenario",list(SCENARIOS.keys()),key="scenario")
        if sc_name!=eng.sc_name:
            sc=SCENARIOS[sc_name]
            for k,vv in dict(noise=sc["noise"],conf=sc["conf"],margin=sc["margin"],
                             flimit=sc["flimit"],vscale=sc["vscale"],seed=sc["seed"]).items():
                st.session_state[k]=vv
            e2=Engine(sc_name,sc["seed"]); st.session_state["eng"]=e2; eng=e2
            st.toast(f"{sc_name} loaded · seed {sc['seed']}")
        st.caption(SCENARIOS[sc_name]["desc"])
        seed=st.number_input("Reproducibility seed",min_value=1,max_value=99999,step=1,key="seed")
        if int(seed)!=eng.seed:
            e2=Engine(eng.sc_name,int(seed)); st.session_state["eng"]=e2; eng=e2
        b1,b2=st.columns(2,gap="small")
        if b1.button("🎲 RANDOMIZE",key="btn_rand"):
            eng._pending_seed=int(np.random.default_rng().integers(1,99999)); st.rerun()
        if b2.button("⟲ DEFAULTS",key="btn_def"):
            eng._pending_defaults=True; st.rerun()
        st.markdown('<div class="sb-h">RUN CONTROL</div>',unsafe_allow_html=True)
        st.slider("Sim speed ×",0.25,3.0,step=0.05,key="speed")
        st.slider("Joint velocity scale",0.4,2.0,step=0.05,key="vscale")
        if st.button("⏭ STEP +10 s",key="btn_step"):
            if eng.estop: st.toast("E-STOP latched — reset required")
            else:
                for _ in range(600):
                    eng.step(DT)
                    if eng.estop: break
                st.toast("Advanced 10 simulated seconds")
        st.markdown('<div class="sb-h">PERCEPTION</div>',unsafe_allow_html=True)
        st.slider("RGB-D noise σ · mm",0.0,8.0,step=0.1,key="noise")
        st.slider("Confidence gate",0.30,0.95,step=0.01,key="conf")
        st.markdown('<div class="sb-h">MOTION & SAFETY</div>',unsafe_allow_html=True)
        st.slider("Collision margin · m",0.02,0.15,step=0.005,key="margin")
        st.slider("Grip force limit · N",6.0,40.0,step=0.5,key="flimit")
        st.toggle("Collision avoidance",key="avoid")
        st.markdown('<div class="sb-h">FAULT INJECTION</div>',unsafe_allow_html=True)
        with kcontainer("fault"):
            f1,f2,f3=st.columns(3,gap="small")
            if f1.button("SLIP",key="f_slip"):
                eng.armed.add("slip"); eng._log("WARN","OPERATOR","Fault armed: grip slip on next transit"); st.toast("Slip armed for next transit")
            if f2.button("AGV",key="f_agv"):
                eng.armed.add("obstacle"); eng._log("WARN","OPERATOR","Fault armed: AGV crossing on next transit"); st.toast("AGV crossing armed")
            if f3.button("DRIFT",key="f_drift"):
                eng.armed.add("drift"); eng._log("WARN","OPERATOR","Fault armed: pose drift on next localization"); st.toast("Pose drift armed")
        st.markdown('<div class="sb-h">VIEWPORT</div>',unsafe_allow_html=True)
        cam=st.selectbox("Camera preset",list(CAM_PRESETS.keys()),key="cam")
        if cam!=getattr(eng,"_last_cam","Overview"):
            eng.view_rev+=1; eng._last_cam=cam
        st.selectbox("Render quality",["High","Balanced"],key="quality")
        t1,t2=st.columns(2,gap="small")
        t1.toggle("Safety zone",key="env"); t2.toggle("Cam frustum",key="frus")
        t1.toggle("EE trail",key="trail"); t2.toggle("Ghost pose",key="ghost")
        t1.toggle("Hitboxes",key="boxes"); t2.toggle("Labels",key="labels")
        st.markdown('<div class="sb-h">EXPORT</div>',unsafe_allow_html=True)
        st.download_button("⬇ scenario.json",scenario_json(eng),file_name="atlasforge_scenario.json",
            mime="application/json",key="dl_sc_sb")
        st.caption("SIMULATED ACTUATORS · ROS 2-READY SCHEMAS · DETERMINISTIC SEEDS · ALL PARAMETERS APPLY LIVE")

# ================================================================= MAIN =====
def main():
    get_engine()
    sidebar()
    live_console()

main()