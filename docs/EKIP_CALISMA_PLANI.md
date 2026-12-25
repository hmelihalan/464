# CENG 464 ekip çalışma planı: RQ2 + E3

> **Güncelleme, 25 Aralık 2026.** Plan `ff259e3` üzerinde yazıldı. O sürümden sonra değişenler:
>
> - **K0.1 bitti.** Melih tür tablosunu `c8b5f6d` ile `data/strict_2023/column_types_roles.csv` yoluna ekledi. `TYPES` yolu değişmedi ve yedek tablo kullanılmadı. Bölüm 2.3'teki bulgu 1 kapandı.
> - **K0.2 bitti.** Araştırma dalı GitHub'dadır. Bulgu 2 kapandı.
> - **K0.3, K0.4 ve K0.5 `k0` dalında tamamlandı.** Ölçülen değerler, doğrulayıcının beklediği adlar ve kolların bilmesi gerekenler `contract/DECISIONS.md` dosyasındadır.
> - İlk veri setinin denetim çıktıları (`data/interim/`, `outputs/`) `5fa3ceb` ile Git'ten çıkarıldı.
> - `.gitignore`, `data/strict_2023/` ve `data/processed/strict_2023/` altında beş dosyaya izin verir. Kollar bu klasörlere yine dosya yazmaz (bölüm 4.2).
> - B6'daki `CSHCN_23` özellik setinde yoktur. Yerine birebir aynısı olan `SC_CSHCN` yazıldı.

| | |
| --- | --- |
| Başlangıç | 25 Aralık 2026 Cuma, 17:00 |
| Birleştirme | 26 Aralık 2026 Cumartesi, 18:00 |
| Teslim | 27 Aralık 2026 Pazar gecesi (yükleme hedefi 21:00) |
| Dayandığı sürüm | `main` @ `ff259e3` |

## 1. Özet

İş, iki saatlik ortak bir başlangıçtan (K0) sonra üç bağımsız kola ayrılır. Kol A veri ve ön işlemeyi, Kol B sınıflandırmayı, Kol C kümeleme ile E3'ü yürütür. K0'da veri, katlar, dört strateji ve çıktı biçimleri dondurulur. Bu noktadan sonra hiçbir kol diğerinin çıktısını beklemez. Her kol kodunu, sonuçlarını, rapor bölümlerini ve slaytlarını kendi klasöründe tamamlar. Ödevin her maddesi bir işe ve bir kanıta bağlanmıştır (bölüm 10).

**İlk iş:** Melih'in `data/strict_2023/column_types_roles.csv` dosyasını git'e eklemesi gerekir. Bu dosya git'te olmadığı için `main`, Melih'in bilgisayarı dışında çalışmıyor.

Plan, `RQ2_E3_ROADMAP.md` içindeki sekiz adımı üç kişiye dağıtır. İçerikte iki değişiklik vardır: S0 stratejisi eklenmiştir ve `ASDDrType_23` dışlaması genel bir kurala bağlanmıştır.

"Deneme değeri" notlu sayılar 25 Aralık'ta `main`'in geçici bir kopyasında ölçüldü. Eksik tür tablosunun yerine araştırma dalındaki sözlükten üretilen bir yedek kullanıldı. Deneme kodu repoya eklenmedi.

| Kol | Konu | Kişi (G0'da yazılır) | 27 Aralık'taki montaj işi | Denetlediği kol |
| --- | --- | --- | --- | --- |
| A | Veri, ön işleme, strateji analizi | | Rapor | B |
| B | Sınıflandırma, prediktörler, güvenilirlik | | Kod paketi ve AI beyanı | C |
| C | Kümeleme ve E3 | | Sunum | A |

## 2. Şu anki durum

### 2.1 Ne yaptık, neden yaptık

Nedenler commit mesajlarından ve repo belgelerinden çıkarılmıştır.

| Tarih | Commit | Yapan | Ne yapıldı | Neden |
| --- | --- | --- | --- | --- |
| 16 Aralık | `739e527` | Melih | İlk veri setinin (1.978 × 811) denetimi, özel kod politikası ve taslak ön işleme eklendi. | RQ2 için izlenebilir bir veri temeli kurmak. |
| 17 Aralık | `64dbdaf` (yalnızca yerel dal) | Göktuğ | İki veri setinde ön işleme araştırması yapıldı; sözlük taslağı ve literatür notları çıkarıldı. | Hoca veri setini değiştirdi; hangi ön işleme kararının sonucu etkilediği ölçüldü. |
| 24 Aralık | `5f41e54`, `16e9cd8` | Melih | README yazıldı; yeni verinin kodlarını anlamlandıran `map_strict_values.py` eklendi. | Eski denetimler yeni veriye (32.934 × 155) aktarılamıyor. |
| 24 Aralık | `5f49377`, `4dfd5c8` | Göktuğ, Melih | PR #1 ile 94 sütunun kod anlamları tamamlandı ve hedef kuralı 1.415 ortak satırda doğrulandı. | Sözlüğü ve hedef tanımını kaynağa bağlamak; üç açık kararı ekibe sormak. |
| 25 Aralık | `ff259e3` | Melih | 131 özellikli manifest, NA dönüşümü ve RQ2 + E3 yol haritası eklendi. | PR #1'deki üç soruyu cevaplamak ve modellemeden önce özellik setini dondurmak. |

### 2.2 Yol haritasına göre konum

| Adım | Durum |
| --- | --- |
| 1. Manifest ve kod dönüşümü | Kod yazıldı. Girdisi olan tür tablosu git'te yok. 22 test geçiyor, ancak hiçbiri iki yeni betiği çağırmıyor. |
| 2. Yeni veri giriş noktası | Kısmen hazır. `prepare_strict_selected.py` yazıldı; `nsch_preprocess.py` hâlâ eski veriyi okuyor. |
| 3. Stratejiler ve katlar | Başlanmadı. |
| 4. Pilot | `main` içinde yok. Araştırma dalında ve bu planın denemesinde yapıldı. |
| 5-8. Sınıflandırma, kümeleme, E3, rapor | Başlanmadı. |

### 2.3 Planı etkileyen bulgular

1. **`main` temiz klonda çalışmıyor.** `build_strict_feature_manifest.py` ve `prepare_strict_selected.py`, tür tablosu bulunamadığı için `FileNotFoundError` veriyor. Dosya yerine konunca hat 131 özellik ve 249.155 NA hücresi üretiyor.
2. **Araştırma dalı yalnızca Göktuğ'un bilgisayarında duruyor.** Bu dalda literatür notları, özellik blokları ve strateji kodu bulunuyor.
3. **Yol haritasındaki S1 ile S3 neredeyse aynı sonucu veriyor.** Üçlüde en büyük sınıflandırma farkı 0,0014 AUC, S1 ile S3 arasındaki küme benzerliği k=3'te 0,93 ARI. S0'ın eklenmesi LogReg'de 0,006 AUC'lik ölçülebilir bir fark sağlıyor.
4. **NA hücrelerinin yaklaşık %84'ü yapısal kod veya "uygulanamaz" 0'dan gelir.** Seçilen 131 özellikte 249.155 NA hücresinin 40.760'ı yapısal kod, 167.708'i "uygulanamaz" 0 dönüşümüdür: (40.760 + 167.708) / 249.155 = %83,7. S0, S1 ve S3 bu hücrelere bir cevap yazar; örneğin özel eğitim almamış 26.552 çocuğa bir başlama yaşı atanır. S2 eksikliği ayrı düzey olarak tutar. Raporun bu farkı açıkça anlatması gerekir.
5. **`data/processed/folds.csv` eski veriye aittir (1.978 satır).** Yeni veriyle kullanılırsa çocuklar yanlış katlara düşer.
6. **Hesaplama darboğaz değil.** 12 algoritma × 4 strateji × 5 kat, 2 çekirdekte yaklaşık 75 dakika sürer; bunun 51 dakikası RBF-SVM'e gider. Bu süre, S2'nin tek katında ölçülen sürelerden hesaplandı. Asıl zaman yorum ve yazıma ayrılmalıdır.
7. **Sunum yönergesi dosyaları eksik.** Ödevin istediği "How to Create Great Presentations" dosyaları repoda ve `docs/odev/` içinde yok.

## 3. Takvim, kapılar ve "bitti" tanımı

| Zaman | Kol A | Kol B | Kol C |
| --- | --- | --- | --- |
| Cuma 17:00-19:00 | A1 ve A2 taslakları | B1, Introduction ve Related Work | K0 (Göktuğ), K0.6 |
| Cuma 19:00-24:00 | A1, A2, A3 | B2 (arka planda koşar), Introduction ve Related Work | C1, C2, C5 |
| Cumartesi 10:00-14:00 | A4, A6 | B3, B4, B5 | C3, C4, C6 |
| Cumartesi 14:00-17:00 | A7, süre kalırsa A5 | B6, B8, süre kalırsa B7 | C8, süre kalırsa C7 |
| Cumartesi 18:00-22:00 | Birleştirme | Birleştirme | Birleştirme |
| Pazar 11:00-21:00 | Rapor montajı ve paketleme | Kod paketi ve AI beyanı | Sunum montajı |

| Kapı | Zaman | Geçiş ölçütü |
| --- | --- | --- |
| G0 | Cuma 19:00 | `k0` PR'ı birleşir. Üç bilgisayarda `python -m pytest tests` ve `python -m flourish.validate --contract` geçer (düz `pytest` bu repoda modül yolunu bulamaz). Kararlar onaylanır ve `contract-v1` etiketi atılır. |
| G1 | Cumartesi 17:00 | Her kolun zorunlu işleri biter, doğrulayıcı geçer ve PR açılır. |
| G2 | Cumartesi 22:00 | Üç PR birleşir, çapraz denetimler geçer, rapor ve sunumun eksiksiz ilk sürümü oluşur. |
| G3 | Pazar 18:00 | İçerik donar. Bu saatten sonra yalnızca biçim ve yazım düzeltilir. |
| G4 | Pazar 21:00 | Paket yüklenir, geri indirilir ve açılarak denetlenir. Gece yarısına kadar üç saat tampon kalır. |

**Bitti tanımı.** Bir iş, aşağıdaki koşulların tamamı sağlandığında biter. "Kısmen bitti" durumu yoktur.

1. Kod, kolun klasöründedir ve `run_all.py` ile çalışır.
2. Çıktı dosyası bu planda yazan yolda ve biçimdedir.
3. Doğrulayıcı hata vermez.
4. Şekil ya da tablo ile en az bir çalışma çıktısı ekran görüntüsü `figures/` klasöründedir.
5. İlgili rapor paragrafı ve slayt yazılmıştır.
6. Denetleyen kişi onay vermiştir.

**Zorunlu ve ek işler.** İş tablolarında Z zorunlu, E ek işi gösterir. Ek işler ancak kolun zorunlu işleri bitince başlar. Cumartesi 14:00-17:00 arasında bitmeyen ek iş iptal edilir ve raporda anılmaz.

**Takılma kuralı.** Bir işte 45 dakika ilerleme olmazsa gruba yazılır. G1'de bitmemiş zorunlu iş varsa, o kolu denetleyen kişi işe katılır ve iş birleştirmeden önce tamamlanır.

## 4. Donmuş kararlar

| No | Konu | Karar |
| --- | --- | --- |
| D1 | Veri | `data/raw/nsch_2023_ml_ready_strict.csv`, 32.934 × 155, SHA-256 `36bf8bfc0fc020435106f2d718cb7e5262c26fba12827854fd6228042adc4eab`. Eski dosyadan sütun eklenmez. |
| D2 | Özellik seti | Manifestteki 131 özellik kullanılır. Dışarıda kalan 24 sütun: 18 birebir kopya, `child_id`, `FWC`, `STRATUM`, `FIPSST`, hedef ve `ASDDrType_23`. Son sütun için kural şudur: NA payı %90'ı aşan özellik çıkarılır (bu sütunda %95,5). |
| D3 | Özel kodlar | Sütun anlamına göre 90/95/995/9990 yapısal, 96/99/999/9999 eksik kod olarak NA olur; geçerli sayısal değerler korunur. Strict özelliklerde 95, 96 ve 99 gözlenir. Dokuz özellikteki "uygulanamaz" 0 da NA olur; `CSHCNtype_23` içindeki 0 geçerlidir. |
| D4 | Stratejiler | S0, S1, S2 ve S3 (bölüm 4.1). |
| D5 | Katlar | `StratifiedKFold(n_splits=5, shuffle=True, random_state=464)`. Tek kaynak `contract/folds_seed464.csv` dosyasıdır. Doldurma, kodlama ve ölçekleme yalnızca eğitim katında fit edilir. |
| D6 | Algoritmalar | LogReg, LDA, GaussianNB, kNN, Decision Tree, Random Forest, Extra Trees, Bagging, AdaBoost, HistGradientBoosting, MLP, SVM-RBF. Hepsi scikit-learn içindedir. |
| D7 | Metrikler | Pozitif sınıf 1'dir. CA, F1, Precision, Recall, GPS ve AUC kat ortalaması ± standart sapma olarak verilir. GPS formülü hoca teyidine kadar çalışma varsayımıdır; karmaşıklık matrisi sayıları saklanır. |
| D8 | En iyi algoritma | CA değeri en yüksek olan algoritmadır. Bu ölçüt rapor şablonunda yazar. ROC için ilk beş de CA'ya göre seçilir. |
| D9 | E3 sınıflandırıcısı | `LogisticRegression(C=0.05, max_iter=2000)`. Ana ızgaradan önce sabitlenir. Sonucu rastgele tohuma bağlı değildir ve denemede S1, S2 ve S3'te üç sınıflandırıcının en yüksek CA değerini vermiştir. |
| D10 | Kümeleme | Dönüştürücü bütün satırlarda hedefsiz fit edilir, ardından PCA ile 20 bileşene inilir. k-means ve GMM bütün satırlarda; yaklaşık Ward sabit 8.000 satırlık örneklemde fit edilir ve kalan satırlar en yakın merkeze atanır. k = 2-6. k, üç iç metriğin çoğunluğuyla seçilir ve en küçük küme satırların en az %5'ini içerir. Ayarlar: k-means `n_init=10`; GMM `covariance_type="full", n_init=3`; silhouette 5.000 satırlık, Hopkins 1.000 satırlık örneklemde hesaplanır; bütün tohumlar 464'tür. |
| D11 | Rapor | Dil İngilizcedir, çünkü ödev metni ve şablon İngilizcedir. Şablon `Course Project - Report - v00g` dosyasıdır. |
| D12 | Sürümler | Python 3.11, numpy 2.4.6, pandas 3.1.2, scikit-learn 1.9.1, scipy 1.17.1. |

### 4.1 Dört strateji

| Strateji | NA hücresine yazılan değer | Kodlama | Sütun sayısı |
| --- | --- | --- | ---: |
| S0 | En sık değer | Kod sayı olarak kalır ve standartlaştırılır | 131 |
| S1 | En sık değer | One-hot | 392 |
| S2 | Ayrı `MISSING` düzeyi | One-hot | 497 |
| S3 | Eğitim katındaki dağılımdan tohumlu rastgele örnek | One-hot | 392 |

On bir sayım sütunu dört stratejide de medyanla doldurulur ve standartlaştırılır. Böylece her karşılaştırma tek bir kararı ölçer: S0→S1 kodlamayı, S1→S2 eksik değerin gösterimini, S1→S3 doldurma yöntemini.

S0, nominal yanıt kodlarını sayı kabul eden deneysel bir başlangıçtır. Kod numaralarının doğal uzaklığı olduğu varsayımı sonuç yorumuna taşınmaz; kategorilerin anlamı için ham veri sözlüğü kullanılır.

Dört strateji ödevle uyumludur. Ödev en az üç strateji ve aynı sabit özellik seti ister. Dört strateji de aynı 131 özelliği kullanır ve eksik değerlerin tamamını doldurur. S2 raporda "constant-category imputation" olarak adlandırılır.

Deneme değerleri kabul ölçütlerinde kullanılır. Değerler beş katın birleştirilmiş tahminlerinden hesaplandı; kat ortalamaları bunlardan en çok 0,0001 sapıyor.

| Ölçüm | S0 | S1 | S2 | S3 |
| --- | ---: | ---: | ---: | ---: |
| LogReg AUC | 0,8479 | 0,8539 | 0,8541 | 0,8527 |
| LogReg CA | 0,7739 | 0,7805 | 0,7807 | 0,7801 |
| LogReg GPS | 0,7590 | 0,7662 | 0,7665 | 0,7658 |
| LogReg hatalı çocuk | 7.445 | 7.230 | 7.224 | 7.242 |
| HistGB AUC (`max_iter=150, learning_rate=0.08`) | 0,8527 | 0,8523 | 0,8530 | 0,8517 |
| kNN AUC (`k=25`) | 0,8186 | 0,8128 | 0,8124 | 0,8122 |

### 4.2 Klasör sahipliği

```text
contract/                  K0'da donar; herkes okur, kimse değiştirmez
flourish/                  K0'da donar; herkes okur, kimse değiştirmez
track_a_data/              yalnızca Kol A yazar
track_b_classification/    yalnızca Kol B yazar
track_c_clustering/        yalnızca Kol C yazar
    code/run_all.py   results/   figures/   report/
report_final/              26 Aralık birleştirmesinde açılır
```

K0 `k0` dalında yapılır ve PR ile `main`'e girer. Birleşmeden sonra `contract-v1` etiketi atılır. Her kol bu etiketten kendi dalını açar: `track-a`, `track-b`, `track-c`. Klasörler ayrı olduğu için git çakışması oluşmaz. `data/strict_2023/` ve `data/processed/` gitignore kapsamındadır; bu yüzden paylaşılacak hiçbir dosya oraya yazılmaz. Donmuş bir dosyada hata bulunursa `contract-change` adlı ayrı bir PR açılır, üç kişi onaylar ve sözleşme sürümü artar. Ardından herkes `run_all.py` dosyasını yeniden çalıştırır.

### 4.3 Arayüzler

Üç kolun kullanacağı imzalar burada sabitlenmiştir. Bu kodu K0'da Göktuğ yazar; A ve B kendi sürümünü yazmaz.

```python
# flourish/__init__.py
CONTRACT_VERSION = "1"

# flourish/data.py
FEATURES: list[str]            # 131 sütun, manifest sırasıyla
COUNT_FEATURES: list[str]      # 11 sayım sütunu
load_xy()                      # -> X (NaN içerir), y (0/1), child_id
load_folds()                   # -> child_id sırasıyla 0-4

# flourish/strategies.py
STRATEGIES = ("S0", "S1", "S2", "S3")
make_preprocessor(strategy, seed=464)    # -> fit edilmemiş scikit-learn dönüştürücüsü
encoded_feature_source(preprocessor)     # -> her çıktı sütununun geldiği ham özellik (B5 ve C4 için)

# flourish/metrics.py
fold_metrics(y_true, y_pred, y_score)    # -> tn, fp, fn, tp, ca, f1, precision, recall, gps, auc

# flourish/oof.py
oof_predict(strategy, estimator, seed=464)
# -> child_id, fold, y_true, y_score, y_pred
# seed=464 sözleşme katlarını okur; başka tohum aynı kuralla yeni kat üretir (yalnızca A4 kullanır)
# y_score olasılık ya da karar değeridir; yalnızca sıralama için kullanılır

# flourish/run_info.py
write_run_info(results_dir, seed)        # -> run_info.json

# flourish/build_contract.py: contract/ dosyalarını yeniden üretir
# flourish/validate.py ve flourish/plotstyle.py
# python -m flourish.validate --contract | --track a | --track b | --track c | --all
save_fig(fig, track, name)
```

Her `results/` klasöründe bir `run_info.json` bulunur. Bu dosya veri SHA-256 değerini, sözleşme sürümünü, commit'i, tohumu ve kütüphane sürümlerini tutar.

### 4.4 Çıktı şemaları

Doğrulayıcı bu dosyaların satır sayısını ve sütun adlarını denetler.

| Dosya | Satır | Sütunlar |
| --- | ---: | --- |
| `contract/folds_seed464.csv` | 32.934 | `child_id, fold` |
| `data_dictionary.csv` | 155 | `column, label_en, role, semantic_type, valid_codes, special_codes, na_share, source, source_page` |
| `exclusions.csv` | 29 | `column, in_file, reason, representative` (dosyadaki 24 sütun ve dosyada bulunmayan 5 zorunlu madde) |
| `strategy_effects.csv` | 45 | `contrast, classifier, seed, delta_auc, delta_ca` |
| `fold_metrics.csv` | 240 | `strategy, algorithm, fold, tn, fp, fn, tp, ca, f1, precision, recall, gps, auc, fit_seconds` |
| `oof_logreg.csv.gz` | 131.736 | `strategy, child_id, fold, y_true, y_score, y_pred` |
| `cluster_metrics.csv` | 60 | `strategy, algorithm, k, sizes, silhouette, davies_bouldin, calinski_harabasz` |
| `cluster_labels.csv.gz` | 32.934 | `child_id` ve 36 etiket sütunu (`S0_kmeans_k2` biçiminde; k = 2, 3, 4) |
| `e3_membership.csv` | 32.934 | `child_id, y_true, err_S0, err_S1, err_S2, err_S3, always_wrong, error_type, e3_cluster` |

### 4.5 Rapor bölümü, şekil, tablo ve slayt dağılımı

Numaralar önceden ayrılmıştır; birleştirmede yeniden numaralama yapılmaz.

| Rapor bölümü | Sahip | Şekil ve tablo | Slayt |
| --- | --- | --- | --- |
| 1 Introduction | B | | 3 |
| 2 Related Work | B | | 4 |
| 3.1 Pipeline, 3.2 Preprocessing strategies | A | Fig. 1, Table 1 | 8, 9 |
| 3.3 Classification setup | B | Table 2 | 11 |
| 3.4 Clustering setup, 3.5 E3 design | C | | 17 |
| 4 Data | A | Table 3, Table 4, Fig. 2a, Fig. 2b | 5, 6, 7 |
| 5.1 Effect of preprocessing decisions | A | Table 5, Fig. 3 | 10 |
| 5.2 Classification results | B | Table 6, Fig. 4, Fig. 5, Fig. 6 | 12, 13, 14 |
| 5.3 Predictors and subgroup reliability | B | Fig. 7, Table 7 | 15, 16 |
| 5.4 Clustering results | C | Table 8, Fig. 8, Fig. 9, Fig. 10 | 18, 19 |
| 6 Extension E3 | C | Table 9, Table 10, Fig. 11, Fig. 12 | 20, 21 |
| 7 Conclusions, eyleme dönük bulgular | Ortak | | 22 |
| 7.1 Limitations and responsible use | A | | 23 |
| References | B | | |
| Appendix: sözlük, tam metrik tablosu, ekran görüntüleri | A, B, C | | |
| Kapak, içindekiler, teşekkür slaytları | C | | 1, 2, 24 |

Taslaklarda atıflar `[Bethell2019]` gibi anahtarlarla yazılır. Numaraları raporu birleştiren kişi verir. Slaytlar boş 16:9 Office temasında hazırlanır; temayı Kol C birleştirirken uygular.

## 5. K0: ortak başlangıç (Cuma 17:00-19:00)

| No | İş | Kim | Girdi | Çıktı | Kabul ölçütü |
| --- | --- | --- | --- | --- | --- |
| K0.1 | Tür tablosunu git'e eklemek | Melih | `data/strict_2023/column_types_roles.csv` | `references/strict_2023_column_types_roles.csv`, güncel `TYPES` yolu, `contract/feature_manifest.csv` | Temiz klonda iki betik çalışır: 131 özellik, 249.155 NA hücresi. |
| K0.2 | Araştırma dalını GitHub'a göndermek | Göktuğ | Yerel dal @ `64dbdaf` | `origin/feature/preprocess-research-goktug` | Diğer iki kişi `research/v2/FINDINGS.md` dosyasını açabilir. |
| K0.3 | Veri ve strateji modülü | Göktuğ | Manifest, yeni veri dosyası, `map_strict_values.py` çıktısı | `flourish/data.py`, `flourish/strategies.py`, `flourish/build_contract.py`, `contract/folds_seed464.csv`, `contract/feature_labels.csv` | Dört stratejinin çıktısında NaN yoktur. Sütun sayıları 131, 392, 497 ve 392 çıkar. |
| K0.4 | Metrik ve kat dışı tahmin modülü | Göktuğ | Bölüm 4.3 | `flourish/metrics.py`, `flourish/oof.py`, `flourish/run_info.py`, `requirements-lock.txt` | GPS'in iki yazımı aynı sonucu verir. LogReg, bölüm 4.1'deki AUC değerlerini ±0,001 ile üretir. |
| K0.5 | Doğrulayıcı, testler ve çizim stili | Göktuğ | Bölüm 4.3 ve 4.4 | `flourish/validate.py`, `flourish/plotstyle.py`, `tests/test_contract.py` | Eksik satır, yanlış sütun adı ve farklı veri SHA'sı hata üretir. |
| K0.6 | Dış bilgileri toplamak | Kol C | WebOnline, hoca | Sunum yönergesi, yükleme sınırı, grup numarası ve adı, hocaya mesaj (bölüm 11) | Cevaplar `contract/DECISIONS.md` içine yazılır. |
| K0.7 | Kararları onaylamak | Üçü birlikte | Bölüm 4 | `contract/DECISIONS.md`, `contract-v1` etiketi | Üç kişi onay verir. `RQ2_E3_ROADMAP.md` ile çelişen yerde bu plan geçerlidir. |

K0.2 birkaç dakikalık bir iştir ve ilk sırada yapılır, çünkü A2, A3, B5 ve B8 bu daldaki dosyaları okur. K0.1 beklenmez. Tablo hazır değilse araştırma dalındaki `07_data_dictionary.csv` dosyasının `proposed_type` sütunundan yedek tür tablosu üretilir ve `qualnum4_23` sıralı olarak işaretlenir. Bu yedek denendi; hat hatasız çalıştı ve 131 özellik üretti.

**Kollar neden birbirini beklemez**

| Olası bekleme | Çözüm |
| --- | --- |
| A ve B'nin K0 bitene kadar beklemesi | A1, A2, B1 ve Related Work ortak koda ihtiyaç duymaz; bu iki saatte onlar yapılır. |
| C'nin E3 için B'nin tahminlerini beklemesi | C, sabit LogReg tahminini `oof_predict` ile kendisi üretir. Denemede dört strateji 14 saniye sürdü. |
| B5 ve C4'ün değişken etiketlerini A1'den beklemesi | Etiketler K0'da `feature_labels.csv` olarak donar. 131 özelliğin tamamının etiketi hazırdır. |
| Raporda numara çakışması | Şekil, tablo ve slayt numaraları bölüm 4.5'te ayrılmıştır. |
| Teslim verisi için sonuçların beklenmesi | `Data.xlsx` yalnızca Kol A'nın çıktılarını içerir. |

## 6. Kol A: veri, ön işleme ve strateji analizi

Çıktı yolları `track_a_data/` klasörüne göredir.

| No | İş | Girdi | Çıktı | Kabul ölçütü |
| --- | --- | --- | --- | --- |
| A1 (Z) | Veri sözlüğü | `feature_labels.csv`, `references/strict_2023_code_meanings.csv`, `map_strict_values.py` çıktısı | `results/data_dictionary.csv` | 155 satırın her birinde etiket, tür, rol, geçerli kodlar, özel kodlar, NA payı, kaynak ve sayfa vardır. `child_id`, hedef ve `FWC` elle tamamlanır. |
| A2 (Z) | Sızıntı ve dışlama tablosu | Manifest, ödevdeki zorunlu liste, `literature_notes.md` bölüm 0 | `results/exclusions.csv`, Table 4 | 131 + 24 = 155 tutar. Dosyada bulunmayan beş zorunlu madde ayrıca listelenir. Hiçbir özelliğin hedefi tek başına belirlemediği gösterilir (en yüksek tek özellik AUC'si 0,712). |
| A3 (Z) | Veri kalitesi ve betimleme | Yeni veri dosyası, manifest, araştırma dalındaki `05_feature_blocks.csv` | `results/data_quality.json`, Fig. 2a, Fig. 2b, Table 3 | Hedef 18.990 / 13.944, kopya satır 0, sabit sütun 0, NA 249.155 hücre (%5,78), en az bir NA içeren satır %97,1. Table 3 özellikleri bloklara göre özetler; tam liste Appendix'tedir. |
| A4 (Z) | Tek karar analizi (RQ2) | `flourish`, LogReg, HistGB, kNN, kat tohumları 464-468 | `results/strategy_effects.csv`, Table 5, Fig. 3 | 45 satır (3 karşılaştırma × 3 sınıflandırıcı × 5 tohum). Farklar aynı katlarda eşleştirilerek hesaplanır, çünkü katlar arası sapma (yaklaşık 0,0035 AUC) S1, S2 ve S3 arasındaki farklardan büyüktür. Her fark tohum sapmasıyla verilir; sapmadan küçük bir fark etki olarak yazılmaz. S3'ün örnekleme tohumu da değişir. |
| A5 (E) | %20 yapay eksiklik testi | `flourish`, tohum 464 | `results/stress_mcar20.csv` | 12 satır. Bütün stratejiler aynı maskeyi kullanır. |
| A6 (Z) | Teslim verisi | A1, A2, yeni veri dosyası, katlar | `results/Data.xlsx`: `README`, `raw_data`, `modelling_data`, `data_dictionary`, `exclusions` | Dosya Excel'de açılır ve satır sayıları tutar. Yalnızca ham sayfa 15,6 MB'dir; toplam boyut yükleme sınırıyla karşılaştırılır. |
| A7 (Z) | Rapor ve slaytlar | A1-A4, A6 | Bölüm 3.1, 3.2, 4, 5.1, 7.1; Fig. 1, Table 1; slayt 5-10 ve 23 | Her ön işleme kararının gerekçesi vardır. Bulgu 4 (NA hücrelerinin %84'ü) metinde açıklanır. |

Sınırlılıklar bölümünde şu dört konu yer alır: 150 aday özelliğin yazarlarca hedefe bakılarak seçilmesi, hedef ile prediktörlerin aynı ebeveynden gelmesi, demografi sütunlarının olmaması ve hiperparametre ayarı yapılmaması.

## 7. Kol B: sınıflandırma, prediktörler ve güvenilirlik

Çıktı yolları `track_b_classification/` klasörüne göredir.

| No | İş | Girdi | Çıktı | Kabul ölçütü |
| --- | --- | --- | --- | --- |
| B1 (Z) | Algoritma yapılandırması | D6 | `code/classifiers.py`, Table 2 | 12 algoritmanın hiperparametreleri ızgaradan önce commit edilir. |
| B2 (Z) | Ana ızgara | `flourish`, B1 | `results/fold_metrics.csv`, `results/oof_logreg.csv.gz` | 240 satır vardır ve eksik birleşim yoktur. LogReg, HistGB ve kNN deneme değerlerinden en çok 0,001 sapar. |
| B3 (Z) | Ana tablo, ROC ve confusion matrix | B2 | Table 6, Fig. 5, Fig. 6 | Table 6 CA'ya göre azalan sıradadır ve GPS'i içerir. ROC grafiğinde beş eğri vardır. Yalnızca en iyi algoritmanın confusion matrix'i verilir. 48 satırlık tam tablo Appendix'tedir. |
| B4 (Z) | Stratejinin sınıflandırmaya etkisi (RQ2) | B2 | `results/rank_stability.csv`, Fig. 4 (12 × 4 ısı haritası) | "Strateji değişince en iyi algoritma değişiyor mu?" sorusu sıra korelasyonuyla cevaplanır. |
| B5 (Z) | Önemli ve yorumlanabilir prediktörler | LogReg, en iyi model, araştırma dalındaki `05_feature_blocks.csv` | `results/predictor_importance.csv`, Fig. 7 | Önem hem sütun hem blok düzeyinde verilir, çünkü sütunların bir kısmı aynı bilgiyi tekrarlar. İlk 10 özelliğin S0-S3 arasındaki örtüşmesi raporlanır. Nedensellik dili kullanılmaz. |
| B6 (Z) | Alt grup güvenilirliği | B2, `SC_CSHCN`, `AutismInd_23`, `WCRIdomains_23` | `results/subgroup_metrics.csv`, Table 7 | Her grup için n, CA, Precision, Recall ve GPS vardır. Bu iş E2 uzantısı değildir; gelir ve ırk sütunları dosyada bulunmaz. |
| B7 (E) | Friedman testi ve ağırlıklı metrikler | B2, `FWC` | `results/friedman.csv`, `results/weighted_metrics.csv` | `FWC` yalnızca değerlendirmede kullanılır. |
| B8 (Z) | Rapor ve slaytlar | B1-B6, `literature_notes.md` | Bölüm 1, 2, 3.3, 5.2, 5.3; `report/references.csv`; slayt 3, 4, 11-16 | En az sekiz kaynak vardır ve her biri açılıp kontrol edilmiştir. Notlarda "NOT VERIFIED" etiketi taşıyan kaynak kullanılmaz. |

Denemede hatasız çalışan yapılandırma: LogReg `C=0.05`; LDA `lsqr, shrinkage=auto`; GaussianNB; kNN `k=25`; Decision Tree `min_samples_leaf=50`; Random Forest ve Extra Trees `300 ağaç, min_samples_leaf=5`; Bagging `50 ağaç`; AdaBoost `200`; HistGB `max_iter=150, learning_rate=0.08`; MLP `(64,), alpha=1e-3, early_stopping`; SVM-RBF `C=1, gamma=scale`. SVM için `probability=True` yerine `decision_function` kullanılır.

GPS tanımı: Precision, Recall, Specificity ve NPV değerlerinin harmonik ortalamasıdır.

`GPS = 4·TP·TN / (4·TP·TN + (TP+TN)·(FP+FN))`

Kaynak: De Diego ve ark., "General Performance Score for classification problems", *Applied Intelligence* 52 (2022), DOI 10.1007/s10489-021-03041-7. Makale bu birleşimi UPM adıyla verir. Hocanın bu metriği kastettiği henüz teyit edilmedi (bölüm 11).

## 8. Kol C: kümeleme ve E3

Çıktı yolları `track_c_clustering/` klasörüne göredir.

| No | İş | Girdi | Çıktı | Kabul ölçütü |
| --- | --- | --- | --- | --- |
| C1 (Z) | Temsil ve küme eğilimi | `flourish`, bütün satırlar, hedefsiz | `results/representation.csv` | Dört satır vardır. PCA'nın açıkladığı varyans ve Hopkins istatistiği verilir. |
| C2 (Z) | Kümeleme ızgarası | C1 | `results/cluster_metrics.csv`, `results/cluster_labels.csv.gz` | 60 satır (3 algoritma × 4 strateji × k = 2-6). Küme boyutları 32.934'e toplanır. Silhouette, Davies-Bouldin ve Calinski-Harabasz vardır. |
| C3 (Z) | Stratejiler arası kararlılık (RQ2) | C2 | `results/cluster_stability.csv`, Fig. 10 | 54 satır (3 algoritma × k = 2, 3, 4 × 6 strateji çifti) ARI değeri içerir. |
| C4 (Z) | Küme profilleri | C2, `feature_labels.csv` | `results/cluster_profiles.csv`, Table 8, Fig. 8, Fig. 9 | Küme sayısı, boyutu, ayırt edici özellikleri ve flourishing oranı vardır. Hedef yalnızca kümeler kurulduktan sonra okunur. |
| C5 (Z) | E3: ortak hatalar | `oof_predict`, D9 | `results/e3_membership.csv`, Table 9, Fig. 11 | 32.934 satır vardır. Deneme değerleri: dört stratejide de yanlış 6.233, en az birinde yanlış 8.438, bağımsızlık varsayımıyla beklenen 79. |
| C6 (Z) | E3: hata kümeleri ve profilleri | C5, S2 temsili | `results/e3_cluster_metrics.csv`, `results/e3_cluster_profiles.csv`, Table 10, Fig. 12 | En az iki iç metrik vardır. Her kümede yanlış pozitif ve yanlış negatif payı verilir. Profil, doğru sınıflanan çocuklarla karşılaştırılır. |
| C7 (E) | Yeniden örnekleme kararlılığı | C2 | `results/cluster_bootstrap.csv` | 20 yeniden örneklemenin ARI dağılımı verilir. |
| C8 (Z) | Rapor ve slaytlar | C1-C6 | Bölüm 3.4, 3.5, 5.4, 6; slayt 1, 2, 17-21, 24 | E3 ayrı bir bölümdedir. |

Uygulama notları:

- Ward, 8.000 satırlık sabit bir örneklemde kurulur ve kalan satırlar en yakın merkeze atanır. Bütün satırların uzaklık matrisi yaklaşık 8,7 GB bellek ister.
- İç metrikler her stratejide farklı bir uzayda hesaplanır. Bu yüzden iki stratejinin silhouette değerleri kıyaslanmaz; strateji etkisi ARI ile ölçülür.
- K-means denemesinde üç iç metrik de dört stratejide k=2'yi seçti. Ana çözüm k=2, ikinci ayrıntı düzeyi k=3 olarak raporlanır. Stratejinin etkisi k=3'te belirginleşti: S1-S2 ARI 0,34, S1-S3 ARI 0,93.
- E3 denemesinde k=2 iki farklı hata grubu verdi. Birinci grupta (1.834 çocuk) özel sağlık ihtiyacı payı %89'dur ve hataların %58'i yanlış negatiftir. İkinci grupta (4.399 çocuk) bu pay %2'dir ve hataların %77'si yanlış pozitiftir. Başka bir deyişle, model bu çocukların çoğunu sorunsuz görür, ancak çocuklar flourishing ölçütünü karşılamaz.

## 9. Birleştirme ve teslim

### 9.1 Cumartesi akşamı

| Saat | İş | Kim |
| --- | --- | --- |
| 18:00 | Her kol bulgularını 10 dakikada anlatır. | Üçü |
| 18:30 | Çapraz denetim yapılır: A, B'yi; B, C'yi; C, A'yı denetler. | Üçü |
| 19:30 | Üç PR birleştirilir. Klasörler ayrı olduğu için sıra önemli değildir. | Üçü |
| 19:45 | `python -m flourish.validate --all` çalıştırılır. | B |
| 20:00 | RQ2'nin cevabı, eyleme dönük bulgular, Conclusions ve Abstract birlikte yazılır. | Üçü |
| 21:00 | Raporun, kod paketinin ve sunumun eksiksiz ilk sürümleri oluşturulur. | A, B, C |

Denetleyen kişi beş şeye bakar:

1. `git diff --name-only contract-v1...track-x` komutu yalnızca o kolun klasöründeki yolları döndürür.
2. `run_all.py` başka bir bilgisayarda çalışır.
3. Rapor bölümündeki her sayı bir `results/` dosyasında bulunur.
4. Şekiller tek başına okunabilir ve metinde atıflıdır.
5. Bölüm 10'da o kola bağlı bütün satırların kanıtı vardır.

`--all` komutunun çapraz denetimleri:

1. Üç kol aynı veri SHA'sını, aynı sözleşme sürümünü ve aynı kütüphane sürümlerini kullanır.
2. Kol B ile Kol C'nin LogReg tahminleri her stratejide en çok 33 çocukta (%0,1) farklıdır.
3. A4'ün 464 tohumlu sonuçları, B2'nin aynı sınıflandırıcı için verdiği AUC'den en çok 0,001 sapar.
4. Dört stratejide de yanlış sınıflanan çocuk sayısı Kol B'nin tahminlerinden yeniden hesaplanır ve Kol C'nin sayısıyla karşılaştırılır (±%1).
5. Bütün kollar aynı 131 özelliği kullanır; kümeleme girdisinde hedef sütunu yoktur.
6. Bölüm 4.5'teki 12 şeklin ve 10 tablonun dosyası vardır.
7. Kodda kişisel bilgisayar yolu (`C:\Users\...`) yoktur.

### 9.2 Pazar

| No | Saat | İş | Kim | Çıktı | Kabul ölçütü |
| --- | --- | --- | --- | --- | --- |
| M1 | 11:00-15:00 | Rapor montajı | A | `Report.docx`, `Report.pdf` | Şekil başlığı altta, tablo başlığı üsttedir; hepsi metinde atıflıdır. Abstract 15-250 kelimedir. Yazar, kurum ve e-posta alanları doludur. Şablon `.docm` olduğu için dosya `.docx` olarak kaydedilir. |
| M2 | 11:00-15:00 | Kod paketi ve AI beyanı | B | `Python Files.zip`, güncel README, AI beyanı | Zip boş bir klasöre açılır ve README'deki komutlarla LogReg satırları yeniden üretilir. Eski veriye ait denetim betikleri pakete girmez. |
| M3 | 11:00-15:00 | Sunum montajı | C | `Presentation.pptx` | 24 slayt vardır. Sunum yönergesindeki kontrol listesi işaretlenmiştir. |
| M4 | 15:00-18:00 | Çapraz okuma | A sunumu, B raporu, C kod paketini okur | Düzeltme listesi | Liste 18:00'de boştur. |
| M5 | 18:00-19:00 | Bütün hattı anlatma provası | Üçü | | Her kişi başka bir kolu anlatır ve soruları cevaplar. |
| M6 | 19:00-21:00 | Paketleme ve yükleme | A paketler, C denetler | Tek zip | Bölüm 10 satır satır okunur. Yüklenen zip geri indirilir ve açılır. |

AI beyanı için her kol kullandığı aracı, amacı, örnek istemi ve doğrulama yöntemini `report/ai_log.md` dosyasına yazar. Araştırma dalı ve PR #1 Claude Code ile üretildi. İlk commit'teki `.mjs` dosyaları OpenAI Codex kullanımına işaret ediyor; bunu Melih teyit eder.

Teslim klasörü:

```text
Groupid_GroupName – CENG464-Course Project/
    Groupid_GroupName - CENG464 Project - Report.docx
    Groupid_GroupName - CENG464 Project - Report.pdf
    Groupid_GroupName - CENG464 Project - Presentation.pptx
    Groupid_GroupName - CENG464 Project - Data.xlsx
    Groupid_GroupName - CENG464 Project - Python Files.zip
```

## 10. Gereksinim matrisi

Teslimden önce bu tablo satır satır okunur. Kanıtı olmayan satır varsa paket yüklenmez.

| No | Ödev gereksinimi | İş | Kanıt |
| ---: | --- | --- | --- |
| 1 | Hedef, prediktörler ve sınıf dengesi anlatılır | A3, A7 | Data bölümü, Fig. 2a |
| 2 | Eksik değer, geçersiz kod, kopya, kimlik ve sabit değişken raporlanır | A3 | `data_quality.json`, Fig. 2b |
| 3 | Açık bir veri sözlüğü hazırlanır | A1 | `data_dictionary.csv`, Appendix |
| 4 | Sızıntıya açık değişkenler belirlenir ve çıkarılır | A2 | `exclusions.csv`, Table 4 |
| 5 | Veri sürümü ve split belgelenir | K0.3, A7 | D1, D5, `folds_seed464.csv` |
| 6 | Her büyük ön işleme kararı açıklanır | A7 | Bölüm 3.2, Table 1 |
| 7 | Hedef değiştirilmez; zorunlu dışlananlar kullanılmaz | K0.5 | `tests/test_contract.py` |
| 8 | Eksik değerler doldurulur | K0.3 | NaN sayısı 0 testi |
| 9 | RQ2: en az üç strateji, aynı sabit özellik seti | K0.3 | S0-S3, 131 özellik |
| 10 | RQ2: sınıflandırma performansına etki | A4, B4 | Table 5, Fig. 3, Fig. 4 |
| 11 | RQ2: küme yapısına etki | C3 | Fig. 10 |
| 12 | RQ2: sonuçların kararlılığı | A4, B4, C3 | Tohum sapması, sıra korelasyonu, ARI |
| 13 | E3: aynı çocuklar mı yanlış sınıflanıyor | C5 | Table 9, Fig. 11 |
| 14 | E3: hatalı vakalar kümelenir ve profilleri anlatılır | C6 | Table 10, Fig. 12 |
| 15 | E3 aynı hedefi, katları ve özellik setini kullanır; ayrı bölümdedir | C5, C8 | Bölüm 6, `--all` denetimi |
| 16 | Stratified 5-fold ve en az 10 algoritma | B1, B2 | 12 algoritma, 240 satır |
| 17 | CA, F1, Precision, Recall ve GPS | B3 | Table 6 |
| 18 | Yalnızca en iyi algoritma için confusion matrix | B3 | Fig. 6 |
| 19 | İlk beş algoritma için tek grafikte ROC AUC | B3 | Fig. 5 |
| 20 | En az üç kümeleme algoritması; hedef kullanılmaz | C1, C2 | `cluster_metrics.csv` |
| 21 | Küme sayısı, boyutları ve en az iki iç metrik | C2, C4 | Table 8, Fig. 8 |
| 22 | Küme profilleri ve küme bazında flourishing oranı | C4 | Table 8, Fig. 9 |
| 23 | Önemli ve yorumlanabilir prediktörler | B5 | Fig. 7 |
| 24 | Sonuçların güvenilir ve sorumlu olduğunun değerlendirilmesi | B6, A7 | Table 7, bölüm 7.1 |
| 25 | Araştırma makalesinin bütün bölümleri | A7, B8, C8, M1 | `Report.docx` |
| 26 | Verinin boyutu, öznitelik adları, açıklamaları ve türleri | A1, A3 | Table 3, Appendix |
| 27 | Analiz hattı | A7 | Fig. 1 |
| 28 | Yapılan her analizin ekran görüntüsü | A, B, C | `figures/`, Appendix |
| 29 | Şekil ve tablo numarası, başlık yeri, metin içi atıf | M1 | `Report.docx` |
| 30 | İlginç ve eyleme dönük bulgular | Cumartesi 20:00 | Bölüm 7, slayt 22 |
| 31 | Tekrar üretilebilir kod | M2 | `Python Files.zip` |
| 32 | Analizde kullanılan veri seti | A6 | `Data.xlsx` |
| 33 | En çok 25 slaytlık, yönergeye uygun sunum | M3 | `Presentation.pptx` |
| 34 | Final araştırma makalesi | M1 | Bölüm 11, soru 2 |
| 35 | Word ile PDF birlikte, dosya adları, tek zip | M6 | Teslim klasörü |
| 36 | AI kullanım beyanı | M2 | Rapor sonu |
| 37 | Herkes bütün hattı anlar ve makaleye katkı verir | Çapraz denetim, M5 | Bölüm sahipliği, prova |
| 38 | Sonradan eklenebilecek gereksinim | Kol C | WebOnline, Cumartesi 17:00 ve Pazar 11:00'de kontrol edilir |

## 11. Açık noktalar ve riskler

Hocaya bugün sorulacaklar:

| No | Soru | Cevap gelmezse |
| ---: | --- | --- |
| 1 | "GPS" hangi metriktir? | Bölüm 7'deki General Performance Score kullanılır. TP, TN, FP ve FN saklandığı için tanım değişse bile hiçbir model yeniden koşmaz. |
| 2 | "Final research paper", "project report" dosyasından ayrı mıdır? | Tek belge teslim edilir, çünkü ödevin adlandırma listesinde yalnızca Report vardır. |
| 3 | Ödevde duyurulan ek gereksinim belli oldu mu? | Pazar akşamındaki tampon kullanılır. |

Hocaya ayrıca bilgi verilir: `ASDDrType_23` artık sızıntı nedeniyle değil, değerlerinin %95,5'i eksik ya da uygulanamaz olduğu için çıkarılıyor.

| Risk | Önlem |
| --- | --- |
| Bir kol G1'e yetişmez. | Ek işler iptal edilir ve denetleyen kişi kalan zorunlu işe katılır. |
| Bilgisayarlar arasında küçük sayısal farklar çıkar. | Kütüphane sürümleri kilitlenir. Tolerans AUC için 0,001, tahmin için 33 çocuktur. |
| Word birleştirmesi biçimi bozar. | Herkes aynı şablonun stillerini kullanır; numaralar önceden ayrılmıştır. |
| `Data.xlsx` yükleme sınırını aşar. | Koddan yeniden üretilebilen `modelling_data` sayfası çıkarılır. |
| RBF-SVM beklenenden uzun sürer. | Cuma gecesi arka planda koşar. Yetişmezse 11 algoritma kalır ve en az 10 koşulu yine sağlanır. |
| Eski kat dosyası kullanılır. | Doğrulayıcı kat dosyasında 32.934 satır arar. |
