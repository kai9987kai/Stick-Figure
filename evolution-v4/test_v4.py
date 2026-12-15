from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json, math
R=Path(__file__).resolve().parent
A=R.parent/'StickFigureAlive-EvolutionStudio-v4.html'
if not A.exists(): A=R/'StickFigureAlive-EvolutionStudio-v4.html'
html=A.read_text(); checks=[]; errors=[]
def check(name,condition):
    assert condition,name
    checks.append(name);print('PASS',name,flush=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=b.new_page(viewport={'width':1440,'height':900},accept_downloads=True);page.on('pageerror',lambda e:errors.append(str(e)));page.set_content(html);ev=page.evaluate
    def click(id):page.locator('#'+id).evaluate('(e)=>e.click()')
    def val(id,v,evt='change'):page.locator('#'+id).evaluate('(e,a)=>{e.value=a[0];e.dispatchEvent(new Event(a[1],{bubbles:true}))}',[str(v),evt])
    def project():return ev('StickFigureEvolution.getProject()')
    def ext():return project()['evolution4']
    def state():return ev('JSON.parse(render_game_to_text())')
    def sample(t):return ev('(t)=>StickFigureEvolution.sampleSequence(t)',t)
    def load(p):ev('(p)=>StickFigureEvolution.loadProject(p)',p)
    ev('StickFigureStudio.setManualClock(true)');click('btnPause');ev('StickFigureStudio.seek(.35)')
    old_ids={x['id'] for x in BeautifulSoup((R/'baseline-v3.html').read_text(),'html.parser').select('[id]')};new_ids={x['id'] for x in BeautifulSoup(html,'html.parser').select('[id]')};check(f'All {len(old_ids)} v3 interface IDs preserved',old_ids<=new_ids)
    old=project();click('v4Store');check('Independent idle asset stored',len(ext()['bank'])==1 and len(ext()['bank'][0]['keys'])==4);val('clipSelect','walk');val('v4ClipName','Walk');click('v4Store');check('Second asset retains independent keys',len(ext()['bank'])==2 and ext()['bank'][0]['keys']!=ext()['bank'][1]['keys']);
    val('v4Bank','clip-1');click('v4Append');val('v4Bank','clip-2');click('v4Append');check('Two shots added',len(ext()['shots'])==2);check('Sequence duration accounts for overlap','1.80s' in page.locator('#v4SequenceInfo').inner_text());
    a=sample(0);z=sample(1);check('Sequence endpoints sample correct clips',a['head']==ext()['bank'][0]['keys'][0]['head'] and z['lhand']==ext()['bank'][1]['keys'][0]['lhand']);
    left=sample((.8-1e-7)/1.8);right=sample((.8+1e-7)/1.8);check('Crossfade entry continuous',max(abs(left[f][j]-right[f][j]) for f in ['head','lhand','rhand','lfoot','rfoot'] for j in [0,1])<.001)
    left=sample((1-1e-7)/1.8);right=sample((1+1e-7)/1.8);check('Crossfade exit continuous',max(abs(left[f][j]-right[f][j]) for f in ['head','lhand','rhand','lfoot','rfoot'] for j in [0,1])<.001)
    click('v4Up');check('Shot reorder',ext()['shots'][0]['id']=='clip-2');click('v4Down');check('Shot order restored',ext()['shots'][0]['id']=='clip-1');click('v4Delete');check('Referenced clip deletion blocked',len(ext()['bank'])==2)
    ev('StickFigureStudio.seek(.35)');prev=project()['timeline'];click('v4Preview');check('Preview does not modify custom keys',project()['timeline']['keys']==prev['keys']);check('Preview uses sequence duration',float(page.locator('#clipDuration').input_value())==1.8);click('btnPlay');ev('advanceTime(1000)');check('Sequence plays at expected time',abs(state()['t_norm']-1/1.8)<.002);click('v4Stop');check('Preview restores prior timeline duration and time',abs(state()['t_norm']-.35)<.002 and float(page.locator('#clipDuration').input_value())==prev['duration']);
    click('v4Bake');check('Baking produces endpoint-inclusive custom clip',len(project()['timeline']['keys'])==55 and project()['timeline']['keys'][-1]['t']==1 and project()['timeline']['mode']=='once');check('Baked endpoint agrees with composition',project()['timeline']['keys'][-1]['lhand']==sample(1)['lhand']);click('undoKey');check('Sequence baking undo restores original custom keys',project()['timeline']['keys']==prev['keys']);
    val('clipSelect','walk');val('loopMode','loop');val('v4Process','optimize');val('v4Strength',.8,'input');click('v4Analyze');report=ev('StickFigureEvolution.getAnalysis()');check('Optimization reduces discrete curvature',report['after']['curvatureRMS']<=report['before']['curvatureRMS']);check('Analysis graph has both channels',page.locator('#v4Graph polyline').count()==2);check('Analysis is reproducible',ev('StickFigureEvolution.getAnalysis()')==report);click('v4Apply');check('Motion processing creates editable keys',len(project()['timeline']['keys'])==60)
    for op in ['smooth','reverse','mirror','resample']:
        val('v4Process',op);click('v4Apply');check(op+' creates finite target channels',all(math.isfinite(x) for k in project()['timeline']['keys'] for f in ['head','lhand','rhand','lfoot','rfoot'] for x in k[f]))
    val('clipSelect','idle');ev('StickFigureStudio.seek(0)');click('v4Root');val('v4RootMode','arc');check('Root arc analytic apex',ev('StickFigureEvolution.rootOffset(.5).y')==-35);check('Root arc starts/ends grounded',ev('StickFigureEvolution.rootOffset(0).y')==0 and ev('StickFigureEvolution.rootOffset(1).y')==0);click('v4Telemetry');click('btnPlay');ev('advanceTime(1000)');rows=ev('StickFigureEvolution.getTelemetry()');check('Telemetry captures solved joints',25<=len(rows)<=31 and len(rows[0])==39);check('Telemetry numerical validity',all(math.isfinite(x) for row in rows for x in row));check('Root motion preserves bone lengths',ev('StickFigureStudio.getMetrics().boneMax')<1e-6);click('btnPause');n=len(rows);ev('advanceTime(500)');check('Telemetry does not record paused frames',len(ev('StickFigureEvolution.getTelemetry()'))==n)
    for id,suffix in [('v4TraceExport','.csv'),('v4Report','.json'),('projectSave','.json'),('v4LegacySave','.json')]:
        with page.expect_download() as d:click(id)
        f=d.value;path=Path(f.path());check(id+' downloads',path.stat().st_size>0 and f.suggested_filename.endswith(suffix));
        if id=='projectSave':check('Regular project save includes v4 assets',json.loads(path.read_text())['evolution4']==ext())
        if id=='v4LegacySave':check('Legacy project export remains v3-compatible','evolution4' not in json.loads(path.read_text()))
    saved=project();load(saved);check('Extended project roundtrip',ext()==saved['evolution4']);bad=json.loads(json.dumps(saved));bad['evolution4']['shots'][0]['id']='missing';try_bad=ev('(p)=>{try{StickFigureEvolution.loadProject(p);return false}catch{return true}}',bad);check('Malformed extension rejected transactionally',try_bad and ext()==saved['evolution4']);legacy=ev('StickFigureStudio.getProject()');load(legacy);check('Legacy v3 project loads with default v4 settings',not ext()['bank'] and not ext()['root']['on']);
    click('v4TraceClear');check('Telemetry clears',not ev('StickFigureEvolution.getTelemetry()'));load(saved);page.locator('#v4Graph').evaluate('(e)=>e.closest("details").open=true');page.locator('#v4Graph').scroll_into_view_if_needed();click('v4Analyze');page.screenshot(path=str(R/'motion-analysis.png'));check('No uncaught v4 runtime errors',not errors);b.close()
(R/'v4-results.json').write_text(json.dumps({'checks_passed':len(checks),'checks':checks,'analysis_example':report,'runtime_errors':errors},indent=2))
