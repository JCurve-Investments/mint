// stdin: Binance aggTrades csv. Joins fills of one order (neighbours, same side, same millisecond). argv1 = output file
// hourly records: int64 hour, then 2 sides x 200 size bins (20 a decade from 1e-6 coins): float qty, uint32 n
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <map>
#include <vector>
using namespace std; const int NB=200; struct H{float dummy; vector<double>q; vector<unsigned>n; H():q(2*NB),n(2*NB){}};
static char buf[1<<22];
int main(int c,char**v){ map<long long,H> m; long long lines=0,orders=0,bad=0,gap=0,back=0,pid=-1,pt=-1,t0=0,lastt=0,firstt=0,fills=0; int ps=-1; double oq=0,tot=0,usd=0; long long lasth=-1; H*cur=0;
 auto flush=[&](){ if(ps<0)return; long long h=pt/3600000; if(h!=lasth){cur=&m[h];lasth=h;} int b=(int)floor((log10(oq)+6)*20+1e-6); if(b<0)b=0; if(b>=NB)b=NB-1; int k=ps*NB+b; cur->q[k]+=oq; cur->n[k]++; orders++; };
 setvbuf(stdin,0,_IOFBF,1<<22);
 while(fgets(buf,4096,stdin)){ if(buf[0]<'0'||buf[0]>'9'){bad++;continue;} char*p=buf; long long id=strtoll(p,&p,10); p++; double pr=strtod(p,&p); p++; double q=strtod(p,&p); p++; long long f=strtoll(p,&p,10); p++; long long l=strtoll(p,&p,10); p++; long long t=strtoll(p,&p,10); p++; int buy=!(*p=='T'||*p=='t'); // buyer is maker -> the taker sold
  if(t>100000000000000LL)t/=1000; lines++; fills+=l-f+1; if(pid>=0&&id!=pid+1)gap++; pid=id; if(!firstt)firstt=t; if(t<lastt)back++; lastt=t; tot+=q; usd+=q*pr;
  if(q<=0){bad++;continue;} if(t==pt&&buy==ps)oq+=q; else{flush();pt=t;ps=buy;oq=q;} }
 flush(); FILE*o=fopen(v[1],"wb"); for(auto&x:m){ fwrite(&x.first,8,1,o); vector<float>q(x.second.q.begin(),x.second.q.end()); fwrite(q.data(),4,2*NB,o); fwrite(x.second.n.data(),4,2*NB,o);} fclose(o);
 printf("%lld,%lld,%lld,%lld,%lld,%lld,%lld,%lld,%.3f,%.0f,%zu\n",lines,fills,orders,bad,gap,back,firstt,lastt,tot,usd,m.size()); }
