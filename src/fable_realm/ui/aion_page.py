"""THE AION landing screen, independently previewable before routing integration."""

import streamlit as st
import streamlit.components.v1 as components


GRAPH_HTML = '''<!doctype html><html lang="en"><meta charset="utf-8">
<style>
*{box-sizing:border-box}body{margin:0;color:#d6b77e;background:#080b11;font:16px Georgia,serif}svg{display:block;width:100%;height:auto;max-height:540px;touch-action:none}line{stroke:#92774c;stroke-opacity:.55}g.node{cursor:grab;outline:none}g.node:active{cursor:grabbing}circle{fill:#101722;stroke:#8b795b;stroke-width:1.4}g.active circle{stroke:#d6b77e;stroke-width:2}g.center circle{stroke:#d6b77e;stroke-width:2}g:focus-visible circle{stroke:white;stroke-width:3}text{fill:#b8ad99;text-anchor:middle;pointer-events:none;font-size:15px}text.sub{font:12px Arial,sans-serif;fill:#9d9b98}g.active text,g.center text{fill:#e9d3a6}
</style><svg viewBox="0 0 640 540" aria-label="THE AION domain graph" role="group"></svg>
<script>
const svg=document.querySelector('svg'), ns='http://www.w3.org/2000/svg';
const data=[['NOUS','Cognitive Engine',320,270],['FABLE','Narrative',320,76],['VISION','Visual',505,165],['HARMONY','Music',505,375],['FORGE','Engineering',320,464],['DISCOVERY','Knowledge',135,375],['DESTINY','Personal',135,165]];
const make=(tag,attrs,parent=svg)=>{const e=document.createElementNS(ns,tag);for(const [k,v] of Object.entries(attrs))e.setAttribute(k,v);parent.append(e);return e};
const nodes=data.map(([name,sub,x,y],i)=>({name,sub,x,y,bx:x,by:y,i}));
const links=nodes.slice(1).map(()=>make('line',{}));
let drag=null;
const reduced=matchMedia('(prefers-reduced-motion: reduce)');
function draw(){nodes.forEach(n=>n.g.setAttribute('transform',`translate(${n.x} ${n.y})`));links.forEach((l,i)=>{for(const [k,v] of Object.entries({x1:nodes[0].x,y1:nodes[0].y,x2:nodes[i+1].x,y2:nodes[i+1].y}))l.setAttribute(k,v)})}
function clamp(n,x,y){const r=n.i===0?78:70;n.bx=Math.max(r,Math.min(640-r,x));n.by=Math.max(r,Math.min(540-r,y));n.x=n.bx;n.y=n.by;draw()}
function point(e){return new DOMPoint(e.clientX,e.clientY).matrixTransform(svg.getScreenCTM().inverse())}
nodes.forEach(n=>{n.g=make('g',{class:'node '+(n.i===0?'center':n.i===1?'active':''),tabindex:'0',role:'group','aria-label':n.name+', '+n.sub+(n.i>1?', planned':'')});make('circle',{r:n.i===0?77:67},n.g);make('text',{y:-3},n.g).textContent=n.name;make('text',{y:17,class:'sub'},n.g).textContent=n.sub;if(n.i>1)make('text',{y:34,class:'sub'},n.g).textContent='PLANNED';n.g.addEventListener('pointerdown',e=>{if(drag)return;const p=point(e);drag={n,id:e.pointerId,dx:n.x-p.x,dy:n.y-p.y};n.g.setPointerCapture(e.pointerId)});n.g.addEventListener('pointermove',e=>{if(drag?.id!==e.pointerId||drag.n!==n)return;const p=point(e);clamp(n,p.x+drag.dx,p.y+drag.dy)});for(const event of ['pointerup','pointercancel','lostpointercapture'])n.g.addEventListener(event,e=>{if(drag?.id===e.pointerId)drag=null});n.g.addEventListener('keydown',e=>{const d={ArrowLeft:[-10,0],ArrowRight:[10,0],ArrowUp:[0,-10],ArrowDown:[0,10]}[e.key];if(d){e.preventDefault();clamp(n,n.x+d[0],n.y+d[1])}})});
function frame(t){for(const n of nodes){if(drag?.n===n)continue;const a=reduced.matches?0:4;n.x=n.bx+a*Math.sin(t/1800+n.i);n.y=n.by+a*Math.cos(t/2200+n.i)}draw();requestAnimationFrame(frame)}draw();requestAnimationFrame(frame);
</script></html>'''


def render_aion(on_enter=None):
    """Return True only when the author explicitly chooses FABLE."""
    with st.container(key="aion_landing"):
        st.html('''<style>
        .st-key-aion_landing {color:#d6b77e;background:#080b11;padding:clamp(16px,2.93vw,45px);}
        .st-key-aion_landing h1 {font-family:Georgia,serif;font-weight:500;color:#e5c997;letter-spacing:.16em;font-size:clamp(26px,3vw,48px);}
        .st-key-aion_landing h2 {font-family:Georgia,serif;font-weight:400;color:#e5c997;}
        .st-key-aion_landing p {color:#bdb7aa;font-family:"Source Sans Pro",sans-serif;}
        .st-key-aion_landing button {background:#080b11;color:#d6b77e;border:1px solid #d6b77e;border-radius:7px;min-height:52px;font-weight:600;}
        </style>''')
        brand, graph = st.columns(2, vertical_alignment="center")
        with brand:
            st.title("T H E A I O N")
            st.subheader("From Consciousness to Reality.")
            st.markdown("**UNDERSTAND · TRANSLATE · REALIZE**")
            st.write("Human intention → AI collaboration → tangible result")
            enter = st.button("ENTER FABLE →", key="aion_enter_fable", on_click=on_enter)
        with graph:
            components.html(GRAPH_HTML, height=550, scrolling=False)
    return enter


def preview():
    st.set_page_config(page_title="THE AION — Preview", layout="wide")
    if render_aion():
        st.success("FABLE selected. Application routing will be connected in the next update.")


if __name__ == "__main__":
    preview()
