# RQ2 + E3: PR #1 sonrası çalışma rotası

> **Güncelleme, 25 Aralık 2026.** Bu rotanın yerini [docs/EKIP_CALISMA_PLANI.md](docs/EKIP_CALISMA_PLANI.md) aldı; çelişen yerde plan geçerlidir. Aşağıdaki 1-3. adımlar tamamlandı; pilot olarak LogReg dört stratejide çalıştırıldı ([contract/DECISIONS.md](contract/DECISIONS.md), bölüm 2). Üç strateji yerine dört strateji (S0-S3) kullanılır ve veri giriş noktası `nsch_preprocess.py` değil `flourish/data.py` dosyasıdır. En altta anılan `PROJECT_REVIEW_TR.md` ve `COLUMN_TYPES_ROLES_TR.md` Git'te yoktur.

Durum: 24 Aralık 2026. Bu plan, `nsch_2023_ml_ready_strict.csv` (32.934 kayıt, 155 sütun; SHA-256 `36bf8bfc0fc020435106f2d718cb7e5262c26fba12827854fd6228042adc4eab`) içindir. Eski extract çıktıları yeni deneylerin girdisi değildir. Ekip kararları birlikte inceleyecek.

Uygulama durumu: özellik manifesti donduruldu; 18 tam kopya ve `ASDDrType_23` dışlandı. `prepare_strict_selected.py` 131 özellikli çalışma kopyasını, özel kod NA dönüşümünü ve denetim tablosunu üretiyor. Metadata/hedef aynı değerlerle korunuyor. İmputation ve modelleme henüz yapılmadı.

## PR #1 ile kesinleşenler

- PR #1 `main` dalına birleştirildi (`4dfd5c8`). `references/strict_2023_code_meanings.csv` türetilmiş değişkenlerin kaynaklı kod anlamlarını ekledi; `map_strict_values.py` artık gözlenen 728 sütun-değer çiftinin tamamını anlamlandırıyor (`unverified_columns: 0`). Bu, kodların modelde nasıl temsil edileceğini kendiliğinden belirlemez.
- Hedefin kaynak üretim kuralı doğrulandı: dört sorunun (`K6Q71_R`, `K7Q84_R`, `K7Q85_R`, `K7Q82_R`) hepsi Always/Usually ise `flourishing_all4=1`. Dört soru strict dosyada yok; hedef aynen korunacak, yeniden üretilmeyecek. Ortak 1.415 kayıtta kural doğrulandı.
- `check_strict_extract.py` mevcut stratejilerin aynı çıktıyı vermesini ve `ASDDrType_23` dağılımını görünür kıldı. Birleşmiş kodda 22 test geçiyor. Sınıflandırma, kümeleme ve E3 henüz uygulanmadı.
- Tür incelemesinde sekiz ek alan gerçek sayım olarak doğrulandı: `MedRiskct_23`, `CondCnt_23`, `cntdiff`, `RelHlthRiskct_23`, `ACEct_23`, `CtFamRes_23`, `SocRiskct_23`, `ACE6ctHH_23`. `qualnum4_23` saf sayım değildir; 4 değeri “4 veya 5” anlamında üstten gruplanmıştır. Yerel tür tablosunda toplam 11 sayım alanı vardır.

## Model kodundan önce ortak kararlar

1. **Özellik manifesti:** 155 alanın her biri için `role`, `type`, `keep/drop`, `reason`, `special_code_rule`, `source` kaydedilsin. `child_id`, hedef, `FWC`, `STRATUM`, `FIPSST`, hedef bileşenleri ve 18 birebir kopya model girdisi olmasın. Tam kopyalarda anlamı açık temsilci seçilsin. Kopya olmayan fakat aynı bilgiyi özetleyen türetilmiş alanlar ayrıca sızıntı/tekrar açısından incelensin. Bütün stratejiler aynı ham özellik manifestini kullansın.
2. **Özel kod kararları:** Kullanıcının mevcut kuralına göre `9990/995/90/95` yapısal, `999/9999/99/96` eksik olarak model dışında tutulur; gerçek sayısal değerler yalnız kod biçimine bakılarak silinmez. Orijinal değer ve dönüşüm nedeni audit dosyasında saklansın. `0` her sütunda eksik değildir: kod kitabının “not applicable/missing” dediği on türetilmiş alanda ve bunların kopyası `CareCoor_23` için NA önerilir; `CSHCNtype_23` içindeki 0 geçerli kategoridir. Bu sütun bazlı karar uygulamadan önce manifestte kesinleştirilsin.
3. **`ASDDrType_23`:** Eski hedef ilişkisine dayalı dışlama gerekçesi strict dosyada geçerli değil. `96` yaklaşık %95 satırda “çocuğa ASD söylendiği hiç belirtilmedi” anlamındadır ve mevcut kurala göre NA olur. Başlangıç manifestinde dışarıda tutuldu: bilgi çok seyrek ve kodun uygulanabilirliği özel. Sonradan yalnız açıklanmış bir duyarlılık analiziyle eklenebilir; stratejiler arasında özellik kümesi değişmesin.
4. **Üç farklı strateji:** Eski `median_mode` ve `knn_mode` aynı çıktıyı veriyor; RQ2 kotasına iki strateji olarak sayılamaz. Başlangıç için S1: kategorik mode + sayısal median; S2: kategorik NA için ayrı MISSING seviyesi + sayısal median; S3: kategorik NA'yı eğitim fold'undaki dağılımdan kayıtlı seed ile örnekleme + sayısal median. One-hot, ölçekleme ve doldurma yalnız eğitim fold'una fit edilsin. S3 için birkaç seed ile kararlılık kontrolü yapılsın. Aynı ham özellikler ve fold'lar kullanılmalı; dönüşen sütun sayıları raporlansın.

## Uygulama sırası ve bitiş ölçütleri

| Sıra | İş | Bitti sayılma ölçütü |
|---|---|---|
| 1 | Manifest ve kod normalizasyonu | 155 alan kararlı; gerçek sayımlar sayısal; karma/ordinal alanlar doğru ele alınmış; hedef ve ID değişmemiş; her özel kod kararı sütun bazında kayıtlı |
| 2 | Strict veri giriş noktası | `nsch_preprocess.py` strict dosyaya uyarlanmış; eski çıktılara yazmıyor; eski veri testleri ile strict testleri ayrılmış |
| 3 | Üç strateji ve fold | Tek 5-fold stratified dosyası; üç dönüşüm gerçekten farklı; train/validation sızıntısı yok |
| 4 | Küçük uçtan uca pilot | Bir sınıflandırıcı × üç strateji; OOF kayıtları, skor yönü, boyut, RAM/süre kontrol edilmiş |
| 5 | Ana sınıflandırma | En az 10 algoritma × 3 strateji × 5 fold; CA, F1, Precision, Recall ve tanımı doğrulanmış GPS; held-out confusion matrix ve ilk 5 için ortak ROC/AUC |
| 6 | Ana kümeleme | En az 3 farklı algoritma, en az 2 iç metrik; hedef fit dışında; küme boyutları, profilleri ve stratejiler arası kararlılık |
| 7 | E3 | Aynı sınıflandırıcının üç stratejideki OOF ortak hataları; hata kesişimi, oranları, bu grupta hedefsiz kümeleme ve profil; küçük örneklem sınırı açık |
| 8 | Rapor ve teslim | Yöntem/karar tablosu, sonuçlar, sınırlılıklar, AI beyanı (PR'daki Claude Code dahil), Word/PDF, sunum, tekrar üretim yönergesi |

## Açık dış bilgi

Elimizdeki ödev PDF'sinde 21 Aralık 2026 yazıyor; güncel teslim tarihi ve GPS formülü elimizde doğrulanmış değil. Bunlar dersin güncel duyurusundan teyit edilmeli. Bu belirsizlik kod sözlüğünü ve pilotu hazırlamayı engellemiyor; GPS sonucu ve teslim takvimi kesinleşmeden rapora son biçim verilmemeli.

Kaynaklar ve ayrıntılı eski inceleme: `README.md`, `references/strict_2023_code_meanings.csv`, `data/strict_2023/PROJECT_REVIEW_TR.md`, `data/strict_2023/COLUMN_TYPES_ROLES_TR.md`. `data/strict_2023/` yerel çıktıları Git dışında tutulur.
