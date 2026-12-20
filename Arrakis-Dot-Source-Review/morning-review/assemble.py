from pathlib import Path
import json, re, html
p=Path(__file__).resolve().parent
sections=[json.loads(f.read_text()) for f in sorted((p/'stages').glob('*.json'))]
esc=lambda x:html.escape(str(x),quote=True)
ids=set(); nav=[]; body=[]
for si,s in enumerate(sections,1):
    sec=f's{si}'; nav.append(f'<a href="#{sec}">{esc(s["title"])}</a>')
    cards=[]
    for c in s['cards']:
        id=c['id']
        assert re.fullmatch('[a-z0-9-]+',id) and id not in ids,id
        ids.add(id)
        imgs=[]
        for a in c.get('images',[]):
            pic=(p/a['file']).resolve()
            assert pic.is_relative_to(p/'art') and pic.suffix=='.svg',pic
            imgs.append('<figure>'+pic.read_text()+'<figcaption>'+esc(a['caption'])+'</figcaption></figure>')
        refs=' · '.join(f'<a href="{esc(x["url"])}" target="_blank" rel="noopener noreferrer">{esc(x["label"])}</a>' for x in c.get('refs',[]) if x['url'].startswith('https://'))
        labels=["Really don't like","Don't like","Neutral","Like","Really like"]
        b=''.join(f'<button type="button" data-value="{i}" aria-pressed="false">{esc(v)}</button>' for i,v in enumerate(labels,1))
        cards.append(f'<article id="{id}" data-card="{id}"><div class="ct"><div class="eyebrow">{esc(c["kicker"])}</div><h3>{esc(c["title"])}</h3><p>{esc(c["summary"])}</p></div><div class="plates">{"".join(imgs)}</div><div class="ct detail"><p><b>Trade-off</b> {esc(c["trade"])}</p><p><b>Check in Codex</b> {esc(c["check"])}</p><p class="refs">{refs}</p><div class="ratings" role="group" aria-label="Rate {esc(c["title"])}">{b}</div><label class="choice"><input type="checkbox" data-shortlist> Shortlist for later (not a final choice)</label><label class="note">Notes <textarea rows="2" placeholder="What would you keep or change?"></textarea></label></div></article>')
    body.append(f'<section id="{sec}"><p class="eyebrow">STUDY {si:02}</p><h2>{esc(s["title"])}</h2><p class="intro">{esc(s["intro"])}</p><div class="cards">{"".join(cards)}</div></section>')
shell=(p/'shell.html').read_text()
(p/'Arrakis-Morning-Review.html').write_text(shell.replace('<!--NAV-->',''.join(nav)).replace('<!--BODY-->',''.join(body)))
print(f'{len(sections)} sections, {len(ids)} independently rateable cards')
