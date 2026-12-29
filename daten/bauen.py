# Laedt den offenen Export von Open Food Facts (ODbL) und behaelt deutsche Produkte mit vollstaendigen Naehrwerten.
import csv,gzip,io,json,re,sys,unicodedata,urllib.request,datetime
csv.field_size_limit(10**9)
U="https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz"
q=urllib.request.Request(U,headers={"User-Agent":"KraftApp/9 (privat; github.com/valentinorott-debug/Kraftwerte)"})
r=urllib.request.urlopen(q,timeout=120)
z=io.TextIOWrapper(gzip.GzipFile(fileobj=io.BufferedReader(r,1<<20)),encoding="utf-8",errors="replace",newline="\n")
kopf=z.readline().rstrip("\n").split("\t");ix={k:i for i,k in enumerate(kopf)}
for k in ["code","product_name","brands","countries_tags","energy-kcal_100g","energy_100g","proteins_100g","carbohydrates_100g","fat_100g","serving_quantity","sugars_100g","fiber_100g","salt_100g","saturated-fat_100g"]:assert k in ix,(k,kopf[:20])
ERS=str.maketrans({"’":"'","‘":"'","“":'"',"”":'"',"„":'"',"–":"-","—":"-","…":"...","œ":"oe","Œ":"OE","\u00a0":" "})
def text(s,n):
    s=unicodedata.normalize("NFC",s).translate(ERS).replace("&quot;",'"').replace("&amp;","&");s=re.sub(r"[<>\\\t\r\n]"," ",s).encode("latin-1","ignore").decode("latin-1");return re.sub(r"\s+"," ",s).strip()[:n].strip()
def zahl(a,k,mx):
    try:v=float(a[ix[k]])
    except (ValueError,IndexError,KeyError):return None
    return v if 0<=v<=mx else None
def fein(v):return ("%.2f"%v).rstrip("0").rstrip(".")
def f(v):return ("%.1f"%v).rstrip("0").rstrip(".")
o=[];ges=de=0;da=set()
for zeile in z:
    ges+=1
    if "en:germany" not in zeile:continue
    a=zeile.rstrip("\n").split("\t")
    if len(a)<len(kopf)-5 or "en:germany" not in a[ix["countries_tags"]]:continue
    de+=1;c=a[ix["code"]].strip()
    if not re.fullmatch(r"\d{8,14}",c) or c in da:continue
    n=text(a[ix["product_name"]],80)
    if len(n)<2:continue
    k=zahl(a,"energy-kcal_100g",950)
    if k is None:
        j=zahl(a,"energy_100g",4000);k=j/4.184 if j is not None else None
    e,h,t=(zahl(a,x,100) for x in ("proteins_100g","carbohydrates_100g","fat_100g"))
    if None in (k,e,h,t) or e+h+t>105:continue
    if k==0 and e+h+t>2:continue
    b=text(a[ix["brands"]].split(",")[0],40);p=zahl(a,"serving_quantity",2000) or 0
    m=a[ix["quantity"]].lower() if "quantity" in ix else "";ml=1 if re.search(r"\d\s*(ml|cl|l|liter)\b",m) else 0
    s=zahl(a,"unique_scans_n",1e9) if "unique_scans_n" in ix else 0
    da.add(c);s=(s or 0)*(8 if re.match(r"4[0-4]",c) or len(c)==8 else 1);o.append((-s,c,"\t".join([c,n,b,f(k),f(e),f(h),f(t),f(p) if p else "","1" if ml else ""]+[("" if (w:=zahl(a,x,100)) is None else fein(w)) for x in ("sugars_100g","fiber_100g","salt_100g","saturated-fat_100g")]).rstrip("\t")))
o.sort();assert len(o)>50000,len(o)
d=("\n"+"\n".join(x[2] for x in o)+"\n").encode("utf-8");g=gzip.compress(d,9,mtime=0)
open("daten/produkte.bin","wb").write(g)
i={"v":2,"stand":datetime.date.today().isoformat(),"n":len(o),"bytes":len(g),"roh":len(d),"deutsch":de,"gesamt":ges,"quelle":"Open Food Facts, openfoodfacts.org, Open Database License (ODbL) 1.0"}
json.dump(i,open("daten/info.json","w"));print(i,o[0][2],o[1][2])
