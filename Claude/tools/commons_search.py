import json, sys, urllib.request, urllib.parse, urllib.error
UA = "ShortVideoBuilder/1.0 (personal project)"
def search(q, n=8):
    p = {"action":"query","format":"json","generator":"search","gsrsearch":f"filetype:bitmap {q}","gsrnamespace":6,"gsrlimit":n,
         "prop":"imageinfo","iiprop":"url|size|extmetadata","iiurlwidth":400}
    req = urllib.request.Request("https://commons.wikimedia.org/w/api.php?"+urllib.parse.urlencode(p), headers={"User-Agent":UA})
    import time
    for i in range(6):
        try:
            d = json.load(urllib.request.urlopen(req, timeout=30)); break
        except urllib.error.HTTPError as e:
            if e.code!=429: raise
            time.sleep(int(e.headers.get("retry-after") or 20)+2)
    else: return []
    out=[]
    for pg in d.get("query",{}).get("pages",{}).values():
        ii=pg["imageinfo"][0]; md=ii.get("extmetadata",{})
        out.append(dict(title=pg["title"], w=ii["width"], h=ii["height"], url=ii["url"], thumb=ii.get("thumburl"),
            lic=md.get("LicenseShortName",{}).get("value",""), artist=md.get("Artist",{}).get("value","")[:80]))
    return out
if __name__=="__main__":
    for q in sys.argv[1:]:
        rs=search(q, 12)
        print("##",q, flush=True)
        for r in rs: print(json.dumps(r), flush=True)
