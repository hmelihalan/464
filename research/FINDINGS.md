# Ön işleme araştırması: bulgular

> ARŞİV (2026-12-17): Bu belge ilk veri setini (`data/raw/nsch_2023_ml_ready_full.csv`, 1.978 × 811) anlatır. Hoca veri setini değiştirdi; buradaki sayılar ve öneriler yeni veri için geçerli değildir. Güncel belge: `research/v2/FINDINGS.md`.

Dal: `feature/preprocess-research-goktug` (kök: `main` @ `739e527`). Tarih: 2026-12-17.

Bu belge ekip içi paylaşım içindir. Paylaşılan politika dosyalarına (`nsch_preprocess.py`, `special_code_policy.py`) dokunulmadı; bütün çalışma `research/` altındadır. Sınıflandırma ve kümeleme sonuçları **sonda** niteliğindedir: sabit hiperparametreli üç sınıflandırıcı ve k-means ile yalnızca ön işleme kararlarının etkisini ölçmek için kullanıldı. Ödevin istediği 10 algoritmalı karşılaştırma ve nihai kümeleme bu dalda yapılmadı.

## 1. Özet

| # | Bulgu | Kanıt |
| --- | --- | --- |
| B1 | Hedef, tanımladığı söylenen flourishing maddeleriyle neredeyse ilişkisiz; hedefi tek başına belirleyen değişken `ASDDrType_23`. | Tek değişken kat dışı AUC: `ASDDrType_23` 0,933; dışlanması zorunlu beş madde 0,50-0,53; dahil edilen 619 özellikte en yüksek 0,585. |
| B2 | `ASDDrType_23` olmadan ulaşılabilir performans düşük ve başka bir vekil değişken yok. | 809 sütunla AUC 0,985; `ASDDrType_23` hariç 808 sütunla 0,633; taslak 619 özellikle 0,63-0,65. |
| B3 | 0-5 yaş flourishing maddelerini (7 sütun) çıkarmak performansı düşürmüyor. | 619 → 612: LogReg 0,588 → 0,591, RF 0,651 → 0,653 (fark gürültü içinde). |
| B4 | "Eksik" denen hücrelerin %93,5'i cevapsızlık değil, sorunun hiç sorulmamasıdır. | Hücrelerin %18,94'ü yapısal (%15,06 form, %3,88 atlama), %1,31'i cevapsızlık. |
| B5 | `96` kodu cevapsızlık değildir; iki ayrı anlamı var. | Coğrafi gizleme (`CBSAFP_YN`, `MPC_YN`, `METRO_YN`) ve "yıl verilmiş, ay bileşeni kullanılmamış" (`SESPLANMO`, `SPCSERVMO`, bebek beslenme gün/hafta alanları). |
| B6 | Sütunların 605'ini one-hot kodlamak yanlış tipleme: 125 sıralı ölçek ve 16 sayım sırasını kaybediyor. | `research/out/02_feature_profile.csv`: 13 sürekli, 16 sayım, 125 sıralı, 279 ikili, 183 nominal, 3 sabit. |
| B7 | Ön işleme stratejisi toplu sınıflandırma metriklerini çok az değiştiriyor (en çok 0,016 AUC); tutarlı küçük etkiler doldurmadan değil kodlama ve ölçeklemeden geliyor. | Bölüm 6: 10 tekrarlı CV, eşleştirilmiş farklar. |
| B8 | Aynı stratejiler çocuk düzeyinde tahminleri belirgin biçimde değiştiriyor. | LogReg, toplantı S1 ile S3: 493 çocuğun doğru/yanlış durumu değişiyor (hata kümesi Jaccard 0,555). |
| B9 | Kümeleme yapısını ön işleme belirliyor. Yapısal kodu ayrı düzey olarak tutan her strateji, k=3'te yaş formunu birebir geri veriyor. | `NA_SKIP` düzeyli stratejilerde k-means k=3 ile `FORMTYPE` arasında ARI = 1,000. |
| B10 | Özellik seçimi, doldurma stratejisinden çok daha etkili. | Kat içi tek değişkenli filtre (ilk 50-100 kodlanmış sütun): LogReg AUC 0,59 → 0,65. |
| B11 | Hedef, otizm tanısını ilk koyan sağlayıcı ve otizm şiddetiyle karşı örneksiz uyumlu; `AutismSev_23` hedefin bir bileşeni gibi davranıyor. | `ASDDrType_23` ∈ {3, 4, 5, 99} → 886/886 hedef 0; ∈ {1, 2} ve `AutismSev_23` = 2 → 477/477 hedef 1. Bölüm 3.1. |
| B12 | Gözlenen `96` kodlarının neredeyse hiçbiri cevapsızlık değil; ayrıca 18 türev sütunda `0` "uygulanamaz" demek ve ekip maskesine girmiyor. | Bölüm 3.1 ve 5. |

Ekip kararı gerektiren öneriler bölüm 10'dadır.

## 2. Nasıl yeniden üretilir

```powershell
uv venv .venv
uv pip install --python .venv\Scripts\python.exe -r requirements.txt pytest
.venv\Scripts\python.exe -X utf8 research\01_leakage_audit.py
.venv\Scripts\python.exe -X utf8 research\02_feature_profile.py      # 03-06 bunun çıktısını okur
.venv\Scripts\python.exe -X utf8 research\03_strategy_probe.py 10    # yaklaşık 45 dakika
.venv\Scripts\python.exe -X utf8 research\04_cluster_probe.py
.venv\Scripts\python.exe -X utf8 research\05_feature_set_probe.py 3
.venv\Scripts\python.exe -X utf8 research\06_missingness_structure.py
.venv\Scripts\python.exe -X utf8 research\07_probe_summary.py
.venv\Scripts\python.exe -X utf8 research\08_target_origin_checks.py
.venv\Scripts\python.exe -m pytest tests -q                          # 13 test
```

Ortam: Python 3.11.0, numpy 2.4.6, pandas 3.1.2, scikit-learn 1.9.1, scipy 1.17.1. Ekip testleri (4) ve `nsch_preprocess.py` bu ortamda hatasız çalıştı; özellik sayısı 619, eksik hücre 248.000.

Bütün sondalar ekip taslağındaki 619 özelliği, ekip kod maskelerini (`special_code_policy.code_masks`) ve aynı katları (`StratifiedKFold(5, shuffle=True, random_state=464)`) kullanır. Doldurma, kodlama ve ölçekleme her katta yalnızca eğitim satırlarında fit edilir (`tests/test_research_strategies.py` bunu denetler).

## 3. Hedef ve sızıntı (B1-B3)

Betik: `01_leakage_audit.py`. Her sütun, özel kodları da ayrı düzey sayılarak kategorik alındı; kat içi hedef kodlamasıyla tek değişkenli kat dışı AUC ve yanlılığı düzeltilmiş Cramér's V hesaplandı; ayrıca her form içinde ayrı ayrı. Form içi AUC, katlar form içinde tabakalı olmadığı için kat başına AUC'lerin ortalamasıdır (bilgisiz bir sütun tam 0,500 alır).

- `ASDDrType_23`: V = 0,846, AUC = 0,933. Değer 3, 4, 5 veya 99 ise hedef her zaman 0 (886 çocuk); 1 veya 2 ise hedef %86,5 oranında 1 (1.008 çocuğun 872'si); 95 ise 42/42.
- Ödevin dışladığı beş madde: `K6Q71_R` 0,532; `K7Q83_R` 0,530; `K7Q84_R` 0,524; `K7Q82_R` 0,509; `K7Q85_R` 0,502. Taslakta dışlanan 14 türevin en yükseği 0,535 (`SchlEngage_23`).
- Dahil edilen 619 özellik: en yüksek tek değişken AUC 0,585 (`MentHDiff_23`); AUC > 0,55 olan 19 özellik; medyan 0,503. Form içinde en yüksek değerler T1 0,622 (`MentHCare_23`), T2 0,588, T3 0,597. En az 20 çocuk içeren ve hedefi %98 saflıkla sabitleyen düzeyi olan dahil özellik yok.
- 0-5 yaş flourishing bileşenleri (`curious0to5_23`, `tender_23`, `resil0to5_23`, `smile_23`, `K6Q70_R`, `K6Q73_R`, `K6Q72_R`): T1 formu içinde AUC 0,44-0,54. Ampirik sızıntı taşımıyorlar; çıkarılma gerekçesi ödevin "flourishing-derived" kuralıdır, performans değil. `curious0to5_23`, 0-5 yaşta `K6Q71_R` ile birebir aynıdır.
- Çok değişkenli tavan (HistGradientBoosting, ham kodlar, aynı katlar): 809 sütun 0,985 AUC / 0,929 doğruluk; `ASDDrType_23` hariç 808 sütun 0,633 / 0,606; taslak 619 özellik 0,632 / 0,602. Çoğunluk sınıfı doğruluğu 0,538.

Sonuç: `ASDDrType_23` dışında gizli bir sızıntı kaynağı bulunmadı. Rapor, sınıflandırıcıların 0,60-0,66 AUC bandında kalacağını ve bunun veri setinin özelliği olduğunu açıkça söylemelidir.

### 3.1 Hedefin kaynağı: dış kaynak taraması ve veri kontrolleri (B11)

Kullanıcının ayrı Claude Chat oturumu kod kitaplarını ve yayınları taradı ve şu hipotezi getirdi (H): veri seti Arcos-Argudo ve ark. (2026) "NSCH-Flourishing-ML" boru hattının ilk sürümünden türemiş olabilir ve hedef, flourishing maddelerinden değil otizm maddeleri `K2Q35A`-`K2Q35D`'den üretilmiştir: hedef = 1 ⟺ şiddet (`K2Q35C`) hafif ya da orta **ve** tanıyı ilk söyleyen (`K2Q35D`) birinci basamak ya da uzman. Dış kaynaklar bu dalda açılıp okunmadı; adresler Chat'in bildirdiği gibidir ve elle teyit edilmelidir: https://www.preprints.org/manuscript/202603.1867 ve doi 10.3390/data11050103.

Betik: `08_target_origin_checks.py`. Veride çalıştırılan kontroller:

| Kontrol | Sonuç |
| --- | --- |
| Ham `K2Q35A`-`K2Q35D` ve `K2Q35A_1_YEARS` veride var mı | Yok. `AUTISMMED`, `AUTISMTREAT`, `FPL_IF` var. H ham maddelerle doğrudan sınanamıyor. |
| `ASDDrType_23` ∈ {3, 4, 5, 99} | 886 çocuk, hepsi hedef 0 (şiddetten bağımsız). |
| `ASDDrType_23` ∈ {1, 2} ve `AutismSev_23` = 2 (hafif) | 477 çocuk, hepsi hedef 1. |
| `ASDDrType_23` ∈ {1, 2} ve `AutismSev_23` = 3 (orta ya da ağır) | 531 çocuk: 395 hedef 1, 136 hedef 0. H'ye göre 136 = ağır; türev sütun orta ile ağırı ayırmadığı için bu veride sınanamıyor. |
| `ASDDrType_23` = 95 | 84 çocuk, 42/42. `SC_AGE_YEARS` < 3 olan 84 çocukla ve `autism_23` = 95 ile birebir aynı satırlar. |
| H'ye karşı örnek | 0. İki türev sütun 1.978 çocuğun 1.363'ünde hedefi tek başına sabitliyor. |
| `AutismSev_23` tek başına | Kat dışı AUC 0,531 (form içinde T1 0,599, T2 0,554, T3 0,534). `ASDDrType_23` olmadan zayıf. |
| `AutismSev_23` çıkarılınca (619 → 618; B0, 3 tekrar) | LogReg 0,5882 → 0,5883; RF 0,6514 → 0,6497. Fark yok. |
| Otizm bloğunun dördü (`AutismSev_23`, `ASDAge_23`, `ASDMed_23`, `ASDBehTreat_23`) çıkarılınca | LogReg 0,5816; RF 0,6500. |

Yorum: H veriyle tutarlı ve karşı örnek yok, ama ham maddeler olmadığı için kanıtlanmış değil. Kesin test, Census 2023 topical public-use dosyasında aynı filtreyi kurmaktır (n = 1.978 ve 914 pozitif beklenir); bu dalda yapılmadı, dış dosya indirmeyi gerektirir. H doğruysa `AutismSev_23` hedefin tanım bileşeninin türevidir; `ASDDrType_23` dışlandığı için tek başına sızıntı gücü düşüktür, yine de ilkesel olarak sızıntı adayıdır. `ASDSevInd_23` onun birebir kopyasıdır ve zaten kopya olarak çıkarılmıştır.

Aynı taramadan gelen ve veride doğrulanan kod bulguları:

- Resmî karşılıklar (Chat'in bildirdiği kaynak: Census metodoloji raporu ve DRC kod kitabı): 90 = evren dışı, 95 = geçerli atlama, 96 = gizlilik nedeniyle bastırılmış, 99 = hatalı eksik. Türetilmiş `_23` sütunlarında bu kodlar değişkene özgü anlam da taşıyor.
- `MentHDiff_23` = 96 olan 84 satır, 3 yaş altı 84 çocukla birebir aynı: burada 96 yaş evreni dışı demek.
- `SatOthComm_23` = 96 olan 1.231 satır, `OtherComm_23` = 2 (iletişim kurulmadı ya da gerekmedi) olan 1.231 satırla birebir aynı: burada 96 payda dışı demek.
- `SESPLANMO` = 96 ⟺ `SESPLANYR` ≥ 3 ve `SPCSERVMO` = 96 ⟺ `K4Q37` ≥ 3 (istisnasız). Ay bileşeni yalnızca yıl 0-2 iken veriliyor.
- Özellik setindeki 96'lar (ölçüm sütunları hariç) 14 sütunda; `SC_ASIAN`'daki 4 hücre dışında hepsi yukarıdaki dört desenden ya da coğrafi gizlemeden biri. Yani gözlenen 96'ların neredeyse tamamı cevapsızlık değil.
- 18 türev sütunda `0` "uygulanamaz" anlamında (ziyaret yok, sevk gerekmedi, karar gerekmedi, gider yok, durum yok, CSHCN değil, hiç almadı): `FamCent_23`, `time_23`, `listen_23`, `sensitiv_23`, `info_23`, `partner_23`, `NoRefPrb_23`, `DrCommR_23`, `CareCoor_23`, `ShareDec_23`, `DiscussOpt_23`, `RaiseConc_23`, `BestChoice_23`, `MedBills_23`, `DailyAct_23`, `CSHCNtype_23`, `SpSerAge_23`, `SpEdAge_23`. Toplam 7.530 hücre; ekip maskesi bunları geçerli değer sayıyor. Sayılırsa yapısal pay %18,94 → %19,56. Bu sütunlar sayısal kodlanırsa 0 ölçeğin alt ucu gibi davranır. `0` anlamları 2018-2019 DRC kod kitabından geliyor; 2023 için teyit edilmedi.
- Chat'in 2018-2019 kod kitabından aktardığı etiketlerin bir kısmı 2023 verisiyle uyuşmuyor: `CSHCNComplex_23` {1, 2, 3}, `mhneeds_23` {1, 2, 3}, `frustrated_23` {1, 2, 3}, `FamResilience_23` {1, 2, 3} (0 yok); `DentCare_23` 4 düzey; `ACEct_23` 0-10. Etiket tablosu doğrudan tip haritasına işlenmedi.
- `FPL_IF` veride var (336 satırda 1). Altı `FPL` kopyası 322 satırda (%16,28) birbirinden farklı; kalan satırlarda altısı aynı değer.

## 4. Tip haritası (B6)

Betik: `02_feature_profile.py`. Çıktı: `research/out/02_feature_profile.csv` (619 satır: önerilen tip, etiket kaynağı, sorulduğu formlar, yapısal ve cevapsız payı, geçerli düzey sayısı, etiketler, yinelenen bilgi sütunları).

| Önerilen tip | Sütun | Etiketi ya da aralığı resmî listede | Etiketi doğrulanmamış |
| --- | ---: | ---: | ---: |
| Sürekli ölçüm | 13 | 13 | 0 |
| Sayım / süre | 16 | 16 | 0 |
| Sıralı | 125 | 110 | 15 |
| İkili | 279 | 189 | 90 |
| Nominal | 183 | 30 | 153 |
| Sabit (kod çıkarılınca tek düzey) | 3 | 1 | 2 |

- Sıralı tip, resmî cevap etiketlerindeki ölçek sözcüklerinden çıkarıldı (Always/Usually/Sometimes/Never, Excellent-Poor, agree-disagree, gün/saat/kez aralıkları vb.). Kural tabanlıdır; elle gözden geçirilmelidir.
- 11 sıralı sütunda ölçek dışı bir düzey var (`HCABILITY` 1 = "sağlık sorunu yok", `ATHOMEHC` ve `ARRANGEHC` 6 = "gerekmiyor", `K7Q02R_R` 6 = "okula kayıtlı değil", `K5Q20_R` 3 = "birden fazla sağlayıcı görmedi", okul hazırlığı maddelerinde 1 = "yapamıyor"). Bunlar sayısal kodlanırsa sıralama bozulur.
- 16 sayım sütununu ekip taslağı one-hot kodluyor: `SESPLANYR`, `SESPLANMO`, `K4Q37`, `SPCSERVMO`, `K11Q43R`, `HHCOUNT`, `FAMCOUNT` ve dokuz bebek beslenme gün/hafta/ay alanı.
- İkiden fazla düzeyi olan 168 sütunun (153 nominal, 15 sıralı) değer etiketleri Census listelerinde yok; `needs_codebook` olarak işaretlendi. Adı sayım gösteren 15'i sıralı, kalanı güvenli varsayılan olarak nominal bırakıldı. Kesin tipleme için DRC 2023 kod kitabı gerekir. İki düzeyli 90 türevin tipi belli (ikili), yalnızca etiketi doğrulanmamış.

## 5. Eksiklik yapısı (B4, B5)

Betik: `06_missingness_structure.py`. 619 özellik × 1.978 çocuk = 1.224.382 hücre.

| Tür | Hücre | Pay | Taşıyan sütun | Farklı sütun deseni |
| --- | ---: | ---: | ---: | ---: |
| Form kaynaklı yapısal (çocuğun formunda soru yok) | 184.420 | %15,06 | 159 | 5 |
| Atlama kaynaklı yapısal (kapı sorusuna bağlı) | 47.499 | %3,88 | 229 | 55 |
| Cevapsızlık (96, 99, 999, 9999, boş metin) | 16.081 | %1,31 | 541 | 373 |

- Sorulduğu formlar: 460 özellik üç formda da, 87 yalnızca T1, 41 T2+T3, 26 yalnızca T3, 3 T1+T2, 2 yalnızca T2. 91 özelliğin %70'ten fazlası yapısal (87'si T1'e özgü).
- Kategorik ve sıralı sütunlarda en sık değerle doldurma 213.463 hücreye (bu sütunların hücrelerinin %18,38'i) hiç sorulmamış bir sorunun cevabını yazar.
- Cevapsızlık sayısı hedefle ilişkisiz (AUC 0,499). Atlama kaynaklı yapısal sayısı zayıf ilişkili (genel 0,553; T1 içinde 0,605): atlama deseni bilgi taşıyor, cevapsızlık taşımıyor.
- Çocuk başına cevapsızlık: medyan 5, ortalama 8,1, en çok 224; 100 çocukta 20 ve üzeri.
- `96` kodu: ekip politikası bunu cevapsızlık sayıyor. Veri iki farklı anlam gösteriyor.
  - Coğrafi gizleme: `CBSAFP_YN` 507, `MPC_YN` 218, `METRO_YN` 184. Rastgele değil; eyalete bağlı olması beklenir (`FIPSST` zorunlu dışlama). En sık değerle doldurmak 507 çocuğa "CBSA içinde" yazar.
  - Kullanılmayan bileşen: `SESPLANMO` 1.203 ve `SPCSERVMO` 1.137 hücrede 96; yıl alanı (`SESPLANYR`, `K4Q37`) bu satırların hepsinde geçerli. Bebek beslenme gün/hafta/ay üçlülerinde de aynı desen (`FRSTSOLIDS_DAY_S` 491, `BREASTFEDEND_DAY_S` 399). `SatOthComm_23` 1.231 ve `MentHDiff_23` 84 hücrede 96; anlamı kod kitabından doğrulanmalı.
  - En yüksek "cevapsızlık" oranlı sütunların hepsi bu yüzden yüksek görünüyor (`SatOthComm_23` %63, `SESPLANMO` %63, `SPCSERVMO` %60, `CBSAFP_YN` %26). Gerçek 99 ailesi çok daha küçük.

## 6. Strateji sondası (B7, B8)

Betikler: `strategies.py`, `03_strategy_probe.py`, `07_probe_summary.py`. 15 strateji × 3 sınıflandırıcı × 10 tekrar × 5 kat. Tekrar 0 ekip katlarıdır (tohum 464); diğer tekrarlar tohum 465-473. AUC, beş katın birleştirilmiş kat dışı tahmininde hesaplandı.

Strateji tanımları (yapısal kod / doldurma / kodlama / ölçekleme):

| Ad | Yapısal kod | Doldurma | Kodlama | Ölçekleme |
| --- | --- | --- | --- | --- |
| M_S1 (toplantı S1) | NaN | medyan | hepsi sayısal kod | Standard |
| M_S2 (toplantı S2) | one-hot sütunlarda ayrı düzey | medyan / mod | 13 ölçüm sayısal, kalanı one-hot | Robust |
| M_S3 (toplantı S3) | NaN | KNN (k=5) | 13 ölçüm sayısal, kalanı one-hot | MinMax |
| B0 tipli taban | NaN | medyan / mod | sürekli, sayım, sıralı sayısal; ikili, nominal one-hot | Standard |
| B1 | ayrı düzey | B0 | B0 | B0 |
| B2 / B3 / B4 | NaN | KNN / Iterative / ortalama + `MISSING` düzeyi | B0 | B0 |
| B5 | NaN | B0 | M_S2 gibi | B0 |
| B6 / B7 | NaN | B0 | B0 | Robust / MinMax |
| B8 | ayrı düzey | KNN | B0 | B0 |
| T_* | ekip taslağı `make_preprocessor` aynen | | | |

AUC, 10 tekrarın ortalaması (tekrarlar arası standart sapma):

| Strateji | LogReg | RF | KNN |
| --- | ---: | ---: | ---: |
| M_S1 naif | 0,596 (0,006) | 0,657 (0,004) | 0,586 (0,004) |
| M_S2 yapısal | 0,600 (0,006) | 0,654 (0,006) | 0,586 (0,005) |
| M_S3 KNN | 0,599 (0,008) | 0,651 (0,005) | 0,602 (0,005) |
| B0 tipli taban | 0,591 (0,005) | 0,656 (0,005) | 0,602 (0,006) |
| B1 ayrı düzey | 0,590 (0,005) | 0,655 (0,005) | 0,600 (0,006) |
| B2 KNN | 0,596 (0,007) | 0,655 (0,007) | 0,607 (0,006) |
| B3 Iterative | 0,595 (0,005) | 0,655 (0,006) | 0,608 (0,005) |
| B4 ortalama + `MISSING` | 0,594 (0,006) | 0,655 (0,004) | 0,599 (0,006) |
| B5 hepsi one-hot | 0,602 (0,006) | 0,653 (0,005) | 0,598 (0,008) |
| B6 Robust | 0,596 (0,004) | 0,656 (0,005) | 0,592 (0,005) |
| B7 MinMax | 0,604 (0,005) | 0,656 (0,005) | 0,590 (0,004) |
| B8 ayrı düzey + KNN | 0,595 (0,006) | 0,656 (0,007) | 0,609 (0,006) |
| T `median_mode` | 0,601 (0,006) | 0,653 (0,006) | 0,596 (0,007) |
| T `mean_constant` | 0,606 (0,006) | 0,653 (0,005) | 0,592 (0,006) |
| T `knn_mode` | 0,602 (0,006) | 0,653 (0,005) | 0,598 (0,007) |

Doğruluk bütün stratejilerde LogReg 0,571-0,582, RF 0,614-0,623, KNN 0,567-0,585 aralığında; F1 0,46-0,55 (`03_strategy_scores.csv`).

B0'a göre eşleştirilmiş AUC farkı (aynı kat tohumunda strateji − B0; ortalama, parantez içinde 10 tekrardan kaçında pozitif):

| Değişen tek faktör | LogReg | RF | KNN |
| --- | ---: | ---: | ---: |
| B1: yapısal kod ayrı düzey | −0,002 (0) | −0,002 (2) | −0,002 (4) |
| B2: KNN doldurma | +0,005 (9) | −0,002 (4) | +0,005 (8) |
| B3: Iterative doldurma | +0,003 (8) | −0,002 (5) | +0,006 (10) |
| B4: ortalama + `MISSING` | +0,002 (9) | −0,001 (3) | −0,003 (3) |
| B5: hepsi one-hot | +0,010 (10) | −0,003 (2) | −0,004 (3) |
| B6: RobustScaler | +0,004 (10) | 0,000 (4) | −0,010 (0) |
| B7: MinMaxScaler | +0,012 (10) | 0,000 (3) | −0,012 (1) |

Okuma:

- Bütün etkiler küçük: en büyük mutlak fark 0,016 AUC (KNN sınıflandırıcı, M_S1 ve M_S2). Bir stratejinin kat tohumları arasındaki standart sapması 0,005-0,006; aynı tohumda 15 strateji arasındaki standart sapma LogReg 0,005, RF 0,003, KNN 0,008. Tek bir 5 katlı koşuda stratejiler birbirinden ayrılamaz.
- Eşleştirilmiş karşılaştırmada bazı etkiler küçük ama yön olarak tutarlı. En tutarlı olanlar eksik değer ele alışı değil, **kodlama ve ölçekleme**: LogReg'de one-hot ve MinMax +0,010 ve +0,012 (10/10); KNN sınıflandırıcıda Robust ve MinMax −0,010 ve −0,012.
- Eksik değer ele alışının kendisi (B1-B4) en çok ±0,006 oynatıyor. KNN ve Iterative doldurma LogReg ve KNN sınıflandırıcıda tutarlı küçük kazanç veriyor; yapısal kodu ayrı düzey yapmak hiçbir sınıflandırıcıda kazandırmıyor.
- RF bütün faktörlere duyarsız (|fark| ≤ 0,005).
- Toplantı üçlüsünde gözlenen farkların çoğu bu yüzden doldurmadan değil, birlikte değişen kodlama ve ölçeklemeden geliyor (örnek: KNN sınıflandırıcıda M_S1 − B0 = −0,016; ikisi de medyanla dolduruyor, fark sayısal kodlamada).
- Ekip taslağındaki üçlü birbirinden ayrılmıyor: RF'de üçü de 0,653; LogReg'de 0,601-0,606.

Çocuk düzeyinde kararlılık (ekip katları, tohum 464; `03_oof_seed464.csv`):

| | LogReg | RF | KNN |
| --- | ---: | ---: | ---: |
| Hata oranı aralığı (15 strateji) | 0,422-0,440 | 0,377-0,400 | 0,413-0,444 |
| Hata kümeleri arası Jaccard: en düşük / ortalama / en yüksek | 0,555 / 0,724 / 0,975 | 0,759 / 0,812 / 0,999 | 0,510 / 0,597 / 0,945 |
| Toplantı üçlüsünün üçünde de yanlış | 552 (%27,9) | 631 (%31,9) | 493 (%24,9) |
| Toplantı üçlüsünün en az birinde yanlış | 1.177 (%59,5) | 915 (%46,3) | 1.236 (%62,5) |
| Ekip taslağı üçlüsünün üçünde de yanlış | 769 (%38,9) | 663 (%33,5) | 648 (%32,8) |
| 15 stratejinin hepsinde yanlış | 426 (%21,5) | 531 (%26,8) | 263 (%13,3) |
| Hiçbirinde yanlış değil | 694 | 967 | 489 |

- LogReg tohumsuzdur, yani farklar tamamen ön işlemeden gelir: toplantı S1-S3 arasında 493 çocuğun doğru/yanlış durumu değişiyor (Jaccard 0,555), S1-S2 408 (0,615), S2-S3 349 (0,660). Ekip taslağında `median_mode` ile `knn_mode` yalnızca 31 çocukta ayrışıyor (0,964); B0 ile B1 41 çocukta (0,953).
- RF'de aynı strateji ve aynı katlarla yalnızca orman tohumunu değiştirmek 138-145 çocuğu değiştiriyor (Jaccard 0,83). RF'de stratejiler arası Jaccard ortalaması 0,81 (en düşük 0,76) olduğundan strateji etkisi tohum gürültüsünden ayrılamıyor.
- B0 + RF kat dışı olasılıklarının %30'u 0,45-0,55 aralığında; sınıra yakın çocuk çok.
- E3 ön izleme: "üç stratejide de yanlış" kümesinin büyüklüğü seçilen üçlüye ve sınıflandırıcıya göre 493 ile 769 arasında değişiyor. RF + toplantı üçlüsünde bu kümeye girme oranı formlar arasında benzer (%31-33), gerçek sınıfı 1 olanlarda %44, 0 olanlarda %21.

## 7. Kümeleme sondası (B9)

Betik: `04_cluster_probe.py`. Her strateji bütün satırlarda fit edildi (denetimsiz; hedef kullanılmadı), 20 bileşenli PCA üzerinde k-means (`n_init=10`, tohum 464).

| Strateji | k=3 siluet | k=3 ARI (küme, `FORMTYPE`) | k=3 küme boyutları | PC1 varyansının form payı |
| --- | ---: | ---: | --- | ---: |
| Toplantı S1 (hepsi NaN, medyan, sayısal kod) | 0,101 | 0,389 | 716 / 542 / 720 | 0,06 (PC2: 0,75) |
| Toplantı S2 (`NA_SKIP` düzeyi, one-hot, Robust) | 0,217 | 1,000 | 710 / 542 / 726 | 0,98 |
| Toplantı S3 (KNN, one-hot, MinMax) | 0,121 | 0,120 | 733 / 628 / 617 | 0,05 |
| B0 tipli taban (hepsi NaN, medyan/mod) | 0,098 | 0,374 | 707 / 519 / 752 | 0,04 (PC2: 0,77) |
| B1 = B0 + `NA_SKIP` düzeyi | 0,148 | 1,000 | 542 / 710 / 726 | 0,97 |
| B5 = B0 + hepsi one-hot | 0,127 | 0,417 | 853 / 540 / 585 | 0,83 |

- `NA_SKIP` düzeyi kullanan stratejilerde k=3 kümeleri yaş formunun kendisidir (542 / 710 / 726 = T1 / T2 / T3). En yüksek siluet bu stratejilerdedir; yani iç metrik, anketin yapısını "iyi kümeleme" diye ödüllendirir.
- Stratejiler arası k=3 ARI: S1-S2 0,39; S1-S3 0,35; S2-S3 0,12. Küme üyeliği stratejiye göre büyük ölçüde değişiyor.
- Hiçbir kümede flourishing oranı sınıf dengesinden (0,46) belirgin sapmıyor (0,39-0,54 aralığı).
- Yalnızca üç formda da sorulan 460 özellikle kümeleme yapıldığında form etkisi kayboluyor: ARI(küme, `FORMTYPE`) B0 için 0,001, B1 için 0,002 (`05_feature_set_probe.py`).

## 8. Özellik seti sondası (B3, B10)

Betik: `05_feature_set_probe.py`. Ön işleme B0'da sabit; 3 tekrar × 5 kat; AUC ortalaması (tekrarlar arası standart sapma).

| Özellik seti | Özellik | LogReg | RF |
| --- | ---: | ---: | ---: |
| F0 ekip taslağı | 619 | 0,588 (0,005) | 0,651 (0,005) |
| F1 = F0 − 7 adet 0-5 flourishing maddesi | 612 | 0,591 (0,005) | 0,653 (0,005) |
| F2 = F1 − yeniden kodlanmış kopyalar ve sabitler | 596 | 0,592 (0,005) | 0,650 (0,001) |
| F3 = F2 − başka sütunun kaba hali olan `_23` türevleri | 527 | 0,601 (0,009) | 0,658 (0,004) |
| F4 = F1'de yalnızca üç formda sorulanlar | 460 | 0,610 (0,002) | 0,650 (0,006) |
| F5 = F1, tek `FPL_I1` | 607 | 0,592 (0,005) | 0,651 (0,004) |
| F1 + kat içi filtre, ilk 25 kodlanmış sütun | 25 | 0,645 (0,005) | 0,638 (0,009) |
| F1 + kat içi filtre, ilk 50 | 50 | 0,653 (0,002) | 0,650 (0,003) |
| F1 + kat içi filtre, ilk 100 | 100 | 0,654 (0,005) | 0,660 (0,002) |
| F1 + kat içi filtre, ilk 200 | 200 | 0,646 (0,003) | 0,658 (0,005) |

- Filtre `SelectKBest(f_classif)` ile her eğitim katında yeniden seçildi; kat dışı satırlar seçime girmedi.
- Doğrusal model için özellik sayısını azaltmak +0,06 AUC kazandırıyor; bu, bölüm 6'daki en büyük strateji etkisinin (0,016) yaklaşık dört katıdır.
- Altı `FPL` kopyasından beşini atmak sonucu değiştirmiyor.
- F2 ve F3 satırları yalnızca "yinelenen bilgiyi atma" olarak okunmamalı. Kopya ve kaba hal ilişkisi ham kodlar üzerinden bulundu; model ise kodları NaN yapılmış ve doldurulmuş veriyi görüyor. Atılan bazı `_23` türevleri ham sütundaki 95'i gerçek bir düzeye çeviriyor (`EyeExam_23`, `EyeGlassContact_23`, `VisionDisorder_23`: 965'er satır; `MedBills_23`: 665 satır; `therapy_23`, `DrCommR_23`, `serve_23`), dolayısıyla atılınca atlama bilgisinin bir kısmı da gidiyor. F3'te bu durumdaki sütun sayısı 69 kaba halden 13'tür (3.487 hücre).
- Dikkat: RQ2 "aynı sabit geçerli özellik seti" istiyor. Filtre kullanılacaksa her strateji için aynı kural kat içinde uygulanmalı ve raporda belirtilmelidir; bu ekip kararıdır.

## 9. Yinelenen bilgi

`02_feature_profile.csv` içindeki `recoded_copy_of` ve `function_of` sütunları, ham kodlar üzerinden fonksiyonel bağımlılıkla bulundu (A'nın her düzeyi B'nin tek düzeyine gidiyorsa B, A'nın fonksiyonudur).

- 14 çift aynı bilgiyi farklı kodla taşıyor (28 sütun). CLAUDE.md'de bilinen 9 çifte ek olarak: `EYECARE1`/`EyeExam_23`, `EYECARE2`/`EyeGlassContact_23`, `EYECARE3`/`VisionDisorder_23`, `K3Q25`/`MedBills_23`, `ARRANGEHC`/`TimeCoord_23`.
- 104 sütun başka bir sütunun kaba halidir (örnek: `age5_23` ← `SC_AGE_YEARS`, `Cond2more_23` ← `CondCnt_23`, `Diff2more_23` ← `cntdiff`, `ChHlthSt_23` ← `K2Q01`, `famstruct5_23` ← `FAMILY_R`, `BIRTHWT_VL` ve `BIRTHWT_L` ← `BIRTHWT`).
- Kod çıkarılınca sabit kalan 3 sütun: `K6Q13A`, `autism_23`, `MEDB10ScrQ5_23`.

## 10. Ekip kararı için öneriler

Bunlar öneridir; paylaşılan politika ekip kararı olmadan değiştirilmedi.

1. **Özellik seti.** 7 adet 0-5 flourishing sütununu çıkar (619 → 612). Gerekçe ödev kuralı; performans kaybı yok. İsteğe bağlı: 3 sabit sütun ve 14 kopya çiftinin `_23` tarafı (612 → 596).
2. **Tip haritası.** `02_feature_profile.csv` başlangıç olarak kabul edilsin; 11 ölçek dışı düzey ve 168 `needs_codebook` sütunu gözden geçirilsin.
3. **`96` kodu.** Cevapsızlıktan ayrılsın ve yapısal gruba alınsın (bölüm 3.1): coğrafi üç sütunda ayrı "bastırılmış" düzeyi; `MentHDiff_23` ve `SatOthComm_23`'te evren / payda dışı; yıl/ay ve gün/hafta/ay bileşenleri tek süre değişkenine birleştirilsin ya da bileşen sütunları çıkarılsın.
4. **RQ2 stratejileri.** Toplantı tablosu her stratejide dört şeyi birden değiştiriyor. Önerilen kontrollü üçlü, kodlama ve ölçeklemeyi sabit tutup yalnızca eksik değer ele alışını değiştirir:
   - A (naif): yapısal ve cevapsız aynı NaN; medyan / mod.
   - B (yapısal farkındalıklı): yapısal kod kategoriklerde ayrı düzey; yalnızca cevapsızlık medyan / mod ile.
   - C (çok değişkenli): yapısal ve cevapsız aynı NaN; KNN.
   Kodlama ve ölçekleme etkisi isteniyorsa ayrı bir ablasyon tablosu olarak verilebilir (bu daldaki B5-B7).
5. **Değerlendirme.** Stratejiler arası fark (en çok 0,016 AUC) tek bir 5 katlı koşunun gürültüsüyle aynı büyüklükte olduğundan tekrarlı CV ve eşleştirilmiş fark raporlansın. RQ2'nin "kararlılık" ayağı çocuk düzeyinde ölçülsün (strateji değişince doğru/yanlış durumu değişen çocuk sayısı).
6. **E3 sınıflandırıcısı.** Tohuma bağlı olmayan bir sınıflandırıcı seçilsin (örneğin lojistik regresyon) ya da tohumlar üzerinden ortalama alınsın. RF'de yalnızca tohum değişimi 140 kadar çocuğun doğru/yanlış durumunu değiştiriyor (Jaccard 0,83); bu, stratejiler arası farkla aynı büyüklükte.
7. **Kümeleme temsili.** Önceden sabitlensin. Yapısal kod ayrı düzey olarak girerse kümeler yaş formudur. Seçenekler: yalnızca üç formda sorulan 460 özellik; ya da her form içinde ayrı kümeleme.

8. **`AutismSev_23`.** Sızıntı adayı olarak sızıntı tablosuna yazılsın ve dışlama için öğretim üyesinden `ASDDrType_23` ile aynı gerekçeyle onay istensin. Performans maliyeti yok (bölüm 3.1).
9. **Hedefin kaynağı.** H ekipçe değerlendirilsin ve öğretim üyesine sorulsun: veri seti Arcos-Argudo ve ark. boru hattından mı, hedef otizm maddelerinden mi kuruldu? Cevap raporun Data bölümünü ve sonuç yorumunu belirler. Hedef değiştirilmez, yalnızca belgelenir.
10. **`0` = uygulanamaz.** 18 türev sütunda 0 ya nominal kodlansın ya da sıralı kod + gösterge olarak ele alınsın; 2023 kod kitabıyla teyit edilsin.
11. **`FPL`.** Yalnızca `FPL_I1` kullanılsın ve üç stratejide sabit tutulsun; beş kopyayı atmak sonucu değiştirmiyor (bölüm 8). `povlev4_23` onun kaba halidir.

## 11. Sınırlar

- Sınıflandırıcı hiperparametreleri sabit ve ayarlanmamış (LogReg `C=0.05`; RF 300 ağaç, `min_samples_leaf=5`; KNN `k=25`). Mutlak AUC değerleri nihai sonuç değildir.
- Tip haritası kural tabanlıdır; 168 türev sütunun etiketi doğrulanmadı.
- Toplantı tablosu yoruma açık yerlerde şöyle okundu: S1'de bütün sütunlar sayısal kodla ve medyanla; S2'de sürekli sütunlardaki yapısal kodlar da medyanla dolduruldu (tablo belirtmiyor); S3'te KNN bütün sütunlarda 0-1 ölçeğinde çalıştı ve kategorik kodlar en yakın eğitim düzeyine yuvarlandı. `IterativeImputer` hafif ayarla çalıştı (`max_iter=3`, `n_nearest_features=20`).
- Kümeleme sondası yalnızca k-means ile ve PCA(20) üzerinde yapıldı.
- "Yapısal kod ayrı düzey" seçeneği yalnızca one-hot kodlanan sütunlarda çalışır. Tipli kodlamada (B1, B8) sıralı ve sayım sütunları sayısal blokta olduğundan yapısal hücrelerin %37,5'i (231.919'un 86.878'i) yine medyanla doldurulur; B1 ile B0 farkı "ikili ve nominal sütunlarda `NA_SKIP`" olarak okunmalıdır. Hepsi one-hot kodlamada (toplantı S2) bu oran %0,6'dır.
- KNN ve Iterative doldurma nominal kodların ortalamasını alıp en yakın eğitim düzeyine yuvarlar; komşuların hiçbirinde olmayan bir düzey üretebilir. Iterative çıktısı eğitim aralığına kırpılmıyor.
- `BREASTFEDEND_MO_S` tip haritasında sayım olarak duruyor (ekip taslağı sürekli sayıyor); "hepsi one-hot" kodlamada one-hot'a giriyor. Sütunun %79'u yapısal.
- `03` AUC'yi beş katın birleştirilmiş kat dışı tahmini üzerinde hesaplar (kat başına ortalama değil); bütün stratejilerde aynı olduğundan karşılaştırmayı etkilemez.
- Kod, ayrı bir inceleme ajanıyla bağımsız olarak gözden geçirildi: katlar arası sızıntı, satır/sütun hizalama hatası ya da yanlış vektörde hesaplanan metrik bulunmadı. İncelemenin bulduğu iki yorum sorunu (form içi AUC'nin taban düzeyi; F2/F3'ün atlama bilgisini de atması) düzeltildi ya da yukarıda not edildi.
- 96 kodunun ve türevlerdeki 0'ın anlamları veri desenleri ve Claude Chat'in aktardığı 2018-2019 / 2024 belgeleriyle eşleştirildi; 2023 DRC kod kitabı ve 2023 metodoloji raporu doğrudan okunmadı.
- Bölüm 3.1'deki dış kaynak bilgileri (ön baskı, makale, kod kitabı sayfaları) Claude Chat'ten aktarıldı ve bu dalda bağımsız olarak açılıp doğrulanmadı.

## 12. Dosyalar

| Dosya | İçerik |
| --- | --- |
| `research/common.py` | Ham veri, ekip özellik seti, yapısal / cevapsız maskeleri, katlar |
| `research/strategies.py` | Dört bağımsız faktörlü (yapısal kod, doldurma, kodlama, ölçekleme) ön işleme; 12 hazır strateji |
| `research/01_leakage_audit.py` … `07_probe_summary.py` | Yukarıdaki bölümlerin betikleri |
| `research/08_target_origin_checks.py` | Bölüm 3.1'deki hedef kaynağı ve kod kontrolleri |
| `research/out/01_leakage_scan.csv` | 808 sütun için hedef ilişkisi (genel ve form içi) |
| `research/out/02_feature_profile.csv` | 619 özellik için tip haritası ve profil |
| `research/out/03_strategy_scores.csv`, `03_oof_seed464.csv` | Strateji sondası skorları ve çocuk bazında kat dışı olasılıklar |
| `research/out/04_cluster_probe.csv`, `05_feature_set_scores.csv`, `06_feature_absence.csv` | Kümeleme, özellik seti ve eksiklik tabloları |
| `tests/test_research_strategies.py` | 9 test: NaN'sız çıktı, yalnızca eğitim katı istatistiği (basit, KNN, Iterative; karışık indeksler), eğitim düzeyine yuvarlama, `NA_SKIP` ayrımı, kodlama blokları, geçersiz faktör |

Bu dalın betikleri ve belgesi Claude Code (Claude Fable 5.2) ile üretildi; bölüm 3.1'deki kaynak taraması Claude Chat ile yapıldı. İkisi de AI kullanım beyanına yazılmalıdır.
