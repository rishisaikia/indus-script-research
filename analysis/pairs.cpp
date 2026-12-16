// Same scoring rule and city input. Each query gets its own training set.
#define main original_main
#include "cities.cpp"
#undef main
#include <set>
bool positions(const Pool& pool,const Text& t,int method){
 int n=t.size();
 vector<vector<double>> a(n,vector<double>(n));
 for(auto &u:pool){
   int m=u.size();
   if(m==1)continue;
   for(int j=0;j<m;j++){
    auto it=find(t.begin(),t.end(),u[j]);if(it==t.end())continue;
    for(int k=0;k<n;k++){
      double d=(1.*k/(n-1)-1.*j/(m-1))/.12;
      a[it-t.begin()][k]+=method==0?(k==j):method==1?(n-k==m-j):method==2?((n-k==m-j)+(k==j)):exp(-0.5*d*d);
    }
   }
 }
 vector<ll> best(1<<n,-1);best[0]=0;
 for(int mask=1;mask<(1<<n);mask++){
   int k=__builtin_popcount(mask)-1;
   int count=0;
   for(int j=0;j<n;j++)if(mask&(1<<j)){
     ll v=best[mask^(1<<j)]+llround(1e8*log1p(a[j][k]));
     if(v>best[mask]){best[mask]=v;count=1;}else if(v==best[mask])count++;
   }
   if(mask==(1<<(k+1))-1&&(count!=1||best[mask]!=best[mask^(1<<k)]+llround(1e8*log1p(a[k][k]))))return false;
 }
 return true;
}
int main(){
 mt19937 rng(53051);
 string ed,site;int ns,na,nt;
 cout<<"edition,site,base,n,city,left,right,both,relative,cut4,cut3,cut3_no_edges,retained3,cut3_margin,random_hits\n";
 cerr<<"edition,site,mode,trial,hit,denominator\n";
 while(cin>>ed>>site>>ns>>na>>nt){
  vector<string> ids;auto city=readpool(ns),all=readpool(na),test=readpool(nt,&ids);
  vector<vector<int>> reps(3,vector<int>(999));
  for(int i=0;i<nt;i++){
    auto &t=test[i];Pool v,h;
    for(auto &u:city){
      set<int> common;
      for(int x:u)if(find(t.begin(),t.end(),x)!=t.end())common.insert(x);
      if(common.size()<4)h.push_back(u);
      if(common.size()<3)v.push_back(u);
    }
    learn(city);int obs=score(t).hit;learn(city,-1);
    cout<<ed<<','<<site<<','<<ids[i]<<','<<t.size()<<','<<obs;
    for(int j=0;j<4;j++)cout<<','<<positions(city,t,j);
    learn(h);cout<<','<<score(t).hit;learn(h,-1);
    learn(v);auto z=score(t,true,1,t.size()>=9&&score(t).hit);
    cout<<','<<z.hit<<','<<score(t,false).hit<<','<<v.size()<<','<<z.margin;learn(v,-1);
    // Only counts involving the supplied signs or boundary affect scoring.
    // Project all other signs to 1000, leaving lengths, denominator and column counts fixed.
    bool keep[B]={};for(int x:t){if(x>=1000)abort();keep[x]=true;}
    map<int,vector<int>> bins;
    for(int j=0;j<int(v.size());j++){
      bins[v[j].size()].push_back(j);
      for(int &x:v[j])if(!keep[x])x=1000;
    }
    int random_hits=0;
    Pool train=v;
    for(int mode=1;mode<=3;mode++)for(int r=0;r<999;r++){
      for(auto &item:bins){
        auto &idx=item.second;int m=item.first;
        for(int j=0;j<m;){
          int width=(mode==1||(mode==3&&j==0))?1:min(2,m-j);
          auto order=idx;shuffle(order.begin(),order.end(),rng);
          for(size_t b=0;b<idx.size();b++)for(int k=j;k<j+width;k++)train[idx[b]][k]=v[order[b]][k];
          j+=width;
        }
      }
      learn(train);int ok=score(t).hit;learn(train,-1);
      reps[mode-1][r]+=ok;
      if(mode==1)random_hits+=ok;
    }
    cout<<','<<random_hits<<endl;
  }
  for(int m=0;m<3;m++)for(int r=0;r<999;r++)
    cerr<<ed<<','<<site<<','<<m+1<<','<<r<<','<<reps[m][r]<<','<<nt<<'\n';
 }
 return 0;
}
