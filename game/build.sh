# Packs the game into "Hpa-An Drive.html" and makes game/test_phone.html, a copy with test helpers.
set -e
cd "$(dirname "$0")/.."
python -I game/pack.py .
{ cat "Hpa-An Drive.html"; echo "<script>"; cat game/autotest2.js; cat <<'J'
window.P=(sel,type,x,y,id)=>document.querySelector(sel).dispatchEvent(new PointerEvent(type,{pointerId:id,pointerType:'touch',clientX:x,clientY:y,bubbles:true,cancelable:true}));window.draw=()=>{for(let i=0;i<40;i++)G.camera(1/60);G.render();G.mini();G.hud(.3)};
J
echo "</script>"; } > game/test_phone.html
