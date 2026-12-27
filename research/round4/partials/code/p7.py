"""Topic 7: the registry, corrected. Checked against folders, commits and branches on 25 December 2026, evening."""
import pandas as pd
r=pd.read_csv('/home/user/mint/research/refine/REGISTRY.csv').fillna(''); r['old_status']=r.status; b='branch claude/project-thread-vfmj4x: '; r['correction']=''
def s(i,status=None,path=None,why=''):
    k=r.id==i; assert k.sum()==1,i
    if status: r.loc[k,'status']=status
    if path: r.loc[k,'branch_or_file']=path
    r.loc[k,'correction']=why
s('R3-CRASH','finished; recorder running every 4 hours since 25 Dec',why='recorder no longer starting: record_job/log has rows')
s('R3-BIDS','finished; recorder running every 4 hours since 25 Dec; event bids closed until access is cleared',why='same')
s('R3-THIN',path='research/grand3/thinpairs/REPORT.md',why='path right; recorder log exists beside it')
s('R3-BOOK',path=b+'research/grand3/smallbook/REPORT.md',why='path is not on the refine branch')
s('R3-FWD','frozen; CORE judged without the insurance fund, original kept beside it; first day 1 Jan 2027',b+'research/grand3/forward_mix/RULES.md','frozen time out of date: rules changed by the commit of 17:39 UTC')
s('R3-OPEN',path=b+'research/grand3/kraken/REPORT.md and reopened/REPORT.md',why='path is not on the refine branch')
s('RF-REVIEW','finished; reviewers A, B, C',why='covers version 1 only, not safe2')
s('RF-SAFE2','finished; rebuilt by a second person in round4/v2',why='"not rebuilt by a second person" is repaired')
s('RF-NEXT1','finished: program right, its 14% too friendly (own middle 12%)','research/round4/plan/REPORT.md','was "open"')
s('RF-NEXT2','approved and written; first day 1 Jan 2027','research/refine/forward/RULES.md','was "waits for AP"; commit of 17:42 UTC says "not frozen yet", so check log/frozen.json before 1 January')
s('RF-NEXT3',why='still waits for AP by the records I can read')
n=[('R4-V2','ROUND4','version 2 rebuilt and attacked','report written','research/round4/v2/REPORT.md','RF-SAFE2'),('R4-PLAN','ROUND4','planning simulator rebuilt, honest range, lock-out','finished','research/round4/plan/REPORT.md','RF-FINAL'),('R4-FULL','ROUND4','full trend + crash orders taken apart','finished','research/round4/fulltrend/REPORT.md','RF-FINAL'),('R4-PART','ROUND4','eight partly covered topics','finished','research/round4/partials/REPORT.md','RF-AUDIT')]
a=pd.DataFrame([dict(id=x[0],team=x[1],topic=x[2],status=x[3],branch_or_file=x[4],depends_on=x[5],old_status='(missing)',correction='added') for x in n]); r=pd.concat([r,a]); r.to_csv('/home/user/mint/research/round4/partials/out/registry.csv',index=False); print(len(r),(r.correction!='').sum()); print(r[['id','status']].to_string())
