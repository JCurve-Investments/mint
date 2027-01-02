import requests,re,io,pyarrow.parquet as pq,sys
B='https://aws-public-blockchain.s3.us-east-2.amazonaws.com/'
S=requests.Session()
class H(io.RawIOBase):
    def __init__(s,u,n): s.u=u;s.n=n;s.p=0;s.b=0
    def readable(s):return True
    def seekable(s):return True
    def seek(s,o,w=0): s.p=o if w==0 else s.p+o if w==1 else s.n+o;return s.p
    def tell(s):return s.p
    def read(s,k=-1):
        if k<0:k=s.n-s.p
        r=S.get(s.u,headers={'Range':f'bytes={s.p}-{s.p+k-1}'}).content;s.p+=k;s.b+=k;return r
for c in ['transactions','token_transfers']:
  for y in ['2016-06-15','2017-12-15','2019-06-12','2021-05-12','2023-06-14','2025-06-11']:
    L=re.findall(r'<Key>([^<]+)</Key>.*?<Size>(\d+)</Size>',S.get(B+f'?list-type=2&prefix=v1.0/eth/{c}/date={y}/').text)
    tot=sum(int(n) for k,n in L)
    if not L: print(c,y,'none');continue
    k,n=L[0]; m=pq.ParquetFile(H(B+k,int(n))).metadata
    col={}
    for g in range(m.num_row_groups):
        for j in range(m.num_columns):
            q=m.row_group(g).column(j);col[q.path_in_schema]=col.get(q.path_in_schema,0)+q.total_compressed_size
    print(c,y,len(L),'files',round(tot/1e6,1),'MB; rows file0',m.num_rows,'rg',m.num_row_groups,{a:round(b/int(n),3) for a,b in col.items()},flush=True)
print(re.findall(r'<Prefix>([^<]+)</Prefix>',S.get(B+'?list-type=2&delimiter=/&prefix=v1.1/').text))
