"""Measure presented timestamps (CPU side after render), not the arithmetic mean of FPS."""
import csv, json, re, math, pathlib, statistics as stats, sys, collections, hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1]
qa=root/'qa'
def readcsv(name):
    with (qa/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def metrics(data):
    ms=sorted(float(r['frame_ms']) for r in data)
    assert ms and ms[0]>0
    n=len(ms)
    percentile=lambda p:ms[math.ceil(n*p/100)-1]
    return dict(frames=n,elapsed_s=round(sum(ms)/1000,4),fps=round(1000/stats.mean(ms),2),
        low1=round(1000/stats.mean(ms[-math.ceil(n*.01):]),2),median_ms=round(stats.median(ms),2),
        p95_ms=percentile(95),p99_ms=percentile(99),max_ms=ms[-1],over100=sum(v>100 for v in ms),
        calls=round(stats.mean(int(r['draws']) for r in data)),primitives=round(stats.mean(int(r['primitives']) for r in data)),
        forced_draws=sum(int(r['covered']) for r in data))
def process(name):
    rows=readcsv(name)
    result=metrics(rows)
    assert abs(float(rows[-1]['elapsed_s'])-result['elapsed_s'])<.01
    assert all(int(r['frame_number'])==46+i for i,r in enumerate(rows))
    log=(qa/(name+'.log')).read_text()
    if name in ['endurance','smooth']:
        assert 'active true' in log and 'BLOCKED' not in log and 'ERROR:' not in log
        assert result['elapsed_s'] >= (600 if name=='endurance' else 55)
        assert '(1920.0, 1080.0)' in log and 'Forward+' in log
        mem=lambda key: round(int(re.search(r'(\d+)\s+'+key,log).group(1))/2**20,2)
        result.update(peak_MiB=mem('peak memory footprint'),max_rss_MiB=mem('maximum resident set size'))
        result['thermal_states']=dict(collections.Counter(k['thermal_state'] for k in readcsv(name+'_thermal'))) if (qa/(name+'_thermal.csv')).exists() else {}
        rss=readcsv(name+'_rss')
        if rss:result['sampled_rss_MiB']=[round(int(r['rss_KiB'])/1024,2) for r in (rss[0],rss[-1])]
        result['scale']=float(re.search(r'scale ([0-9.]+)',log).group(1))
        result['cycles']=int(rows[-1]['cycle'])
        result['levels']={lev:metrics([r for r in rows if r['level']==lev]) for lev in sorted(set(r['level'] for r in rows))}
        result['slow_frames']=[{k:r[k] for k in ['elapsed_s','frame_ms','x','y','eye_z','level','waypoint']} for r in sorted(rows,key=lambda r:float(r['frame_ms']),reverse=True)[:10]]
        result['first29']=metrics([r for r in rows if float(r['elapsed_s'])<29.01])
        result['pass']=result['fps']>=30 and result['low1']>=24 if name=='endurance' else result['fps']>=60
    return result
if __name__=='__main__':
    if len(sys.argv)>1:
        print(metrics(readcsv(sys.argv[1])))
        raise SystemExit
    results={key:process(key) for key in ('art/before','endurance','smooth')}
    sha,path=(qa/'release.sha256').read_text().strip().split('  ',1)
    assert hashlib.sha256((root/path).read_bytes()).hexdigest()==sha
    results['pack_sha256']=sha
    results['app_MiB']=round(sum(f.stat().st_size for f in (root/'dist/Huangchao.app').rglob('*') if f.is_file())/2**20,1)
    (qa/'summary.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
    for n in ('art/before','endurance','smooth'):print(n,{k:v for k,v in results[n].items() if k not in ['slow_frames','levels']})
    print('Levels',results['endurance']['levels'])
