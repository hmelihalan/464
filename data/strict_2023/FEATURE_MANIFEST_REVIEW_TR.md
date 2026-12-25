# Strict CSV özellik manifesti: uygulanan seçim

Üretim: `.venv\Scripts\python.exe -X utf8 build_strict_feature_manifest.py`. Tam 155 satırlık tablo: `feature_manifest.csv`. Script yalnız strict CSV, mevcut sütun tür incelemesi ve PR #1'de eklenen kod anlamları tablosunu okur; veriyi dönüştürmez. Kaynak hash'i ve 18 kopya sütunun 32.934 satırdaki eşitliğini yeniden doğrular.

| Önerilen eylem | Sütun sayısı | Açıklama |
|---|---:|---|
| `include_candidate` | 131 | Model girdisi olarak seçildi; eksikler yalnız işaretlendi, henüz doldurulmadı |
| `exclude_exact_duplicate` | 18 | `representative` alanındaki sütunla birebir aynı |
| `exclude_metadata` | 4 | `child_id`, `FWC`, `STRATUM`, `FIPSST` |
| `target_only` | 1 | `flourishing_all4`; girdi değil |
| `exclude_sparse_asd` | 1 | `ASDDrType_23`; seyrek uygulanabilirlik nedeniyle dışarıda |

Türler: 50 nominal, 42 sıralı kategori, 40 ikili kategori, 11 doğrulanmış sayım, 7 karma kategori; diğer 5 sütun hedef/kimlik/ağırlık/tasarım alanları. `qualnum4_23` karma kategoridir: 4 kodu “4 veya 5” olarak gruplanır. Tür tablosunda 64 alanın istatistiksel tür kanıtı hâlâ ihtiyatlıdır; kod anlamlarının PR ile kaynaklanması bu alanlara otomatik olarak sayısal veya sıralı tür vermez. İlk model için nominal tutmak ve one-hot kullanmak güvenli başlangıçtır.

`0` kodu 13 sütunda kaynakça geçerli değerdir (sayımda gerçek sıfır dahil). 11 sütunda “not applicable” ve kod kitabına göre eksik kabul edilir; ikisi kopya (`npmCareCoorR_23`, `CareCoorR_23`) olduğundan modelde kalan 9 temsilcide bu kural uygulandı. `CSHCNtype_23` içindeki 0 geçerli kategoridir. `child_id=0` ve `target=0` özellik kodu olmadığından ayrı tutulur.

`ASDDrType_23` için eski hedef ilişkisi gerekçesi artık kullanılmamalı. PR #1, `96` kodunu “çocuğa ASD söylendiği hiç belirtilmedi” diye açıklıyor; mevcut eksik kod politikasında bu sütunun yaklaşık %95'i NA olacak. Dışlama kararı bu seyrekliğe dayanır. Ekip ileride duyarlılık analizi yaparsa özellik kümesini ayrı bir sürüm olarak kaydetmeli.

Strict dosyada eski taslakta listelenen doğrudan hedef bileşenleri ve hedefe çok yakın flourishing türevleri yok. Bu yokluk, kalan 131 özelliğin hedefle ilişkisiz olduğu anlamına gelmez; yalnız doğrudan kopya/sızıntı kontrolünün ilk katıdır. Kopya olmayan toplulaştırılmış göstergeler raporda açıklanmalı; ileride çıkarılacaksa karar bütün stratejilere ortak uygulanmalı.

`prepare_strict_selected.py` seçimi ve kod kararlarını uyguladı. `data/processed/strict_2023/selected_raw_codes.csv` 136 sütunluk ham kodlu kopya; `selected_with_missing.csv` aynı sütunlarda özellik eksiklerini boş hücre olarak tutar. `selection_and_code_audit.csv` her kaynak sütunun eylemini ve NA nedenini kaydeder. `summary.json` kaynak hash'i ve toplamları içerir. 40.760 yapısal, 40.687 eksik kod ve 167.708 uygulanamaz `0` hücresi özelliklerde NA oldu; 131 özellikte toplam 249.155 NA hücresi vardır. Metadata ve hedef değerleri dosyadan geri okunarak karşılaştırıldı ve aynıdır. Kaynak CSV değişmedi.

**Sonraki adım:** imputation ve encoding kararları. Bunlar `selected_with_missing.csv` üzerinde bütün veri için fit edilmemeli; her çapraz doğrulama eğitim katında ayrı fit edilmeli.
