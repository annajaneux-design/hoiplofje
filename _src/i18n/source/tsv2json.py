import json,re,sys
en=json.load(open('/home/claude/hoiplofje/_src/i18n/en.json'))
lang=sys.argv[1]
out={};bad=0
for line in open(f'tr/{lang}.tsv',encoding='utf-8'):
  line=line.rstrip('\n')
  if not line.strip(): continue
  i,txt=line.split('|',1)
  if i not in en: print('UNKNOWN',i); bad+=1; continue
  ph=lambda s: sorted(re.findall(r'</?\d+/?>',s))
  if ph(en[i])!=ph(txt): print('PLACEHOLDERS',i,en[i][:60],'||',txt[:60]); bad+=1
  out[i]=txt
miss=[i for i in en if i not in out and i!='711e6ef935']
print(lang,'translated',len(out),'missing',len(miss),miss[:5],'problems',bad)
json.dump(out,open(f'/home/claude/hoiplofje/_src/i18n/{lang}.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
