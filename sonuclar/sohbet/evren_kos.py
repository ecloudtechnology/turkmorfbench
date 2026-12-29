# -*- coding: utf-8 -*-
"""TurkMorfBench çekirdeği, sohbet protokolü, Evren LLM API üzerinden (düşünme kapalı, temperature 0, en fazla 512 jeton).
Kullanım: EVREN_API_KEY=... python evren_kos.py <evren model adı> <etiket> [işçi]   -> cevaplar/<etiket>.jsonl  (kaldığı yerden sürer)"""
import json, os, sys, threading, time, urllib.error, urllib.request
from concurrent.futures import ThreadPoolExecutor
from turkmorfbench import sohbet, veri
MODEL, AD = sys.argv[1:3]; ISCI = int(sys.argv[3]) if len(sys.argv) > 3 else 8
KOK = os.path.dirname(os.path.abspath(__file__)); HEDEF = f"{KOK}/cevaplar/{AD}.jsonl"
A = os.environ["EVREN_API_KEY"]
U = "https://evren-llmapi.ssyz.org.tr/v1/chat/completions"
os.makedirs(KOK + "/cevaplar", exist_ok=True)
M = veri.yukle(); var = {json.loads(l)["kimlik"] for l in open(HEDEF)} if os.path.exists(HEDEF) else set()
is_ = [m for m in M if m["kimlik"] not in var]; kilit = threading.Lock(); f = open(HEDEF, "a", encoding="utf8")
s = {"n": 0, "hata": 0, "kr": 0.0}; t0 = time.time()
def sor(m):
    g = {"model": MODEL, "messages": [{"role": "user", "content": sohbet.istem_kur(m)}], "temperature": 0, "max_tokens": 512,
         "chat_template_kwargs": {"enable_thinking": False}}
    for d in range(6):
        try:
            r = urllib.request.Request(U, json.dumps(g).encode(), {"X-API-Key": A, "Content-Type": "application/json", "User-Agent": "curl/8"})
            with urllib.request.urlopen(r, timeout=120) as y: c = json.loads(y.read())
            x = c["choices"][0]; k = c.get("usage", {})
            with kilit:
                f.write(json.dumps({"kimlik": m["kimlik"], "cevap": x["message"].get("content"), "bitis": x.get("finish_reason"),
                                    "cikti_jeton": k.get("completion_tokens"), "akil_jeton": (k.get("completion_tokens_details") or {}).get("reasoning_tokens"),
                                    "servis": (k.get("evren") or {}).get("routed_model")}, ensure_ascii=False) + "\n"); f.flush()
                s["n"] += 1; s["kr"] += float((k.get("evren") or {}).get("credits_charged_cr") or 0)
                if s["n"] % 200 == 0: print(f"{AD} {s['n']}/{len(is_)} {time.time()-t0:.0f} sn kredi {s['kr']:.3f}", flush=True)
            return
        except urllib.error.HTTPError as e:
            h = f"{e.code} {e.read()[:200]!r}"; bek = float(e.headers.get("Retry-After") or 2 ** d)
            if e.code in (400, 401, 402, 403): break
        except Exception as e: h, bek = repr(e)[:200], 2 ** d
        time.sleep(min(bek, 40))
    with kilit:
        s["hata"] += 1
        if s["hata"] <= 5: print(AD, "HATA", m["kimlik"], h, flush=True)
with ThreadPoolExecutor(ISCI) as p: list(p.map(sor, is_))
print(f"{AD} BİTTİ yeni {s['n']} hata {s['hata']} toplam {len(var)+s['n']}/{len(M)} {time.time()-t0:.0f} sn kredi {s['kr']:.3f}", flush=True)
