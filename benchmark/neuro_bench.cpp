// CPU and native CUDA share one fixed-point structural LIF step.
// Build: g++ -O3 -std=c++17 -fopenmp neuro_bench.cpp -o neuro_cpu
//        nvcc -x cu -O3 -std=c++17 -Xcompiler=-fopenmp neuro_bench.cpp -o neuro_cuda
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>
#include <limits>
#include <iomanip>
#ifdef _OPENMP
#include <omp.h>
#endif
#ifdef __CUDACC__
#include <cuda_runtime.h>
#define HD __host__ __device__
#else
#define HD
#endif
using I=int32_t; using L=int64_t;
struct Graph { I n; std::vector<I> ptr,src,w,drive; std::vector<L> norm; };
Graph load(const std::string& path, I copies){
    std::ifstream f(path); L n,m,k;
    if(!(f>>n>>m>>k)||n<1||m<0||k<0||k>n||copies<1||n>2000000/copies||m>30000000/copies)
        throw std::runtime_error("invalid graph dimensions (max 2M nodes, 30M pairs with copies)");
    Graph g; g.n=I(n*copies); g.ptr.resize(g.n+1); g.drive.resize(g.n); g.norm.resize(g.n);
    std::vector<I> stim(n); for(L j=0;j<k;j++){ L x; if(!(f>>x)||x<0||x>=n||stim[x]) throw std::runtime_error("invalid stimulus"); stim[x]=1; }
    struct E {I a,b,w;}; std::vector<E> es; es.reserve(m);
    for(L j=0;j<m;j++){ L a,b,w; if(!(f>>a>>b>>w)||a<0||b<0||a>=n||b>=n||w<1||w>1000000) throw std::runtime_error("invalid edge"); es.push_back({I(a),I(b),I(w)}); }
    std::string extra; if(f>>extra) throw std::runtime_error("trailing graph content");
    std::sort(es.begin(),es.end(),[](E x,E y){return x.b!=y.b?x.b<y.b:x.a<y.a;});
    for(size_t j=1;j<es.size();j++) if(es[j].a==es[j-1].a&&es[j].b==es[j-1].b) throw std::runtime_error("duplicate edge");
    g.src.reserve(m*copies); g.w.reserve(m*copies);
    for(I c=0;c<copies;c++){
        L j=0; for(I b=0;b<n;b++){
            I i=I(c*n+b); g.ptr[i]=I(g.src.size()); g.drive[i]=stim[b];
            L sum=0; while(j<m&&es[j].b==b){g.src.push_back(I(c*n+es[j].a));g.w.push_back(es[j].w);sum+=es[j].w;j++;}
            g.norm[i]=std::max<L>(1,sum);
        }
    } g.ptr[g.n]=I(g.src.size()); return g;
}
HD inline void step_one(I i,I t,const I* ptr,const I* src,const I* w,const I* drive,const L* norm,const I* prev,I* next,I* v,I* counts){
    L incoming=0; for(I e=ptr[i];e<ptr[i+1];e++) incoming+=L(w[e])*prev[src[e]];
    // Bound incoming gain; 1-step delay, leak 3/4, no refractory, all weights positive.
    I u=(v[i]*3)/4+I((incoming*384)/norm[i])+((t%40<8&&drive[i])?128:0);
    I fire=u>=256; next[i]=fire; v[i]=fire?0:u; counts[i]+=fire;
}
struct Result { double ms; std::vector<I> counts,v,spikes; };
Result cpu(const Graph& g, I steps, I threads){
    std::vector<I> p(g.n),q(g.n),v(g.n),counts(g.n);
    auto t0=std::chrono::steady_clock::now();
    for(I t=0;t<steps;t++){
        #pragma omp parallel for schedule(static) num_threads(threads) if(threads>1)
        for(I i=0;i<g.n;i++) step_one(i,t,g.ptr.data(),g.src.data(),g.w.data(),g.drive.data(),g.norm.data(),p.data(),q.data(),v.data(),counts.data());
        p.swap(q);
    }
    double ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t0).count();
    return {ms,std::move(counts),std::move(v),std::move(p)};
}
#ifdef __CUDACC__
void check(cudaError_t e){if(e!=cudaSuccess)throw std::runtime_error(cudaGetErrorString(e));}
template<class T> struct Dev{T* p=nullptr; size_t n; explicit Dev(size_t n):n(n){if(n)check(cudaMalloc(reinterpret_cast<void**>(&p),n*sizeof(T)));} ~Dev(){if(p)cudaFree(p);} Dev(const Dev&)=delete; Dev& operator=(const Dev&)=delete; void upload(const std::vector<T>& x){if(n)check(cudaMemcpy(p,x.data(),n*sizeof(T),cudaMemcpyHostToDevice));} void zero(){if(n)check(cudaMemset(p,0,n*sizeof(T)));} std::vector<T> get(){std::vector<T> x(n);if(n)check(cudaMemcpy(x.data(),p,n*sizeof(T),cudaMemcpyDeviceToHost));return x;}};
__global__ void kernel(I n,I t,const I* ptr,const I* src,const I* w,const I* drive,const L* norm,const I* prev,I* next,I* v,I* counts){I i=blockDim.x*blockIdx.x+threadIdx.x;if(i<n)step_one(i,t,ptr,src,w,drive,norm,prev,next,v,counts);}
struct GPU{
    const Graph& g; Dev<I> ptr,src,w,drive,p,q,v,counts; Dev<L> norm;
    GPU(const Graph& x):g(x),ptr(x.ptr.size()),src(x.src.size()),w(x.w.size()),drive(x.drive.size()),p(x.n),q(x.n),v(x.n),counts(x.n),norm(x.norm.size()){ptr.upload(g.ptr);src.upload(g.src);w.upload(g.w);drive.upload(g.drive);norm.upload(g.norm);}
    Result run(I steps){p.zero();q.zero();v.zero();counts.zero();check(cudaDeviceSynchronize());auto t0=std::chrono::steady_clock::now();I* a=p.p;I* b=q.p;
        for(I t=0;t<steps;t++){kernel<<<(g.n+255)/256,256>>>(g.n,t,ptr.p,src.p,w.p,drive.p,norm.p,a,b,v.p,counts.p);std::swap(a,b);}
        check(cudaGetLastError());check(cudaDeviceSynchronize());double ms=std::chrono::duration<double,std::milli>(std::chrono::steady_clock::now()-t0).count();
        return {ms,counts.get(),v.get(),a==p.p?p.get():q.get()};
    }
};
#endif
uint64_t digest(const Result& r){uint64_t h=14695981039346656037ULL;for(auto* arr:{&r.counts,&r.v,&r.spikes})for(uint32_t x:*arr)for(int j=0;j<4;j++){h^=(x>>(8*j))&255U;h*=1099511628211ULL;}return h;}
bool identical(const Result&a,const Result&b){return a.counts==b.counts&&a.v==b.v&&a.spikes==b.spikes;}
std::string escape(const std::string& s){std::string out;for(char c:s){if(c=='"'||c=='\\')out+='\\';if(static_cast<unsigned char>(c)>=32)out+=c;}return out;}
int main(int argc,char** argv){try{
    if(argc!=7){std::cerr<<"Usage: neuro_bench GRAPH cpu|cuda:INDEX STEPS REPEATS COPIES CPU_THREADS\n";return 2;}
    std::string backend=argv[2],name="CPU"; I steps=std::stoi(argv[3]),repeats=std::stoi(argv[4]),copies=std::stoi(argv[5]),threads=std::stoi(argv[6]);
    if(steps<1||steps>1000000||repeats<1||repeats>100||threads<1||threads>128)throw std::runtime_error("invalid run configuration");
    #ifndef _OPENMP
    if(threads!=1)throw std::runtime_error("OpenMP not enabled");
    #endif
    auto g=load(argv[1],copies); std::vector<double> times; Result first;
    auto collect=[&](auto run){run(); for(I r=0;r<repeats;r++){auto x=run();times.push_back(x.ms);if(r==0)first=std::move(x);else if(!identical(first,x))throw std::runtime_error("repeats diverged");}};
    bool verified=false; L vram=0,allocated=0;
    if(backend=="cpu"){collect([&]{return cpu(g,steps,threads);});verified=identical(first,cpu(g,steps,1));}
    else if(backend.rfind("cuda:",0)==0){
        #ifdef __CUDACC__
        I dev=std::stoi(backend.substr(5)); check(cudaSetDevice(dev));cudaDeviceProp props{};check(cudaGetDeviceProperties(&props,dev));name=props.name;vram=props.totalGlobalMem;
        allocated=L(g.ptr.size()+g.src.size()+g.w.size()+g.drive.size()+4LL*g.n)*sizeof(I)+L(g.norm.size())*sizeof(L);
        GPU gpu(g);collect([&]{return gpu.run(steps);});verified=identical(first,cpu(g,steps,1));
        #else
        throw std::runtime_error("CUDA not compiled: build with nvcc; no silent CPU fallback");
        #endif
    }else throw std::runtime_error("backend must be cpu or cuda:INDEX");
    if(!verified)throw std::runtime_error("CPU reference mismatch");
    std::sort(times.begin(),times.end()); double med=times.size()%2?times[times.size()/2]:(times[times.size()/2-1]+times[times.size()/2])/2;
    double p95=times[(95*times.size()+99)/100-1];L total=std::accumulate(first.counts.begin(),first.counts.end(),L(0));I active=std::count_if(first.counts.begin(),first.counts.end(),[](I x){return x>0;});
    std::cout<<std::setprecision(10)<<"{\n  \"backend\": \""<<backend<<"\",\n  \"device\": \""<<escape(name)<<"\",\n  \"nodes\": "<<g.n<<",\n  \"directed_pairs\": "<<g.src.size()<<",\n  \"copies\": "<<copies<<",\n  \"steps\": "<<steps<<",\n  \"repeats\": "<<repeats<<",\n  \"cpu_threads\": "<<threads<<",\n  \"median_ms\": "<<med<<",\n  \"p95_ms\": "<<p95<<",\n  \"node_steps_per_s\": "<<double(g.n)*steps*1000/med<<",\n  \"edge_checks_per_s\": "<<double(g.src.size())*steps*1000/med<<",\n  \"total_spikes\": "<<total<<",\n  \"active_nodes\": "<<active<<",\n  \"state_digest_fnv1a64\": \""<<std::hex<<digest(first)<<std::dec<<"\",\n  \"exact_cpu_reference\": true,\n  \"device_vram_bytes\": "<<vram<<",\n  \"allocated_cuda_array_bytes\": "<<allocated<<",\n  \"times_ms_sorted\": [";
    for(size_t i=0;i<times.size();i++)std::cout<<(i?", ":"")<<times[i];
    std::cout<<"]\n}\n";
    return 0;
}catch(const std::exception& e){std::cerr<<"ERROR: "<<e.what()<<'\n';return 1;}}
