from pathlib import Path
from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import json, tempfile, math
ROOT=Path(__file__).resolve().parent
APP=ROOT.parent/'StickFigureAlive-EvolutionStudio-v4.html'
if not APP.exists(): APP=ROOT/'StickFigureAlive-EvolutionStudio-v4.html'
original=ROOT/'original.html'
if not original.exists(): original=ROOT.parent/'Pasted text(20261215-085943).txt'
html=APP.read_text(); old=original.read_text(); checks=[]
def check(name, condition):
    if not condition: raise AssertionError(name)
    checks.append(name); print('PASS',name,flush=True)
old_ids={x['id'] for x in BeautifulSoup(old,'html.parser').select('[id]')}; new_ids=[x['id'] for x in BeautifulSoup(html,'html.parser').select('[id]')]
check(f'All {len(old_ids)} original DOM IDs preserved',old_ids<=set(new_ids)); check('Unique DOM IDs',len(new_ids)==len(set(new_ids)))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':1440,'height':900},accept_downloads=True); errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content(html); page.wait_for_timeout(150); ev=page.evaluate
    def click(id): page.locator('#'+id).evaluate('(e)=>e.click()')
    def value(id,v,event='input'): page.locator('#'+id).evaluate('(e,a)=>{e.value=a[0];e.dispatchEvent(new Event(a[1],{bubbles:true}))}',[str(v),event])
    def state(): return ev('JSON.parse(render_game_to_text())')
    def project(): return ev('StickFigureStudio.getProject()')
    def sync(): ev('advanceTime(17)')
    check('Original automation hooks present',ev('typeof advanceTime==="function" && typeof render_game_to_text==="function"'))
    original_page=b.new_page(viewport={'width':1440,'height':900}); original_page.set_content(old); original_page.wait_for_timeout(100); original_state=original_page.evaluate('JSON.parse(render_game_to_text())'); check('Original state schema preserved',set(original_state)==set(state()) and set(original_state['systems'])==set(state()['systems'])); original_page.close()
    ev('StickFigureStudio.setManualClock(true)'); click('btnPause'); click('btnReset'); t=state()['t_norm']; click('btnStep'); check('Single-frame step advances paused time',.015<=state()['t_norm']-t<=.018)
    ev('StickFigureStudio.seek(.3)'); t=state()['t_norm']; ev('advanceTime(500)'); check('Paused timeline is stationary',state()['t_norm']==t)
    click('btnPlay'); ev('advanceTime(200)'); check('Playback advances',abs(state()['t_norm']-.5)<.002)
    click('btnPause'); value('speed',1); value('clipDuration',2,'change'); ev('StickFigureStudio.seek(.1)'); click('btnPlay'); ev('advanceTime(600)'); check('Duration-aware clock',abs(state()['t_norm']-.4)<.002)
    value('loopMode','once','change'); ev('StickFigureStudio.seek(.95)'); click('btnPlay'); ev('advanceTime(200)'); check('Once mode stops at endpoint',state()['t_norm']==1 and not state()['playing'])
    value('loopMode','pingpong','change'); ev('StickFigureStudio.seek(.95)'); click('btnPlay'); ev('advanceTime(200)'); check('Ping-pong reverses at endpoint',abs(state()['t_norm']-.95)<.002)
    value('loopMode','loop','change'); value('clipDuration',1,'change'); click('btnPause');
    for mode in ['flat','wave','steps','noise']:
        value('terrainMode',mode,'change'); value('clipSelect','walk','change'); click('btnPlay'); ev('advanceTime(500)'); check('Terrain '+mode+' yields finite valid skeleton',ev('StickFigureStudio.getMetrics().boneMax < 1e-6') and state()['terrain']['mode']==mode)
    click('btnPause'); value('terrainMode','flat','change'); value('clipSelect','idle','change'); ev('StickFigureStudio.seek(.2)'); click('btnPossess'); sync(); before=ev('StickFigureStudio.getTargets()'); ev('advanceTime(300)'); after=ev('StickFigureStudio.getTargets()'); check('Possession targets persist on idle',before['lhand']==after['lhand'] and before['head']==after['head']); click('btnPossess');
    # Real pointer interaction, not direct internal assignment.
    click('btnPossess'); box=page.locator('#c').bounding_box(); target=ev('StickFigureStudio.getTargets()'); hips=state()['body']['hips']; x=box['x']+hips['x']+target['rhand'][0]; y=box['y']+hips['y']+target['rhand'][1]; page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+22,y-15);page.mouse.up();sync(); after=ev('StickFigureStudio.getTargets()'); check('Pointer drag updates possessed hand',after['rhand'][0]-target['rhand'][0]>15);click('btnPossess')
    click('btnBeat'); click('btnPlay'); ev('advanceTime(1000)'); check('Beat reactor retained',state()['beat']['on']);click('btnBeat');click('btnPause');click('btnCom');check('COM toggle retained',project()['settings']['fx']['showCOM']==False);click('btnCom')
    click('btnGenerateClip'); check('Original style generator retained',len(project()['timeline']['keys'])==10); click('btnExport'); v2=json.loads(page.locator('#jsonBox').input_value()); check('Original v2 export preserved',v2['version']==2 and len(v2['keys'])==10)
    click('btnClearKeys');check('Clear custom keys',not project()['timeline']['keys']);click('undoKey');check('Undo restores original keys',len(project()['timeline']['keys'])==10);click('redoKey');check('Redo clears again',not project()['timeline']['keys']);value('jsonBox',json.dumps(v2));click('btnImport');check('Original v2 timeline re-imports',project()['timeline']['keys']==v2['keys']);
    invalid={'version':2,'keys':[None]};value('jsonBox',json.dumps(invalid));click('btnImport');check('Malformed import leaves existing data intact',project()['timeline']['keys']==v2['keys']);
    click('btnRec');click('btnPlay');ev('advanceTime(500)');click('btnRec');click('btnPause');check('Legacy recording captures samples',len(project()['timeline']['keys'])>10)
    for preset in ['run','dance','jump','wave','crouch','skate','punch','balance']:
        value('motionPreset',preset,'change');click('buildMotion');keys=project()['timeline']['keys'];check('Synthesized '+preset,len(keys)==24 and all(math.isfinite(v) for k in keys for f in ['head','lhand','rhand','lfoot','rfoot'] for v in k[f]))
    # Key editor: select, modify, move, duplicate, remove.
    ev('advanceTime(17)');value('keySelect',0,'change');value('key_head_0',19);value('keyTime',.015);click('keyApply');check('Key coordinates/time editable',any(abs(k['t']-.015)<1e-6 and k['head'][0]==19 for k in project()['timeline']['keys']));ev('StickFigureStudio.seek(.99)');click('keyDuplicate');check('Key duplication at playhead',len(project()['timeline']['keys'])==25);click('keyDelete');check('Selected key deletion',len(project()['timeline']['keys'])==24)
    click('poseSave');check('Pose stored',len(project()['poses'])==1);click('poseLoad');check('Stored pose enters possession',state()['systems']['possess']);click('btnPossess');
    value('mixClip','walk','change');value('mixWeight',.5);value('mixMask','upper','change');a=ev('StickFigureStudio.sample(.23)');value('mixWeight',0);c=ev('StickFigureStudio.sample(.23)');check('Upper body blend preserves feet',a['lfoot']==c['lfoot'] and a['rfoot']==c['rfoot'] and a['lhand']!=c['lhand']);value('mixWeight',.5);click('bakeMix');check('Bake layer writes custom clip',len(project()['timeline']['keys'])==24 and project()['settings']['mix']['weight']==0)
    for mode in ['linear','hold','cubic','smooth']:
        value('interpolation',mode,'change');check('Finite sample '+mode,ev('Object.values(StickFigureStudio.sample(.321)).flat().every(Number.isFinite)'))
    page.locator('#enhancedIK').evaluate('(e)=>e.click()');page.locator('#adaptiveHip').evaluate('(e)=>e.click()');page.locator('#showJoints').evaluate('(e)=>e.click()');value('rigScale',1.5);value('jointLimit',100);value('kneeBend','left','change');click('btnPlay');ev('advanceTime(1000)');click('btnPause');check('Enhanced rig retains exact limb lengths',ev('StickFigureStudio.getMetrics().boneMax')<1e-6)
    proj=project();ev('(p)=>StickFigureStudio.loadProject(p)',proj);loaded=project();check('Project settings and keys round-trip',loaded['settings']==proj['settings'] and loaded['timeline']['keys']==proj['timeline']['keys'] and loaded['poses']==proj['poses'])
    report=ev('StickFigureStudio.runChecks()');check(f"Built-in solver suite {report['passed']}/{report['total']}",report['passed']==report['total'])
    for id,suffix in [('projectSave','.json'),('timelineDownload','.json'),('csvExport','.csv'),('pngExport','.png')]:
        with page.expect_download(timeout=5000) as d: click(id)
        f=d.value; check(id+' downloads '+suffix,f.suggested_filename.endswith(suffix) and Path(f.path()).stat().st_size>0)
    # Live video recording needs actual animation frames, not the manual clock.
    ev('StickFigureStudio.setManualClock(false)');click('btnPlay');
    if ev('!!window.MediaRecorder && !!document.querySelector("canvas").captureStream'):
        click('videoExport');page.wait_for_timeout(750)
        with page.expect_download(timeout=7000) as d: click('videoExport')
        check('Video export produces a media file',Path(d.value.path()).stat().st_size>0)
    page.screenshot(path=str(ROOT/'desktop-test.png'))
    page.set_viewport_size({'width':390,'height':844});page.wait_for_timeout(200);check('Mobile viewport has no horizontal overflow',ev('document.documentElement.scrollWidth<=innerWidth+1'));check('Mobile canvas usable',page.locator('#c').bounding_box()['height']>=280);page.screenshot(path=str(ROOT/'mobile-test.png'))
    check('No uncaught browser exceptions',not errors); b.close()
result={'browser':'Chromium via Playwright','checks_passed':len(checks),'checks':checks,'solver':report,'runtime_errors':errors}
(ROOT/'test-results.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
