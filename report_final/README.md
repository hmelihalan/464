# Ortak rapor ve sunum

Raporun, sunumun ve teslim paketinin 27 Aralık 16:18 sürümü. Göktuğ, üç kolun `main` dalındaki işini birleştirerek hazırladı. Bu dal henüz `main`'e birleştirilmedi.

| Dosya | İçerik |
| --- | --- |
| [Report.pdf](DRAFT%205_CorpusOre%20%E2%80%93%20CENG464-Course%20Project/5_CorpusOre%20-%20CENG464%20Project%20-%20Report.pdf) | Rapor, 60 sayfa. Tarayıcıda açılır |
| [Report.docx](DRAFT%205_CorpusOre%20%E2%80%93%20CENG464-Course%20Project/5_CorpusOre%20-%20CENG464%20Project%20-%20Report.docx) | Aynı raporun Word dosyası |
| [Presentation.pptx](DRAFT%205_CorpusOre%20%E2%80%93%20CENG464-Course%20Project/5_CorpusOre%20-%20CENG464%20Project%20-%20Presentation.pptx) | 25 slayt. Konuşma metinleri slaytların not bölümünde |
| [Data.xlsx](DRAFT%205_CorpusOre%20%E2%80%93%20CENG464-Course%20Project/5_CorpusOre%20-%20CENG464%20Project%20-%20Data.xlsx) | Veri dosyası. `deliverables` dalındakiyle birebir aynı |
| [Python Files.zip](DRAFT%205_CorpusOre%20%E2%80%93%20CENG464-Course%20Project/5_CorpusOre%20-%20CENG464%20Project%20-%20Python%20Files.zip) | `main` dalındaki kod (`ffa3b4f`) ve ham veri |
| [DEGISIKLIKLER.md](DEGISIKLIKLER.md) | Raporda ve sunumda neyin, neden değiştiği |
| [SUNUM_KONTROL_LISTESI.md](SUNUM_KONTROL_LISTESI.md) | Hocanın 40 maddelik sunum listesi, süre planı ve kimin neyi anlatacağına dair öneri |

Klasör adındaki `DRAFT`, raporda hâlâ bizim dolduracağımız dört yer olduğunu gösteriyor.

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

## Yüklemeden önce kalanlar

1. **Yapay zekâ beyanı.** Raporun son sayfasında dört sarı yer var. Bunları yapay zekâya yazdırmayalım.
   - Göktuğ: Claude'u sohbet olarak da kullandı mı, ne için?
   - Melih: hangi OpenAI araçlarını, ne için kullandı?
   - Hepimiz: yapay zekâdan gelen kodda ve metinde neyi değiştirdik?
   - Hepimiz: kim hangi bölümü okudu, ne buldu?
2. **Antigravity cümlesi.** Beyan, Antigravity'yi yalnızca 26 Aralık'taki ilk ortak rapor ve sunum için anıyor. `deliverables` dalındaki beyan uçtan uca doğrulamayı ve Kol B ile Kol C'nin ekran görüntülerini de sayıyordu. Aksen, eksik varsa ekler misin?
3. **Hocanın adı.** Slayt 24'ün ilk kutusuna yazılacak.
4. **Kol C'nin onayı.** 34 numaralı düzeltme, kümelemede neden 20 bileşen kullanıldığını anlatıyor. Gerekçeyi birleştirirken yazdık; kontrol edilmesi gerekiyor.
5. **Geri kalan işler** [issue #6](https://github.com/hmelihalan/464/issues/6) içinde: hocaya sorular, WebOnline kontrolleri, okuma, prova ve yükleme. Oradaki 2. bölüm (küçük kusurlar) bitti.

## Dosyaları değiştirmek ve yüklemek

Word ve PowerPoint dosyalarını Git birleştiremez. Bu yüzden aynı anda yalnızca bir kişi değiştirsin ve başlamadan önce haber versin.

1. Raporu Word'de düzeltip kaydedin. Sonra aynı klasöre, aynı adla PDF olarak da kaydedin.
2. Sunumu PowerPoint'te düzeltip kaydedin. `Data.xlsx` ve `Python Files.zip` hazır, onlara dokunmayın.
3. Sarı yerler dolunca klasör adının başındaki `DRAFT` kelimesini silin. Ad `5_CorpusOre – CENG464-Course Project` olmalı.
4. Klasörü zipleyip WebOnline'a yükleyin. Zip yaklaşık 43 MB tutuyor.
5. Zip'i geri indirip açın. İçinde beş dosya olmalı: rapor (Word ve PDF), sunum, veri ve kod.

İsterseniz düzeltilmiş dosyaları Göktuğ'a gönderin; onun bilgisayarındaki komut dosyaları denetleyip paketi yeniden üretiyor.

## Ne denetlendi, ne denetlenmedi?

- Rapordaki ve slaytlardaki sayılar sonuç dosyalarıyla karşılaştırıldı. 27 Aralık'ta `main` üzerinde 222 test ve doğrulayıcı geçti.
- 30 kaynağın hepsi açıldı, ama 12'sinin yalnızca özeti okunabildi.
- Denenmeyenler: Kol B'nin 75-90 dakikalık tam koşusunu kod paketinden çalıştırmak, kodu macOS ya da Linux'ta çalıştırmak, slaytları siyah beyaz basmak.
