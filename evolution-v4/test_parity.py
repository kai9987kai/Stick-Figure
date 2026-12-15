from pathlib import Path
from playwright.sync_api import sync_playwright
import json
R=Path(__file__).resolve().parent
A=R.parent/'StickFigureAlive-EvolutionStudio-v4.html'
if not A.exists(): A=R/'StickFigureAlive-EvolutionStudio-v4.html'
results=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); pages=[b.new_page(viewport={'width':1440,'height':900}) for _ in range(2)]
    for page,html in zip(pages,[(R/'baseline-v3.html').read_text(),A.read_text()]):
        page.set_content(html);page.evaluate('StickFigureStudio.setManualClock(true)');page.evaluate('document.getElementById("btnPause").click()');page.evaluate('document.getElementById("btnReset").click()')
    base=pages[0].evaluate('StickFigureStudio.getProject()')
    for terrain in ['flat','wave','steps','noise']:
        for clip in ['idle','walk','custom']:
            for advanced in [False,True]:
                proj=json.loads(json.dumps(base));proj['settings']['terrain']['mode']=terrain;proj['timeline']['clip']=clip;proj['settings']['rig']['enhanced']=advanced;proj['settings']['rig']['adaptive']=advanced;proj['settings']['beat']['on']=advanced
                if clip=='custom':proj['timeline']['keys']=pages[0].evaluate('StickFigureStudio.generate("dance",42,1,24)')
                samples=[]
                for page in pages:
                    page.evaluate('(p)=>StickFigureStudio.loadProject(p)',proj);page.evaluate('document.getElementById("btnReset").click()');page.evaluate('document.getElementById("btnPlay").click()');states=[]
                    for t in [100,200,400,600]:
                        page.evaluate('(t)=>advanceTime(t)',t);states.append(page.evaluate('JSON.parse(render_game_to_text())'))
                    samples.append(states)
                name=f'{terrain}/{clip}/enhanced={advanced}'
                assert samples[0]==samples[1],name
                results.append(name);print('PASS',name,flush=True)
    b.close()
(R/'parity-results.json').write_text(json.dumps({'scenarios':len(results),'state_snapshots':len(results)*4,'checks':results},indent=2))
