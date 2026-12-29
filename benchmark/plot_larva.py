#!/usr/bin/env python3
"""Plot the real structural matrix and the exact fixed-point reference model."""
import argparse
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from scipy.sparse import csr_matrix
from prepare_larva import prepare


def simulate(mat, stim, steps):
    n=len(mat); adj=csr_matrix(mat.T, dtype=np.int64)
    norm=np.maximum(1,np.asarray(adj.sum(axis=1)).ravel())
    drive=np.zeros(n,dtype=np.int64);drive[stim]=1
    p=np.zeros(n,dtype=np.int64);v=p.copy();counts=p.copy(); raster=[]
    for t in range(steps):
        u=(v*3)//4+((adj@p)*384)//norm+128*drive*(t%40<8)
        p=(u>=256).astype(np.int64);v=np.where(p,0,u);counts+=p;raster.append(p.copy())
    h=14695981039346656037
    for byte in np.concatenate((counts,v,p)).astype('<u4').tobytes():
        h=((h^byte)*1099511628211)&((1<<64)-1)
    return np.array(raster), counts, f'{h:x}'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',type=Path,required=True);p.add_argument('--report',type=Path,required=True)
    p.add_argument('--out',type=Path,default=Path('assets/real-connectome.png'))
    p.add_argument('--data-out',type=Path,default=Path('benchmark/data'));args=p.parse_args()
    mat, ids, stim, annot, ds=prepare(args.source,args.data_out)
    report=json.loads(args.report.read_text()); runs=report['results']
    one=next(x for x in runs if x['backend']=='cpu' and x['copies']==1)
    raster,counts,signature=simulate(mat,stim,one['steps'])
    assert int(counts.sum())==one['total_spikes'] and signature==one['state_digest_fnv1a64'], 'Independent NumPy/SciPy reference mismatch'
    plt.style.use('dark_background')
    fig,ax=plt.subplots(2,2,figsize=(12,8.5),facecolor='#0b101e')
    fig.subplots_adjust(left=.085,right=.975,top=.89,bottom=.13,wspace=.32,hspace=.43)
    fig.suptitle('TURNA NEUROMINER  /  REAL DROSOPHILA LARVAL CONNECTOME',fontsize=17,fontweight='bold',color='#d8eaff')
    for a in ax.flat:
        a.set_facecolor('#101a2b');a.tick_params(colors='#c0d0e0',labelsize=9);a.grid(alpha=.12);a.spines[['top','right']].set_visible(False)
    order=sorted(range(len(ids)),key=lambda i:(annot.get(ids[i],'unknown'),int(ids[i])))
    # Display downsampled binned directed-pair density, not anatomical locations.
    a,b=np.nonzero(mat); rev=np.empty(len(ids),int);rev[order]=np.arange(len(ids))
    hist,_,_=np.histogram2d(rev[a],rev[b],bins=160,range=((0,len(ids)),(0,len(ids))))
    im=ax[0,0].imshow(np.log1p(hist),cmap='magma',origin='lower',extent=(0,len(ids),0,len(ids)),aspect='auto')
    ax[0,0].set(title='Actual structural adjacency (binned)',xlabel='Postsynaptic neurons · grouped by cell type',ylabel='Presynaptic neurons');fig.colorbar(im,ax=ax[0,0],label='log(1 + directed pairs)')
    ax[0,1].hist(np.count_nonzero(mat,axis=1),bins=40,color='#4ee6c4',alpha=.85)
    ax[0,1].set(title='Actual number of outgoing partners',xlabel='Unique outgoing partners per neuron',ylabel='Neurons')
    active=np.where(counts>0)[0];t,i=np.nonzero(raster[:,active]);ax[1,0].scatter(t,i,s=5,color='#5cc8ff')
    ax[1,0].set(title=f'Artificial LIF simulation · {len(active)} active / {len(ids):,}',xlabel='Simulation step (not calibrated ms)',ylabel='Active neuron index')
    seq=[x for x in runs if x.get('mode','sequential')=='sequential'];
    for dev in sorted(set(x['backend'] for x in seq)):
        rr=sorted([x for x in seq if x['backend']==dev],key=lambda x:x['copies']);ax[1,1].plot([x['nodes'] for x in rr],[x['edge_checks_per_s']/1e6 for x in rr],'o-',label=dev)
    ax[1,1].set(title='Measured throughput · replicated larger loads',xlabel='Nodes (1× original, >1× independent copies)',ylabel='Million edge checks / second',xscale='log');ax[1,1].legend()
    if not any(x['backend'].startswith('cuda:') for x in runs):ax[1,1].text(.03,.10,'CUDA: not measured (no GPU in test host)',transform=ax[1,1].transAxes,color='#ffb55e',fontsize=10)
    fig.text(.02,.025,f'Winding et al. Science (2023), doi:10.1126/science.add9330 | {ds["neurons"]:,} nodes · {ds["directed_pairs"]:,} pairs · {ds["synapse_count_sum"]:,} summed counts | Structural data, NOT physiological validation.',fontsize=8,color='#aebed0')
    args.out.parent.mkdir(parents=True,exist_ok=True);fig.savefig(args.out,dpi=125);print(f'Independent model match: {signature}; spikes={int(counts.sum())}')
if __name__=='__main__':main()
