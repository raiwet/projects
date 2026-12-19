import re
def two_col(body):
    # Settings and Guide: each topic (an h3 and what follows it) in its own section, so on a computer they sit in two columns without splitting
    def wrap(m):
        head,ind,inner,end=m.group(1),m.group(2),m.group(3),m.group(4)
        chunks=re.split(r'(?=^'+ind+r'<h3[ >])',inner,flags=re.M)
        out=''
        for c in chunks:
            if not c.strip(): continue
            c=c.rstrip('\n')+'\n'
            out+=ind+'<section class="part">\n'+c+ind+'</section>\n'  # not re-indented: that would change what's inside <pre>
        return head+out+end
    for d in ('settings','guide'):
        body=body.replace(f'<dialog id="{d}" aria-labelledby',f'<dialog id="{d}" class="two-col" aria-labelledby')
        body=re.sub(r'(<dialog id="'+d+r'"[^>]*>\n\t+<div class="dialog-head">.*?\n(\t+)\t?<div class="dialog-body">\n)',lambda m:m.group(0),body)
        m=re.search(r'(<dialog id="'+d+r'"[^>]*>\n[^\n]*\n(\t+)<div class="dialog-body">\n)(.*?)(\n?\2</div>\n\t+</dialog>)',body,re.S)
        if m:
            ind=m.group(2)+'\t'
            class M: pass
            mm=M(); 
            g=(m.group(1),ind,m.group(3)+'\n',m.group(4).lstrip('\n'))
            body=body[:m.start()]+wrap(type('X',(),{'group':lambda s,i:g[i-1]})())+body[m.end():]
    return body

def make(slug,title,desc,light,dark,comment,css,body,scripts,group='personal'):
    t=open('./docs/tools/link-cleaner/index.html').read()
    t=t[:t.index('	<body>')]
    t=re.sub(r'<!--\n.*?\n-->',lambda m:'<!--\n'+comment+'\n-->',t,count=1,flags=re.S)
    t=re.sub(r'<title>.*?</title>','<title>'+title+'</title>',t)
    t=re.sub(r'(name="description" content=")[^"]*',lambda m:m.group(1)+desc,t)
    t=t.replace('#1463c7',light).replace('#6cabff',dark).replace('/link-cleaner.png','/'+slug+'.png').replace('/link-cleaner.svg','/'+slug+'.svg')
    t=re.sub(r'\n\t\t<link rel="stylesheet" href="\.\./\.\./assets/css/popup\.css">|\n\t\t<script defer src="\.\./\.\./assets/js/popup\.js"></script>[^\n]*','',t)  # trackers carry their own pop-up code
    body=two_col(body)
    a=t.index('			#out {');b=t.index('		</style>');t=t[:a]+css+t[b:]
    open(f'./docs/{group}/{slug}/index.html','w').write(t+'	<body>\n'+body+scripts+'	</body>\n</html>\n')
