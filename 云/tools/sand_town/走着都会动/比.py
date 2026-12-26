import json
a={tuple(q['框']):q for q in json.load(open('闹_旧.json'))}; b={tuple(q['框']):q for q in json.load(open('闹.json'))}; w=json.load(open('重.json'))
print('没有闹、却变静的'); [print(b[k]['近'],a[k]['静'],b[k]['静'],[n for n in a[k]['看得见'] if '风' in w.get(n,{}).get('全',{})]) for k in a if a[k]['最多']<=3 and b[k]['静']>a[k]['静']+.001]
print('变闹', [(b[k]['近'],a[k]['超三'],b[k]['超三']) for k in a if b[k]['超三']>a[k]['超三']+.001])
