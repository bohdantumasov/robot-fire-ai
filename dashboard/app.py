import sqlite3,os,time
from pathlib import Path
import streamlit as st
st.set_page_config(page_title='Fire Robot Monitor');st.title('Fire Robot — research monitor');st.warning('Демонстраційні моделі. Не для реального реагування на пожежі.')
path=Path(os.getenv('FIRE_DB',str(Path(__file__).resolve().parents[1]/'data/fire_system.db')))
if not path.exists():st.info('Запустіть монітор або вкажіть FIRE_DB.');st.stop()
with sqlite3.connect(f'file:{path}?mode=ro',uri=True) as db:
    nodes=db.execute('SELECT node,last_seen,hops,flags FROM nodes').fetchall();st.dataframe([{'node':n,'status':'OFFLINE' if time.time()-t>30 else 'RELAY' if h else 'ONLINE','sensor_ok':bool(f&1)} for n,t,h,f in nodes]);st.subheader('Події');st.dataframe(db.execute('SELECT * FROM fire_events ORDER BY started DESC LIMIT 100').fetchall());st.subheader('Останні показники');st.dataframe(db.execute('SELECT node,ts,temp,humidity,pressure,gas FROM sensor_data ORDER BY ts DESC LIMIT 100').fetchall())
if st.button('Оновити'):st.rerun()
