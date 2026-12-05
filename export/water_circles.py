import os,re,json,urllib.parse,html
X='/workspace/projects/obsidian/export/X';P=X+'/Posts'
RELS=[('God-with-nature','God ↔ Nature'),('nature-with-man','Nature ↔ Man'),('man-with-man','Man ↔ Man'),('man-with-God','Man ↔ God')]
DOMS=[('work','Work'),('family','Family'),('spirituality','Spirituality'),('sexuality','Sexuality'),('','Not yet placed')]
tree={r:{d:[] for d,_ in DOMS} for r,_ in RELS}
for f in sorted(os.listdir(P)):
    if not f.endswith('.md'):continue
    t=open(os.path.join(P,f),encoding='utf-8').read()
    def L(k):
        m=re.search(r'^'+k+r':\s*\[(.*?)\]',t,re.M);return [s.strip() for s in m.group(1).split(',') if s.strip()] if m else []
    g=re.search(r'\*\*Gist:\*\*\s*(.*)',t);gist=g.group(1) if g else f[:-3]
    rs=L('relationships') or ['man-with-man'];ds=L('domains') or ['']
    uri='obsidian://open?vault='+urllib.parse.quote('Obsidian Vault')+'&file='+urllib.parse.quote('X/Posts/'+f[:-3])
    for r in rs:
        for d in ds:
            if r in tree and d in tree[r]: tree[r][d].append({'name':gist[:90],'uri':uri,'value':1})
root={'name':'Christ — the whole','children':[{'name':rl,'children':[{'name':dl,'d':d,'children':tree[r][d]} for d,dl in DOMS if tree[r][d]] or [{'name':'(empty)','value':0.5}]} for r,rl in RELS]}
d3=open('/workspace/projects/obsidian/export/d3.min.js').read()
page=open('/workspace/projects/obsidian/export/water_template.html').read().replace('/*D3*/',d3).replace('/*DATA*/',json.dumps(root,ensure_ascii=False))
open(X+'/X Water Circles.html','w',encoding='utf-8').write(page)
