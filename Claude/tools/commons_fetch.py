import hashlib, sys, urllib.request, urllib.parse, time, os
UA={"User-Agent":"ShortVideoBuilder/1.0 (personal project)"}
def url(name, width=None):
    n=name.replace(" ","_"); h=hashlib.md5(n.encode()).hexdigest(); q=urllib.parse.quote(n)
    if width: 
        ext = ".png" if n.lower().endswith((".png",)) else ""
        return f"https://upload.wikimedia.org/wikipedia/commons/thumb/{h[0]}/{h[:2]}/{q}/{width}px-{q}"
    return f"https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/{q}"
def get(name, out, width=None):
    for i in range(6):
        try:
            data=urllib.request.urlopen(urllib.request.Request(url(name,width),headers=UA),timeout=120).read()
            open(out,"wb").write(data); return True
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(int(e.headers.get("retry-after") or 15)+2); continue
            print("ERR",e.code,name); return False
if __name__=="__main__":
    outdir=sys.argv[1]; width=int(sys.argv[2]) if sys.argv[2]!="full" else None
    os.makedirs(outdir,exist_ok=True)
    for line in open(sys.argv[3]):
        key,name=line.rstrip("\n").split("|",1)
        ext=os.path.splitext(name)[1].lower()
        if width and ext==".png": pass
        o=os.path.join(outdir,key+(".png" if ext==".png" else ".jpg"))
        print(key, get(name,o,width), flush=True)
