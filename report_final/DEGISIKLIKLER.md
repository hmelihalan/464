# Raporda ve sunumda ne değişti?

Bu liste ortak raporu ve sunumu sizin elinizdekilerle karşılaştırıyor:

- **Rapor**, `main` dalındaki kol metinleriyle. O dosyalar olduğu gibi duruyor, değişiklikler yalnızca ortak raporda.
- **Sunum**, `deliverables` dalındaki 26 Aralık sunumuyla.

Kendi kolunuzun tablosuyla başlayın. Bir değişikliği istemiyorsanız numarasını yazın.

## Bütün kollarda

- Atıf anahtarları (`[Bethell2019]`) yazar adına göre sıralı numaralara çevrildi. Beş internet belgesine son erişim tarihi eklendi (27 Aralık'ta beşi de açıldı).
- Yazım Amerikan İngilizcesine, tırnak ve tireler tek biçime getirildi.
- Plandaki Table 1-10 ve Fig. 1-12 numaraları aynen kaldı. Plan dışındaki tablolar ek numarası aldı (Table A1-A10). Tek istisna bölüm 7'deki yeni Table 11.
- Tablo ve şekiller, sayfalarda boşluk kalmasın diye ilk anıldıkları yerden birkaç paragraf sonra, bazen sonraki sayfada duruyor.

## Kol A

| No | Dosya | Eski | Yeni | Neden |
| ---: | --- | --- | --- | --- |
| 1 | `report_text.py` | RQ2 asks for at least three strategies; we compare four, | The assignment asks for at least three strategies; we compare four, | Strateji sayısını RQ2 değil, ödev metni söylüyor |
| 2 | `report_text.py` | a file in the repository records the fold of each child. | the column fold of the sheet modelling_data in the submitted workbook records the fold of each child. | Okuyan kişide repo değil, teslim edilen dosyalar var |
| 3 | `report_text.py` | We use the final file of the authors’ public repository (its name is in Table 4) and call it the strict extract. | We use the final file of the authors’ public repository, https://github.com/miguelarcosa/NSCH-CuratedDataSet (the file name is in Table 4), and call it the strict extract. | Ödev verinin kaynağını istiyor |
| 4 | `report_text.py` | a row number and three survey design columns. | a row number and three survey design columns. Section 3.2 explains how the codes are converted and how the values are filled, encoded and scaled. | Ödev ön işlemeyi veri bölümünde istiyor |
| 5 | `report_text.py` | The types follow the type table of the project, which counts some features with a natural order, such as MotherMH_23, as nominal. | Table A1 lists the types. Some features with a natural order, such as MotherMH_23, are counted as nominal. | Okuyan kişi tür tablosunu bilmiyor |
| 6 | `report_text.py` | The step from S1 to S2 also shows | Table 5 does not compare S2 with S3. Between them, one difference meets the conditions: the CA of LogReg is 0.0013 higher under S2, which is about 43 children. The step from S1 to S2 also shows | S2 ile S3 hiç karşılaştırılmamıştı. Bu fark etki kuralını sağlıyor, ama küçük |
| 7 | `report_text.py` | falls by 0.0066 to 0.0152, and | falls by 0.0066 to 0.0152 (Fig. A5), and | Bu sayılar Table A2'de yok, Fig. A5'te var |
| 8 | `report_text.py` | LogReg leads by 0.0016 to 0.0020. | LogReg leads by 0.0016 to 0.0020 (means over five seeds, Fig. A5). | Table A3 tek tohum gösterdiği için farkları başka çıkıyor |
| 9 | `report_text.py` | for example by showing which topics a family-support program should cover. | for example by showing which topics are linked to flourishing. | Eski cümle ilişkiden program çıkarıyordu |
| 10 | `report_text.py` | and Fig. A7 the check that compares it with the source file. | and Fig. A7 the check that compares it with the source file. The title bars name the parts of the project: Track A is data and preprocessing, Track B classification, and Track C clustering and error analysis. | Kol adları yalnızca ekran görüntülerinde geçiyor |
| 11 | `tables.py` | 131 + 24 = 155. | 131 + 24 = 155. Table A1 marks the 18 duplicates, and the sheet exclusions of the submitted workbook names the column that each one repeats. | Tablo 18 kopyadan yalnızca birinin adını veriyor |
| 48 | `report_text.py` | are filled with the median and standardized in all four strategies, so they cannot cause a difference between strategies. | are filled with the median and standardized in the same way in all four strategies. Only their weight relative to the other columns differs. | İşlem aynı, ama bu özelliklerin toplam varyanstaki payı stratejiye göre değişiyor |
| 49 | `report_text.py` | problems [CAHMI2026] and contains no target item. | problems [CAHMI2026] and contains no target item.  **The kept feature closest to the target.** In the official variable list, K7Q70_R (argues too much) comes just before three of the four target items and has the same question words (“How often”) and the same four answers [CensusTopical2025]. It is also one of the most important features (Sect. 5.3). We keep it, because it asks about another behavior, the codebook lists it as a separate indicator [CAHMI2026], and neither the assignment nor the dataset authors exclude it. Logistic regression hardly changes without this feature: under S1, the AUC falls from 0.854 to 0.852. | Hedefe bu kadar yakın bir özelliğin neden kaldığı raporda yazmıyordu. Sayılar kod paketindeki `closest_feature.py` betiğinden |

- Bölüm 4'ün sırası değişti: öngörücülerin anlatımı 4.4'ten 4.2'ye geldi, eski 4.2 ve 4.3 birer sıra kaydı. Böylece Table 3, Table 4'ten önce geliyor. Metindeki bölüm atıfları da buna göre değişti.
- Table 3'ten sonra yeni bir paragraf var: "Special health care needs". Bu terimin anlamı raporda hiç yazmıyordu.
- Table 3 tek sayfaya sığsın diye yazısı 7 puntoya indi ve sütun genişlikleri değişti.

## Kol B

| No | Dosya | Eski | Yeni | Neden |
| ---: | --- | --- | --- | --- |
| 12 | `section_1_introduction.md` | affect the classification results, the cluster structure and the stability of both? | affect classification performance, cluster structure and the stability of conclusions? | Bölüm 3.1'deki gibi, ödevin kendi ifadesi |
| 13 | `section_1_introduction.md` | These decisions are often mentioned in one sentence and rarely tested. | We found no study that tests how these decisions change the prediction of flourishing in the NSCH (Sect. 2.2). | Başka çalışmalar hakkındaki eski iddianın kaynağı yoktu |
| 14 | `section_2_related_work.md` | are documented in the project's supplementary repository. | are documented in the file `literature_search_log.md` of the submitted code. | Okuyan kişide repo değil, teslim edilen dosyalar var |
| 15 | `section_3_3_classification_setup.md` | as the shared classifier for E3. | as the classifier for E3. | “Shared” kelimesi E3'teki ortak hatalarla karışıyor |
| 16 | `section_3_3_classification_setup.md` | For the shared logistic regression, we | For logistic regression, we | “Shared” kelimesi E3'teki ortak hatalarla karışıyor |
| 17 | `section_3_3_classification_setup.md` | For the shared logistic regression under | For logistic regression under | “Shared” kelimesi E3'teki ortak hatalarla karışıyor |
| 18 | `table_02_classifiers.md` | serves as the shared classifier for E3. | serves as the classifier for E3. | “Shared” kelimesi E3'teki ortak hatalarla karışıyor |
| 19 | `section_5_2_classification_results.md` | These intervals describe one set of folds. | The intervals in Table A5 describe one set of folds. | Bu cümleden önce hiçbir aralıktan söz edilmiyor |
| 20 | `section_5_2_classification_results.md` | and that our data do not separate S1, S2 and S3. | and that the choice among S1, S2 and S3 changes little. | Beş tohumda S2 ile S3 farkı etki kuralını sağlıyor (CA +0.0013) |
| 21 | `section_5_3_predictors_reliability.md` | from 0.546 for a confidence of 0.50 to 0.60 to 0.953 above 0.90. | from 0.546 (confidence 0.50-0.60) to 0.953 (above 0.90). | Art arda dört sayı zor okunuyordu |
| 22 | `section_5_3_predictors_reliability.md` | `MEMORYCOND` and `SCREENTIME`. | `MEMORYCOND` and `SCREENTIME`. Any two strategies share four or five of their top five blocks. | Bölüm 3.3 bu sonucu haber veriyor, ama metinde yoktu (importance_overlap.csv) |
| 23 | `section_2_related_work.md` | incorporated into the 2023 NSCH as the Whole Child Risk Index—groups | computed for the 2023 NSCH as the Whole Child Risk Index [CAHMI2026]—groups | Cümlenin kaynağı yoktu. Endeks anketin bir parçası değil, cevaplardan hesaplanıyor |
| 24 | `section_5_2_classification_results.md` | folds give 240 fitted models. | folds give 240 fitted models. Figure 4 shows the mean CA of all 48 combinations. | Fig. 4'e Fig. 5'ten önce atıf gerekiyor |
| 25 | `section_5_2_classification_results.md` | Table 7 gives all classifiers | Table 6 gives all classifiers | Plan Table 1-10'u ayırıyor, diğer tablolar ek numarası aldı |
| 26 | `section_5_2_classification_results.md` | The appendix lists all 48 combinations | Table A3 lists all 48 combinations | Plan Table 1-10'u ayırıyor, diğer tablolar ek numarası aldı |
| 27 | `section_5_2_classification_results.md` | nearly the same order (Table 8) | nearly the same order (Table A4) | Plan Table 1-10'u ayırıyor, diğer tablolar ek numarası aldı |
| 28 | `section_5_2_classification_results.md` | Table 9 compares the strategies | Table A5 compares the strategies | Plan Table 1-10'u ayırıyor, diğer tablolar ek numarası aldı |
| 29 | `section_5_3_predictors_reliability.md` | The table below shows how | Table A6 shows how | Plan Table 1-10'u ayırıyor, diğer tablolar ek numarası aldı |
| 30 | `section_5_3_predictors_reliability.md` | Table 10 gives the metrics | Table 7 gives the metrics | Plan Table 1-10'u ayırıyor, diğer tablolar ek numarası aldı |
| 31 | `section_5_3_predictors_reliability.md` | The appendix gives the 95% intervals. | Table A7 gives the 95% intervals. | Plan Table 1-10'u ayırıyor, diğer tablolar ek numarası aldı |
| 32 | `section_5_3_predictors_reliability.md` | confidence of the prediction (Table 11) | confidence of the prediction (Table A8) | Plan Table 1-10'u ayırıyor, diğer tablolar ek numarası aldı |
| 33 | `section_3_3_classification_setup.md` | uses all four cells of the confusion matrix, so | uses all four cells of the confusion matrix (true and false positives, TP and FP, and true and false negatives, TN and FN), so | Eşitlik 1'deki kısaltmalar açıklanmamıştı |
| 46 | `section_5_2_classification_results.md` | and LogReg leads under the other three strategies. | and LogReg leads under the other three strategies. Under S3, however, its lead over the MLP is only 0.0007, less than the 0.001 that a run on another computer can change. | S3'teki fark raporun kendi sınırının (0.001) altında, metin bunu söylemiyordu |
| 47 | `section_3_3_classification_setup.md` | and Whole Child Risk Index domains on the pooled out-of-fold predictions—because small subgroups cannot be averaged reliably per fold—reporting CA alongside the majority-class baseline CA, precision, recall, specificity, and GPS with 95% intervals from 10,000 bootstrap samples. | and Whole Child Risk Index domains. We use the pooled out-of-fold predictions, because small subgroups cannot be averaged reliably per fold. We report CA alongside the majority-class baseline CA, and also precision, recall, specificity, and GPS, with 95% intervals from 10,000 bootstrap samples. | Tek cümle 54 kelimeydi |
| 50 | `section_5_2_classification_results.md` | with their standard deviations. | with their standard deviations.  **Comparison with the dataset paper.** Its authors reported a CA of 0.773 and an AUC of 0.847 for logistic regression [Arcos2026]. Our S0, which also keeps the codes as numbers, gives nearly the same values (0.774 and 0.848). One-hot encoding with its scaling (S1) gives 0.781 and 0.854. The comparison is rough, because the authors replaced missing codes with -1 and tested on a single held-out 30% of the data, while we fill the gaps and use five folds. | Yayımlanmış sonuçlar yalnızca literatür bölümünde duruyordu, bizimkilerle karşılaştırılmıyordu |

- Bölüm 5.3'ün içindeki cevap payları tablosu eke taşındı (Table A6).
- Table A7'de "Flourishing" ve "Majority CA" sütunları yok; ikisi de Table 7'de var. Sayfaya sığması için güven aralıkları ikinci satıra indi.
- Tablolara kısa notlar eklendi: Table 2 (varsayılan ayarlar), Table 6 ve A3 (pozitif sınıf, GPS'in yeri), Table 7 (Majority CA ve risk alanlarının anlamı), Table A5 ve A7 (aralıkların nasıl hesaplandığı), Table A8 (güvenin tanımı).
- Ekran görüntüsü ikiye çıktı. Fig. A8a sizin `run_all.png` dosyanız. Fig. A8b yeni: ödev her analizin ekran görüntüsünü istediği için `show_results.py` sonuç dosyalarınızı okuyup ana sonuçları yazdırıyor. Betik kod paketine eklendi.
- Fig. 5 rapor ve slayt 13 için yeniden çizildi. LDA ve HistGB iki yeşil tondaydı ve eğrileri üst üste geliyordu; HistGB artık macenta. Çizen fonksiyon ve tahminler sizinki, dosyalarınız değişmedi.

## Kol C

| No | Dosya | Eski | Yeni | Neden |
| ---: | --- | --- | --- | --- |
| 34 | `section_3_4_clustering_setup.md` | so they do not rank the strategies. | so they do not rank the strategies. We cluster the components because they are uncorrelated, while one-hot columns of the same question depend on each other. A full covariance matrix of the mixture model then has 210 free values instead of 123,753 for the 497 columns of S2. The number 20 was fixed before the runs and is the same for every strategy. We tested no other number. | Ödev her büyük karar için gerekçe istiyor. **Kol C onaylamalı: gerekçeyi birleştirmede yazdık** |
| 35 | `section_5_4_clustering_results.md` | **With two clusters, S0 differs more than the handling of missing values.** | **With two clusters, only S0 stands apart.** | Bir strateji bir kararla karşılaştırılıyordu |
| 36 | `section_3_5_e3_design.md` | match the logistic regression results in Table 6. | match the logistic regression results in Table A3. | Table 6 yalnızca S1'i gösteriyor, cümle dört strateji hakkında |
| 37 | `section_5_4_clustering_results.md` | not as two distinct types of children. | not as two distinct types of children. Figure 9 shows the profiles of the k-means clusters. | Fig. 9'a Fig. 10'dan önce atıf gerekiyor |
| 38 | `section_5_4_clustering_results.md` | (Appendix, `appendix_c1_representation.png`) | (Fig. A9) | Dosya adı yerine şekil numarası |
| 39 | `section_5_4_clustering_results.md` | k-means and GMM agree at only 0.17 to 0.30 | k-means and GMM agree at only 0.17 to 0.29 | En büyük değer 0.2948 |
| 40 | `section_5_4_clustering_results.md` | are filled or represented, and it depends moderately on the encoding together with the scaling that belongs to it. | are filled or represented. For k-means, it depends moderately on the encoding together with the scaling that belongs to it. For approximate Ward, this cannot be separated from the variation between samples. | k = 2 iken yalnızca örneklemi değiştirmek de S0'ın Ward kümelerini o kadar değiştiriyor |
| 41 | `section_6_shared_errors.md` | The analysis covers one classifier and unweighted data. | The analysis covers one classifier, one division into folds and unweighted data. | Eksik bir sınırlılık |
| 42 | `section_6_shared_errors.md` | 30.6% against 71.8% do not share ideas very well | 30.6% against 71.8% share ideas less than very well | Grupta “somewhat well” cevabı da var |
| 43 | `section_6_shared_errors.md` | 62.4% do not share ideas very well | 62.4% share ideas less than very well | Grupta “somewhat well” cevabı da var |
| 44 | `section_6_shared_errors.md` | Section 5.3 showed a low specificity | Table 7 shows a low specificity | Bölüm 5.3 bu iki değeri yalnızca tabloda veriyor |
| 45 | `section_6_shared_errors.md` | show the same pattern under every strategy: | show the same pattern (Table A10). | Table A10 yalnızca dört stratejinin ortak hatalarını gösteriyor |
| 51 | `section_5_4_clustering_results.md` | The other two algorithms are less stable themselves. A different sample lowers the ARI of approximate Ward within one strategy to as little as 0.58 for k = 2 and 0.39 for k = 3. GMM with k = 3 falls to 0.48 with other seeds. Low agreement between strategies cannot be attributed to the strategy alone in these cases. | The other two algorithms are not always stable themselves. A different sample lowers the ARI of approximate Ward within one strategy to as little as 0.58 for k = 2 and 0.39 for k = 3. GMM gives the same two clusters with every seed that we tried, but with k = 3 other seeds lower its ARI to as little as 0.48. For approximate Ward, and for GMM with k = 3, low agreement between strategies can therefore not be attributed to the strategy alone. | k = 2 iken GMM daha kararsız değil: tohumlar arasındaki ARI dört stratejide de 1.000 |
| 52 | `section_5_4_clustering_results.md` | All twelve solutions with k = 2 contain | With k = 2 under S2, approximate Ward forms clusters of 22,751 and 10,183 children, and GMM forms clusters of 19,099 and 13,835. Across the strategies, the smaller cluster holds 22% to 31% of the children for approximate Ward and 42% to 46% for GMM (Fig. A10d). All twelve solutions with k = 2 contain | Ödev kümelerin boyutlarını istiyor; Ward ve GMM boyutları yalnızca ekran görüntüsündeydi |
| 53 | `section_6_shared_errors.md` | The model is often confident about them, and it is wrong. | Many of them are therefore not borderline cases, but the model is less certain about them than about the children whom every strategy classifies correctly (0.35). | “Often confident” fazla iddialı: ortanca uzaklık 0.21, doğru sınıflanan çocuklarda 0.35 |
| 54 | `section_5_4_clustering_results.md` | gives 38% to 44% and 74% to 77%. | gives 38% to 44% and 74% to 77%. Under S1 to S3, the lower rate of GMM belongs to its larger cluster. | Boyutlar metne girince düşük oranın küçük kümede olduğu sanılabilirdi; GMM'de S1-S3 altında tersi |

- Bölüm 6.3'ün içindeki tablo eke taşındı (Table A10) ve `e3_group_pattern.csv` dosyasından gelen çocuk sayısı sütunu eklendi.
- Table 8'in sütun başlıklarındaki küme adları kısaltıldı, örneğin "Few health needs" yerine "Few needs". Metindeki adlar aynı.
- `captions.md` içindeki etiket listesi Table A9 oldu.
- Ekran görüntülerinin (Fig. A10a-A10f) boş kısımları kesildi.

## Sunum

Taban, `deliverables` dalındaki 26 Aralık sunumudur. 25 slaydın konusu ve sırası aynı kaldı. Bütün slaytlar için geçerli olanlar:

- Slaytlar hocanın "Creating Great Presentations" klasörüne göre yeniden düzenlendi. Yazı büyüdü ve kalınlaştı (metin en az 18, tablo en az 16 punto), kelime azaldı, tablolar kısaldı.
- Sayılar `main` dalındaki sonuç dosyalarından geliyor ve rapordakilerle aynı.
- Konuşma notlarının tamamı yeniden yazıldı. Olası soruların cevapları notlardaki "For questions" bölümünde.
- 1, 7, 10-19, 21 ve 25. slaytların başlığı değişti.
- Slayt 10, 13 (ROC) ve 17-21'deki şekiller sonuç dosyalarından daha büyük yazıyla yeniden çizildi. Slayt 5, 6, 7, 8, 12 ve 15'teki grafikler ve şemalar ile slayt 13'teki ısı haritası PowerPoint'te düzenlenebilir.

| Slayt | Değişiklik | Neden |
| ---: | --- | --- |
| 1 | Başlık raporun başlığıyla aynı oldu, üniversitenin logosu eklendi, "Presented by" çıktı | Hocanın listesi ilk slaytta logo istiyor; "Presented by" yalnızca başkasının çalışması sunulurken yazılıyor |
| 1, 25 | Notlardaki parantez içi yönergeler çıktı | Okunacak metnin içinde duruyorlardı. Aynı hatırlatmalar `SUNUM_KONTROL_LISTESI.md` içinde (27-29 ve 37-40) |
| 1-5, 7, 9, 11, 14-17, 22-25 | Birer fotoğraf eklendi; bağlantıları slayt 24'te | Hocanın listesi fotoğraf ve sonda bağlantı istiyor |
| 4 | "No prior NSCH flourishing study tests..." yerine "In our search: no study..." | Taramamız sistematik değil, kesin iddianın kanıtı yok |
| 6 | Notta bir cevaptaki en düşük flourishing payı 0.068 değil 0.042 | `feature_screening.csv` |
| 7 | Yeni başlık: "Missing Values: Most Are Not Lost Answers" | Başlık sonucu söylüyor |
| 8 | "Frozen contract-v1" çıktı, nottaki test sayısı 221 yerine 222 oldu | `contract-v1` etiketi atılmadı; testler 115 + 107 |
| 10 | Yeni başlık: "Encoding Is the Only Decision with an Effect" | Rapordaki etki kuralının sonucu |
| 11 | "Working assumption pending instructor confirmation" çıktı | İzleyicinin işi değil. **GPS'in anlamını hocaya yine de sorun** |
| 13 | ROC şeklinde HistGB'nin rengi değişti | LDA ile ikisi de yeşildi ve üst üste geliyordu |
| 14 | Tek tohumdaki farkın (+0.0068) yanına beş tohumun ortalaması (+0.0052) yazıldı | İki sayı farklı deneylerden geliyor |
| 17 | Hopkins yerine karıştırılmış veriyle karşılaştırma var | Ayrımın zayıf olduğunu daha açık gösteriyor. Hopkins raporda duruyor |
| 18 | Üç kümenin neye göre ayrıldığı yazıldı: "by burden", "by family strengths" | Notlar olmadan anlaşılmıyordu |
| 19 | Başlıkta "Stay Stable" yerine "Are Mostly Stable" | S0 ile uyum yalnızca 0.73-0.77 |
| 20, 21 | 6,242 yerine 6,244; S1'de 7,231 yerine 7,227; kümede 4,394 yerine 4,396 | `main` dalındaki E3 sonuçları; rapor da bunları kullanıyor |
| 20 | Notta "often confident, but wrong" yerine doğru sınıflanan çocukların uzaklığı var (0.35) | Raporun 6.1 bölümüyle aynı; 0.21 "emin" demeye yetmiyor |
| 21 | 0.6 eşiğinin sonucu eklendi, bedeli notta | Raporda var; kör noktanın ne kadar küçülebildiğini gösteriyor |
| 22 | "Four Actionable Priorities" (örneğin "Invest in Family-Stress Programs") yerine üç bulgu ve bir açık soru | İlişkiden program önerisi çıkmaz; raporun sonuç bölümü de böyle |
| 22 | RQ2'nin üçüncü cevabı eklendi: sekiz sonuçtan beşi dört stratejide de aynı | Rapordaki yeni Table 11 |
| 24 | Fotoğraf bağlantıları eklendi. **Hocanın adını siz yazmalısınız** | Ad elimizdeki belgelerde yok |
| 25 | "Thank you" yerine "Questions & Answers" | Hocanın listesi |

Yer açmak için şu bilgiler slaytlara konmadı. Soru gelirse notlara ya da rapora bakın:

| Slayt | Bilgi | Nerede |
| ---: | --- | --- |
| 9 | Hazırlanan tablonun sütun sayısı | Not; raporda Table 1 |
| 10 | Etkilerin sayıları (LogReg +0.0061 AUC, kNN −0.0053) | Not; şeklin kendisi |
| 11 | Sınıflandırıcıların ayarları | Raporda Table 2 |
| 14 | Kendall sütunu ve en iyi sınıflandırıcılar | Raporda Table A4 |
| 15 | S0 altındaki sıra | Not |
| 16 | Çocuk sayıları, bir ve iki risk alanı olan gruplar | Raporda Table 7 |
| 17 | Bileşen sayısı, karıştırılmış verinin sayıları | Not; raporda bölüm 5.4 |
| 18 | Üç kümenin flourishing oranları | Not |
| 19 | GMM ile uyum (0.17-0.29) | Not |
| 20 | Yanlış pozitif ve yanlış negatif sayıları | Not (ortak hatalar); raporda Table 9 |
| 21 | 0.6 eşiğinin bedeli (7.2% → 12.8%) | Not |

## Ortak metin (üçünüzün onayı gerekir)

Birleştirmede yeni yazıldı: başlık, Abstract, Keywords, bölüm 7'deki RQ2 ve E3 cevapları, Table 11, kurum için üç bulgu ile bir açık soru, Appendix D-F'nin giriş paragrafları ve AI beyanı. Metindeki sayılar kolların `results/` dosyalarından geliyor.

AI beyanında yalnızca sizin yazabileceğiniz 4 yer sarı duruyor:

- Göktuğ: confirm that Claude was also used as a chat, and state for what.
- Melih: name the OpenAI tools that you used (ChatGPT at the start of the classification part, Codex in the first commit) and what came from them.
- Team: describe what you changed, who changed it and why. An AI tool must not fill in this part.
- Team: state who read which sections, figures and slides, and what they found.
