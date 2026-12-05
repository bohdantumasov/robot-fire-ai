FEATURES=['temp','humidity','pressure','gas','temp_delta','gas_delta','temp_mean','humidity_mean']
def features(rows):
    if not rows:raise ValueError('no samples')
    a,b=rows[0],rows[-1]
    return [b['temp'],b['humidity'],b['pressure'],b['gas'],b['temp']-a['temp'],b['gas']-a['gas'],sum(x['temp'] for x in rows)/len(rows),sum(x['humidity'] for x in rows)/len(rows)]
