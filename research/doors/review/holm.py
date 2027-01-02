import pandas as pd,re,numpy as np; from scipy.stats import norm
D='/home/user/mint/research/doors/'; L=pd.concat([pd.read_csv(D+f'{d}/LEDGER.csv').assign(team=d) for d in('panel','facts','options')]); print(len(L),'rows',L.team.value_counts().to_dict())
# value and error read by hand from each row: (value - chance, error). Rows with several readings give one line each
V={'H1':[(.027-.034,.047)],'H1-late':[(.045+.049,.074)],'H1-12m':[(-.040+.018,.090)],'H1-win':[(.024,.039),(.041,.0435),(.078,.048)],'H1-grp':[(-.027,.051),(-.031,.051),(-.017,.051)],'H1-L':[(.28,.59),(.29,1.13),(.17,1.17),(-3.15,3.49)],'H1b':[(-.003,.052),(.043,.083)],'H1c':[('p',.018)],'P1':[(-.099,.058)],'P2':[(.764,.176)],'P3':[(.125,.195)],'P4':[(-.264,.158)],'P5':[(.941,.395)],'P6':[(.174,.613)],'S1':[(-.053,.058)],'S2':[(.165,.172)],'S3':[(.289,.105)],'S3c':[(.165,.080)],'S4':[(-.147,.045)],'M4':[(-.11,.19)],
'FA-F1':[(.051,.032)],'FA-F2':[(.034,.021)],'FA-F3':[(.018,.022)],'FA-F4':[(.076,.034)],'FA-F4w':[(.08,.84),(-1.12,1.15),(-.18,.58)],'FA-F5':[(.076,.029)],'FA-F5w':[(.46,.59),(-.03,.47)],'FA-F5s':[(.080,.027)],'FA-F6':[(.014,.042)],'FA-F7':[(.006,.224)],'FA-S1':[(.016,.027)],'FA-S2':[(-.027,.016)],'FA-x1':[(.048,.030),(-.016,.031),(.012,.031),(.064,.034)],'FA-x2':[(.109,.035),(.018,.038),(.042,.031),(.017,.033),(-.022,.033),(.035,.033),(-.032,.033)],'FA-x3':[(.067,.021)],'FA-x4':[(-.006,.035),(.034,.035),(0,.020),(-.006,.035),(.035,.035),(.081,.032),(.043,.045)],'FA-x5':[(.58,.19),(.56,.25),(.53,.28),(.92,.30)],
'D8-Ma':[(.08,.11)],'D8-Mb':[(-.05,.08)],'D8-M2a':[(.14,.11)],'D8-D1':[(.82,.42)],'D8-D2':[],'D8-S1':[(-.05,1.94)],'D8-S2':[(-1.43,.39)],'D8-S3':[(.45,.08)],'D8-O1':[(-.49,.25)],'D8-O2':[(-.11,.10)]}
R=[]
for i in L.id:
    v=V.get(i)
    if not v: print('no usable error:',i); continue
    for n,(a,e) in enumerate(v): R.append((i+('' if len(v)==1 else f'.{n+1}'),np.nan if a=='p' else a/e,e if a=='p' else 2*norm.sf(abs(a/e))))
def holm(R):
    R=sorted(R,key=lambda r:r[2]); h=0; O=[]
    for k,r in enumerate(R): h=max(h,min(1,(len(R)-k)*r[2])); O.append(r+(h,))
    return pd.DataFrame(O,columns='row t p holm'.split())
# one look per ledger row (smallest p of the row, as the row's claim)
B={}
for r in R: k=r[0].split('.')[0]; B[k]=min(B.get(k,r),r,key=lambda z:z[2])
print('all readings',len(R)); print(holm(R).head(14).round(4).to_string()); print('one reading a row',len(B)); print(holm(list(B.values())).head(14).round(4).to_string())
# my own numbers put in place of theirs for the rebuilt rows
M={'P1':(-.097,.063),'P2':(.747,.202),'P3':(.124,.183),'P4':(-.243,.158),'S3':(.290,.096),'S3c':(.165,.093),'FA-F5':(.079,.029),'FA-F4':(.091,.035),'D8-Ma':(.09,.11),'D8-Mb':(-.04,.08),'H1':(.013,.047)}
Q=[(r[0],M[r[0]][0]/M[r[0]][1],2*norm.sf(abs(M[r[0]][0]/M[r[0]][1]))) if r[0] in M else r for r in R]; print('with my numbers'); print(holm(Q).head(10).round(4).to_string())
