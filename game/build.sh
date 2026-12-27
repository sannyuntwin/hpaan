# The patch_v2 to patch_v6 scripts made older versions. Do not run them again: they would undo the realistic look.
PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; "$PY" -I game/pack.py "$(pwd -W)"
{ cat "Hpa-An Drive.html"; echo "<script>"; cat game/autotest2.js; cat <<'J'
window.P=(sel,type,x,y,id)=>document.querySelector(sel).dispatchEvent(new PointerEvent(type,{pointerId:id,pointerType:'touch',clientX:x,clientY:y,bubbles:true,cancelable:true}));window.draw=()=>{for(let i=0;i<40;i++)G.camera(1/60);G.render();G.mini();G.hud(.3)};
J
echo "</script>"; } > game/test_phone.html
