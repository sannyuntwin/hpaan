PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; "$PY" -I game/patch_v3.py "$(pwd -W)" && "$PY" -I game/patch_v4.py "$(pwd -W)" && "$PY" -I game/patch_v5.py "$(pwd -W)" && "$PY" -I game/patch_v6.py "$(pwd -W)" && "$PY" -I game/pack.py "$(pwd -W)"
{ cat "Hpa-An Drive.html"; echo "<script>"; cat game/autotest2.js; cat <<'J'
window.P=(sel,type,x,y,id)=>document.querySelector(sel).dispatchEvent(new PointerEvent(type,{pointerId:id,pointerType:'touch',clientX:x,clientY:y,bubbles:true,cancelable:true}));window.draw=()=>{for(let i=0;i<40;i++)G.camera(1/60);G.render();G.mini();G.hud(.3)};
J
echo "</script>"; } > game/test_phone.html
