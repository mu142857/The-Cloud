import sys; from 动图 import *
T=sys.argv[1]; W=Image.new('RGB',(1920,1500),(0,0,0)); J={e['pic'][:-4]:e for e in json.loads((FO/'火.json').read_text())}
for r,(名,b,h,x,y,w,ht) in enumerate((('面铺炉火','sand_huaishu','mian',224,320,130,88),('糖铺炉火','sand_ji_s2','tang',6690,230,164,92))):
    底图_=屋底(b,h,x,y,w,ht)
    for j,n in enumerate((0,2,4,6,8,10)): W.paste(放(底图_.copy(),J[名],n,x,y).convert('RGB').resize((636,int(636*ht/w)),0),(j%3*640,(r*2+j//3)*(372)))
W.save(T)
