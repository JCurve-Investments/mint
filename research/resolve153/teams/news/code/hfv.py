import html, json, urllib.request
K='"sampleData":{"columns"'
def page(ds,p,split="train",cfg="default"):
    s=html.unescape(urllib.request.urlopen(f"https://huggingface.co/datasets/{ds}/viewer/{cfg}/{split}?p={p}",timeout=60).read().decode())
    r=json.JSONDecoder(strict=False).raw_decode(s[s.index(K)+13:])[0]["rows"]; return [{c:v.get("value") for c,v in x["cells"].items()} for x in r]
