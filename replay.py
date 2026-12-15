"""Build or check the offline meter lab with the published Knolo binaries."""
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256
from subprocess import run, PIPE, Popen
from select import select
import os, json, sys, shutil, re

root = Path(__file__).resolve().parent
proof = root/'proof'
def read(path):
    return json.loads(path.read_text())

def demo(tmp, build):
    def cli(tool, *args, data=None, fail=False):
        binary = root/'node_modules'/'.bin'/tool
        r = run([binary, *args], cwd=tmp, env={'PATH':os.environ['PATH'],'HOME':str(tmp)},
                input=data, stdout=PIPE, stderr=PIPE, text=True, timeout=20)
        if bool(r.returncode) != fail:
            raise RuntimeError((tool,r.returncode,r.stdout,r.stderr))
        return r.stdout.strip()
    if build:
        proof.mkdir()
        (tmp/'empty').mkdir()
        for n in ['pool','limit','retest']:
            dest = tmp/'notes'/n
            dest.mkdir(parents=True)
            shutil.copy(root/'notes'/f'{n}.md',dest/'SKILL.md')
        box = tmp/'box.json'
        cli('knolo-box','init','--config',box,'--skills',tmp/'notes',
            '--managed-skills',tmp/'empty','--agent','publisher')
        cli('knolo-box','build','--config',box)
        images = tmp/'.knolo'/'box'
        pin = read(images/'pins.json')['scopes']['skills']
        for f in ['skills.v5','policy.json']:
            shutil.copy(images/f, proof/f)
        (proof/'pin.json').write_text(json.dumps(pin,indent=2)+'\n')
    pin = read(proof/'pin.json')
    image = proof/'skills.v5'
    assert sha256(image.read_bytes()).hexdigest() == pin['sha256']
    cli('knolo','verify',image)
    config = tmp/'receiver.json'
    (tmp/'audit').mkdir()
    cli('knolo','mount','add','sha256:'+pin['sha256'],'--path',image,'--policy',proof/'policy.json',
        '--config',config,'--id','skills','--agent','receiver','--audit-dir',tmp/'audit')
    queries = {'pool':'batch omitted', 'limit':'strict crossing','retest':'counter replay'}
    requests = [dict(id=1,method='initialize',params=dict(protocolVersion='2025-11-25',
        capabilities={},clientInfo=dict(name='allocation-lab',version='1.0.0'))),
        dict(method='notifications/initialized')]
    requests += [dict(id=i,method='tools/call',params=dict(name='knolo_search',arguments=dict(query=q)))
                 for i,q in enumerate(queries.values(),2)]
    replies = {}
    with Popen([root/'node_modules'/'.bin'/'knolo-mcp','--config',config],
               cwd=tmp, env={'PATH':os.environ['PATH'],'HOME':str(tmp)},
               stdin=PIPE, stdout=PIPE, text=True) as mcp:
        try:
            for req in requests:
                print(json.dumps(dict(jsonrpc='2.0',**req)), file=mcp.stdin, flush=True)
                if 'id' in req:
                    if not select([mcp.stdout],[],[],10)[0]:
                        raise TimeoutError(req['id'])
                    r = json.loads(mcp.stdout.readline())
                    replies[r['id']] = r
            mcp.stdin.close()
            mcp.wait(timeout=5)
        finally:
            if mcp.poll() is None:
                mcp.kill()
    assert set(replies)=={1,2,3,4}, replies
    excerpts = {}
    for i,n in enumerate(queries,2):
        found = replies[i]['result']['structuredContent']
        hit, = found['hits']
        assert hit['match']=='all' and hit['stateRoot']==pin['stateRoot']
        assert (root/'notes'/f'{n}.md').read_text().strip() in hit['excerpt'],hit
        excerpts[n] = hit['excerpt'].split('\n# ',1)[-1]
        fresh = (proof if build else tmp)/f'{n}.json'
        cli('knolo','receipt','export',hit['receiptId'],'--config',config,'--out',fresh)
        cli('knolo','receipt','verify',fresh,'--pack',image)
        bundle = proof/f'{n}.json'
        record = read(bundle)['receipt']
        assert [h['objectId'] for h in record['returned']] == [hit['objectId']]
        assert record['query'] == queries[n] and record['hitCount'] == 1
        assert record['stateRoot'] == pin['stateRoot']
        for op in ['verify','cite']:
            result = cli('knolo','receipt',op,bundle,'--pack',image)
            record = proof/f'{n}.{op}.txt'
            if build:
                record.write_text(result+'\n')
            assert result and record.read_text().strip()==result
        print(n,queries[n],hit['objectId'],'verified')
    # Bind the numeric inputs to this exact note format. No general NLP.
    def number(note, pattern):
        value, = re.findall(pattern,excerpts[note])
        return int(value)
    size = number('pool',r'each consumed (\d+) synthetic')
    facts = dict(iris=size, reed=size,
                 premium=number('pool',r'contains (\d+) premium'),
                 standardRate=number('pool',r'Standard costs (\d+) cents'),
                 premiumRate=number('pool',r'premium (\d+) cents'),
                 total=number('pool',r'invoice is (\d+) cents'),
                 limit=number('limit',r'against a (\d+) cent limit'))
    assert facts == read(root/'cases.json')
    assert number('retest',r'premium count of (\d+)') == 51
    broken = tmp/'damaged.v5'
    broken.write_bytes(image.read_bytes()[:128])
    cli('knolo','receipt','verify',bundle,'--pack',broken,fail=True)
    print('Rejected truncated image')
    altered = read(bundle)
    altered['receipt']['query'] = queries['pool']
    bad = tmp/'wrong-query.json'
    bad.write_text(json.dumps(altered))
    cli('knolo','receipt','verify',bad,'--pack',image,fail=True)
    print('Rejected altered query')
    run(['node','check.mjs'],cwd=root,check=True)

if __name__=='__main__':
    if not __debug__ or sys.argv[1:] not in ([],['--build']):
        raise SystemExit('python3 replay.py [--build] without -O')
    with TemporaryDirectory() as t:
        demo(Path(t),len(sys.argv)>1)
