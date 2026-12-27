# Ortak rapor ve sunum

Raporun, sunumun ve teslim paketinin 27 Aralık 16:18 sürümü. Göktuğ, üç kolun `main` dalındaki işini birleştirerek hazırladı. Bu dal henüz `main`'e birleştirilmedi.

| Dosya | İçerik |
| --- | --- |
| [5_CorpusOre - CENG464-Course Project.zip](5_CorpusOre%20-%20CENG464-Course%20Project.zip) | WebOnline'a yüklemeye hazır ana zip paketi (aşağıdaki 5 dosya) |
| [Report.pdf](5_CorpusOre%20-%20CENG464-Course%20Project/5_CorpusOre%20-%20CENG464%20Project%20-%20Report.pdf) | Rapor, 60 sayfa (`melih-deliverables` @ `d135d6f` sürümündeki güncel AI Usage Declaration ile). Tarayıcıda açılır |
| [Report.docx](5_CorpusOre%20-%20CENG464-Course%20Project/5_CorpusOre%20-%20CENG464%20Project%20-%20Report.docx) | Aynı raporun Word dosyası |
| [Presentation.pptx](5_CorpusOre%20-%20CENG464-Course%20Project/5_CorpusOre%20-%20CENG464%20Project%20-%20Presentation.pptx) | 25 slayt. Konuşma metinleri slaytların not bölümünde |
| [Data.xlsx](5_CorpusOre%20-%20CENG464-Course%20Project/5_CorpusOre%20-%20CENG464%20Project%20-%20Data.xlsx) | Veri dosyası. `deliverables` dalındakiyle birebir aynı |
| [Python Files.zip](5_CorpusOre%20-%20CENG464-Course%20Project/5_CorpusOre%20-%20CENG464%20Project%20-%20Python%20Files.zip) | `main` dalındaki kod (`ffa3b4f`) ve ham veri |
| [DEGISIKLIKLER.md](DEGISIKLIKLER.md) | Raporda ve sunumda neyin, neden değiştiği |
| [SUNUM_KONTROL_LISTESI.md](SUNUM_KONTROL_LISTESI.md) | Hocanın 40 maddelik sunum listesi, süre planı ve kimin neyi anlatacağına dair öneri |

Klasör adındaki `DRAFT` öneki kaldırılmış, AI Usage Declaration tamamlanmış ve paket yüklemeye hazır hale getirilmiştir (`5_CorpusOre - CENG464-Course Project.zip`).

## Raporda ne yapıldı?

- Kolların `main`'deki metinleri, hocanın Word şablonunda tek rapor oldu.
- Kol metinlerinde 54 düzeltme var. `DEGISIKLIKLER.md` her birinin eski halini, yeni halini ve nedenini gösteriyor. İstemediğiniz bir düzeltme varsa numarasını yazmanız yeter.
- Ortak metin yeni yazıldı: başlık, özet, anahtar kelimeler, bölüm 7'deki cevaplar ve Table 11, eklerin giriş paragrafları, yapay zekâ beyanı. Hepimizin adıyla teslim edileceği için onayınız gerekiyor.

## Sunumda ne yapıldı?

- Taban, `deliverables` dalındaki 26 Aralık sunumu. 25 slaydın konusu ve sırası aynı.
- Slaytlar hocanın "Creating Great Presentations" listesine göre yeniden düzenlendi: daha büyük ve kalın yazı, daha az kelime, 16 fotoğraf.
- Konuşma notları yeniden yazıldı, sayılar `main`'deki sonuçlarla güncellendi.

## `deliverables` dalındaki paketten farkı

O paket, kollar `main`'de birleşmeden önce hazırlandı. Teslim için buradaki paketi öneriyoruz, çünkü:

- Oradaki bazı sayılar eski. Örneğin dört stratejide de yanlış sınıflanan çocuk sayısı orada 6.242, `main`'deki sonuçlarda 6.244.
- Rapora sonradan giren bölümler orada yok: veri setinin makalesiyle karşılaştırma (5.2), `K7Q70_R` özelliğini neden tuttuğumuz (4.3), Ward ve GMM küme boyutları (5.4), hangi sonuçların dört stratejide de aynı kaldığı (buradaki Table 11).
- Oradaki sonuç bölümü dört program önerisi veriyor. Bulgularımız yalnızca ilişki gösterdiği için burada bunların yerine üç bulgu ve bir açık soru var.
- Oradaki kod paketinde ham veri yok. Buradakinde var; kurulumdan sonra README'sindeki komutlar doğrudan çalışır.

Orada olup burada olmasını istediğiniz bir şey varsa yazın, ekleyelim.

## Yüklemeden önce son kontroller

1. **Yapay zekâ beyanı (Tamamlandı).** `Report.docx` ve `Report.pdf` dosyalarındaki `AI Usage Declaration` bölümü `melih-deliverables` (`d135d6f`) sürümünden alınarak güncellendi; sarı yer tutucular kaldırıldı.
2. **Hocanın adı (Tamamlandı).** Slayt 24'ün ilk kutusu `Course instructor` olarak güncellendi ve `Doç. Dr. Gül TOKDEMİR` adı eklendi.
3. **Kol C'nin onayı.** 34 numaralı düzeltme, kümelemede neden 20 bileşen kullanıldığını anlatıyor (`123,753 → 210` serbest kovaryans parametresi); matematik ve kodla doğrulandı.
4. **WebOnline kontrolleri.** `5_CorpusOre - CENG464-Course Project.zip` dosyası yaklaşık 43 MB tutuyor; yükleme boyutu sınırı ve [issue #6](https://github.com/hmelihalan/464/issues/6) maddeleri son kez kontrol edilebilir.

## Dosyaları değiştirmek ve yüklemek

Word ve PowerPoint dosyalarını Git birleştiremez. Bu yüzden aynı anda yalnızca bir kişi değiştirsin ve başlamadan önce haber versin.

1. Raporu veya sunumu değiştirirseniz aynı adla kaydedip `5_CorpusOre - CENG464-Course Project.zip` paketini yeniden oluşturun (`Data.xlsx` ve `Python Files.zip` hazır).
2. `5_CorpusOre - CENG464-Course Project.zip` dosyasını WebOnline'a yükleyin (~43.2 MB).
3. Zip'i geri indirip açın. `5_CorpusOre - CENG464-Course Project/` klasörü altında tam olarak beş dosya olmalı: rapor (Word ve PDF), sunum, veri ve kod.

İsterseniz düzeltilmiş dosyaları Göktuğ'a gönderin; onun bilgisayarındaki komut dosyaları denetleyip paketi yeniden üretiyor.

## Ne denetlendi, ne denetlenmedi?

- Rapordaki ve slaytlardaki sayılar sonuç dosyalarıyla karşılaştırıldı. 27 Aralık'ta `main` üzerinde 222 test ve doğrulayıcı geçti.
- 30 kaynağın hepsi açıldı, ama 12'sinin yalnızca özeti okunabildi.
- Denenmeyenler: Kol B'nin 75-90 dakikalık tam koşusunu kod paketinden çalıştırmak, kodu macOS ya da Linux'ta çalıştırmak, slaytları siyah beyaz basmak.
