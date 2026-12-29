#!/usr/bin/env python3
"""Run reproducible CPU / native CUDA benchmarks; never substitute CPU for CUDA."""
import argparse
import concurrent.futures
import hashlib
import json
from pathlib import Path
import platform
import subprocess as sp
import sys

ROOT=Path(__file__).resolve().parents[1]

def command(args):
    return sp.check_output(args,cwd=ROOT,text=True,stderr=None)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--graph',type=Path,default=ROOT/'benchmark/data/larva.graph')
    p.add_argument('--out',type=Path,default=ROOT/'benchmark/results-local/report.json')
    p.add_argument('--cpu-only',action='store_true')
    p.add_argument('--devices',nargs='+',default=['cuda:0','cuda:1'])
    p.add_argument('--copies',nargs='+',type=int,default=[1,4,16])
    p.add_argument('--steps',type=int,default=500)
    p.add_argument('--repeats',type=int,default=5)
    p.add_argument('--cpu-threads',type=int,default=1)
    p.add_argument('--arch',default='sm_86',help='RTX 3050 Ampere; change for another GPU')
    p.add_argument('--concurrent-gpus',action='store_true',help='Extra simultaneous independent jobs; no combined VRAM')
    a=p.parse_args()
    graph=a.graph.resolve(); output=a.out.resolve()
    if not graph.is_file():p.error('Prepare the data first: python benchmark/prepare_larva.py --download')
    build=ROOT/'benchmark/build';build.mkdir(exist_ok=True)
    code=ROOT/'benchmark/neuro_bench.cpp';cpu=build/'neuro_cpu';gpu=build/'neuro_cuda'
    command(['g++','-O3','-std=c++17','-fopenmp',str(code),'-o',str(cpu)])
    info={'platform':platform.platform(),'cpu':platform.processor(),'graph_sha256':hashlib.sha256(graph.read_bytes()).hexdigest(),
          'g++':command(['g++','--version']).splitlines()[0], 'cpu_only':a.cpu_only}
    if Path('/proc/cpuinfo').exists():
        info['cpu_model']=next((x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name')), 'unknown')
    if not a.cpu_only:
        info['nvidia_smi']=command(['nvidia-smi','--query-gpu=index,name,uuid,driver_version,memory.total','--format=csv'])
        info['nvcc']=command(['nvcc','--version'])
        command(['nvcc','-x','cu','-O3','-std=c++17','-Xcompiler=-fopenmp',f'-arch={a.arch}',str(code),'-o',str(gpu)])
    results=[]
    def run(device,copies):
        print(f'Benchmark {device} x{copies}',file=sys.stderr,flush=True)
        executable=cpu if device=='cpu' else gpu
        return json.loads(command([str(executable),str(graph),device,str(a.steps),str(a.repeats),str(copies),str(a.cpu_threads)]))
    for copies in a.copies:
        baseline=run('cpu',copies);baseline['mode']='sequential';results.append(baseline)
        if a.cpu_only:continue
        def validate(r,mode):
            if r['state_digest_fnv1a64']!=baseline['state_digest_fnv1a64'] or r['total_spikes']!=baseline['total_spikes'] or not r['exact_cpu_reference']:
                raise RuntimeError('CPU/CUDA reference mismatch')
            r['speedup_vs_configured_cpu']=baseline['median_ms']/r['median_ms'];r['mode']=mode
            return r
        for dev in a.devices:results.append(validate(run(dev,copies),'sequential'))
        if a.concurrent_gpus and len(a.devices)>1:
            with concurrent.futures.ThreadPoolExecutor(max_workers=len(a.devices)) as pool:
                for r in pool.map(lambda dev:run(dev,copies),a.devices):results.append(validate(r,'concurrent_independent'))
    output.parent.mkdir(parents=True,exist_ok=True)
    report={'metadata':info,'results':results,'timing':'Median synchronized wall time; excludes allocation/upload/download and reference check; includes launches; one full warmup; no energy or hashrate claim.'}
    output.write_text(json.dumps(report,indent=2)+'\n')
    print(output)
if __name__=='__main__':main()
