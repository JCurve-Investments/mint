// Own owner clustering, day by day, past only. Called from build.py once a day.
#include <cstdint>
#include <vector>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <algorithm>
#include <unordered_map>
typedef uint64_t u64; typedef uint32_t u32;
static const u64 C=0x9E3779B97F4A7C15ull;
static inline u64 mix(u64 x){x^=x>>32;x*=0xD6E8FEB86659FD93ull;x^=x>>32;return x;}
struct Addr{ // address table, key 0 = free
  u64*k;u32*p;u64 m,n; void init(int b){m=(1ull<<b)-1;k=(u64*)calloc(m+1,8);p=(u32*)malloc((m+1)*4);n=0;}
  int64_t find(u64 x){u64 i=mix(x)&m;while(k[i]){if(k[i]==x)return i;i=(i+1)&m;}return -1;}
  u32 add(u64 x,bool&nw){u64 i=mix(x)&m;while(k[i]){if(k[i]==x){nw=false;return i;}i=(i+1)&m;}k[i]=x;p[i]=i;n++;nw=true;return i;}
  u32 root(u32 i){while(p[i]!=i){p[i]=p[p[i]];i=p[i];}return i;}
}A;
struct Own{u64*k;u32*v;u64 m,n; // coins paid by a hub: key -> address slot of the payer
  void init(int b){m=(1ull<<b)-1;k=(u64*)calloc(m+1,8);v=(u32*)malloc((m+1)*4);n=0;}
  void put(u64 x,u32 w){if(n*10>m*8)return;u64 i=mix(x)&m;while(k[i]){if(k[i]==x){v[i]=w;return;}i=(i+1)&m;}k[i]=x;v[i]=w;n++;}
  bool take(u64 x,u32&w){u64 i=mix(x)&m;while(k[i]&&k[i]!=x)i=(i+1)&m;if(!k[i])return false;w=v[i];u64 j=i;for(;;){j=(j+1)&m;if(!k[j])break;u64 h=mix(k[j])&m;if((i<=j)?(i<h&&h<=j):(i<h||h<=j))continue;k[i]=k[j];v[i]=v[j];i=j;}k[i]=0;n--;return true;}
}O;
struct St{float in,out;u32 size;int day;};
static std::unordered_map<u32,St> S; // only owners with more than one address or any counted payment
static std::unordered_map<u32,char> H; static double RATE=10; static u64 NUL;
static u64 nunion=0;
extern "C" {
void init(int ab,int ob,double r,u64 nul){A.init(ab);O.init(ob);RATE=r;NUL=nul;S.reserve(1<<24);}
static inline void decay(St&s,int d){if(s.day<d){float f=powf(29.f/30.f,d-s.day);s.in*=f;s.out*=f;s.day=d;}}
// out: 0..11 delivered coins by class, 12..23 number, 24..35 withdrawn, 36..47 number; 48 hubs 49 addresses 50 owncoins 51 top hub in-rate 52 swept coins(1-8) 53 all coins>=1 of day, 54 mixing tx
void day(int d,u64 no,const u64*ok,const float*ov,const u64*oa,const u64*ot,u64 ni,const u64*ik,const float*iv,const u64*ia,const u64*it,double*R){
  memset(R,0,60*8);
  std::vector<u32> I(ni),Q(no); for(u64 i=0;i<ni;i++)I[i]=i; for(u64 i=0;i<no;i++)Q[i]=i;
  std::sort(I.begin(),I.end(),[&](u32 a,u32 b){return it[a]<it[b]||(it[a]==it[b]&&a<b);});
  std::sort(Q.begin(),Q.end(),[&](u32 a,u32 b){return ot[a]<ot[b]||(ot[a]==ot[b]&&a<b);});
  auto cls=[](float v){int c=(int)floor(log2(v)+1e-6);return c<0?0:c>11?11:c;};
  struct Un{u32 a,b;}; std::vector<Un> U; std::vector<std::pair<u32,int>> IN,OUT; // counts, applied after the day
  std::vector<u32> sl; std::vector<char> nw; std::vector<float> vs; std::vector<std::pair<u64,u32>> mine;
  // pass 1: look up inputs with yesterday's owners. New addresses get a slot, but are marked new for the whole day
  std::vector<u32> SI(ni); std::vector<char> NI(ni,0); std::unordered_map<u32,char> fresh;
  for(u64 q=0;q<ni;q++){u32 i=I[q]; if(ia[i]==NUL||ia[i]==0){SI[i]=0xffffffff;continue;} bool n; u32 s=A.add(ia[i],n); if(n)fresh[s]=1; SI[i]=s;}
  for(u64 i=0;i<ni;i++) if(SI[i]!=0xffffffff&&fresh.count(SI[i]))NI[i]=1;
  u64 b=0;
  for(u64 a=0;a<ni||b<no;){
    u64 t; if(a<ni&&(b>=no||it[I[a]]<=ot[Q[b]]))t=it[I[a]]; else t=ot[Q[b]];
    u64 a2=a;while(a2<ni&&it[I[a2]]==t)a2++; u64 b2=b;while(b2<no&&ot[Q[b2]]==t)b2++;
    // mixing?
    bool mixx=false; if(a2-a>=3&&b2-b>=3){vs.clear();for(u64 q=b;q<b2;q++)vs.push_back(ov[Q[q]]);std::sort(vs.begin(),vs.end());int run=1;for(size_t z=1;z<vs.size();z++){if(vs[z]==vs[z-1]){if(++run>=3)mixx=true;}else run=1;}
      if(mixx){u64 f=0xffffffff;int df=0;for(u64 q=a;q<a2&&df<3;q++){u32 s=SI[I[q]];if(s!=f){f=s;df++;}}mixx=df>=3;}}
    if(mixx)R[54]++;
    // payer: the hub among known payers (largest), else first known
    u32 pay=0xffffffff; bool ph=false;
    for(u64 q=a;q<a2;q++){u32 s=SI[I[q]];if(s==0xffffffff||NI[I[q]])continue;u32 r=A.root(s);if(H.count(r)){if(!ph||S[r].in>S[pay].in)pay=r;ph=true;}else if(pay==0xffffffff)pay=r;}
    u32 first=0xffffffff; for(u64 q=a;q<a2;q++)if(SI[I[q]]!=0xffffffff){first=SI[I[q]];break;}
    for(u64 q=a;q<a2;q++){u32 i=I[q];u32 w;bool own=O.take(ik[i],w);if(SI[i]==0xffffffff)continue;
      if(ph&&!mixx&&NI[i]){bool same=own&&A.root(w)==pay; if(!same){int c=cls(iv[i]);R[c]+=iv[i];R[12+c]++;if(c<3)R[52]+=iv[i];IN.push_back({pay,1});}}
      else if(!ph&&!mixx&&!(own)){IN.push_back({SI[i],1});}   // an owner's own coin shown by its spending, for non-hubs
      if(!mixx&&SI[i]!=first)U.push_back({first,SI[i]});}
    for(u64 q=b;q<b2;q++){u32 i=Q[q];R[53]+=ov[i];int64_t s=(oa[i]==NUL||oa[i]==0)?-1:A.find(oa[i]); u32 r=0xffffffff; if(s>=0&&!fresh.count((u32)s))r=A.root((u32)s);
      bool rh=r!=0xffffffff&&H.count(r);
      if(rh&&!(ph&&r==pay)){int c=cls(ov[i]);R[c]+=ov[i];R[12+c]++;IN.push_back({r,1});}
      if(ph&&!(r==pay)){int c=cls(ov[i]);R[24+c]+=ov[i];R[36+c]++;mine.push_back({ok[i],pay});}
      if(first!=0xffffffff&&!(r!=0xffffffff&&r==A.root(first)))OUT.push_back({ph?pay:first,1});}
    a=a2;b=b2;
  }
  // end of day: join, count, judge hubs
  for(auto&u:U){u32 x=A.root(u.a),y=A.root(u.b);if(x==y)continue;nunion++;St sx{0,0,1,d},sy{0,0,1,d};auto f=S.find(x);if(f!=S.end())sx=f->second;auto g=S.find(y);if(g!=S.end()){sy=g->second;}decay(sx,d);decay(sy,d);
    if(sy.size>sx.size)std::swap(x,y); A.p[y]=x;S.erase(y);S[x]=St{sx.in+sy.in,sx.out+sy.out,sx.size+sy.size,d};}
  for(auto&c:IN){u32 r=A.root(c.first);St&s=S[r];if(!s.size){s.size=1;s.day=d;}decay(s,d);s.in+=1/30.f;}
  for(auto&c:OUT){u32 r=A.root(c.first);St&s=S[r];if(!s.size){s.size=1;s.day=d;}decay(s,d);s.out+=1/30.f;}
  for(auto&m:mine)O.put(m.first,m.second);
  // clean small idle owners now and then, keep size of joined ones
  if(d%30==0){for(auto i=S.begin();i!=S.end();){decay(i->second,d);if(i->second.size==1&&i->second.in+i->second.out<.02)i=S.erase(i);else ++i;}}
  // hubs: only owners touched today or hubs of yesterday can change
  std::unordered_map<u32,char> H2; double top=0;
  auto chk=[&](u32 r){auto f=S.find(r);if(f==S.end())return;St&s=f->second;decay(s,d);if(s.in>=RATE&&s.out>=RATE){H2[r]=1;if(s.in>top)top=s.in;}};
  for(auto&h:H)chk(A.root(h.first)); for(auto&c:IN)chk(A.root(c.first)); for(auto&c:OUT)chk(A.root(c.first));
  H.swap(H2); R[48]=H.size();R[49]=A.n;R[50]=O.n;R[51]=top;
}
}
