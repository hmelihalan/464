# Sözleşme kararları

Sözleşme sürümü 1, 25 Aralık 2026.

`contract/` ve `flourish/` üç kolun ortak girdisidir. K0 PR'ı birleşip `contract-v1` etiketi atılınca ikisi de donar: herkes okur, kimse değiştirmez. Kökteki `build_strict_feature_manifest.py` ve `special_code_policy.py` de donar, çünkü `flourish` bunları kullanır. Bu iki dosya teslim edilen kod arşivinde de bulunmalıdır.

Donmuş bir dosyada hata bulunursa `contract-change` adlı ayrı bir PR açılır ve üç kişi onaylar. Ardından `flourish/__init__.py` içindeki `CONTRACT_VERSION` artırılır. Bir tablo değiştiyse `flourish/validate.py` içindeki `CONTRACT_SHA256` değeri de güncellenir. Son olarak herkes `run_all.py` dosyasını yeniden çalıştırır.

Kararların gerekçesi `docs/EKIP_CALISMA_PLANI.md` dosyasındadır. `RQ2_E3_ROADMAP.md` ile çelişen yerde plan geçerlidir.

## 1. Kararlar

| No | Konu | Karar |
| --- | --- | --- |
| D1 | Veri | `data/raw/nsch_2023_ml_ready_strict.csv`, 32.934 × 155, SHA-256 `36bf8bfc0fc020435106f2d718cb7e5262c26fba12827854fd6228042adc4eab`. Eski dosyadan sütun eklenmez. |
| D2 | Özellik seti | `contract/feature_manifest.csv` içindeki 131 özellik. Dışarıda kalan 24 sütun: 18 birebir kopya, `child_id`, `FWC`, `STRATUM`, `FIPSST`, hedef ve `ASDDrType_23`. Son sütun, NA payı %90'ı aşan özellik çıkarılır kuralıyla dışarıdadır (%95,5). İçeride kalanlarda en yüksek pay %81,2'dir (`SpEdAge_23`). |
| D3 | Özel kodlar | Kaynak ve sütun anlamı kontrol edilerek 90/95/995/9990 yapısal, 96/99/999/9999 eksik kod olarak NA olur; gerçek sayısal değerler korunur. Strict dosyada özellikler üzerinde gözlenenler 95, 96 ve 99'dur. Ayrıca dokuz özellikteki "uygulanamaz" 0 değeri NA olur; `CSHCNtype_23` içindeki 0 geçerli bir düzeydir. NA nedenleri `data/processed/strict_2023/selection_and_code_audit.csv` dosyasında ayrıdır. |
| D4 | Stratejiler | S0, S1, S2 ve S3 (bölüm 2). |
| D5 | Katlar | `StratifiedKFold(n_splits=5, shuffle=True, random_state=464)`. Tek kaynak `contract/folds_seed464.csv` dosyasıdır. Doldurma, kodlama ve ölçekleme yalnızca eğitim katında fit edilir. |
| D6 | Algoritmalar | LogReg, LDA, GaussianNB, kNN, Decision Tree, Random Forest, Extra Trees, Bagging, AdaBoost, HistGradientBoosting, MLP, SVM-RBF. |
| D7 | Metrikler | Pozitif sınıf 1'dir. CA, F1, Precision, Recall, GPS ve AUC kat ortalaması ± standart sapma olarak verilir. `flourish.metrics` içindeki GPS formülü, hocanın kastettiği tanım teyit edilene kadar çalışma varsayımıdır; TP/TN/FP/FN saklanır. |
| D8 | En iyi algoritma | CA değeri en yüksek olan algoritma. ROC için ilk beş de CA'ya göre seçilir. |
| D9 | E3 sınıflandırıcısı | `LogisticRegression(C=0.05, max_iter=2000)`. Ana ızgaradan önce sabitlenir. |
| D10 | Kümeleme | Dönüştürücü bütün satırlarda hedefsiz fit edilir, ardından PCA ile 20 bileşene inilir. k-means (`n_init=10`) ve GMM (`covariance_type="full"`, `n_init=3`) bütün satırlarda fit edilir. Ward, sabit 8.000 satırlık örneklemde fit edilir; kalan satırlara en yakın merkez etiketi atanır. Bu yaklaşık Ward çözümü raporda açıkça adlandırılır. k = 2-6. k, üç iç metriğin çoğunluğuyla seçilir ve en küçük küme satırların en az %5'ini içerir. Silhouette 5.000, Hopkins 1.000 satırlık örneklemde hesaplanır. Bütün tohumlar 464'tür. |
| D11 | Rapor | Dil İngilizcedir. Şablon `Course Project - Report - v00g` dosyasıdır. |
| D12 | Sürümler | Python 3.11, numpy 2.4.6, pandas 3.1.2, scikit-learn 1.9.1, scipy 1.17.1. Tam liste `requirements-lock.txt` dosyasındadır. |

### Ortak sınıflandırıcılar

A4, B2 ve C5 bu üç modeli aynı ayarlarla kullanır. Ayarlar farklı olursa kolların sonuçları birbirini tutmaz ve doğrulayıcı hata verebilir. Kalan dokuz modelin ayarları Kol B'nindir (B1).

| Ad | Tanım |
| --- | --- |
| `LogReg` | `LogisticRegression(C=0.05, max_iter=2000)` |
| `HistGB` | `HistGradientBoostingClassifier(max_iter=150, learning_rate=0.08, random_state=464)` |
| `kNN` | `KNeighborsClassifier(n_neighbors=25)` |

HistGB'de `random_state` yazılmazsa sonuç her koşuda değişir. Yalnızca bu tohumu değiştirmek S1→S2 AUC farkını -0,0001 ile +0,0009 arasında oynattı. A4'te kat tohumu 464-468 arasında değişirken `random_state` 464 kalır.

## 2. Stratejiler ve kabul ölçümü

| Strateji | NA hücresine yazılan değer | Kodlama | Çıktı sütunu |
| --- | --- | --- | ---: |
| S0 | En sık değer | Kod sayı olarak kalır, `StandardScaler` | 131 |
| S1 | En sık değer | One-hot | 392 |
| S2 | Ayrı `MISSING` düzeyi | One-hot | 497 |
| S3 | Eğitim değerlerinden tohumlu rastgele örnek | One-hot | 392 |

On bir sayım sütunu dört stratejide de medyanla doldurulur ve `StandardScaler` ile ölçeklenir. S0→S1 kodlamayı, S1→S2 eksik değerin gösterimini, S1→S3 doldurma yöntemini ölçer.

S0, nominal kategorilerin sayısal kodlarına aritmetik uzaklık verir. Bu bir deneysel kodlama karşılaştırmasıdır; nominal kodların sıralı veya eşit aralıklı olduğu iddia edilmez. S0 katsayıları kategori etkisi olarak yorumlanmaz; yorumlanabilir değişken profilleri için ham yanıt anlamları kullanılır.

Aşağıdaki değerler 25 Aralık'ta `oof_predict` ve D9 sınıflandırıcısıyla ölçüldü. Beş katın birleştirilmiş tahminlerinden hesaplandı; parantez içi plandaki deneme değeridir.

| Ölçüm | S0 | S1 | S2 | S3 |
| --- | ---: | ---: | ---: | ---: |
| AUC | 0,8479 (0,8479) | 0,8539 (0,8539) | 0,8541 (0,8541) | 0,8533 (0,8527) |
| CA | 0,7738 (0,7739) | 0,7805 (0,7805) | 0,7804 (0,7807) | 0,7801 (0,7801) |
| GPS | 0,7588 (0,7590) | 0,7663 (0,7662) | 0,7663 (0,7665) | 0,7658 (0,7658) |
| Hatalı çocuk | 7.451 (7.445) | 7.229 (7.230) | 7.231 (7.224) | 7.242 (7.242) |

Dört stratejide de yanlış sınıflanan çocuk 6.242 (6.233), en az birinde yanlış sınıflanan 8.448 (8.438). S3'ün AUC'si başka doldurma tohumlarıyla 0,8528 ile 0,8537 arasında değişir.

Sonuç aynı bilgisayarda her koşuda aynıdır. Başka bilgisayarda birkaç çocuk farklı çıkabilir, çünkü LogReg çözücüsü belirli bir toleransta durur. S1'in hata sayısı 1, 2, 3, 4 ve 12 iş parçacığıyla 7.226 ile 7.231 arasında kaldı; tek tek bakınca en çok 20 çocuğun tahmini değişti. Başka işlemci türleri taklit edildiğinde bu sayı 23 oldu.

Doğrulayıcı, B ile C arasında strateji başına en çok 33 çocuklık farkı kabul eder. Kollardan biri `max_iter=2000` yazmadığında fark 32'ye kadar çıktı, yani sınıra dayandı.

Raporda bir sayı tek bir kolun çıktısından alınır: metrikler B'den, E3 sayıları C'den.

## 3. Doğrulayıcının beklediği adlar

Plan dosya adlarını, sütunları ve satır sayılarını sabitler (bölüm 4.4), sütunlardaki değerleri sabitlemez. Aşağıdaki adlar K0'da seçildi. Farklı yazım hata üretir.

| Dosya | Sütun | Değerler |
| --- | --- | --- |
| `strategy_effects.csv` | `contrast` | `S0_to_S1`, `S1_to_S2`, `S1_to_S3`. `delta_auc` ve `delta_ca`, ikinci strateji eksi birinci stratejidir. |
| `strategy_effects.csv` | `classifier`, `seed` | `LogReg`, `HistGB`, `kNN`; 464-468 |
| `fold_metrics.csv` | `algorithm` | `LogReg`, `LDA`, `GaussianNB`, `kNN`, `DecisionTree`, `RandomForest`, `ExtraTrees`, `Bagging`, `AdaBoost`, `HistGB`, `MLP`, `SVM-RBF` |
| `cluster_metrics.csv` | `algorithm` | `kmeans`, `ward`, `gmm` |
| `cluster_labels.csv.gz` | etiket sütunları | `S0_kmeans_k2` biçiminde; k = 2, 3, 4 |
| `e3_membership.csv`, `oof_logreg.csv.gz` | `y_true`, `y_pred`, `err_S0`-`err_S3`, `always_wrong` | 0 ya da 1. `always_wrong`, dört `err_` sütunu da 1 ise 1'dir. |
| `exclusions.csv` | `column` | Dosyadaki 24 sütun ve dosyada bulunmayan `K6Q71_R`, `K7Q84_R`, `K7Q85_R`, `K7Q82_R`, `K7Q83_R` |

- Boş hücre yalnızca `representative`, `special_codes`, `source_page`, `error_type` ve `e3_cluster` sütunlarında kabul edilir. Ölçüm sütunları sayı içerir.
- SVM-RBF yetişmezse `fold_metrics.csv` bu algoritma olmadan, 220 satırla da kabul edilir. Yarım kalmış SVM-RBF satırları dosyaya yazılmaz.

`figures/` klasöründeki dosya adları rapor numarasıyla başlar: `fig05_roc.png`, `fig02a_target.png`, `table06_results.png`. Numaraların sahipleri planın 4.5 bölümündedir.

`--track` bir kolun `run_info.json` dosyasını ve tablolarını denetler. Şekiller, kişisel bilgisayar yolları ve kollar arası karşılaştırmalar yalnızca `--all` ile denetlenir. `OK` yalnızca planın 4.4 bölümündeki dosyalar için geçerlidir; `Data.xlsx`, `data_quality.json`, `rank_stability.csv`, `cluster_stability.csv` ve profil tabloları denetlenmez.

## 4. Yeni bilgisayarda kurulum

`nsch_2023_ml_ready_strict.csv` git'te yoktur. Elinizde yoksa [NSCH-CuratedDataSet](https://github.com/miguelarcosa/NSCH-CuratedDataSet) deposundaki `NSCH-flourishing.zip` içinde birebir aynısı bulunur.

```powershell
git clone https://github.com/hmelihalan/464.git
cd 464
# nsch_2023_ml_ready_strict.csv dosyasını data\raw\ klasörüne kopyalayın
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-lock.txt
.venv\Scripts\python.exe -m pytest tests
.venv\Scripts\python.exe -m flourish.validate --contract
```

Testler yaklaşık bir dakika sürer ve hiçbiri atlanmamalıdır; atlanan test, veri dosyasının yerinde olmadığını gösterir. Son komut `OK` yazmalıdır. Düz `pytest` modülleri bulamaz. macOS ve Linux'ta Python yolu `.venv/bin/python` olur.

Repo sizde zaten varsa `git clone` yerine `git pull` yeterlidir. Eski `data/processed/folds.csv` dosyası ilk veri setine aittir (1.978 satır) ve kullanılmaz.

`contract/` tabloları şu iki komutla yeniden üretilir; sonuç git'teki dosyalarla aynı olmalıdır:

```powershell
.venv\Scripts\python.exe map_strict_values.py
.venv\Scripts\python.exe -m flourish.build_contract
```

## 5. Kollarda kullanım

Komutlar repo kökünden ve modül olarak çalıştırılır. `python track_a_data/code/run_all.py` yazımı `flourish` paketini bulamaz.

```powershell
.venv\Scripts\python.exe -m track_a_data.code.run_all
.venv\Scripts\python.exe -m flourish.validate --track a
```

```python
from sklearn.linear_model import LogisticRegression

from flourish import ROOT, STRATEGIES, TRACK_DIRS
from flourish.data import FEATURES, load_folds, load_xy
from flourish.metrics import fold_metrics
from flourish.oof import oof_predict
from flourish.plotstyle import STRATEGY_COLORS, save_fig
from flourish.run_info import write_run_info
from flourish.strategies import encoded_feature_source, make_preprocessor

oof = oof_predict("S1", LogisticRegression(C=0.05, max_iter=2000))
rows = [fold_metrics(part["y_true"], part["y_pred"], part["y_score"]) for _, part in oof.groupby("fold")]

X, y, child_id = load_xy()                              # kümeleme yalnızca X'i kullanır
encoded = make_preprocessor("S2").fit_transform(X)      # numpy dizisi, NaN yok

write_run_info(ROOT / TRACK_DIRS["a"] / "results", seed=464)
```

- `oof.attrs["fit_seconds"]`, sınıflandırıcının beş kattaki fit süresini verir. B2 `fit_seconds` sütununu buradan alır. Ön işleme süresi dahil değildir.
- `oof_predict` 464 dışında bir tohumla çağrılırsa hem katlar hem S3'ün doldurma değerleri değişir. Bunu yalnızca A4 kullanır.
- Kol içindeki modüller de kökten itibaren tam yolla içe aktarılır: `from track_b_classification.code.classifiers import ...`. Yalnızca `import classifiers` yazmak hata verir.
- Dönüştürücünün çıktısında önce 11 sayım sütunu gelir. Çıktı sütunlarını adlandırmak için `FEATURES` sırası değil, `encoded_feature_source(preprocessor)` kullanılır. `get_feature_names_out()`, S2'nin `MISSING` düzeyini `category__K8Q31_-1.0` biçiminde yazar.

## 6. Tür tablosu notu

Plan, Melih'in tür tablosu gelmezse araştırma dalındaki sözlükten üretilecek bir yedek tanımlar (K0.1). Tablo 25 Aralık'ta `c8b5f6d` ile `data/strict_2023/column_types_roles.csv` yoluna eklendi. Bu yüzden yedek kullanılmadı ve `build_strict_feature_manifest.py` değiştirilmedi.

İki tablo karşılaştırıldı:

- 155 sütunun 36'sında tür farklıdır. Melih'in tablosu 29 sütunu sıralı yerine nominal, yedi sütunu karma sayar.
- On bir sayım sütunu iki tabloda aynıdır. Stratejiler yalnızca sayım sütunlarını ayırdığı için tür farkı model girdisini değiştirmez. Etkisi Table 3 ve veri sözlüğüyle sınırlıdır.
- Beş kopya grubunda temsilci farklıdır (bölüm 7, madde 1).

## 7. Kollar başlamadan bilinmesi gerekenler

1. **Beş özellik, `05_feature_blocks.csv` içinde başka adla geçer.** Bu dosyayı özellik listesiyle doğrudan birleştirmek beş özelliği düşürür (A3, B5). Önce aşağıdaki adlar değiştirilir; değerler birebir aynıdır. Dosyada ayrıca özellik olmayan `ASDDrType_23` de bulunur.

   | Özellik setindeki ad | Eski ad |
   | --- | --- |
   | `SC_CSHCN` | `CSHCN_23` |
   | `MAKEFRIEND` | `MakeFriend_23` |
   | `BULLIED_R` | `bullied_23` |
   | `SCREENTIME` | `ScreenTime_23` |
   | `K7Q02R_R` | `SchlMiss_23` |

2. **Blok dosyası ve literatür notları araştırma dalındadır.** Yolları `research/v2/out/05_feature_blocks.csv` ve `research/v2/web/literature_notes.md`. Blok dosyasında her satır bir bloktur ve `members` sütunundaki adlar boşlukla ayrılır. Dosyayı çalışma klasörüne almak için:

   ```powershell
   git restore --source origin/feature/preprocess-research-goktug -- research/v2/out/05_feature_blocks.csv
   ```

   Kol, dosyayı kendi klasörüne kopyalar; `research/` commit edilmez.
3. **A5, `oof_predict` ile yapılamaz.** Bu fonksiyon maskelenmiş özellik almaz. A5 `load_xy`, `load_folds` ve `make_preprocessor` ile kendi döngüsünü yazar.
4. **Doğrulayıcı, bir kolun gerçekten hangi özellikleri kullandığını göremez.** Çıktı tablolarında bu bilgi yoktur. Kümeleme girdisinde hedef bulunmadığı, kodu denetleyen kişi tarafından kontrol edilir.

## 8. Bekleyen dış bilgiler (K0.6)

| No | Konu | Cevap gelmezse | Cevap |
| ---: | --- | --- | --- |
| 1 | "GPS" hangi metriktir? | General Performance Score kullanılır (De Diego ve ark. 2022, DOI 10.1007/s10489-021-03041-7). TP, TN, FP ve FN saklandığı için tanım değişirse model yeniden koşmaz. | |
| 2 | "Final research paper", "project report" dosyasından ayrı mıdır? | Tek belge teslim edilir. | |
| 3 | Ödevde duyurulan ek gereksinim belli oldu mu? | Pazar akşamındaki tampon kullanılır. | |
| 4 | "How to Create Great Presentations" dosyaları nerede? | | |
| 5 | WebOnline yükleme sınırı nedir? | `Data.xlsx` büyük gelirse `modelling_data` sayfası çıkarılır. | |
| 6 | Grup numarası ve adı nedir? | | |
| 7 | Hocaya bilgi: `ASDDrType_23` artık sızıntı nedeniyle değil, değerlerinin %95,5'i NA olduğu için dışarıda. | | |

## 9. Onay (K0.7)

Üç kişi onaylayınca PR birleştirilir ve `contract-v1` etiketi atılır.

| Kişi | Kol | Onay | Tarih |
| --- | --- | --- | --- |
| | A | | |
| | B | | |
| | C | | |
