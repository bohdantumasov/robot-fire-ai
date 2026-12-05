"""Synthetic smoke-test data only. No scientific claims or deployment authorization."""
import csv,json
import numpy as np,joblib,sklearn
from sklearn.ensemble import RandomForestClassifier,RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score,mean_absolute_error
from src.ai.feature_extraction import FEATURES
import config

def train():
    rng=np.random.default_rng(42); n=800
    t=rng.uniform(12,75,n); h=rng.uniform(15,95,n); p=rng.uniform(960,1040,n);g=rng.uniform(0,16000,n);dt=rng.uniform(-4,20,n);dg=rng.uniform(-500,6000,n)
    x=np.column_stack([t,h,p,g,dt,dg,t-dt/2,h+rng.normal(0,2,n)])
    score=(t-35)/25+(g-4000)/9000+dt/18-h/130
    fire=(score>0.7).astype(int);risk=np.where(score>1.4,'high',np.where(score>0.4,'medium','low'))
    spread=np.column_stack([np.clip(score*k,0,10) for k in (0.5,1.5,2.5)]) # unitless synthetic index, not geographic spread
    ready=((score>0.7)&(score<1.5)).astype(int) # placeholder, not a safe readiness model
    config.MODEL_DIR.mkdir(exist_ok=True); (config.ROOT/'datasets').mkdir(exist_ok=True)
    with (config.ROOT/'datasets/synthetic_demo.csv').open('w',newline='') as f:
        writer=csv.writer(f);writer.writerow(FEATURES+['fire','risk','spread_60','spread_300','spread_600','ready']);writer.writerows([list(a)+[b,c,*d,e] for a,b,c,d,e in zip(x,fire,risk,spread,ready)])
    metrics={};a,b=train_test_split(np.arange(n),test_size=.25,random_state=42)
    for name,y,reg in [('fire_detection',fire,False),('fire_spread_prediction',spread,True),('fire_risk_assessment',risk,False),('suppression_readiness',ready,False)]:
        model=(RandomForestRegressor if reg else RandomForestClassifier)(n_estimators=24,max_depth=6,random_state=42,n_jobs=1)
        model.fit(x[a],y[a]);joblib.dump(model,config.MODEL_DIR/(name+'.joblib'),compress=3)
        metrics[name]={'MAE' if reg else 'accuracy':float(mean_absolute_error(y[b],model.predict(x[b])) if reg else accuracy_score(y[b],model.predict(x[b])))}
    (config.MODEL_DIR/'metadata.json').write_text(json.dumps({'synthetic':True,'features':FEATURES,'sklearn':sklearn.__version__,'horizons_s':[60,300,600]},indent=2))
    (config.ROOT/'results').mkdir(exist_ok=True);(config.ROOT/'results/synthetic_metrics.json').write_text(json.dumps(metrics,indent=2))
if __name__=='__main__':train()
