from pathlib import Path
p=Path(__file__).resolve().parent
s=(p/'baseline-v3.html').read_text()
def replace(a,b):
 global s
 assert s.count(a)==1,(a,s.count(a));s=s.replace(a,b)
replace('<title>Stick Figure Alive — Evolution Studio</title>','<title>Stick Figure Alive — Evolution Studio v4</title>')
replace('</style>','.v4-card{border-color:#376071}.v4-graph{width:100%;height:auto;background:#0a111b;border-radius:8px;margin:6px 0}.v4-card select[size]{min-height:100px}.v4-card .status{font-size:11px;min-height:55px}</style>')
replace('      <div class="card"><h2>Live diagnostics', (p/'additions.html').read_text()+'\n      <div class="card"><h2>Live diagnostics')
replace('window.StickFigureStudio=Object.freeze', (p/'additions.js').read_text()+'\nwindow.StickFigureStudio=Object.freeze')
replace('pref=W*.5+sw;','pref=W*.5+sw+v4RootOffset(t).x;')
replace('let desired=gy-72*studio.scale-bv*.35;','let desired=gy-72*studio.scale-bv*.35;') if False else None
replace('s.hips.y=damp(s.hips.y,desired,8.2,timeline.dt)','s.hips.y=damp(s.hips.y,desired+v4RootOffset(t).y,8.2,timeline.dt)')
# Root motion should own horizontal root, rather than get attenuated by foot support feedback.
replace('blend=lerp(pref,support,proc.balance*.75);','blend=v4.root.on&&!poss.on?pref:lerp(pref,support,proc.balance*.75);')
# Existing walk locks are not world-space locomotion contacts; release during choreography and sequence playback.
replace('if(!poss.on&&el.clipSel.value==="walk"&&proc.plant>0)','if(!poss.on&&!v4.root.on&&!v4.preview&&el.clipSel.value==="walk"&&proc.plant>0)')
replace('applyAt(timeline.tNorm,true)}else if','applyAt(timeline.tNorm,true);v4Capture(dt)}else if')
# Keep regular save truly compatible and avoid preview duration leaking into v3 project.
replace("function projectData(){return{format:","function projectData(){return{format:") if False else None
replace('Initialized. Evolution Studio online; original rig controls retained.','Initialized. Evolution Studio v4 online; original rig controls retained.')
replace('MOTION WORKBENCH','MOTION WORKBENCH · V4')
replace('Evolution Studio · v3','Evolution Studio · v4')
(p.parent/'StickFigureAlive-EvolutionStudio-v4.html').write_text(s)
