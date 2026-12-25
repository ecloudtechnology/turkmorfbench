# TurkMorfBench çekirdek, sohbet protokolü (Kaggle Benchmarks göreviyle aynı istem), yerel ağırlıklar.
# Kullanım: python sohbet_kos.py <model dizini> <etiket> [vllm|hf]  ->  ./sohbet_cikti/<etiket>.jsonl
# Okuma ve puanlama: puanla.py
import json, os, re, sys, time
import torch
from turkmorfbench import veri as V

yol, ad = sys.argv[1:3]
CIK = os.environ.get("SOHBET_CIKTI", "sohbet_cikti"); os.makedirs(CIK, exist_ok=True)
hedef = os.path.join(CIK, ad + ".jsonl")
if os.path.exists(hedef):
    print("zaten var:", hedef); raise SystemExit(0)

HARFLER = "ABCDEFGH"
ISTEM = (
    "Aşağıda bir Türkçe gövde ve bu gövdeden türetilmiş aday biçimler var. Adaylardan yalnız biri Türkçenin "
    "ses ve ek kurallarına (ünlü uyumu, ünsüz benzeşmesi, yumuşama, kaynaştırma, ek sırası) uygundur; "
    "diğerleri bu kurallardan en az birini çiğner. Gövde gerçek bir kelime olmayabilir; o durumda da "
    "kurallara göre karar ver.\n\n"
    "Gövde: {govde}\n\n"
    "{secenekler}\n\n"
    "Yalnız doğru adayın harfini yaz."
)

def istem_kur(govde, secenek):
    return ISTEM.format(govde=govde, secenekler="\n".join(f"{HARFLER[i]}) {b}" for i, b in enumerate(secenek)))

def harf_oku(cevap, n):
    gecerli = HARFLER[:n]
    metin = (cevap or "").strip().strip("*").strip()
    if len(metin) == 1 and metin.upper() in gecerli:
        return gecerli.index(metin.upper())
    if metin and metin[0] in gecerli and (len(metin) == 1 or not metin[1].isalpha()):
        return gecerli.index(metin[0])
    m = re.search(r"(?<![A-Za-zÇĞİÖŞÜçğıöşü])([%s])(?![A-Za-zÇĞİÖŞÜçğıöşü])" % gecerli, metin)
    return gecerli.index(m.group(1)) if m else None

M = V.yukle("cekirdek")
MOTOR = sys.argv[3] if len(sys.argv) > 3 else "vllm"
MAKS = 512
t0 = time.time()
from transformers import AutoTokenizer
tok_yol = yol
_tc = os.path.join(yol, "tokenizer_config.json")
if MOTOR == "vllm" and os.path.exists(_tc):
    _d = json.load(open(_tc))
    if isinstance(_d.get("extra_special_tokens"), list):
        # transformers 5 biçimi (liste) vLLM ortamındaki 4.51'de açılmıyor: jetonlayıcı dosyalarının yamalı kopyası
        tok_yol = os.path.join(CIK, "tok", ad); os.makedirs(tok_yol, exist_ok=True)
        for f in os.listdir(yol):
            if ("token" in f or f in ("vocab.json", "merges.txt", "chat_template.jinja")) and f != "tokenizer_config.json":
                h = os.path.join(tok_yol, f)
                if not os.path.exists(h): os.symlink(os.path.join(yol, f), h)
        _d["extra_special_tokens"] = {}
        json.dump(_d, open(os.path.join(tok_yol, "tokenizer_config.json"), "w"), ensure_ascii=False)
        print("jetonlayıcı yamalı kopyadan:", tok_yol, flush=True)
tok = AutoTokenizer.from_pretrained(tok_yol)

def sablon(p):
    msg = [{"role": "user", "content": p}]
    try:
        return tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True, enable_thinking=False)
    except TypeError:
        return tok.apply_chat_template(msg, tokenize=False, add_generation_prompt=True)

metin = [sablon(istem_kur(m["govde"], m["secenek"])) for m in M]
print("örnek istem sonu:", repr(metin[0][-120:]), flush=True)
cevap = [None] * len(M)
if MOTOR == "vllm":
    from vllm import LLM, SamplingParams
    llm = LLM(model=yol, tokenizer=tok_yol, dtype="bfloat16", max_model_len=4096, gpu_memory_utilization=0.90, seed=0)
    print(f"{ad}: yüklendi {time.time()-t0:.0f} sn", flush=True); t1 = time.time()
    from vllm.inputs import TokensPrompt
    girdi = [TokensPrompt(prompt_token_ids=tok(x, add_special_tokens=False).input_ids) for x in metin]
    out = llm.generate(girdi, SamplingParams(temperature=0.0, max_tokens=MAKS))
    for i, o in enumerate(out):
        cevap[i] = o.outputs[0].text
else:
    import torch
    from transformers import AutoModelForCausalLM
    tok.padding_side = "left"
    if tok.pad_token is None:
        tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(yol, dtype=torch.bfloat16, device_map="cuda").eval()
    print(f"{ad}: yüklendi {time.time()-t0:.0f} sn", flush=True); t1 = time.time()
    sira = sorted(range(len(M)), key=lambda i: len(metin[i]))
    B = 96
    with torch.no_grad():
        for s in range(0, len(sira), B):
            idx = sira[s:s + B]
            enc = tok([metin[i] for i in idx], return_tensors="pt", padding=True, add_special_tokens=False).to("cuda")
            o = model.generate(**enc, max_new_tokens=MAKS, do_sample=False, pad_token_id=tok.pad_token_id)
            for j, i in enumerate(idx):
                cevap[i] = tok.decode(o[j, enc.input_ids.shape[1]:], skip_special_tokens=True)
cevap = [re.sub(r"<think>.*?</think>", "", c or "", flags=re.S).strip() for c in cevap]
print(f"{ad}: üretim {time.time()-t1:.0f} sn", flush=True)

dogru = okunamadi = 0
with open(hedef + ".tmp", "w") as f:
    for m, c in zip(M, cevap):
        sec = harf_oku(c, len(m["secenek"]))
        d = sec == m["altin_sira"]; dogru += d; okunamadi += sec is None
        f.write(json.dumps({"kimlik": m["kimlik"], "kova": m["kova"], "gercek": bool(m["gercek"]), "hucre": m.get("hucre"),
                            "govde": m["govde"], "cevap": c, "secilen": sec, "dogru": d}, ensure_ascii=False) + "\n")
os.rename(hedef + ".tmp", hedef)
print(f"=== {ad}: {100*dogru/len(M):.1f}% ({dogru}/{len(M)}), okunamadı {okunamadi} ===", flush=True)
