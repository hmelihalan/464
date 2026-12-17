# Yeni veri seti (strict) üzerinde ön işleme araştırması

Dal: `feature/preprocess-research-goktug`. Tarih: 2026-12-17.
Veri: `data/nsch_2023_ml_ready_strict.csv`, SHA-256 `36bf8bfc0fc020435106f2d718cb7e5262c26fba12827854fd6228042adc4eab`.

Bu belge, hocanın değiştirdiği veri setinin ilk incelemesidir. İlk veri seti (`data/raw/nsch_2023_ml_ready_full.csv`) için yazılmış `research/FINDINGS.md` artık yalnızca arşivdir; oradaki sayıların hiçbiri yeni veri için geçerli değildir. Buradaki her sayı bu makinede betik çalıştırılarak üretildi; internetten gelen bilgiler ayrı bölümdedir ve kaynağıyla verilir.

Sınıflandırıcı ve k-means koşuları yalnızca ön işleme kararlarını ölçen sondalardır; nihai 10 algoritmalı karşılaştırma, nihai kümeleme ve E3 değildir.

## 1. Kısa özet

| No | Bulgu | Sonuç |
| --- | --- | --- |
| Y1 | Yeni veri 32.934 satır × 155 sütun; 155 sütunun hepsi eski 811 sütunun içinde. Örneklem artık yalnızca otizmli çocuklar değil, 6-17 yaşın tamamı. | Eski verideki 0-5 yaş, form (90) kodları, demografi ve gelir sütunları yok. |
| Y2 | Hedef yeniden tanımlanmış: `K6Q71_R`, `K7Q84_R`, `K7Q85_R`, `K7Q82_R` maddelerinin dördü de "always/usually" ise 1. Eski veriyle eşleşen 1.415 satırda bu kural 1.415/1.415 tutuyor. | Hedef artık ödev metnindeki tanımla aynı. Eski hedef aynı çocukların %45'inde farklıydı. |
| Y3 | Tek değişkenli sızıntı yok: en yüksek tek özellik AUC 0,712; hiçbir özelliğin hedefi sabitleyen düzeyi yok. `ASDDrType_23` artık sızıntı değil (AUC 0,539). | Sızıntı tablosu yeniden yazılmalı; `ASDDrType_23` karantinasının gerekçesi kalmadı. |
| Y4 | Problem artık öğrenilebilir: 150 özellikle çok değişkenli AUC 0,852, doğruluk 0,778 (çoğunluk sınıfı 0,577). Eski veride tavan 0,63-0,66 idi. | Sınıflandırma karşılaştırması anlamlı hale geldi. |
| Y5 | 150 özelliğin 18'i birebir kopya, 32'si daha ince bir sütunun kabalaştırılmış hali; 132 tekil özellik 26 korelasyon bloğuna toplanıyor. Blok başına tek özellik (26 özellik) AUC 0,842 veriyor ; kat içi seçimle 0,844. 50 yedekli sütunu çıkarmak performansı değiştirmiyor (bölüm 5.7). | Özellik seti çok yedekli; sabit geçerli özellik seti kararı gerekiyor. |
| Y6 | Eksiklik çok az: cevapsızlık (99) hücrelerin %0,90'ı, geçerli atlama (95/96) %1,46'sı. Satırların %81'inde hiç cevapsızlık yok. Cevapsızlığın %66'sı satırların %3,5'inde toplanıyor (anketin son bölümlerini boş bırakanlar). | Yaş formuna bağlı yapısal eksiklik (eski verinin ana konusu) tamamen kalktı. |
| Y7 | Doğal eksiklikle doldurma yöntemi sonucu değiştirmiyor: tipli tabana göre KNN, iterative, ortalama+sabit ve atlama düzeyi farkları en çok 0,0006 AUC. Fark yaratan kodlama ve ölçekleme: LogReg'de ham sayısal kodlama −0,006; KNN'de MinMax −0,018. | RQ2'nin "eksik değer stratejisi" kısmı bu veride neredeyse etkisiz; bölüm 8'deki kapsam sorusu buradan çıkıyor. |
| Y8 | Kümeler artık yaş formunu değil sağlık ihtiyacı durumunu izliyor (k=2'de CSHCN ile ARI 0,55-0,81). Doldurma yöntemi kümeleri az değiştiriyor (ARI 0,89-1,00); kodlama değiştiriyor (ARI 0,37-0,86). | Küme yapısı için belirleyici ön işleme kararı kodlamadır. |
| Y9 | Sürekli sütun yok: 150 özellikte 72 sıralı, 40 ikili, 26 nominal, 12 sayım (sondalarda kullanılan 132 tekil özellikte 62, 36, 22, 12). | Ekip taslağındaki `median_mode` ve `knn_mode` artık birebir aynı işlemi yapıyor. |
| Y10 | Sütunlar dosyada hedefle ilişkiye göre sıralı (dosya konumu ile tek özellik AUC arasında Spearman −0,81). Kaynak makale bunu doğruluyor: 150 özellik karşılıklı bilgi ile, bizim katlarımıza giren satırların %70'i üzerinde seçilmiş. | Çapraz doğrulama sonuçları bir miktar iyimser olabilir; raporda sınırlılık olarak yazılmalı. |
| Y11 | Dosya yayımlanmış bir veri seti: Arcos-Argudo ve ark., *Data* 2026;11(5):103. Makalenin taban sonucu (LogReg ROC-AUC 0,847, RF 0,845) burada yaklaşık olarak yeniden üretildi (aynı işlem hattı, 5 katlı çapraz doğrulama: 0,846-0,847 ve 0,847). Tipli kodlama LogReg'i 0,854'e çıkarıyor. | Raporun veri ve literatür bölümleri için birincil kaynak; karşılaştırma tabanı hazır. |
| Y12 | 2023 DRC kod kitabı bulundu: 101 türev göstergenin etiketi ve türetme kuralı çıkarıldı, 30'dan fazla kural veride istisnasız doğrulandı. 10 göstergede 0 değeri resmen "uygulanamaz" demek; 95/96 ile birlikte 132 tekil özellikte hücrelerin %5,5'i (150 özellikte %5,1). | 155 sütunluk veri sözlüğü taslağı hazır (`out/07_data_dictionary.csv`). |
| Y13 | Demografi yok: yaş, cinsiyet, ırk/etnisite, gelir (`FPL`), sigorta, aile tipi, `FORMTYPE` sütunları veride değil. | RQ1-E2, RQ1-E3 ve RQ2-E2 uzantıları bu veriyle yapılamaz. Adalet değerlendirmesi yalnızca sağlık durumu alt grupları ve eyalet üzerinden yapılabilir. |

## 2. Yeniden üretim

```powershell
.venv\Scripts\python.exe -m pytest tests -q                       # 20 test
cd research\v2
..\..\.venv\Scripts\python.exe -X utf8 01_profile.py              # profil, sızıntı, kopyalar, eksiklik
..\..\.venv\Scripts\python.exe -X utf8 02_strategy_probe.py 1     # strateji sondası (doğal eksiklik)
..\..\.venv\Scripts\python.exe -X utf8 02_strategy_probe.py 1 0.2 # stres testi: %20 yapay eksik
..\..\.venv\Scripts\python.exe -X utf8 03_cluster_probe.py        # küme sondası
..\..\.venv\Scripts\python.exe -X utf8 04_probe_summary.py natural
..\..\.venv\Scripts\python.exe -X utf8 05_data_understanding.py   # atlama mantığı, bloklar, doz-yanıt
..\..\.venv\Scripts\python.exe -X utf8 06_codebook_checks.py      # resmi kuralların veride sınanması
..\..\.venv\Scripts\python.exe -X utf8 07_data_dictionary.py      # veri sözlüğü
..\..\.venv\Scripts\python.exe -X utf8 08_not_applicable_probe.py # uygulanamaz değerler, yayımlanan taban
..\..\.venv\Scripts\python.exe -X utf8 09_seed_noise.py           # kat tohumu gürültüsü, yaklaşık 6 dakika
..\..\.venv\Scripts\python.exe -X utf8 10_feature_set_probe.py    # özellik seti boyutu
```

Kat tanımı değişmedi: `StratifiedKFold(n_splits=5, shuffle=True, random_state=464)`; her katta 2.788-2.789 sıfır ve 3.798 bir var.

## 3. Ne değişti

| Konu | İlk veri (full) | Yeni veri (strict) |
| --- | --- | --- |
| Boyut | 1.978 × 811 | 32.934 × 155 |
| Örneklem | Otizm tanılı çocuklar, 0-17 yaş | 6-17 yaşın tamamı; otizmi olmayan 31.242, otizmli 1.441 |
| Hedef oranı | 1 = %46,2 | 1 = %57,7 (FWC ağırlıklı %59,7) |
| Hedef tanımı | Dört maddeden üretilemiyordu; `ASDDrType_23` ile neredeyse belirleniyordu | Dört maddenin hepsi "always/usually" (doğrulandı) |
| Dışlanması zorunlu maddeler | Veride vardı | Beş madde ve 14 flourishing türevi veride yok; `FWC`, `STRATUM`, `FIPSST` duruyor |
| Aday özellik | 619 (ekip taslağı) | 150; tekil 132 |
| Sürekli sütun | 13 | 0 |
| Form kodu (90) | Hücrelerin %15'i | Yok |
| Geçerli atlama (95/96) | %3,9 | %1,46 (9 sütun) |
| Cevapsızlık (99) | %1,3 | %0,90 |
| Çok değişkenli AUC tavanı | 0,63-0,66 | 0,852 |
| Demografi, gelir, sigorta | Var | Yok |

### 3.1 Aynı çocuklar iki dosyada da var

Yeni dosyadaki 153 ortak sütunun tamamı üzerinden satır eşleştirmesi yapıldı (anahtar çakışması yok).

- Eski verinin 6-17 yaşındaki 1.436 satırının 1.415'i yeni dosyada birebir aynı özellik değerleriyle bulunuyor. Bulunmayan 21 satırda flourishing maddelerinin en az biri cevapsız.
- Eski verinin 0-5 yaşındaki 542 satırının hiçbiri yeni dosyada yok.
- Eşleşen 1.415 satırda eski ve yeni hedef 633 satırda farklı (eski 1 → yeni 0: 538; eski 0 → yeni 1: 95).
- Eski dosyada duran dört madde ile yeni hedef karşılaştırıldı: dördü de 1 ya da 2 ise yeni hedef 1, değilse 0. 1.415 satırda istisna yok. `K7Q83_R` (ödev) kurala dahil değil; dahil edilince 9 satır uyuşmuyor.

Sonuç: yeni veri, ödev metnindeki hedef tanımının ("learning interest, task persistence, emotional regulation, caring about school performance") doğru uygulanmış hali. Eski verideki hedef hatalıydı; ilk turdaki "hedef otizm maddelerinden üretilmiş" hipotezi ve `ASDDrType_23` sızıntısı o hatalı hedefe aitti.

## 4. Veriyi anlama

### 4.1 Tasarım değişkenleri

- `FWC` (ağırlık) 19,7-54.078 arasında; etkin örneklem büyüklüğü 8.607. Ağırlıksız hedef oranı %57,7, ağırlıklı %59,7. Ödev `FWC`, `STRATUM`, `FIPSST` sütunlarını prediktör olarak yasaklıyor; üçünün birlikte AUC'si 0,523.
- 51 eyalet; eyalet başına 331-3.298 satır; eyalet hedef oranı %49,9-%65,7.

### 4.2 Özel kodlar

Yeni veride yalnızca üç kod kaldı ve hiçbir sütunda gerçek ölçümle karışmıyor (en büyük geçerli değer 23).

| Kod | Görüldüğü yer | Veriden çıkan anlam |
| --- | --- | --- |
| 96 | Yalnızca `ASDDrType_23`, 31.242 hücre | `AutismInd_23` = 1 (otizm yok) olan satırların tamamı ve yalnızca onlar: soru uygulanmıyor |
| 95 | `A2_MENTHEALTH` 5.383; `MotherMH_23`, `MotherHSt_23` 3.055; `FatherMH_23`, `FatherHSt_23` 6.577; `RaiseConc_23`, `BestChoice_23`, `DiscussOpt_23` 5.371 | İkinci yetişkin yok; anne ya da baba birincil bakıcı olarak bildirilmemiş; karar maddelerinde son 12 ayda sağlık ziyareti olmamış (bu 5.371 satırın hepsinde `DrCommR_23` = 0) |
| 99 | 129 sütun, 44.231 hücre | Cevapsızlık |

- Anne ve baba sütunlarında 95 aynı satırlarda birlikte görülür (ruh sağlığı ve genel sağlık çifti). Anne ve baba birlikte 95: 1.203 satır.
- Türev göstergelerde 0 değeri bir eksik kodu değil, gerçek bir düzeydir ("koşul yok", "hizmete gerek olmadı"): örneğin `SpEdAge_23` = 0 26.552 satır, `DailyAct_23` = 0 19.256 satır, `RaiseConc_23` = 0 14.941 satır. Resmi etiketler bölüm 6.2'de.
- Atlamanın uygulandığı satırlarda hedef oranı farklı: baba bilgisi yoksa %51,4 (varsa %59,2), ikinci yetişkin yoksa %52,9 (varsa %58,6), karar maddeleri atlanmışsa %63,7 (değilse %56,5). Atlama bilgi taşıyor; doldurulup silinmemeli.
- Cevapsızlık (99) hücrelerinde hedef oranı %56,9, genel ortalama %57,7. En az 100 cevapsız hücresi olan 113 sütunda bu oran ortalama %56,3 (çeyrekler %53,9-%58,7, uçlar %36-%68). Satırdaki cevapsızlık sayısının hedefle ilişkisi yok (AUC 0,505). 21 sütunda hiç kod yok.

### 4.3 Cevapsızlığın örüntüsü

- 26.702 satırda (%81,1) hiç cevapsızlık yok. 1-2 hücre: 2.635 satır; 3-5: 2.107; 6-10: 423; 11-20: 565; 20'den fazla: 502.
- 10 ve üzeri cevapsız hücresi olan 1.139 satır (%3,5) bütün cevapsızlığın %65,8'ini taşıyor. Bu satırlarda aile dayanıklılığı maddeleri (`HOPEFUL`, `STRENGTHS`, `WKTOSOLVE`, `TALKABOUT`) %82-83, yetişkin sağlığı maddeleri %72 oranında boş. Bunlar anketin sonundaki bölümlerdir: cevapsızlık rastgele dağılmıyor, anketi yarıda bırakma biçiminde bloklar halinde geliyor.
- Geri kalan satırlarda en sık boş kalan sütunlar: `SpSerAge_23` %2,7, `K4Q36` %2,5, `K4Q23` %1,4.
- Sütun başına cevapsızlık: medyan %0,60, en çok %3,36 (`A2_MENTHEALTH`).

### 4.4 Yedeklilik

- 18 birebir kopya (17 grup): `MAKEFRIEND`/`MakeFriend_23`, `MEMORYCOND`/`DiffMem_23`, `ADHDSev_23`/`ADHDSevInd_23`, `ADHDind_23`/`ADHD_23`, `CSHCN_23`/`SC_CSHCN`, `K7Q70_R`/`argue_23`, `K4Q22_R`/`MentHCare_23`, `bullied_23`/`BULLIED_R`, `BULLY`/`bully_23`, `ENGAGE_PICKY`/`PickyEat_23`, `ASDSevInd_23`/`AutismSev_23`, `ScreenTime_23`/`SCREENTIME`, `ENGAGE_INTEREST`/`LowInterest_23`, `AutismInd_23`/`autism_23`, `CareCoor_23`/`CareCoorR_23`/`npmCareCoorR_23`, `SchlMiss_23`/`K7Q02R_R`, `ACE1`/`ACEincome_23`.
- Tekil 132 özelliğin 32'si daha ince bir sütunun birleştirilmiş hali: `DiffCare_23` ← `K8Q31`, `bother_23` ← `K8Q32`, `angry_23` ← `K8Q34`, `ShareIdeas_23` ← `K8Q21`, `ParCoping_23` ← `K8Q30`, `hopeful_23` ← `HOPEFUL`, `Cond2more_23` ← `CondCnt_23`, `MedRisk2more_23` ve `MedRisk1more_23` ← `MedRiskct_23`, `WCRIdomains_23` ← `RiskCombo_23`, `ChHlthSt_23` ← `K2Q01`, `BedTime_23` ← `BEDTIME` ve benzerleri. Kopya da kabalaştırma da olmayan 100 özellik kalıyor.
- |Spearman| > 0,9 olan 82 çift, > 0,7 olan 183 çift var (8.646 çiftten).
- Dosya: `out/01_feature_profile.csv` (`identical_to`, `coarsening_of` sütunları).

### 4.5 Özellik blokları

132 tekil özellik, 1 − |Spearman| uzaklığında ortalama bağlantılı kümelemeyle (kesim 0,6) 26 bloğa ayrılıyor; 9'u tek özellikli. Blokların anlamı ve katkısı (HistGradientBoosting, ekip katları; "çıkarınca düşüş" bloğun yerine konulamayan katkısıdır):

| Blok | Özellik sayısı | En güçlü özellik (tek AUC) | Yalnız bu blok AUC | Çıkarınca düşüş |
| --- | ---: | --- | ---: | ---: |
| Ebeveynin zorlanması: bakımı zor, rahatsız ediyor, öfke, çok tartışır | 7 | `K8Q32` (0,712) | 0,768 | 0,0115 |
| Sağlık durumu ve özel ihtiyaç: koşul sayısı, CSHCN tarayıcısı, DEHB, kaygı, davranış | 40 | `MedRiskct_23` (0,697) | 0,736 | 0,0048 |
| Ebeveyn-çocuk iletişimi ve ebeveynin başa çıkması | 4 | `K8Q21` (0,671) | 0,712 | 0,0036 |
| Risk endeksi, olumsuz çocukluk yaşantıları, sosyal risk | 14 | `RiskCombo_23` (0,705) | 0,716 | 0,0001 |
| Aile dayanıklılığı | 10 | `HOPEFUL` (0,622) | 0,648 | 0,0016 |
| Yetişkinlerin ruh ve beden sağlığı | 7 | `A1_MENTHEALTH` (0,642) | 0,665 | 0,0014 |
| Öğrenme güçlüğü, gelişim gecikmesi, özel eğitim | 16 | `K6Q15` (0,597) | 0,642 | 0,0002 |
| Genel sağlık | 3 | `K2Q01` (0,628) | 0,629 | 0,0001 |
| Otizm | 4 | `AutismInd_23` (0,539) | 0,539 | −0,0001 |

- Tek özellikli güçlü bloklar: `GRADES` (0,687), `MakeFriend_23` (0,659), `K7Q04R_R` okulun aileyi arama sayısı, `ScreenTime_23`.
- Hiçbir blok tek başına vazgeçilmez değil; en büyük düşüş 0,0115. Bilgi bloklar arasında büyük ölçüde paylaşılıyor.
- Blok başına tek özellikle (26 özellik) AUC 0,842; tümüyle 0,852. Blok lideri tüm veride tek özellik AUC'sine göre seçildi, yani bu sayı da iyimser; kat içi seçim bölüm 5.7'de. Tek özellik AUC'sine göre ilk 5/10/20/40/80: 0,783/0,815/0,830/0,844/0,850 (seçim tüm veride yapıldı, iyimser).
- LogReg (0,854) HistGradientBoosting (0,852) ile aynı düzeyde: ilişki büyük ölçüde toplamsal, etkileşim az.

### 4.6 Doz-yanıt

Hedef oranı düzeyler boyunca düzenli değişiyor (`out/05_dose_response.csv`):

| Özellik | Düzeylere göre hedef oranı |
| --- | --- |
| `K8Q32` çocuk ebeveyni rahatsız eden şeyler yapıyor | hiç %77, nadiren %56, bazen %27, genellikle %7, her zaman %16 |
| `K8Q21` önemli şeyleri konuşabilme | çok iyi %71, biraz iyi %42, pek iyi değil %12, hiç iyi değil %6 |
| `MedRiskct_23` tıbbi risk sayısı | 0: %72, 1: %55, 2: %40, 3: %17, 4: %16 |
| `GRADES` notlar | çoğu A %76, A-B %59, B-C %35, C-D %14, D ve altı %7, okul not vermiyor %45 |
| `MakeFriend_23` arkadaş edinme güçlüğü | yok %68, biraz %35, çok %10 |
| `bullied_23` zorbalığa uğrama | hiç %68, yılda 1-2 kez %52, ayda 1-2 kez %32, haftada 1-2 kez %24, neredeyse her gün %16 |
| `A1_MENTHEALTH` birinci yetişkinin ruh sağlığı | mükemmel %74, çok iyi %60, iyi %44, orta %29, kötü %26 |
| `HOPEFUL` aile zor zamanda umutlu kalır | her zaman %68, çoğu zaman %49, bazen %24 |
| `ScreenTime_23` ekran süresi | 1 saatten az %66, 1 saat %69, 2 saat %65, 3 saat %56, 4 saat ve üzeri %43 |
| `SC_CSHCN` özel sağlık ihtiyacı | var %34, yok %68 |
| `AutismInd_23` otizm | yok %60, geçmişte %39, şu an %14 |

- Sıralı ölçeklerde ilişki büyük ölçüde tek yönlü; sıralı kodlama bilgiyi korur. İstisnalar az gözlemli uç düzeylerde: `K8Q32` "her zaman" (215 çocuk) %16 iken "genellikle" %7; `HOPEFUL` son düzey (88 çocuk) %27 iken bir önceki %24.
- Ölçek dışı düzeyler sıraya uymuyor: `GRADES` = 6 "okul not vermiyor" %45 ile ortada. Bu sütunlar nominal ele alınmalı ya da ölçek dışı düzey ayrı gösterge yapılmalı.

### 4.7 Tip haritası taslağı

`research/v2/data.py` içindeki kural: 2 geçerli düzey ikili; adından ve değerlerinden sayım olduğu görülen 12 sütun sayım; tek sıraya dizilemeyen ya da ölçek dışı düzeyi olan 26 sütun nominal; kalan 72 sütun sıralı. Sonuç (150 özellik): 72 sıralı, 40 ikili, 26 nominal, 12 sayım, 0 sürekli, 0 sabit. Sondalarda kullanılan 132 tekil özellikte: 62 sıralı, 36 ikili, 22 nominal, 12 sayım. Etiketler artık sözlükte (`out/07_data_dictionary.csv`); nominal listesi buna göre tek tek gözden geçirilmeli.

## 5. Ön işleme sondaları

Tasarım ilk turla aynı (`research/strategies.py`): dört bağımsız faktör (atlama kodu: birleştir ya da ayrı düzey; doldurucu; kodlama; ölçekleyici), her seferinde tek faktör değişir. 132 tekil özellik, ekip katları, üç sabit sınıflandırıcı. KNN doldurucu için verici satır sayısı 3.000 ile sınırlandı (örneklem büyüdüğü için).

### 5.1 Sınıflandırma, doğal eksiklik (tek tekrar, tohum 464)

| Strateji | LogReg AUC | RF AUC | KNN AUC |
| --- | ---: | ---: | ---: |
| B0 tipli taban (birleştir, medyan/mod, tipli, standart) | 0,8535 | 0,8462 | 0,8210 |
| B1 atlama ayrı düzey | 0,8536 | 0,8457 | 0,8215 |
| B2 KNN doldurma | 0,8534 | 0,8462 | 0,8204 |
| B3 iterative doldurma | 0,8535 | 0,8463 | 0,8216 |
| B4 ortalama ve sabit kategori | 0,8535 | 0,8457 | 0,8208 |
| B5 hepsi one-hot | 0,8543 | 0,8435 | 0,8127 |
| B6 RobustScaler | 0,8537 | 0,8462 | 0,8209 |
| B7 MinMaxScaler | 0,8538 | 0,8462 | 0,8030 |
| B8 atlama düzeyi ve KNN | 0,8536 | 0,8460 | 0,8209 |
| Toplantı S1 naif (ham sayısal, standart) | 0,8479 | 0,8472 | 0,8177 |
| Toplantı S2 yapısal (one-hot, robust) | 0,8542 | 0,8427 | 0,8129 |
| Toplantı S3 çok değişkenli (KNN, one-hot, minmax) | 0,8541 | 0,8437 | 0,8129 |

- Doldurma yöntemi ve atlama düzeyi: tabana göre en büyük fark 0,0006 AUC. Pratikte sıfır. Dikkat: `strategies.py` içinde `NA_SKIP` düzeyi yalnızca one-hot kodlanan sütunlarda oluşur. Tipli kodlamada atlama kodu taşıyan 9 sütunun 3'ü (`A2_MENTHEALTH`, `MotherMH_23`, `FatherMH_23`) sıralı olduğu için B1 ve B8'de bu üç sütundaki 15.015 atlama hücresi medyanla doldurulur. Atlama düzeyinin bütün sütunlarda sınandığı karşılaştırma bölüm 5.4'tedir.
- Kodlama: LogReg'de ham sayısal kodlama 0,006 kaybettiriyor (nominal sütunlar sayı gibi okunuyor); KNN'de one-hot 0,008 kaybettiriyor; RF'de one-hot 0,003 kaybettiriyor.
- Ölçekleme: yalnızca KNN sınıflandırıcısında MinMax 0,018 kaybettiriyor.
- 12 strateji arasındaki AUC aralığı: LogReg 0,006, RF 0,005, KNN 0,019. Bu tek tekrarlı koşudur; kat tohumu sapması 0,0002-0,0004 olduğu için (bölüm 5.6) 0,001 altındaki farklar yorumlanmamalı.

Çocuk düzeyi (tohum 464, eşik 0,5):

| Sınıflandırıcı | Strateji başına hata | Hata kümesi Jaccard (en düşük / ortalama) | 12 stratejinin hepsinde yanlış | En az birinde yanlış | Toplantı üçlüsünde hep yanlış |
| --- | ---: | ---: | ---: | ---: | ---: |
| LogReg | 7.204-7.436 | 0,786 / 0,900 | 6.071 | 8.590 | 6.318 |
| RF | 7.486-7.607 | 0,857 / 0,898 | 6.393 | 8.764 | 6.795 |
| KNN | 8.341-8.938 | 0,701 / 0,800 | 5.959 | 11.535 | 7.161 |

- Yanlış sınıflanan çocukların büyük çoğunluğu her stratejide aynı: LogReg'de strateji başına yaklaşık 7.300 hatanın 6.071'i 12 stratejinin hepsinde ortak. 12 strateji birbirinden bağımsız değil (RF için ölçekleme değişiklikleri aynı tahmini verir); bu yüzden asıl gösterge üç stratejili kesişimdir: toplantı üçlüsünde LogReg 6.318. E3 sorusunun cevabı bu veride "çoğunlukla evet": hataların yaklaşık yüzde 85'i ortak.
- İlk veride bu oran çok daha düşüktü (ortalama Jaccard 0,60-0,81); orada E3 strateji seçimine çok duyarlıydı, burada değil.

### 5.2 Kümeleme sondası (PCA 20 bileşen, k-means, tüm satırlar)

| Karşılaştırma | k=2 | k=3 | k=4 |
| --- | ---: | ---: | ---: |
| Atlama ayrı düzey ile birleştir (B1 - B0) ARI | 1,00 | 0,95 | 0,99 |
| Ortalama+sabit ile medyan/mod (B4 - B0) ARI | 0,99 | 0,92 | 0,95 |
| KNN doldurma ile medyan/mod (B2 - B0) ARI | 0,98 | 0,93 | 0,95 |
| Iterative doldurma ile medyan/mod (B3 - B0) ARI | 0,98 | 0,89 | 0,93 |
| Hepsi one-hot ile tipli (B5 - B0) ARI | 0,68 | 0,50 | 0,53 |
| Ham sayısal ile tipli (S1 - B0) ARI | 0,86 | 0,37 | 0,79 |
| Toplantı S1 ile S2 ARI | 0,71 | 0,41 | 0,48 |

- Doldurma yöntemi kümeleri az değiştiriyor (dört doldurucu arasında ARI 0,89-1,00); kodlama belirgin değiştiriyor (0,37-0,86). k-means başlangıç tohumu kaynaklı ARI sapması en az 0,98 düzeyinde uyum verdiği için (bağımsız incelemede ölçüldü) kodlama farkları gürültü değil.
- k=2'de kümeler özel sağlık ihtiyacı durumunu izliyor: CSHCN ile ARI tipli kodlamada 0,55, one-hot'ta 0,81. Küme başına hedef oranı %20-%30 ve %70.
- "İkinci yetişkin yok" atlama örüntüsü kümeleri belirlemiyor (ARI en çok 0,05). İlk verideki "kümeler yaş formunun aynısı" sorunu burada yok.
- Silüet değerleri düşük (k=2'de 0,26-0,39, k≥3'te 0,11-0,30; 5.000 satırlık örneklemde): belirgin ayrık kümeler yok, sağlık ihtiyacı ekseninde bir süreklilik var.
- 32.934 satırda tam uzaklık matrisi gerektiren algoritmalar (hiyerarşik, spektral) yaklaşık 8,7 GB ister; nihai kümelemede ölçeklenebilir algoritma ya da örnekleme gerekir.

### 5.3 Stres testi: geçerli hücrelerin %20'si rastgele silinirse

Doğal eksiklik az olduğu için stratejilerin gerçekten fark yaratıp yaratmadığı, geçerli hücrelerin %20'si tamamen rastgele (tohumlu) silinerek sınandı (`02_strategy_probe.py 1 0.2`; NaN payı %2,6'dan %22,1'e çıkıyor, her satırda eksik var).

| Strateji | LogReg AUC | RF AUC | KNN AUC |
| --- | ---: | ---: | ---: |
| B0 tipli taban (medyan/mod) | 0,8452 | 0,8407 | 0,8107 |
| B2 KNN doldurma | 0,8447 | 0,8389 | 0,8143 |
| B3 iterative doldurma | 0,8474 | 0,8409 | 0,8161 |
| B4 ortalama ve sabit kategori | 0,8461 | 0,8395 | 0,8150 |
| B5 hepsi one-hot | 0,8449 | 0,8376 | 0,7973 |
| B7 MinMaxScaler | 0,8455 | 0,8407 | 0,7895 |

- Verinin beşte biri silindiğinde tipli tabanın kaybı yalnızca 0,008 AUC (LogReg 0,8535 → 0,8452). Bilgi 26 blokta tekrarlandığı için silinen hücre başka sütunlardan geri kazanılıyor.
- %20 eksikte bile doldurma yöntemleri arasındaki en büyük fark LogReg'de 0,003, RF'de 0,002, KNN sınıflandırıcısında 0,006. LogReg'de iterative doldurma tabandan 0,002 iyi (satır yeniden örneklemesiyle %95 aralık 0,001-0,003); RF'de fark yok. Tek maske ve tek kat tohumu ile ölçüldü.
- Çocuk düzeyinde uyum biraz düşüyor ama yüksek kalıyor: hata kümesi ortalama Jaccard LogReg 0,83, RF 0,86, KNN 0,76.
- KNN doldurma pahalı: verici satır 3.000 ile sınırlıyken bile strateji başına 5-7 dakika (medyan/mod 25 saniye).

### 5.4 "Uygulanamaz" değerleri doldurmak ile korumak

Kod kitabına göre (bölüm 6.2) 10 türev göstergede 0 değeri "uygulanamaz" demektir. Bunlar 95/96 ile birlikte 132 tekil özellikte hücrelerin %5,5'idir (uygulanamaz 0: %3,86; 95/96: %1,66); cevapsızlığın (%0,94) yaklaşık altı katı. İki gösterge (`CareCoorR_23`, `npmCareCoorR_23`) `CareCoor_23` sütununun birebir kopyasıdır; kopyalar çıkarılınca 0 değerleri o sütunda kalır. Beş işlem karşılaştırıldı (`08_not_applicable_probe.py`; tipli kodlama, aynı katlar):

| İşlem | LogReg AUC | RF AUC | KNN AUC |
| --- | ---: | ---: | ---: |
| Düzey olarak bırak (dosyadaki hali) | 0,8535 | 0,8462 | 0,8210 |
| Hepsini eksik say ve doldur (medyan/mod), tipli kodlama | 0,8532 | 0,8464 | 0,8209 |
| Hepsini eksik say ve doldur; 15 atlama sütunu one-hot | 0,8533 | 0,8461 | 0,8217 |
| Ayrı `NA_SKIP` düzeyi (15 atlama sütunu one-hot), yalnızca 99 doldurulur | 0,8536 | 0,8460 | 0,8212 |
| Yayımlanan taban işlem hattı: bütün kodlar −1, ham sayısal kodlama | 0,8461 | 0,8472 | 0,8146 |

- Atlama ya da "uygulanamaz" değeri taşıyan 15 sütun var (9'unda 0, 9'unda 95/96, 3'ünde ikisi birden). `NA_SKIP` düzeyi yalnızca one-hot sütunlarda oluştuğu için dördüncü satırda bu 15 sütunun hepsi one-hot kodlandı; üçüncü satır aynı kodlamayla doldurma yapar, yani üçüncü ile dördüncü satırın farkı yalnızca atlama düzeyinin etkisidir.
- Atlama düzeyinin etkisi: LogReg +0,0003, RF −0,0001, KNN −0,0005. "Uygulanamaz" hücreleri doldurmanın etkisi (birinci ile ikinci satır): −0,0003, +0,0002, −0,0001. Hepsi kat tohumu sapması (0,0002-0,0004) düzeyinde; sınıflandırma performansı açısından ayırt edilemiyor. Uygulanamaz bilgisi başka sütunlarda da bulunuyor (örneğin `qualnum4_23` = 0 ile `CSHCN_23` = 2 aynı satırlar).
- Çocuk düzeyinde etki küçük ama sıfır değil: "bırak" ile "doldur" arasında doğru/yanlış durumu değişen çocuk sayısı LogReg 417, RF 722, KNN 1.040; aynı kodlamada doldurma ile atlama düzeyi arasında 446, 689, 1.093 (32.934 içinde). RF için bu sayının ne kadarının modelin kendi rastlantısallığından geldiği ölçülmedi.
- İlk koşuda iki hata vardı ve bağımsız incelemede bulundu: kopyası çıkarılan `CareCoorR_23` yüzünden `CareCoor_23` içindeki 14.258 "uygulanamaz" hücre işlem dışında kalıyordu, ve üç sıralı atlama sütununda `NA_SKIP` düzeyi oluşmuyordu. Yukarıdaki tablo düzeltilmiş koşudur.
- Son satır veri setini yayımlayan makalenin işlem hattının yaklaşık yeniden üretimidir (aynı kod işlemi ve kodlama; bölme ve hiperparametreler farklı). Makale lojistik regresyon için ROC-AUC 0,847 (test) ve 0,844 (5 katlı CV), rastgele orman için 0,845 bildiriyor; burada 0,846 ve 0,847 çıktı. Tipli kodlama LogReg'i 0,007 artırıyor.

### 5.5 Sondalardan çıkan sonuç

Bu veride eksik değer stratejisi sınıflandırma sonucunu ölçülebilir biçimde değiştirmiyor: doğal eksiklikte, "uygulanamaz" değerler doldurulduğunda ve verinin %20'si silindiğinde bile. Sonucu değiştiren ön işleme kararları şunlar: kodlama biçimi (ham sayısal, tipli, one-hot) ve mesafe tabanlı yöntemlerde ölçekleme. Özellik setinin boyutu ayrıca bölüm 5.7'de ölçüldü. Küme yapısını da kodlama belirliyor.

### 5.6 Kat tohumu gürültüsü

Üç strateji beş farklı kat tohumuyla (464-468) koşturuldu (`09_seed_noise.py`).

| | LogReg | RF | KNN |
| --- | ---: | ---: | ---: |
| AUC'nin tohumlar arası standart sapması (tipli taban) | 0,0002 | 0,0002 | 0,0004 |
| Hepsi one-hot eksi tipli taban, ortalama fark | +0,0007 | −0,0028 | −0,0087 |
| Ham sayısal eksi tipli taban, ortalama fark | −0,0057 | +0,0008 | −0,0031 |

- Altı farkın hepsi beş tohumda da aynı işaretli; eşleştirilmiş farkın standart sapması 0,00004-0,0005. Kodlama etkileri küçük ama gerçek.
- Doldurucular arası farklar (bölüm 5.1, en çok 0,0006) gürültünün bir ile üç katı arasında; bu farklar için ayrı tekrarlı ölçüm yapılmadı ve yön bildirilmemeli.
- İlk veride aynı sapma 0,005-0,006 idi; yeni veride örneklem büyüdüğü için yaklaşık 25 kat küçük.

### 5.7 Özellik setinin boyutu

Tipli taban ön işlemesiyle, aynı katlarda (`10_feature_set_probe.py`):

| Özellik seti | Sütun | LogReg AUC | RF AUC | KNN AUC |
| --- | ---: | ---: | ---: | ---: |
| 150 aday özelliğin tümü | 271 | 0,8535 | 0,8471 | 0,8217 |
| 132 (birebir kopyalar çıkarılmış) | 238 | 0,8535 | 0,8462 | 0,8210 |
| 100 (kopyalar ve kabalaştırmalar çıkarılmış) | 195 | 0,8535 | 0,8481 | 0,8214 |
| 26 (blok başına bir özellik, kat içinde seçilmiş) | 63 | 0,8438 | 0,8406 | 0,8193 |
| 150, yayımlanan işlem hattı (kodlar −1, ham sayısal) | 150 | 0,8460 | 0,8478 | 0,8172 |

- 50 yedekli sütunu çıkarmak performansı değiştirmiyor: LogReg üç sette de 0,8535; RF ve KNN farkları 0,002'nin altında ve yönü tutarsız.
- Blok başına tek özellik (26 özellik; lider her katın eğitim satırlarında seçildi, bloklar hedef kullanılmadan kuruldu) LogReg'de 0,010, RF'de 0,006, KNN'de 0,002 kaybettiriyor. Tüm veride seçimle bulunan 0,842 ile kat içi seçimin 0,844'ü aynı düzeyde; iyimserlik bu örneklem büyüklüğünde ihmal edilebilir.
- Yayımlanan işlem hattı 150 özellikle 0,846 (LogReg) ve 0,848 (RF) veriyor; makalenin bildirdiği 0,847 ve 0,845 ile uyumlu.
- Tek tekrarlı koşudur; 0,001 altındaki farklar yorumlanmamalı.

## 6. İnternet araştırması

İki ayrı araştırma yapıldı; notların tamamı `web/codebook_2023_notes.md` ve `web/literature_notes.md` dosyalarında, her iddia kaynağı ve doğrulama etiketiyle duruyor. Aşağıdaki özet yalnızca kaynağı okunmuş maddeleri içerir. Resmi kurallar ayrıca `06_codebook_checks.py` ile veride sınandı.

### 6.1 Veri setinin kaynağı

- Yeni dosya yayımlanmış bir veri setidir: Arcos-Argudo M, Bojorque R, Pesántez F, Nieto-Andrade K. "NSCH-Flourishing-ML: A Curated Dataset and Reproducible Pipeline for Machine Learning Analysis of Child Flourishing." *Data* 2026;11(5):103, DOI 10.3390/data11050103. Depo: https://github.com/miguelarcosa/NSCH-CuratedDataSet. Deponun README dosyası bu çalışmada doğrudan okundu: dosya adı `nsch_2023_ml_ready_strict.csv`, 32.934 × 155, hedef 18.990 / 13.944. Hepsi elimizdeki dosyayla aynı. Ödev metnindeki "NSCH-Flourishing-ML" adı da buradan geliyor.
- Örneklem akışı (makale): 55.162 tamamlanmış anket → 6-17 yaş 33.638 → dört maddede geçerli cevabı olan 32.934. Census belgesindeki form sayıları (T2 15.241 + T3 18.397 = 33.638) bununla tutarlı.
- Hedef (makale): dört maddenin hepsinde "Always" ya da "Usually". Bölüm 3.1'de eski dosyadaki maddelerle bağımsız olarak aynı kural bulundu.
- 150 özellik, eğitim bölmesinde (70/30, tohum 42) karşılıklı bilgi (mutual information) ile seçilmiş; makalenin ilk 15 özelliği dosyadaki ilk 15 sütunla aynı sırada. Yani sütunlar karşılıklı bilgiye göre sıralı ve özellik seçimi bizim çapraz doğrulama katlarımıza giren satırlarla yapılmış. Bu, raporda sınırlılık olarak yazılmalı: çapraz doğrulama sonuçları bir miktar iyimser olabilir ve bu geri alınamaz.
- Makalenin ön işlemesi: boş metin ve 90, 95, 97, 98, 99 kodları eksik sayılıp −1 ile dolduruluyor; one-hot yok. 96 bu listede yok; yani `ASDDrType_23` içindeki 31.242 adet 96 değeri makalenin modellerine sayı olarak giriyor.
- Makale, türetilmiş göstergelerle ham maddelerin birlikte bulunmasını "yaygın yedeklilik yok" diye geçiyor; bölüm 4.4'teki sayım (18 birebir kopya, 32 kabalaştırma) bunun aksini gösteriyor.

### 6.2 Kodların resmi anlamı

Kaynak: CAHMI/DRC "2023 NSCH SPSS Codebook for Data Users" sürüm 1.1 (https://www.nschdata.org/learn-about-the-nsch/nsch-codebooks) ve Census 2023 Methodology Report.

| Kod | Resmi kategori | Bu dosyadaki karşılığı |
| --- | --- | --- |
| 90 | Not in universe: soru çocuğun yaş formunda yok | Dosyada yok (yalnızca 6-17 yaş) |
| 95 | Legitimate skip: önceki cevaba göre soru uygulanmaz | Anne/baba hanede birincil bakıcı değil; sağlık ziyareti olmadı (`S4Q01` = 2) |
| 96 | Genel kural: gizlilik için bastırılmış | `ASDDrType_23` için değişkene özel etiket: "Never told that child has ASD" (bastırma değil, atlama) |
| 99 | Missing in error: geçerli cevap yok | Cevapsızlık |
| 0 | Genel kuralda yok; 10 türev göstergede "uygulanamaz" olarak etiketli ve SPSS'te eksik değer ilan edilmiş | `DailyAct_23`, `SpEdAge_23`, `SpSerAge_23`, `RaiseConc_23`, `BestChoice_23`, `DiscussOpt_23`, `DrCommR_23`, `CareCoorR_23`, `npmCareCoorR_23`, `qualnum4_23` |

- Kod kitabı açıkça uyarıyor: türev değişkenlerde kodun anlamı değişkenin kendi etiketinden okunmalı; sabit bir genel kural her değişken için doğru değil.
- Census raporu: bütün maddelerde cevap fırsatlarının %98'inden fazlası geçerli; atlama deseni gerektiren ve anketin sonuna yakın maddelerde cevapsızlık daha yüksek. Bölüm 4.3'teki blok örüntüsü bununla uyumlu.
- HRSA Analytic Guide: eksik gösterge sütunu yaklaşımını cevapsızlık için "least desirable" olarak niteliyor; yaşa bağlı maddelerin alt popülasyon olarak incelenmesini öneriyor. Rehber, geçerli atlamaların model özelliğine çevrilmesi hakkında bir şey söylemiyor.

### 6.3 Değişkenlerin anlamı

101 türev göstergenin başlığı, türetme kuralı ve değer etiketleri kod kitabında bulundu; 49 ham maddenin etiketi Census değişken listesinden geliyor. Birleştirilmiş sözlük: `out/07_data_dictionary.csv` (155 satır). Yalnızca `TOTCSHCN` ve `TOTNONSHCN` sütunlarının etiketi bulunamadı.

Veride sınanan resmi kurallar (`06_codebook_checks.py`, hepsi istisnasız tuttu):

- 24 türev gösterge tek bir ham maddenin yeniden kodlanmış hali (örneğin `DiffCare_23` = `K8Q31` içinde 4 ve 5 birleştirilmiş).
- `ParAggrav_23` = üç zorlanma maddesinden en az biri "usually/always" (32.645/32.645).
- `CtFamRes_23` = dört aile dayanıklılığı maddesinde "all/most of the time" sayısı (32.000/32.000).
- `WCRIdomains_23` = en az bir riski olan alan sayısı (32.521/32.521).
- `ASDDrType_23` = 96 yalnızca ve her zaman `AutismInd_23` = 1 iken.

En güçlü özelliklerin anlamı:

- `K8Q31`, `K8Q32`, `K8Q34`: geçen ay ebeveyn çocuğu bakımı zor buldu, çocuğun yaptıkları ebeveyni rahatsız etti, ebeveyn çocuğa öfkelendi (1 Never - 5 Always). `ParAggrav_23` bunların özeti.
- `MedRiskct_23`: dört tıbbi riskten kaçının karşılandığı (karmaşık özel sağlık ihtiyacı, iki ya da daha fazla süregelen koşul, en az bir işlevsel güçlük, orta/kötü genel sağlık).
- `RiskCombo_23`, `WCRIdomains_23`: Whole Child Risk Index; tıbbi, sosyal ve ilişkisel risk alanlarının birleşimi. 12 ölçüt, 60'tan fazla anket maddesi. İlişkisel alan `ParAggrav_23` ile ebeveyn başa çıkmasını, hane içi olumsuz yaşantıları ve bakıcı ruh sağlığını içeriyor.
- `K8Q21`: ebeveyn ile çocuğun önemli şeyleri ne kadar iyi konuşabildiği.
- `qualnum4_23`, `CSHCNtype_23`, `mhneeds_23`: özel sağlık ihtiyacı tarayıcısının beş ölçütünden türetilmiş.

Bileşik endeksler veri setindeki başka sütunlardan kurulduğu için yedeklilik tasarım gereğidir; özellik önemi tabloları blok düzeyinde verilmezse önem kopyalar arasında bölünür.

### 6.4 Hedef ve literatür

- DRC'nin resmi 6-17 yaş flourishing göstergesi (Indicator 2.4) üç maddedir: öğrenmeye ilgi (`K6Q71_R`), başladığı işi bitirme (`K7Q84_R`), zorlukta sakin kalma (`K7Q85_R`). Okul başarısını önemseme (`K7Q82_R`) ayrı bir göstergenin, okul bağlılığının (Indicator 5.2) parçasıdır; ikinci parçası ödev maddesi `K7Q83_R`. `flourishing_all4` adı DRC belgelerinde geçmiyor; makale yazarlarının bileşimidir.
- Kod kitabındaki ağırlıksız sayım: üç maddeyi karşılayan 6-17 yaş %59,7. Dört maddeli hedef %57,7. CDC, 2023-2024 için ulusal tahmini %61 olarak veriyor.
- Bethell, Gombojav, Whitaker (Health Affairs 2019;38(5):729-737; 2016-17 verisi, o dönemde ölçek "definitely true"): ebeveyn-çocuk iletişimi "very well" için ayarlanmış odds oranı 12,55; aile dayanıklılığı ve bağ endeksi 4-6 puan için 3,71; ebeveyn başa çıkması 3,56; karmaşık özel sağlık ihtiyacı olanlarda flourishing %12,8, olmayanlarda %46,0. Yazarların uyarısı: üç madde engelli çocuklarda aynı anlamı taşımayabilir; ebeveyn bildirimi olumlu yönde yanlı olabilir.
- Bethell ve ark. (Academic Pediatrics 2022;22(6):952-964): risk alanı olmayan çocuklarda flourishing %61,8, üç alanda da riski olanlarda %21,2. Bizim veride `RiskCombo_23` için %76 ve %24.
- Otizmli çocuklarda flourishing: Zhang ve Reszka (Disabilities 2025;5(2):57) %15,5; bizim veride otizmi süren çocuklarda %13,7.
- Makine öğrenmesiyle NSCH flourishing tahmini yapan, hakemli tek çalışma olarak veri setinin kendi makalesi bulundu.
- Bizim bulgularla örtüşme: literatürün en güçlü bulduğu değişkenler (ebeveyn zorlanması, ebeveyn-çocuk iletişimi, özel sağlık ihtiyacının karmaşıklığı) bölüm 4.5'teki en güçlü üç blokla aynı.
- Raporda yazılması gereken sınırlılık: hedef de prediktörler de aynı ebeveynin aynı ankette verdiği cevaplardır; en güçlü prediktörler ebeveynin çocuk hakkındaki kendi değerlendirmesidir. "Önemli prediktör" nedensellik olarak yazılamaz.

Açılamayan ya da yalnızca arama özetinde görülen kaynaklar notlarda "NOT VERIFIED" etiketiyle duruyor ve burada kullanılmadı.

## 7. Eski çalışmanın durumu

### 7.1 Geçersiz kalanlar

| Eski bulgu ya da iş | Neden geçersiz |
| --- | --- |
| `ASDDrType_23` sızıntısı, karantina kararı, hoca onayı | Hatalı hedefe aitti. Yeni hedefle AUC 0,539. |
| "Hedef otizm maddelerinden üretilmiş" hipotezi, D1-D11 kontrolleri, `AutismSev_23` sızıntı adayı, Census dosyası indirme isteği | Hedef değişti ve tanımı doğrulandı. |
| `curious0to5_23` ve 0-5 yaş flourishing bileşenleri sorusu | Sütunlar ve 0-5 yaş satırları yok. |
| Yaş formuna bağlı yapısal eksiklik (%15), 90 kodu desenleri, "mod doldurma başka yaş grubunun cevabını yazar" | 90 kodu yok. |
| 96 kodunun coğrafi gizleme ve ay/gün bileşeni olduğu bulgusu | O sütunlar yok; 96 artık tek sütunda ve başka anlamda. |
| `FPL_I1`-`FPL_I6`, sürekli sütunlar, KNN uzaklığını `FPL` sütunlarının belirlemesi | Sürekli sütun yok. |
| "Kümeler yaş formunun aynısı (ARI 1,000)" | Form kodu yok; bölüm 5.2'ye bakın. |
| Bütün sayılar: AUC 0,59-0,66, strateji farkları, hata kesişimi 493-769, kat içi filtre kazancı | Farklı örneklem ve farklı hedef. |
| 619 özellikli tip haritası, 168 etiketsiz türev sütun listesi | Özellik seti değişti; etiketler artık bulundu. |
| Ekip belgeleri ve ara dosyaları: `data/interim/` (641 sütun envanteri, kopya eşlemesi, kod kararları, form/atlama denetimi), `DATASET_GUIDE.md`, `PREPROCESSING.md`, `FORM_SKIP_INTEGRITY.md`, `outputs/` Excel dosyaları | Eski dosyayı anlatıyor. Etiket tabloları kısmen yeniden kullanıldı (49 ham madde). |
| `nsch_preprocess.py` içindeki `EXPLICIT_EXCLUSIONS`, `TARGET_PROXIMAL`, `QUARANTINE`, `CONTINUOUS` listeleri | Çoğu sütun yok; `CONTINUOUS` boş kalıyor; karantinanın gerekçesi kalmadı. |
| Ekip taslağındaki üç strateji | Sürekli sütun olmadığı için `median_mode` ve `knn_mode` aynı işlemi yapıyor. |
| Claude Chat bağlam promptu ve devam mesajı | Tümüyle eski veriyi anlatıyor; yeniden yazılmalı. |

### 7.2 Yeniden kullanılanlar

| Varlık | Durum |
| --- | --- |
| `research/strategies.py` (dört faktörlü ön işleme) ve 9 testi | Veriden bağımsız; yeni sondalarda aynen kullanıldı. KNN verici sınırı eklendi. |
| Yöntemler: kat dışı düzey oranı AUC'si ile sızıntı taraması, işlevsel bağımlılıkla yedeklilik bulma, tek faktör değiştiren tasarım, hata kümesi Jaccard, bilinen bir bölünmeye karşı ARI | Yeni betiklere taşındı. |
| Kat tanımı (5 kat, tabakalı, tohum 464) | Aynı; yeni satırlar için yeniden üretiliyor. |
| Ekip kodu `prepare_dataset` | Yeni dosyada hatasız çalışıyor: 131 özellik (132 tekil eksi `ASDDrType_23`), hepsi kategorik. |
| Ödev kısıtları, rapor biçimi, teslim listesi | Değişmedi (ödev metninin değişip değişmediği teyit edilmeli). |
| İlk turdan dersler: kat içi fit, 0,001 düzeyindeki farkları tohum gürültüsü ölçülmeden yorumlamama, bağımsız kod incelemesi | Geçerli. |
| İki dosyanın satır eşleştirmesi | Hedef tanımını doğrulamak için tek bağımsız kanıt; eski dosya bu yüzden silinmemeli. |

### 7.3 Yeni veride yeniden yapılacaklar

1. Sızıntı ve dışlama tablosu: `FWC`, `STRATUM`, `FIPSST`; dosyada bulunmayan 19 hedefe yakın değişken makaledeki listeyle birlikte.
2. Sabit geçerli özellik seti kararı: 150, 132 (kopyasız) ya da 100 (kopyasız ve kabalaştırmasız).
3. Tip haritasının sözlükle gözden geçirilmesi.
4. Kod politikası: 99 cevapsızlık; 95, 96 ve "uygulanamaz" 0 için tek kural.
5. Strateji tanımı ve kapsam kararı (bölüm 8).
6. Tohum gürültüsünün ölçülmesi (tekrarlı çapraz doğrulama); şu anki sondalar tek tekrarlıdır.
7. Nihai sınıflandırma, kümeleme ve uzantı.
8. Veri sözlüğünün teslim biçimi; taslağı `out/07_data_dictionary.csv`.

## 8. Kapsam sorusu: RQ2 bu veride ne kadar taşıyor

Ödev metnindeki iki çekirdek soru ve uzantıları yeni veriye göre değerlendirildi.

| Seçenek | Yeni veride durum |
| --- | --- |
| RQ2 çekirdek (en az üç ön işleme stratejisi) | Yapılabilir. Eksik değer stratejilerinin sınıflandırmaya etkisi ölçülemeyecek kadar küçük (bölüm 5.1, 5.3, 5.4). Fark kodlama ve ölçeklemeden geliyor: LogReg 0,006, KNN 0,019 AUC; küme yapısında belirgin (ARI 0,37-0,86). |
| RQ2-E1 eksik gösterge sütunları | Yapılabilir; cevapsızlık hedefle ilişkisiz olduğu için etkisiz çıkması beklenir. |
| RQ2-E2 gelir, sigorta, ırk/etnisite, aile tipi alt grupları | Yapılamaz: bu sütunlar dosyada yok. |
| RQ2-E3 her stratejide yanlış sınıflanan çocuklar | Yapılabilir. Hataların çoğu ortak: LogReg'de toplantı üçlüsünün üçünde de yanlış 6.318 çocuk (strateji başına yaklaşık 7.300 hata). |
| RQ1 çekirdek (tam set ile yaklaşık 10, 25, 50, 100 değişken; en az üç özellik seçme tekniği) | Yapılabilir ve verinin yapısına uygun: 132 tekil özellik, 26 blok; 26 özellikle tüm set arasındaki fark LogReg'de 0,010 AUC; 100 özellik tüm setle aynı (bölüm 5.7). |
| RQ1-E1 seçim tekniklerinin katlar ve teknikler arası örtüşmesi | Yapılabilir. Birebir kopyalar ve kabalaştırmalar seçim kararlılığını doğrudan etkiler. |
| RQ1-E2 gelir, sigorta, aile tipi alt grupları | Yapılamaz: sütunlar yok. |
| RQ1-E3 risk altındaki çocuklar (`FOODSIT`, `FPL_I1`) | Yapılamaz: sütunlar yok. |

Güncelleme (2026-12-17): ekip üyesi RQ2 + E3 ile devam etme yönünde karar bildirdi; ödev metni değişmedi, yalnızca veri ve teslim tarihi değişti. Ekip genelinde teyit edilmelidir.

RQ2 seçilmeye devam edilirse dürüst sonuç şudur: bu veri setinde sonuçlar eksik değer stratejisine dayanıklıdır, belirleyici olan kodlamadır. Bu savunulabilir bir bulgudur ama karşılaştırmanın büyük kısmı sıfıra yakın farklardan oluşur. RQ1 ise verinin en belirgin özelliği olan yedekliliği doğrudan konu alır. Hangisinin seçileceği ekip kararıdır; RQ değiştirmenin serbest olup olmadığı hocaya sorulmalıdır.

RQ2 ile devam edilirse stratejiler için öneri (toplantı tablosundaki dört faktörün ayrıştırılmış hali):

| Strateji | Kodlar | Doldurma | Kodlama | Ölçekleme |
| --- | --- | --- | --- | --- |
| S1 yayımlanan taban | Bütün kodlar tek işaret | Sabit −1 | Ham sayısal | Standart |
| S2 tip farkındalıklı | 99 eksik; 95, 96 ve "uygulanamaz" 0 ayrı düzey | Medyan / mod | Sıralı ve sayım sayısal, ikili ve nominal one-hot; atlama ya da uygulanamaz değeri taşıyan 15 sütun tipinden bağımsız one-hot | Standart |
| S3 çok değişkenli | S2 ile aynı | Iterative | S2 ile aynı | Standart |

S1-S2 farkı kod ve kodlama kararını, S2-S3 farkı yalnızca doldurucuyu ölçer. Stres testi (yapay eksiklik) raporda dayanıklılık kanıtı olarak ayrı verilebilir.

## 9. Öneriler (ekip kararı gerektirir)

1. Tek veri kaynağı yeni dosya olsun; dosyanın depodaki yeri ve SHA-256 değeri belgelensin. Eski dosya yalnızca hedef tanımının doğrulaması için saklansın.
2. Raporun veri bölümünde kaynak makale ve DRC kod kitabı atıflansın; hedefin üç maddelik resmi gösterge ile bir okul bağlılığı maddesinin bileşimi olduğu yazılsın.
3. 18 birebir kopya çıkarılsın (132 özellik). 32 kabalaştırma için karar verilsin: ham maddeyi tutup türevi atmak bilgi kaybettirmez ve performansı değiştirmez (bölüm 5.7).
4. Atlama kodu olan sütunlar (9 sütun) ve "uygulanamaz" 0 içeren sütunlar (10 sütun) için uygulanamaz durumu ayrı düzey olarak korunsun; bu çocuklara cevap uydurulmasın. Performansa ölçülebilir etkisi yok (bölüm 5.4); gerekçe performans değil anlamdır, ve küme profillerinin yorumunu kolaylaştırır. Bunun için bu 15 sütunun one-hot kodlanması gerekir.
5. `GRADES`, `SchlMiss_23`, `ARRANGEHC`, `ATHOMEHC` gibi ölçek dışı düzeyi olan sütunlar sıralı sayı olarak kodlanmasın.
6. `ASDDrType_23` özellik setine geri alınsın; karantina gerekçesi kalmadı.
7. Özellik önemi blok düzeyinde raporlansın.
8. Nihai kümelemede 32.934 satıra ölçeklenen algoritmalar seçilsin ya da örnekleme belgelensin. KNN doldurma kullanılacaksa verici sınırı belgelensin.
9. Sorumluluk değerlendirmesi için eldeki alt gruplar kullanılsın: özel sağlık ihtiyacı, otizm, risk alanı sayısı ve (yalnızca değerlendirme için) eyalet. Demografik alt grup analizi yapılamadığı sınırlılık olarak yazılsın.
10. 0,001 AUC altındaki farklar fark olarak raporlanmasın: kat tohumu sapması 0,0002-0,0004 (bölüm 5.6). Nihai karşılaştırmada tekrarlı çapraz doğrulama ve eşleştirilmiş fark kullanılsın.

## 10. Sınırlar

- 12 stratejili sondalar tek tekrarlıdır (tohum 464). Tohum gürültüsü yalnızca üç strateji için beş tohumla ölçüldü (bölüm 5.6); doldurucular arası farklar için tekrarlı ölçüm yapılmadı.
- KNN doldurma 3.000 verici satırla sınırlandı; tam veriyle sonucu farklı olabilir.
- Iterative doldurucu 3 yineleme ve 20 komşu özellikle çalışıyor; kategorik kodların ortalamasını alıp en yakın düzeye yuvarlıyor.
- Yapay eksiklik tamamen rastgeledir; gerçek cevapsızlık blok halindedir (bölüm 4.3). Blok halinde silme denenmedi.
- Tip haritası kural tabanlı taslaktır; nominal listesi sözlükle tek tek doğrulanmadı.
- Blok analizi Spearman korelasyonuna ve tek bir kesim eşiğine dayanır; eşik değişirse blok sayısı değişir.
- Özellikler veri setini yayımlayanlarca hedefe bakılarak seçilmiş; bunun çapraz doğrulama sonuçlarına etkisi ölçülemez.
- İnternet kaynaklarından kod kitabı ve depo README dosyası doğrudan okundu; makale ve literatür maddeleri araştırma notlarındaki doğrulama etiketleriyle sınırlıdır. Rapora girmeden önce alıntılar asıl kaynaktan bir kez daha kontrol edilmelidir.
- Bağımsız kod incelemesi yapıldı (bölüm 10.1).

### 10.1 Bağımsız kod incelemesi

Yeni betikler ve bu belge ayrı bir inceleme oturumunda (aynı araç, bağımsız bağlam) gözden geçirildi.

- Temiz bulunanlar: hedef ya da kat sızıntısı yok (bütün fit işlemleri eğitim satırlarında; KNN verici alt kümesi eğitim satırlarından; küme sondası hedefsiz); satır ve sütun hizalaması doğru; yapay eksiklik maskesi bütün stratejilerde aynı; `redundancy`, `status_frames` ve çocuk düzeyi özet mantığı doğru; belgedeki sayılar `out/` dosyalarıyla uyumlu.
- Bulunan iki mantık hatası düzeltildi ve ilgili koşular yenilendi (bölüm 5.4). İki test eklendi.
- Düzeltilen ifadeler: blok lideri seçimindeki iyimserlik notu ve kat içi ölçüm (5.7); "en iyi doldurucu" iddiası LogReg ile sınırlandı (5.3); özellik seti boyutu artık ölçülüyor (5.7); E3 için 12 stratejili kesişim yerine üç stratejili kesişim öne alındı (5.1); kodlama ARI aralığı 0,37-0,86 olarak düzeltildi; küme sondasına KNN ve iterative doldurma eklendi (5.2); yayımlanan taban için "yaklaşık yeniden üretim" denildi; tip sayıları 132 özellik için ayrıca verildi; uygulanamaz payı 132 özellik üzerinden yeniden hesaplandı (%5,5).
- Düzeltilmeden bırakılan: `strategies.py` içinde `NA_SKIP` düzeyi yalnızca one-hot sütunlarda oluşuyor; bu, B1 ve B8 stratejilerinin tanımını daraltır (bölüm 5.1'deki not). Nihai stratejiler yazılırken ele alınmalı.

## 11. Dosyalar

| Dosya | İçerik |
| --- | --- |
| `data.py` | Yeni veri için yükleyici, kod maskeleri, tip haritası, yedeklilik, katlar |
| `01_profile.py` | Profil, sızıntı taraması, kopyalar, eksiklik, çok değişkenli tavan |
| `02_strategy_probe.py` | Strateji sondası; isteğe bağlı yapay eksiklik |
| `03_cluster_probe.py` | Küme sondası |
| `04_probe_summary.py` | Strateji sondası özeti, çocuk düzeyi uyum |
| `05_data_understanding.py` | Atlama mantığı, cevapsızlık örüntüsü, bloklar, doz-yanıt |
| `06_codebook_checks.py` | Resmi kod kitabı kurallarının veride sınanması |
| `07_data_dictionary.py` | 155 sütunluk veri sözlüğü |
| `08_not_applicable_probe.py` | "Uygulanamaz" değerler için dört işlem ve yayımlanan tabanın yeniden üretimi |
| `09_seed_noise.py` | Kat tohumu gürültüsü (üç strateji, beş tohum) |
| `10_feature_set_probe.py` | Özellik seti boyutu: 150, 132, 100, blok başına bir özellik (kat içi seçim) |
| `out/` | Yukarıdaki betiklerin tabloları. Çocuk düzeyi kat dışı tahmin dosyaları (`02_oof_seed464_*.csv`, 8 MB) depoya alınmadı; `02_strategy_probe.py` ile yeniden üretilir ve `04_probe_summary.py` bunlara ihtiyaç duyar. |
| `web/` | İnternet araştırması notları (kaynak ve doğrulama etiketleriyle) |
| `../../tests/test_research_v2.py` | 7 test |

Yapay zeka kullanımı: bu klasördeki betikler, testler, belgeler ve `web/` altındaki araştırma notları Claude Code (Anthropic) ile üretildi; internet araştırması aynı aracın alt görevleriyle yapıldı. Sayılar betikler çalıştırılarak elde edildi. AI beyan formuna işlenmelidir.
