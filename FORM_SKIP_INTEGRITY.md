# Yaş, form ve atlama kodu tutarlılığı denetimi

> **Arşiv, 25 Aralık 2026.** Bu denetim ilk veri setine (1.978 × 811) aittir ve yeni veriye aktarılamaz. Güncel durum [README.md](README.md) dosyasındadır. Ayrıntı dosyaları ve betiğin okuduğu sütun envanteri Git'ten çıkarıldı. Bu yüzden `audit_form_skip_integrity.py` temiz bir klonda çalışmaz; eski çıktılar `git show ff259e3:<yol>` ile okunabilir.

## Kullanılan kaynaklar

Bu denetim yalnız proje veri setini (`data/raw/nsch_2023_ml_ready_full.csv` ve birebir kopya sütunları kaldırılmış `data/interim/nsch_2023_unique_columns.csv`) ve Census'un [2023 topical](https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Topical-Variable-List.pdf) ile [screener](https://www2.census.gov/programs-surveys/nsch/technical-documentation/codebook/2023-NSCH-Screener-Variable-List.pdf) soru listelerini kullanır. Sonradan sağlanan `.dta` dosyası ve ondan üretilen eşleştirme dosyaları **kullanılmadı**. Ham proje CSV'si, temizlikte kaldırılmış bir önceki sorunun atlama koşulunu değerlendirmek için okunur; değiştirilmez.

Denetimi yeniden üretmek için proje kökünde `.venv\Scripts\python.exe -X utf8 audit_form_skip_integrity.py` çalıştırılır.

## Sonuç

| Kontrol | Kapsam | Uyumsuzluk |
| --- | ---: | ---: |
| `SC_AGE_YEARS` ↔ `FORMTYPE` | 1.978 çocuk | **0** |
| Form dışı sorularda `90`; boy/kiloda `9990` | 121 alan, 136.498 hücre | **0** |
| Form dışındayken yanlışlıkla `95` | Aynı 121 alan | **0** |
| Form dışındayken `99` veya `96` | Aynı 121 alan | **0** |
| Açık `Skip if` / koşullu sorularda `95` veya `A2_AGE` için `995` | 132 değerlendirilebilir alan; 35.398 adet `95` ve 376 adet `995` | **0** |
| Kuralı proje CSV'sinden değerlendirilemeyen | `AUTISMMED`, `AUTISMTREAT` | 2 alan |

Yaş–form eşleşmesi: T1 = 0–5 yaş (542 kayıt), T2 = 6–11 yaş (710 kayıt), T3 = 12–17 yaş (726 kayıt). Formu tek ya da iki yaş grubuna uygulanan sorularda `90`, tam olarak form dışındaki kayıtlar içindir. Boy/kilo, T1 dışlamasını `9990` ile gösterir. Form dışındaki 136.498 hücrenin tamamı beklenen kodla eşleşir; form içindeki hiçbir kayıt yanlışlıkla bu kodu almaz.

`95` bulunan 131 kaynak soru alanının tamamında kod, ilgili atlama koşuluyla kayıt bazında eşleşir. Örneğin `S4Q01=2` olan 179 çocuğun tamamında `K5Q31_R=95`; `S4Q01=1` olduğunda bu alanda `95` yok. `K6Q13A` gibi birden çok koşulu olan sorularda da tüm `or` koşulları birlikte kontrol edildi. 129 alandaki kural PDF'de açıkça yazıyor. `ENGAGECONCERN` için PDF'deki “önceki sekiz davranıştan herhangi biri 1 ise sor” koşulunun tersi kullanıldı; `A2_EMPLOYED_R` için `A2_RELATION=8` örüntüsü diğer A2 alanlarıyla karşılaştırılarak değerlendirildi. Bu iki koşul ayrı kanıt türü olarak CSV'de işaretlidir.

`A2_AGE`, geçerli atlamayı `95` yerine `995` ile kodluyor: `A2_RELATION=8` olan 376 çocukla birebir eşleşir. `BIRTHWT_OZ_S` ve `FPL_I1`–`FPL_I6` alanlarındaki `95` gerçek sayısal değer olabileceğinden atlama kuralına sokulmadı.

## Doğrulama sınırı

`AUTISMMED` ve `AUTISMTREAT` soru listelerinde `K2Q35A=2` olursa atlanır. Fakat `K2Q35A` proje CSV'sinin ham 811 sütununda da yok. Bu iki alanın önceki soruyla ilişkisi bu proje dosyasından bağımsız olarak doğrulanamaz. Her ikisinde de gözlenen `95` sayısı sıfırdır; bu tek başına hata kanıtı değildir.

Kaynak soru listesinde bulunmayan türetilmiş göstergeler için kesin atlama formülü bilinmiyor. Bu alanların 49'unda `90`, her yaşın kendi içinde tamamen var veya tamamen yok biçimindedir; yaşa bağlı uygulanmama örüntüsüne güçlü biçimde uyar. `95` kullanan 105 türetilmiş alanın 60'ında da saf yaş örüntüsü vardır. Kalan 45 alan için koşullu atlama kuralı ancak DRC gösterge kod kitabıyla doğrulanabilir. Bu rapordaki **sıfır uyumsuzluk** sonucu, değerlendirilebilir resmi soru/form kuralları içindir; bütün 641 sütunun semantik olarak tamamen doğrulandığı anlamına gelmez.

## Ayrıntı dosyaları

- `data/interim/form_90_integrity.csv`: Sütun başına form, beklenen ve gözlenen `90/9990`, uyumsuzluk.
- `data/interim/skip_95_integrity.csv`: Sütun başına PDF'deki koşul, beklenen ve gözlenen atlama kodu, uyumsuzluk.
- `data/interim/derived_age_code_integrity.csv`: Türetilmiş alanlarda kodların hangi yaşlarda tam/kısmi görüldüğü.
- `data/interim/form_skip_integrity_summary.json`: Sayısal özet.
