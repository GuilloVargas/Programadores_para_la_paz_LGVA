import requests, time
s = requests.Session()
s.cookies.set('MoodleSession', 'sr02c70l06oir91pimm6ocl3un', domain='udecartagena.com')
for g in [497, 498, 499]:
    r = s.get('https://udecartagena.com/report/log/index.php', params={'chooselog':1,'id':8,'group':g,'download':'csv','logreader':'logstore_standard','edulevel':-1}, timeout=60)
    lines = r.text.strip().split('\n')
    print(f'Group {g}: {len(lines)} lineas')
    print(lines[1][:100] if len(lines)>1 else 'vacio')
    time.sleep(3)
