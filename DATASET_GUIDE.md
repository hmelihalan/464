# NSCH 2023 proje veri seti: ortak inceleme notu

> **Arşiv, 25 Aralık 2026.** Bu belge ilk veri setini (1.978 × 811) anlatır. Proje `nsch_2023_ml_ready_strict.csv` ile yürür. Güncel durum [README.md](README.md), geçerli kararlar [contract/DECISIONS.md](contract/DECISIONS.md) dosyasındadır. Aşağıda adı geçen `data/interim/` dosyaları Git'ten çıkarıldı; `git show ff259e3:<yol>` ile okunabilir.

## Dosyalar ve kapsam

- Ham dosya: `data/raw/nsch_2023_ml_ready_full.csv`; 1.978 satır × 811 sütun. Ham dosya korunuyor.
- Şu anda kabul edilen tek dönüşüm, değeri bütün 1.978 satırda birebir aynı olan 170 sütunun kaldırılmasıdır. Sonuç: `data/interim/nsch_2023_unique_columns.csv`; 1.978 satır × 641 sütun.
- `data/interim/exact_duplicate_columns.csv` hangi adın hangisine eşit olduğunu gösterir. Birden fazla adın bu örneklemde aynı değerleri taşıması, kavramsal olarak her zaman eşit olduklarını kanıtlamaz.
- `data/interim/column_inventory_641.csv` bütün 641 sütunu tek tek listeler: sıra, ad, yaklaşık konu grubu, doğrulanabilen açıklama ve kaynağı, soru formu, tür, farklı değer sayısı, boşluk ve özel kod sıklıkları, en sık değerler ve gözden geçirme notu. `inspect_dataset.py` ile yeniden üretilebilir.

## Satır ve hedef

Her satır bir çocuk kaydıdır. `child_id` 1.978 satırda benzersizdir; model girdisi değil, aynı çocuğu stratejiler boyunca izleme anahtarıdır. Tamamen aynı iki satır yoktur. `YEAR` her kayıtta 2023'tür ve sabittir.

`flourishing_all4` ikili sınıflandırma hedefidir: 0 = 1.064 (%53,8), 1 = 914 (%46,2). Hedef, veri setinde 0–5 yaş için de doludur; hedef üretim kuralının ayrıntısı verilen değişken belgelerinden ayrıca doğrulanmalıdır. Hedefe dokunulmamalıdır.

`SC_AGE_YEARS` 0–17 arasındadır: 0–5 yaş 542 çocuk, 6–11 yaş 710 çocuk, 12–17 yaş 726 çocuk. Hedef dağılımları sırasıyla 274/268, 359/351 ve 431/295'tir (0/1). Yaş, uygulanabilir soruları ve bazı kodları belirleyen ana değişkendir.

## Sütun grupları

Bu gruplar **inceleme kolaylığı için yaklaşık gruplardır**; doğrulanmış resmi veri sözlüğü sınıfları değildir. Örneğin `K2Q` kodunun tek başına alanın sağlık veya aile olduğunu göstermediği durumlar vardır. Tam isim listesi envanterdedir.

| Grup | Sütun | Örnekler ve kapsam |
| --- | ---: | --- |
| Kimlik, tasarım, meta veri | 5 | `child_id`, `FWC` ağırlığı, `STRATUM` örnekleme tabakası, `FIPSST` eyalet kodu, `YEAR` |
| Hedef | 1 | `flourishing_all4` |
| Demografi ve hane | 72 | yaş, cinsiyet, ırk/etnisite, gelir/yoksulluk, hane üyeleri, ebeveyn bilgisi |
| Fiziksel sağlık ve işlevsellik | 149 | boy/kilo, doğum, hastalıklar, gelişim, işlevsellik, diş ve göz sağlığı |
| Sağlık hizmetlerine erişim | 91 | düzenli bakım, doktor, terapi, hizmet alma ve karşılanmayan ihtiyaç |
| Aile ve hane koşulları | 83 | ebeveyn sağlığı, bakım, ekonomik durum, aile etkileşimi ve hane olayları |
| Okul ve topluluk | 61 | gelişim basamakları, okul, sosyal katılım ve etkinlikler |
| Duygusal ve zihinsel sağlık | 28 | kaygı, davranış, ruh sağlığı ve ilgili sorular |
| Sağlık sigortası | 15 | sigorta türü, kapsam, erişim boşlukları |
| Mahalle ve güvenlik | 12 | çevre, mahalle ve güvenlik soruları |
| Ham soru kodları | 88 | `K2Q`, `K3Q`, `K4Q`, `K5Q`, `K6Q`, `K7Q`, `K8Q`, `K10Q`, `K11Q`, `K12Q`, `SC_K2Q`, `C4Q` önekleri altında henüz tematik sınıfı doğrulanmamış alanlar |
| Bütüncül risk endeksi | 11 | `MedRisk*`, `SocRisk*`, `RelHlthRisk*` gibi türetilmiş ölçüler |
| Ulusal performans ölçüleri | 17 | `npm*` alanları |
| Ulusal sonuç ölçüleri | 7 | `nom*` alanları; flourishing ile doğrudan ilişkili olanlar ayrıca kontrol edilmeli |
| Standartlaştırılmış ölçüler | 1 | `smPhysAct12to17_23` |

Buradaki toplam 641'dir. Ham soru kodlarını bir araya topladık; her kodun açıklaması resmî soru listesinde bulunduğunda envanter satırına eklendi. Toplam `K…Q…` biçimindeki 120 sütunun tamamı resmî 2023 listelerinde eşleşiyor: 108 topical, 12 screener. `SC_K2Q…` isimleri screener listesindeki `C_K2Q…` adlarına eşleştirildi.

## Veri türleri ve özel değerler

Okuma sırasında 637 sütun tam sayı, 3 sütun ondalık sayı, 1 sütun metin olarak algılanır. Bu **istatistiksel tür** değildir: 1/2/3 kodlu anket yanıtları sayısal göründüğü hâlde kategoriktir. `nomObesity6to17_23` içinde 74 adet yalnızca boşluk olan metin hücresi vardır. Pandas'ın ilk okumasında gerçek `NaN` sayısı sıfırdır.

Özel kodların toplam görünümleri: `90` 185.069, `95` 55.337, `96` 6.612, `99` 9.425, `995` 377, `999` 85, `9990` 1.084, `9999` 163. Bu sayılar bütün tablodaki **literal değer sayılarıdır**, eksik gözlem sayıları değildir. Aynı sayı bir sütunda geçerli yanıt, başka sütunda soru atlama veya yanıtsızlık olabilir. Kodlar sütun bazında resmi yanıt seçenekleriyle eşleştirilmelidir.

- `K7Q84_R` için `90` tam 542 kez, yani 0–5 yaş grubu kadar görülür; 6–17 yaş sorusunun bu gruba uygulanmamasına uygundur. Aynı nedenle yaşa özel sütunlarda 90 sık görülür.
- `BREASTFEDEND_MO_S` için `90` 1.436 kez, yani 6–17 yaş grubu kadar görülür. `95` 129, `99` 6 kez görülür; anlamları ayrıca doğrulanmalıdır.
- `HEIGHT` ve `WEIGHT` için `9990` ayrı ayrı 542 kez görülür. Bunların 0–5 yaşta ölçülmemesiyle eşleştiği görülür. `HEIGHT` için `9999` 58, `WEIGHT` için `9999` 27 kez daha görülür.
- `BIRTHWT_OZ_S` içindeki `99` otomatik olarak eksik sayılamaz; doğum ağırlığı ons değeri olabilir. `FPL_I1`–`FPL_I6` içindeki `99` da gelir düzeyi olabilir.
- `A2_AGE` içinde `995` 376 ve `999` 48 kez görülür. `995`, proje CSV'si ve soru listesindeki atlama koşuluyla eşleşir; `999` kullanıcı kararıyla eksik değer olarak işaretlenmiştir.

Bu yüzden **bütün 90/95/99 değerlerini topluca `NaN` yapmak hatalıdır**. Uygulanmayan soru ile yanıt vermemeyi ayırmak gerekir. Yaşa göre uygulanmayan bir değeri doldurmak, olmayan bir yanıt icat eder ve E3'te yanlış sınıflandırılan çocukların kümelerini bozabilir.

Proje CSV'si ve resmî soru listeleriyle yapılan [yaş, form ve atlama tutarlılığı denetiminde](FORM_SKIP_INTEGRITY.md), 1.978 kaydın yaş–form eşleşmesinde, 121 kaynak alanın form dışı kodlamasında ve değerlendirilebilir 132 atlama koşulunda uyumsuzluk bulunmadı. Türetilmiş sütunlardaki kodların kesin anlamı ayrıca doğrulanmalıdır. Kullanıcı kararıyla uygulanan dönüşüm ve sayısal istisnalar [ön işleme notunda](PREPROCESSING.md) kayıtlıdır.

### K soru alanlarının yanıt kodu denetimi

`audit_k_questions.py`, tekrarsız verideki 120 `K…Q…` sütununu 2023 Census soru listelerindeki yanıt seçenekleriyle eşleştirir. `data/interim/k_question_value_audit.csv` soru başına resmî seçenekleri, gözlenen değerleri ve seçenek dışı değerleri yan yana verir. `data/interim/k_question_value_mapping.csv` ise **her sütun ve gözlenen değer için bir satır** içerir; resmî yanıt anlamı, görülme sayısı ve kaynak PDF sayfası kaydedilir. İki sayısal aralık sorusu (`K4Q37`, `K11Q43R`) da kapsanır.

Toplam 536 gözlenen sütun-değer eşleşmesinin 348'i resmî yanıt seçeneği, 188'i seçenek dışıdır. Seçenek dışı değerlerin tamamı `90` (30.212 hücre; 31 sütun), `95` (14.292; 38 sütun), `99` (1.853; 119 sütun) kodlarıdır. Bunlar soru listesinde yanıt olarak tanımlanmamıştır; yaş ve atlama koşulları ayrıca denetlenmiştir.

## Türetilmiş alanlar, tekrarlar ve hedef sızıntısı

`_23`, `npm`, `nom`, `sm` ve risk endeksi alanları ham soru yanıtlarından türetilmiş olabilir. Bunların hepsi otomatik olarak çıkarılacak sütunlar değildir; ancak hedefle aynı bilgiyi kodlayanlar modelde yer almamalıdır. Örneğin tam kopya oldukları için `finishes_23` → `K7Q84_R`, `resil6to17_23` → `K7Q85_R`, `cares_23` → `K7Q82_R`, `homework_23` → `K7Q83_R` eşleşmeleri var. Dolayısıyla yasaklanan bir hedef bileşeninin **eşdeğer kopyası da yasak** sayılmalıdır.

Ödevin ad vererek dışladığı `K6Q71_R`, `K7Q84_R`, `K7Q85_R`, `K7Q82_R`, `K7Q83_R`, `FWC`, `STRATUM`, `FIPSST` model girdisi olmamalıdır. `child_id` de model girdisi değildir. `YEAR` sabittir. Diğer hedefe çok yakın türetilmiş alanlar ortak incelemede karara bağlanmalıdır. `ASDDrType_23` kodları 3, 4, 5 ve 99 bu veri kesitinde yalnız hedef 0'da görülüyor; bu olağandışı ilişki veri kökeni kontrolünü gerektirir, tek başına sızıntı kanıtı değildir.

`FPL_I1`–`FPL_I6` yoksulluk düzeyi için altı ayrı atama değeridir. Bunlar birebir aynı sütun değildir ve altısını birden bağımsız özellik gibi kullanmak karar gerektirir.

## RQ2 + E3 için sıradaki karar

RQ2'de üç ön işleme stratejisi **aynı uygun özellik listesi**, aynı çocuklar ve aynı çapraz doğrulama katlarıyla karşılaştırılmalı. E3'te her stratejinin her çocuk için eğitim katı dışında üretilmiş tahmini tutulmalı; üç stratejinin de yanlış sınıflandırdığı çocukların kesişimi bulunmalı. Bu ortak hata çocukları, hedefi kümeleme girdisine sokmadan kümelenip yaş, sağlık, aile, erişim ve yapısal kod örüntüleriyle açıklanmalı. Hangi sınıflandırıcının E3 için kullanılacağı ve kümelerin hangi temsil üzerinden kurulacağı deney tasarımında önceden sabitlenmelidir.

Birebir kopya sütunlar kaldırılmış, özel kodlar da ayrı bir ara kopyada kullanıcı kararına göre işaretlenmiştir. `nsch_preprocess.py` içindeki özellik seçimi ve üç strateji **taslaktır**, ortak karar olarak uygulanmış değildir.

## Açıklama kaynakları ve sınır

641 sütunun 340'ı [Census 2023 topical variable list](https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Topical-Variable-List.pdf), 24'ü [screener variable list](https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Screener-Variable-List.pdf), 100'ü sağlanan kısa değişken dizini ile eşleştirildi. 177 sütunun tam tanımı bu üç listeden doğrulanamadı; envanterde açıkça işaretlendi. Bu genellikle türetilmiş alanlar ve teknik değişkenler için söz konusudur. Envanterde bir kaynak başlığı olması, kod değerlerinin veya türetme formülünün de doğrulandığı anlamına gelmez. Türetilmiş ölçülerin tam tanımları için [NSCH Data Resource Center codebooks](https://www.nschdata.org/learn-about-the-nsch/nsch-codebooks) ayrıca incelenmelidir.
