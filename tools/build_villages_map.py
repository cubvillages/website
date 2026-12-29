import json, re, html

SITE = '/home/claude/website'
XY = json.load(open('/home/claude/website/tools/villages_xy.json', encoding='utf-8'))
HE2AR = json.load(open('/home/claude/website/tools/villages_he2ar.json', encoding='utf-8'))

META = json.load(open(f'{SITE}/tools/villages_meta.json', encoding='utf-8'))
V = META['V']
STATUS_KEY = {'לא מוכרים': 'u', 'מוכרים (אל־קסום ונווה מדבר)': 'r', 'בהליכי הכרה או הקמה': 'p', 'הוחרבו': 'd'}
status = {}
for g, names in V.items():
    for n in names:
        status[n] = STATUS_KEY[g]

EN = {
 'אם נמילה': 'Umm Nmilah', 'אם רתאם': 'Umm Rattam', 'אום אלבדון': 'Umm Badun', 'אז־זערורה': "Az-Za'arura",
 'אז־זרנוג': 'Az-Zarnug', 'אל־באט': 'Al-Bat', 'אל־באט אל־ע׳רבי': 'Al-Bat al-Gharbi', 'אל־באטל': 'Al-Batil',
 'אל־בחירה': 'Al-Bhira', 'אל־בקיעה': "Al-Buqay'a", 'אל־ג׳ורף': 'Al-Jurf', 'גטמאת': 'Al-Gatamat',
 'אל־מטהר': 'Al-Mtahhar', 'אל־גרין (אל־עוקבי)': 'Al-Grin (Al-Uqbi)', 'אל־מד׳בח': 'Al-Madhbah',
 'אל־מכימן': 'Al-Mkimin', 'אל־מסאעדיה': "Al-Msa'adiyya", 'אל־סרה': 'As-Sirra', 'אל־ע׳זה': 'Al-Ghazza',
 'אלע׳רה': 'Al-Gharra', 'ארואיס': 'Al-Ruways', 'אס־סדיר': 'As-Sdir', 'באט אל־סראיעה': "Bat as-Saraya'a",
 'ביר אל־חמאם': 'Bir al-Hamam', 'ביר אל־משאש': 'Bir al-Mshash', 'דחייה': 'Dhahiyya',
 'ואדי אל־משאש': 'Wadi al-Mshash', 'ח׳רבת אל־וטן': 'Khirbet al-Watan', 'ראס ג׳ראבא': 'Ras Jraba',
 'טויל אבו ג׳רול': 'Twayyil Abu Jarwal', 'נחל אריכא': 'Wadi Ariha', 'נחל חווה': 'Nahal Hava',
 'סהל אלבגאר': 'Al-Baggar', 'סוואווין': 'Swawin', 'עווג׳אן': 'Awajan', 'עתיר': 'Atir',
 'תל אל־מלח': 'Tal al-Malah', 'אום בטין': 'Umm Batin', 'א־סייד': 'As-Sayyid', 'דריג׳את': 'Drijat',
 'כוחלה': 'Kuhla', 'מולדה': "Sa'wa (Molada)", 'מכחול': 'Makhul', 'תראבין א־צאנע': "Tarabin as-Sani'",
 'אבו תלול': 'Abu Tlul', 'ביר הדאג׳': 'Bir Haddaj', 'קסר א־סר': 'Qasr as-Sirr', 'ח׳שם זנה': 'Khashim Zanna',
 'עבדה': 'Abda', 'רח׳מה': 'Rakhama', 'ואדי אן־נעם': "Wadi an-Na'am", 'אל־פורעה': "Al-Fur'a",
 'אל־עראקיב': 'Al-Araqib', 'אל־פוח׳ארי': 'Al-Fukhari', 'כרכור': 'Karkur',
 'אל־מזרעה (אל־שהבא)': "Al-Mazra'a (Ash-Shahba)", 'אל־חומרה': 'Al-Humra', 'ח׳רבת זבאלה': 'Khirbet Zabbala',
 'א־סר': 'As-Sirr', 'תל ערד מזרח': 'Tal Arad East', 'אבו קרינאת (אם מתנאן)': 'Abu Qrenat (Umm Mitnan)',
 'תל ערד מערב': 'Tal Arad West', 'אום אל־חיראן': 'Umm al-Hiran',
}
assert set(EN) == set(XY), set(XY) ^ set(EN)

# 2024 council table (estimates). 'with' = shared figure with another point on the map
POP = {
 'דחייה': 1100, 'ח׳רבת זבאלה': 1200, 'אם נמילה': 2200, 'עווג׳אן': 2750, 'אל־מכימן': 1200, 'באט אל־סראיעה': 800,
 'מולדה': 5200, 'ח׳רבת אל־וטן': 4000, 'עתיר': 1200, 'אלע׳רה': 3500, 'אל־גרין (אל־עוקבי)': 1000, 'אום בטין': 5000,
 'אל־באט אל־ע׳רבי': 500, 'אל־חומרה': 800, 'תל אל־מלח': 700, 'אל־בחירה': 1800, 'אל־ע׳זה': 550, 'כוחלה': 500,
 'דריג׳את': 1050, 'אל־סרה': 1200, 'אז־זערורה': 2900, 'אל־פורעה': 3900, 'ביר אל־חמאם': 2100, 'אז־זרנוג': 5000,
 'ביר אל־משאש': 2500, 'סוואווין': 650, 'אל־מד׳בח': 1500, 'ח׳שם זנה': 3000, 'אבו תלול': 4000, 'ואדי אל־משאש': 900,
 'א־סר': 2100, 'ואדי אן־נעם': 15000, 'אל־מזרעה (אל־שהבא)': 580, 'אם רתאם': 1500, 'רח׳מה': 2500, 'קסר א־סר': 3000,
 'אבו קרינאת (אם מתנאן)': 4050, 'ביר הדאג׳': 6000, 'אס־סדיר': 550, 'כרכור': 2500,
}
SHARED = {  # name -> (figure, partner)
 'גטמאת': (1250, 'אל־מטהר'), 'אל־מטהר': (1250, 'גטמאת'),
 'תל ערד מזרח': (850, 'תל ערד מערב'), 'תל ערד מערב': (850, 'תל ערד מזרח'),
 'עבדה': (1600, 'סהל אלבגאר'), 'סהל אלבגאר': (1600, 'עבדה'),
}

CITIES_HE = META['cities_he']
CITIES_AR = META['cities_ar']
CITIES_EN_NAMES = ['Beersheba', 'Dimona', 'Arad', 'Yeruham', 'Ofakim', 'Netivot', 'Sderot', 'Kiryat Gat', 'Rahat',
                   'Hura', 'Kuseife', 'Tel Sheva', "Ar'ara BaNegev", 'Lakiya', 'Segev Shalom']
CITIES_EN = [[n, c[1], c[2]] for n, c in zip(CITIES_EN_NAMES, CITIES_HE)]

L = {
 'he': dict(
  dir='rtl', pre='/', title='מפת הכפרים | המועצה למען הכפרים הבדואיים הלא מוכרים',
  desc='כל הכפרים הבדואיים בנגב על מפה אחת: איפה הם נמצאים, מה מעמדם וכמה תושבים חיים בהם',
  kick='מפת הכפרים', h1='הכפרים הבדואיים בנגב', lead='איפה הם נמצאים, מה מעמדם וכמה תושבים חיים בהם. לחצו על כפר כדי לראות את הפרטים',
  search='חפשו כפר', nores='לא נמצא כפר בשם הזה',
  st={'u': 'לא מוכר', 'r': 'מוכר (אל־קסום ונווה מדבר)', 'p': 'בהליכי הכרה או הקמה', 'd': 'הוחרב'},
  stp={'u': 'לא מוכרים', 'r': 'מוכרים (אל־קסום ונווה מדבר)', 'p': 'בהליכי הכרה או הקמה', 'd': 'הוחרבו'},
  pop='כ-{n} תושבים', popshared='כ-{n} תושבים יחד עם {p}', popna='אין אומדן אוכלוסייה',
  councils='המועצות האזוריות המוצעות', close='סגירה',
  ctitle='המועצות האזוריות המוצעות', ctext='לפי תוכנית המועצה, הכפרים יצורפו לשלוש מועצות אזוריות בדואיות מורחבות: אל־קסום, נווה מדבר ומועצה חדשה בבקעת באר שבע. השרטוט להמחשה בלבד, וגבולותיו אינם מדויקים',
  cimgalt='שרטוט המועצות האזוריות המוצעות: אל־קסום, בקעת באר שבע ונווה מדבר', clink='לתוכנית המועצות האזוריות',
  listh='כל הכפרים', src='מספרי התושבים: אומדן המועצה, 2024. המעמד מעודכן לנובמבר 2026. צילום אוויר: Esri, Vantor, Earthstar Geographics',
  maparia='מפת צילום אוויר של הכפרים הבדואיים בנגב', lang='שפה',
  nav='מפת הכפרים', planhref='/plan/', all='הכל', filter='סינון לפי מעמד', zoomin='התקרבו כדי לראות את שמות הכפרים'),
 'ar': dict(
  dir='rtl', pre='/ar/', title='خريطة القرى | المجلس من أجل القرى البدوية غير المعترف بها',
  desc='كل القرى البدوية في النقب على خريطة واحدة: أين تقع، ما مكانتها وكم يسكن فيها',
  kick='خريطة القرى', h1='القرى البدوية في النقب', lead='أين تقع، ما مكانتها وكم يسكن فيها. اضغطوا على قرية لرؤية التفاصيل',
  search='ابحثوا عن قرية', nores='لم نجد قرية بهذا الاسم',
  st={'u': 'غير معترف بها', 'r': 'معترف بها (القسوم ونافيه مدبار)', 'p': 'في طور الاعتراف أو الإقامة', 'd': 'مُهدَّمة'},
  stp={'u': 'غير معترف بها', 'r': 'معترف بها (القسوم ونافيه مدبار)', 'p': 'في طور الاعتراف أو الإقامة', 'd': 'مُهدَّمة'},
  pop='نحو {n} نسمة', popshared='نحو {n} نسمة مع {p}', popna='لا يوجد تقدير لعدد السكان',
  councils='المجالس الإقليمية المقترحة', close='إغلاق',
  ctitle='المجالس الإقليمية المقترحة', ctext='وفق خطة المجلس، تنضم القرى إلى ثلاثة مجالس إقليمية بدوية موسّعة: القسوم ونافيه مدبار ومجلس جديد في سهل بئر السبع. الرسم توضيحي فقط وحدوده غير دقيقة',
  cimgalt='رسم المجالس الإقليمية المقترحة: القسوم وسهل بئر السبع ونافيه مدبار', clink='إلى خطة المجالس الإقليمية',
  listh='كل القرى', src='أعداد السكان: تقدير المجلس، 2024. المكانة محدّثة حتى تشرين الثاني 2026. صورة جوية: Esri, Vantor, Earthstar Geographics',
  maparia='خريطة صور جوية للقرى البدوية في النقب', lang='اللغة',
  nav='خريطة القرى', planhref='/ar/plan/', all='الكل', filter='تصفية حسب المكانة', zoomin='قرّبوا الخريطة لرؤية أسماء القرى'),
 'en': dict(
  dir='ltr', pre='/en/', title='Village Map | The Council for the Unrecognized Bedouin Villages',
  desc='All the Bedouin villages in the Negev on one map: where they are, their status and how many people live there',
  kick='Village Map', h1='The Bedouin villages of the Negev', lead='Where they are, their status and how many people live there. Tap a village to see the details',
  search='Search for a village', nores='No village by that name',
  st={'u': 'Unrecognized', 'r': 'Recognized (Al-Kasom and Neve Midbar)', 'p': 'Recognition or establishment underway', 'd': 'Destroyed'},
  stp={'u': 'Unrecognized', 'r': 'Recognized (Al-Kasom and Neve Midbar)', 'p': 'Recognition or establishment underway', 'd': 'Destroyed'},
  pop='About {n} residents', popshared='About {n} residents, together with {p}', popna='No population estimate',
  councils='Proposed regional councils', close='Close',
  ctitle='The proposed regional councils', ctext="Under the Council's plan, the villages would join three expanded Bedouin regional councils: Al-Kasom, Neve Midbar and a new council in the Beersheba Valley. The drawing is for illustration only and its borders are not exact",
  cimgalt='Drawing of the proposed regional councils: Al-Kasom, Beersheba Valley and Neve Midbar', clink='To the Regional Councils Plan',
  listh='All villages', src="Population figures: Council estimate, 2024. Status updated to November 2026. Aerial imagery: Esri, Vantor, Earthstar Geographics",
  maparia='Aerial map of the Bedouin villages in the Negev', lang='Language',
  nav='Village Map', planhref='/en/plan/', all='All', filter='Filter by status', zoomin='Zoom in to see the village names'),
}
COLORS = {'u': '#B8451F', 'r': '#2F6B2A', 'p': '#C58A00', 'd': '#6B6B6B'}


def name(he, lg):
    return he if lg == 'he' else HE2AR[he] if lg == 'ar' else EN[he]


def popline(he, lg):
    t = L[lg]
    if status.get(he) == 'd':
        return ''
    if he in POP:
        return t['pop'].format(n=f'{POP[he]:,}')
    if he in SHARED:
        n, p = SHARED[he]
        return t['popshared'].format(n=f'{n:,}', p=name(p, lg))
    return t['popna']


def build(lg):
    t = L[lg]; pre = t['pre']
    base = open(f'{SITE}{pre}privacy/index.html', encoding='utf-8').read()
    head_end = base.index('</head>')
    head = base[:head_end]
    head = re.sub(r'<title>[^<]*</title>', f'<title>{html.escape(t["title"])}</title>', head)
    head = head.replace('privacy/', 'villages-map/')
    head = re.sub(r'\n\.policy[^\n]*', '', head)
    og = (f'<meta name="description" content="{html.escape(t["desc"])}">\n'
          f'<meta property="og:title" content="{html.escape(t["kick"])}">\n'
          f'<meta property="og:description" content="{html.escape(t["desc"])}">\n'
          f'<meta property="og:image" content="https://negevvillages.org/assets/img/share-logo.jpg">\n'
          f'<meta property="og:url" content="https://negevvillages.org{pre}villages-map/">\n'
          '<meta name="twitter:card" content="summary_large_image">\n'
          '<link rel="stylesheet" href="/assets/leaflet/leaflet.css">\n'
          '<script src="/assets/leaflet/leaflet.js"></script>\n')
    head = head.replace('<link rel="icon"', og + '<link rel="icon"', 1)
    head += CSS.replace('DIR', t['dir']) + '\n'
    body = base[head_end:]
    mstart = body.index('<main id="top">'); mend = body.index('</main>') + len('</main>')
    pre_main = body[:mstart]; post_main = body[mend:]
    # language switch and nav current
    pre_main = pre_main.replace('privacy/', 'villages-map/')
    post_main = post_main.replace(f'href="{pre}villages-map/"', f'href="{pre}privacy/"')  # footer keeps privacy link
    pre_main = re.sub(r'<a href="' + re.escape(pre) + r'villages-map/" style="([^"]*)font-weight: 500; color: #3B1D12',
                      lambda m: f'<a href="{pre}villages-map/" aria-current="page" style="{m.group(1)}font-weight: 800; color: #B8451F', pre_main)
    assert f'href="{pre}villages-map/" aria-current="page"' in pre_main, lg

    data = [{'n': name(h, lg), 'he': h, 's': status.get(h, 'u'), 'c': XY[h], 'p': popline(h, lg)} for h in XY]
    coll = {'he': 'he', 'ar': 'ar', 'en': 'en'}[lg]
    data.sort(key=lambda d: d['n'])
    cities = CITIES_HE if lg == 'he' else CITIES_AR if lg == 'ar' else CITIES_EN
    legend = f'<li><button type="button" data-s="all" aria-pressed="true" class="on">{t["all"]}</button></li>' + ''.join(f'<li><button type="button" data-s="{k}" aria-pressed="false"><i style="background:{COLORS[k]}"></i>{t["stp"][k]}</button></li>' for k in 'urpd')
    groups = ''
    for k in 'urpd':
        items = [d for d in data if d['s'] == k]
        lis = ''.join(f'<li><button type="button" data-v="{html.escape(d["n"])}">{html.escape(d["n"])}</button></li>' for d in items)
        groups += f'<div class="vg" data-s="{k}"><h3><i style="background:{COLORS[k]}"></i>{t["stp"][k]} <span>{len(items)}</span></h3><ul>{lis}</ul></div>'
    main = f'''<main id="top" class="vm">
<section class="vm-hero">
<div class="kick">{t["kick"]}</div>
<h1>{t["h1"]}</h1>
<p>{t["lead"]}</p>
</section>
<section class="vm-mapwrap" aria-label="{t["maparia"]}">
<div class="vm-tools">
<div class="vm-search"><input type="search" id="vq" placeholder="{t["search"]}" aria-label="{t["search"]}" autocomplete="off" list="vlist"><datalist id="vlist">{''.join(f'<option value="{html.escape(d["n"])}">' for d in data)}</datalist><span id="vnores" role="status"></span></div>
</div>
<div class="vm-map"><div id="vmap" role="application" aria-label="{t["maparia"]}"></div>
</div>
<ul class="vm-legend" aria-label="{t["filter"]}">{legend}</ul>
<p class="vm-hint">{t["zoomin"]}</p>
</section>
<section class="vm-list" aria-labelledby="vlh">
<h2 id="vlh">{t["listh"]}</h2>
<div class="vgs">{groups}</div>
<p class="vm-src">{t["src"]}</p>
</section>
</main>
<script>
(function(){{
var D={json.dumps(data, ensure_ascii=False)},C={json.dumps(cities, ensure_ascii=False)},COL={json.dumps(COLORS)},ST={json.dumps(t["st"], ensure_ascii=False)};
var el=document.getElementById('vmap');if(!window.L||!el)return;
var map=L.map(el,{{zoom:9,minZoom:8,maxZoom:18,scrollWheelZoom:false,tap:false}});
map.setMaxBounds([[30.4,34.3],[31.7,35.5]]);
map.fitBounds(L.latLngBounds(D.map(function(d){{return d.c;}})),{{padding:[18,18]}});
L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}',{{maxNativeZoom:17,maxZoom:18,attribution:'Esri, Vantor, Earthstar Geographics'}}).addTo(map);
el.addEventListener('click',function(){{map.scrollWheelZoom.enable();}});
C.forEach(function(c){{L.marker([c[1],c[2]],{{icon:L.divIcon({{className:'cl',html:'<span>'+c[0]+'</span>',iconSize:[0,0]}}),interactive:false,keyboard:false}}).addTo(map);}});
var mk={{}};
function esc(s){{return String(s).replace(/[&<>"]/g,function(c){{return {{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}}[c];}});}}
D.forEach(function(d){{
 var m=L.circleMarker(d.c,{{radius:7,color:'#fff',weight:2,fillColor:COL[d.s],fillOpacity:.95}}).addTo(map);
 m.bindTooltip(esc(d.n),{{permanent:true,direction:'top',offset:[0,-8],className:'vl'}});
 m.bindPopup('<div class="vcard"><b>'+esc(d.n)+'</b><span class="vst"><i style="background:'+COL[d.s]+'"></i>'+esc(ST[d.s])+'</span>'+(d.p?'<span class="vpop">'+esc(d.p)+'</span>':'')+'</div>',{{closeButton:true,autoPanPadding:[30,30]}});
 mk[d.n]=m;
}});
function lbl(){{el.classList.toggle('showlbl',map.getZoom()>=11);}}
map.on('zoomend',lbl);lbl();
function go0(n){{var m=mk[n];if(!m)return false;map.flyTo(m.getLatLng(),13,{{duration:.8}});setTimeout(function(){{m.openPopup();}},850);el.scrollIntoView({{behavior:'smooth',block:'center'}});return true;}}
var q=document.getElementById('vq'),nr=document.getElementById('vnores');
function find(v){{v=v.trim();if(!v)return null;var lo=v.toLowerCase();var ex=D.filter(function(d){{return d.n.toLowerCase()===lo;}});if(ex.length)return ex[0].n;var p=D.filter(function(d){{return d.n.toLowerCase().indexOf(lo)>=0;}});return p.length?p[0].n:null;}}
q.addEventListener('change',function(){{var n=find(q.value);nr.textContent=n?'':{json.dumps(t["nores"], ensure_ascii=False)};if(n)go(n);}});
q.addEventListener('keydown',function(e){{if(e.key==='Enter'){{e.preventDefault();var n=find(q.value);nr.textContent=n?'':{json.dumps(t["nores"], ensure_ascii=False)};if(n)go(n);}}}});
var cur='all';var fb=document.querySelectorAll('.vm-legend button');
function filt(k){{cur=k;fb.forEach(function(b){{var on=b.getAttribute('data-s')===k;b.classList.toggle('on',on);b.setAttribute('aria-pressed',on?'true':'false');}});
 D.forEach(function(d){{var m=mk[d.n];var show=(k==='all'||d.s===k);if(show&&!map.hasLayer(m))m.addTo(map);if(!show&&map.hasLayer(m))map.removeLayer(m);}});
 document.querySelectorAll('.vg').forEach(function(g){{g.hidden=!(k==='all'||g.getAttribute('data-s')===k);}});}}
fb.forEach(function(b){{b.addEventListener('click',function(){{var k=b.getAttribute('data-s');filt(k===cur&&k!=='all'?'all':k);}});}});
function go(n){{var d=D.filter(function(x){{return x.n===n;}})[0];if(d&&cur!=='all'&&d.s!==cur)filt('all');return go0(n);}}
document.querySelectorAll('.vgs button').forEach(function(b){{b.addEventListener('click',function(){{go(b.getAttribute('data-v'));}});}});
}})();
</script>'''
    out = head + pre_main + main + post_main
    path = f'{SITE}{pre}villages-map/index.html'
    import os
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(out)
    print('built', path, len(out))


CSS = '''<style>
.vm{max-width:1160px;margin:0 auto;padding:0 24px 40px;box-sizing:border-box;color:#3B1D12}
.vm-hero{padding:30px 0 14px}
.vm-hero .kick{font-size:14px;font-weight:800;color:#B8451F;letter-spacing:.02em}
.vm-hero h1{margin:6px 0 8px;font-size:clamp(28px,4vw,40px);font-weight:800;line-height:1.15}
.vm-hero p{margin:0;font-size:17px;color:#4F3226;max-width:680px}
.vm-tools{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin:8px 0 12px}
.vm-search{flex:1 1 260px;display:flex;flex-direction:column;gap:4px}
.vm-search input{font:inherit;font-size:16px;padding:11px 16px;border:1px solid #EBD3A0;border-radius:999px;background:#FFFFFF;color:#3B1D12;max-width:420px;width:100%;box-sizing:border-box}
.vm-search input:focus{outline:3px solid #F5B321;outline-offset:1px}
#vnores{font-size:14px;color:#B8451F;min-height:0}
.vm-cbtn{font:inherit;font-size:15px;font-weight:800;padding:11px 22px;border-radius:999px;border:2px solid #2F6B2A;background:#FFFFFF;color:#2F6B2A;cursor:pointer}
.vm-cbtn:hover,.vm-cbtn.on{background:#2F6B2A;color:#FFFFFF}
.vm-map{position:relative;border-radius:14px;overflow:hidden;box-shadow:0 6px 22px rgba(59,29,18,.18)}
#vmap{height:min(72vh,640px);min-height:420px;background:#2b2b2b}
.vm-cpanel{position:absolute;inset:12px;z-index:1000;background:#FFFFFF;border-radius:12px;padding:18px 20px;overflow:auto;box-shadow:0 10px 30px rgba(0,0,0,.35)}
.vm-cpanel h2{margin:0 0 10px;font-size:22px;font-weight:800;padding-inline-end:36px}
.vm-cpanel img{display:block;width:100%;height:auto;border-radius:8px;border:1px solid #EBD3A0}
.vm-cpanel p{margin:10px 0;font-size:15px;line-height:1.6;color:#4F3226}
.vm-cpanel a{display:inline-block;background:#F5B321;color:#3B1D12;font-weight:800;text-decoration:none;padding:10px 22px;border-radius:999px}
.vm-x{position:absolute;top:10px;inset-inline-end:12px;width:36px;height:36px;border-radius:50%;border:0;background:#FFF4D6;color:#3B1D12;font-size:24px;line-height:1;cursor:pointer}
.vm-legend{list-style:none;margin:12px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px;font-size:14px;color:#4F3226}
.vm-legend li{display:flex}.vg h3{display:flex;align-items:center;gap:7px}
.vm-legend button{font:inherit;font-size:14px;display:flex;align-items:center;gap:7px;background:#FFFFFF;border:1px solid #EBD3A0;border-radius:999px;padding:6px 13px;color:#4F3226;cursor:pointer}
.vm-legend button:hover{border-color:#B8451F}
.vm-legend button.on{background:#3B1D12;border-color:#3B1D12;color:#FFFFFF;font-weight:700}
.vm-legend button:focus-visible{outline:3px solid #F5B321;outline-offset:2px}
.vm-legend i,.vg h3 i,.vst i{width:12px;height:12px;border-radius:50%;border:2px solid #fff;box-shadow:0 0 0 1px rgba(0,0,0,.25);flex:none;display:inline-block}
.vm-hint{margin:6px 0 0;font-size:13px;color:#6B4A3A}
.vm-list{margin-top:30px}
.vm-list h2{margin:0 0 14px;font-size:26px;font-weight:800}
.vgs{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(260px,100%),1fr));gap:16px}
.vg{background:#FFF4D6;border-radius:12px;padding:14px 16px}
.vg h3{margin:0 0 8px;font-size:16px;font-weight:800}
.vg h3 span{font-weight:500;color:#6B4A3A}
.vg ul{list-style:none;margin:0;padding:0;display:flex;flex-wrap:wrap;gap:4px 6px}
.vg button{font:inherit;font-size:14px;background:#FFFFFF;border:1px solid #EBD3A0;border-radius:999px;padding:5px 11px;color:#3B1D12;cursor:pointer}
.vg button:hover,.vg button:focus-visible{border-color:#B8451F;color:#B8451F;outline:none}
.vm-src{margin:16px 0 0;font-size:13px;color:#6B4A3A}
.vl{background:rgba(255,255,255,.9);border:0;box-shadow:none;font:700 12px/1.2 inherit;color:#3B1D12;padding:1px 6px;direction:DIR;display:none}
.vl:before{display:none}
#vmap.showlbl .vl{display:block}
.cl{background:none;border:0}
.cl span{display:block;transform:translate(-50%,-50%);font-weight:700;font-size:14px;color:#fff;text-shadow:0 0 3px #000,0 0 6px #000;white-space:nowrap;pointer-events:none}
.vcard{display:flex;flex-direction:column;gap:5px;min-width:170px;direction:DIR;font-family:inherit}
.vcard b{font-size:17px;font-weight:800;color:#3B1D12}
.vst{display:flex;align-items:center;gap:6px;font-size:14px;color:#4F3226}
.vpop{font-size:14px;color:#4F3226}
.leaflet-container{font-family:inherit}
.leaflet-popup-content{margin:12px 16px}
</style>'''

for lg in ('he', 'ar', 'en'):
    build(lg)
