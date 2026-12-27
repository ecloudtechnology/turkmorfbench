# Sonuç gönderme · Submitting results

[English below](#english)

Herkes kendi modelinin ya da başkasının açık modelinin sonucunu gönderebilir. Kurallar Erk modelleri dahil
bütün modeller için aynıdır.

### 1. Ham çıktıyı üretin

**Log-olasılık protokolü (`harf`)**

```bash
pip install "turkmorfbench[yerel]"
turkmorfbench gonder --model kurum/model --klasor gonderim/
```

Model bir API uç noktasındaysa (`--uc`) yalnız `pip install turkmorfbench` yeterlidir. `[yerel]` eki `torch`,
`transformers`, `accelerate`, `sentencepiece` ve `protobuf` paketlerini de kurar.

Varsayılan veri tipi float32'dir; büyük modeller için `--dtype bfloat16` verin ve `ayar` alanında belirtin. Kesilen
koşum aynı komutla kaldığı yerden sürer. Koşum ayarları `gonderim/kosum.json` dosyasına yazılır; onu da gönderin.

ya da [lm-evaluation-harness](lm_eval_gorevi/turkmorfbench/README.md) ile `--log_samples` kullanıp örnek dosyasını
`gonderim/cikti.jsonl` adıyla kopyalayın.

**Sohbet protokolü (`sohbet`)**: istem `turkmorfbench.sohbet.istem_kur`, örnekleme kapalı, düşünme kipi kapalı,
en fazla 512 yeni jeton (tablodaki bütün modellerle aynı). Her maddeye `{"kimlik": "...", "cevap": "..."}` satırı yazın; cevabı kırpmayın ya da düzenlemeyin.

### 2. `model.json` dosyasını doldurun

| alan | içerik |
|---|---|
| `ad` | tabloda görünecek ad |
| `gelistirici` | modeli geliştiren kişi ya da kurum |
| `kaynak` | ağırlıkların ya da API'nin herkese açık adresi |
| `surum` | ağırlık commit'i; API ise sürüm adı ve koşum tarihi |
| `protokol` | `harf` ya da `sohbet` |
| `arac` | ölçüm aracı ve sürümü |
| `ayar` | veri tipi, BOS, sohbet şablonu, çözümleme ayarları |
| `egitim_beyani` | TurkMorfBench maddeleri, kural motoru ya da teşhis çıktısı eğitimde kullanıldı mı, nasıl |
| `gonderen` | gönderen kişi ya da kurum |

### 3. Denetleyin ve gönderin

```bash
turkmorfbench dogrula gonderim/
```

`GEÇERLİ` çıktısını aldıktan sonra klasörü `gonderimler/<model-adı>/` altına koyup bir pull request açın.
Dosyayı `gzip` ile sıkıştırabilirsiniz (`cikti.jsonl.gz`).

### Tablo kuralları

- Çekirdeğin 1.778 maddesinin tamamı gerekir. 3.6 çekirdeğiyle (1.836 madde) alınmış çıktılar da kabul edilir; çekirdekte artık bulunmayan 58 madde atlanır. Eksik ya da yinelenen madde kabul edilmez.
- Doğruluğu ve %95 güven aralığını ham çıktıdan biz hesaplarız; bütün satırlar aynı kodla puanlanır.
- Eşit puanda `secenek` sırasında önce gelen şık seçilir.
- Gönderimlerin ham çıktıları repoda herkese açık durur.
- İki protokol ayrı tablolarda gösterilir, birbirine karıştırılmaz.
- Açık ağırlıklı modellerde rastgele seçilen maddeleri yeniden koşarız. Ham çıktı yeniden üretilemiyorsa satır eklenmez.
- Kıyası eCloud Tech. sürdürür. Kendi modelleri (Erk, Erk Law) "geliştiren" sütununda eCloud Tech. olarak görünür ve
  aynı kurallara tabidir.
- Eğitim beyanı gönderimle birlikte yayımlanır. Kıyas verisiyle eğitilmiş modeller tabloda ayrı işaretlenir.
- Karara itiraz için issue açabilirsiniz; tartışma herkese açık yürür.

---

## English

Anyone can submit results for their own model or for any public model. The same rules apply to every model,
including ours.

1. **Produce raw output.** Log-likelihood protocol: `pip install "turkmorfbench[local]"`, then
   `turkmorfbench gonder --model org/model --klasor submission/`
   (float32 by default; pass `--dtype bfloat16` for large models; an interrupted run resumes; include `kosum.json` in the submission).
   For a model behind an API endpoint (`--uc`), `pip install turkmorfbench` is enough. The `[local]` extra
   adds `torch`, `transformers`, `accelerate`, `sentencepiece` and `protobuf`. Alternatively, run the [lm-evaluation-harness task](lm_eval_gorevi/turkmorfbench/README.md) with `--log_samples` and copy the
   samples file to `submission/cikti.jsonl`. Chat protocol: prompt from `turkmorfbench.sohbet.istem_kur`, greedy
   decoding, thinking off, at most 512 new tokens (the same as every row in the table), one `{"kimlik": id, "cevap": unedited answer}` line per item.
2. **Fill in `model.json`:** `ad` (display name), `gelistirici` (developer), `kaynak` (public URL), `surum` (weight
   commit, or API version and run date), `protokol` (`harf` = log-likelihood, `sohbet` = chat), `arac` (tool and
   version), `ayar` (dtype, BOS, chat template, decoding), `egitim_beyani` (whether benchmark items, the rule engine or
   its diagnostics were used in training), `gonderen` (submitter).
3. **Check and submit.** Run `turkmorfbench dogrula submission/`, then open a pull request adding the folder as
   `gonderimler/<model-name>/`. `cikti.jsonl.gz` is accepted.

**Leaderboard rules.** All 1,778 core items are required; outputs obtained with the 3.6 core (1,836 items) are also accepted, and the 58 items no longer in the core are skipped; missing or duplicate items are rejected. Accuracy and 95% intervals are computed by us from the raw
output, with the same code for every row; ties go to the candidate listed first in `secenek`. Raw outputs of submissions stay public. The two protocols are listed in separate tables.
For open-weight models we rerun randomly chosen items; a submission that cannot be reproduced is not listed.
eCloud Tech. maintains the benchmark; its own models (Erk, Erk Law) are listed under that developer name and follow the
same rules. Training declarations are published with the submission, and models trained on benchmark data are marked. Decisions can be disputed in a public issue.
