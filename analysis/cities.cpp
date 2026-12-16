// Independent subset optimisation for distinct signs. No original positions used for fitting.
#include <algorithm>
#include <iostream>
#include <vector>
#include <map>
#include <random>
#include <cmath>
#include <string>
using namespace std;
using ll=long long;
using Text=vector<int>;
using Pool=vector<Text>;
const int B=1001;
int ngram[B][B]={},freq[B]={},tot=0;
void learn(const Pool& v,int delta=1){
 for(const auto& t:v){
   int prev=0;
   for(int x:t){ngram[prev][x]+=delta;freq[x]+=delta;tot+=delta;prev=x;}
   ngram[prev][0]+=delta;freq[0]+=delta;tot+=delta;
 }
}
struct Result{int hit;ll margin;};
ll w[12][12],dp[2048][11];
Result score(const Text& t,bool edge=true,double alpha=1.0,bool brute=false){
 int n=t.size(),e=(1<<n)-1;
 for(int i=0;i<=n;i++)for(int j=0;j<=n;j++){
  int a=i==n?0:t[i],b=j==n?0:t[j];
  w[i][j]=(!edge&&(i==n||j==n))?0:llround(1e8*log1p(ngram[a][b]*(tot+1000.)/(alpha*(freq[b]+1))));
 }
 ll gold=w[n][0]+w[n-1][n];
 for(int i=1;i<n;i++) gold+=w[i-1][i];
 // For a true optimum, none of its prefixes ending at the same sign may have a better or tied path.
 ll prefix=w[n][0];bool ok=true;
 for(int mask=1;mask<=e;mask++){
  for(int f=mask;f;f&=f-1){
   int j=__builtin_ctz(f),rem=mask^(1<<j);
   ll best=rem?-1:w[n][j];int count=1;
   for(int s=rem;s;s&=s-1){
    int i=__builtin_ctz(s);ll cur=dp[rem][i]+w[i][j];
    if(cur>best){best=cur;count=1;}else if(cur==best)count++;
   }
   dp[mask][j]=best;
   if(mask==(1<<(j+1))-1){
    if(j)prefix+=w[j-1][j];
    if(best!=prefix||count>1){ok=false;if(!brute)return {0,0};}
   }
  }
 }
 for(int j=0;j<n-1;j++)if(dp[e][j]+w[j][n]>=gold)ok=false;
 ll margin=0;
 if(brute){
   Text p(n);for(int i=0;i<n;i++)p[i]=i;
   ll rival=-1;
   while(next_permutation(p.begin(),p.end())){
    ll cur=w[n][p[0]]+w[p.back()][n];
    for(int i=1;i<n;i++)cur+=w[p[i-1]][p[i]];
    rival=max(rival,cur);
   }
   margin=gold-rival;if((margin>0)!=ok)abort();
 }
 return {ok,margin};
}
Pool readpool(int size,vector<string>* ids=nullptr){
 Pool p(size);
 for(auto& t:p){int n;cin>>n;t.resize(n);for(auto& x:t){cin>>x;if(x<=0||x>=B)abort();}
 if(ids){string id;cin>>id;ids->push_back(id);}}
 return p;
}
int main(){
 mt19937 rng(51652);
 string ed,site;int ns,na,nt;
 cout<<"edition,site,mode,trial,hit,denominator,nine,eleven\n";
 cerr<<"edition,site,base,n,all,city,no_edges,alpha_01,alpha_10,margin_1e8,all_margin_1e8,deleted,loss_indexes\n";
 while(cin>>ed>>site>>ns>>na>>nt){
  vector<string> ids;auto city=readpool(ns),all=readpool(na),test=readpool(nt,&ids);
  vector<Result> res;
  learn(all); for(auto& t:test)res.push_back(score(t,true,1,t.size()>=9&&score(t).hit));learn(all,-1);
  learn(city);
  for(int i=0;i<nt;i++){
   auto& t=test[i];auto z=score(t,true,1,t.size()>=9&&score(t).hit);
   int broken=0;string lost;
   if(z.hit&&t.size()>=9){
    for(size_t j=0;j<city.size();j++){
     Pool v{city[j]};learn(v,-1);
     if(!score(t).hit){broken++;lost+=to_string(j)+" ";}
     learn(v);
    }
   }
   cerr<<ed<<','<<site<<','<<ids[i]<<','<<t.size()<<','<<res[i].hit<<','<<z.hit<<','<<score(t,false).hit<<','<<score(t,true,.1).hit<<','<<score(t,true,10).hit<<','<<z.margin<<','<<res[i].margin<<','<<broken<<','<<lost<<'\n';
  }
  learn(city,-1);
  map<int,vector<int>> bins;for(int i=0;i<ns;i++)bins[city[i].size()].push_back(i);
  for(int mode=0;mode<=3;mode++){
   for(int r=0;r<(mode?999:1);r++){
    Pool train=city;
    if(mode)for(auto& item:bins){
     auto& idx=item.second;int m=item.first;
     for(int j=0;j<m;){
      int width=(mode==1||(mode==3&&j==0))?1:min(2,m-j);
      auto order=idx;shuffle(order.begin(),order.end(),rng);
      for(size_t i=0;i<idx.size();i++)for(int k=j;k<j+width;k++)train[idx[i]][k]=city[order[i]][k];
      j+=width;
     }
    }
    learn(train);int found=0,nine=0,eleven=0;
    for(auto& t:test)if(score(t).hit){found++;nine+=t.size()==9;eleven+=t.size()==11;}
    learn(train,-1);
    cout<<ed<<','<<site<<','<<mode<<','<<r<<','<<found<<','<<nt<<','<<nine<<','<<eleven<<'\n';
   }
  }
 }
 return 0;
}
