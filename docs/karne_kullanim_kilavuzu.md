# Personel Karne Kullanım Kılavuzu

Bu kılavuz, karneyi ilk kez gören bir personelin bile her kolonu tek tek anlayabilmesi için hazırlandı.
Buradaki bütün örnekler gerçek kayıtlar üzerinden üretildi; personel isimleri gizlendi.

- Kılavuz üretim tarihi: 2026-03-17T15:32:30
- Örnek pozitif vardiya: 2026-03-09 / 16:00 / 24:00 / MersinMakine7
- Örnek negatif vardiya: 2026-03-09 / 08:00 / 16:00 / MersinMakine6

## 1. Karneyi Nasıl Okumalısınız?

Karne iki ana bölümden oluşur.

- Üst bölüm günlük vardiya satırlarıdır. Her satır bir gün ve bir vardiya demektir.
- Alt bölüm aylık özet kısmıdır. Ay sonunda toplu sonucu burada görürsünüz.
- Günlük satırda önce o vardiyanın nasıl geçtiğini, alt bölümde ise ayın toplam sonucunu okursunuz.
- Günlükte artı görmek güzel bir işarettir; ama ay sonu net sonucu anlamak için mutlaka aylık bölüme de bakmak gerekir.

## 2. Töç ve Referans Ne Demek?

Aynı devir her ürün için aynı anlamı taşımaz. Bu nedenle sistem önce üretilen ürünün TOÇ bilgisini bulur, sonra o TOÇ için hedef referansı getirir.

- Canlı L1 örneği: `TCNONE163` için hedef referans 161,155 RPM. Bu, birebir eşleşmiş güçlü referanstır.
- Canlı L5 örneği: `WWİBS315` için hedef referans 440,934 RPM. Bu, birebir kayıt bulunamadığında kullanılan geçici referanstır.
- Bu yüzden iki farklı ürün aynı devirde üretilse bile performans yorumu aynı olmayabilir.

## 3. Günlük Tabloda İki Gerçek Örnek

| Durum | Tarih | Vardiya | Makine | Gerçekleşme | Prim Sınırı | Sonuç |
| --- | --- | --- | --- | --- | --- | --- |
| Prim çıkan vardiya | 2026-03-09 | 16:00 / 24:00 | MersinMakine7 | %89,86 | %80,84 | 246,98 TL |
| Prim çıkmayan vardiya | 2026-03-09 | 08:00 / 16:00 | MersinMakine6 | %64,89 | %80,84 | -43,84 TL |

Prim çıkan vardiyada günlük gerçekleşme %89,86 olduğu için, %80,84 olan sınır geçilmiş ve 246,98 TL yazmıştır.
Prim çıkmayan vardiyada günlük gerçekleşme %64,89 olduğu için sınır geçilememiş ve sonuç -43,84 TL olmuştur.

## 4. Günlük Tablo Kolonları

### Üretim Tarihi

- Bu kolon neyi gösterir: Satırın hangi günün üretimini anlattığını gösterir.
- Nasıl hesaplanır: Hesaplanan bir alan değildir. Sistem vardiya tarihini aynen yazar.
- Nasıl yorumlanır: Aynı gün içinde iki farklı vardiyada çalıştıysanız aynı tarih iki satırda da görünebilir.
- Gerçek örnek: 2026-03-09 -> bu satır 9 Mart 2026 vardiyasına aittir.

### Vardiya

- Bu kolon neyi gösterir: O gün hangi vardiyada çalıştığınızı gösterir.
- Nasıl hesaplanır: Hesap yapılmaz; kayıt hangi vardiyadaysa o yazılır.
- Nasıl yorumlanır: Bir işçinin aynı gün içinde birden fazla vardiya satırı olabilir.
- Gerçek örnek: 16:00 / 24:00 -> bu satır akşam vardiyasını anlatır.

### Makine

- Bu kolon neyi gösterir: Üretimin hangi makinede yapıldığını gösterir.
- Nasıl hesaplanır: Vardiya boyunca çalışılan makine ya da makine listesi sisteme taşınır.
- Nasıl yorumlanır: Makine adı primi tek başına belirlemez; sadece o üretimin nerede yapıldığını gösterir.
- Gerçek örnek: MersinMakine7 -> bu vardiyada üretim MersinMakine7 üzerinde yapılmış.

### Ort. Devir

- Bu kolon neyi gösterir: Makinenin vardiya boyunca ortalama hızını gösterir.
- Nasıl hesaplanır: Makineden gelen devir verileri ortalanır.
- Nasıl yorumlanır: Bu alanı tek başına yorumlamayın. Aynı devir, farklı TOÇ'lerde farklı sonuç anlamına gelebilir.
- Gerçek örnek: 465,4 d/dak -> makine dakikada ortalama 465,4 devir yapmış.

### Çalışma Süresi

- Bu kolon neyi gösterir: Makinenin gerçekten çalıştığı toplam süredir.
- Nasıl hesaplanır: Makinenin üretim yaptığı süreler toplanır ve saat cinsinden yazılır.
- Nasıl yorumlanır: Değer yükseldikçe çalışılan süre artar; ama prim için tek başına yeterli değildir.
- Gerçek örnek: 6,13 saat -> yaklaşık 06:08.

### Çalışma Süresi (Sa,Dk)

- Bu kolon neyi gösterir: Aynı sürenin saat:dakika biçimindeki gösterimidir.
- Nasıl hesaplanır: Ondalık saat değeri, saat ve dakikaya çevrilir.
- Nasıl yorumlanır: Bu alan sadece daha rahat okunması içindir; ana veri yine çalışma süresidir.
- Gerçek örnek: 6,13 saat = 06:08.

### Duruş Süresi

- Bu kolon neyi gösterir: Makinenin vardiyada durduğu toplam süredir.
- Nasıl hesaplanır: Arıza, malzeme bekleme, ayar, müdahale gibi duruşlar toplanır.
- Nasıl yorumlanır: Duruş süresi arttıkça süre verimliliği düşebilir; ama primi doğrudan belirleyen ana alan yine gerçekleşme yüzdesidir.
- Gerçek örnek: 1,87 saat -> yaklaşık 01:52 duruş vardır.

### İşçi Töç Skoru

- Bu kolon neyi gösterir: Sizin o vardiyada gerçekten yaptığınız üretim puanıdır.
- Nasıl hesaplanır: Makinenin ortalama devri, referans hesabına giren süre ile çarpılır.
- Nasıl yorumlanır: Bu alan ne kadar yüksekse o vardiyadaki gerçek üretim puanınız da o kadar yüksektir.
- Gerçek örnek: 2.852,75 puan.

### Referans Töç Skoru

- Bu kolon neyi gösterir: Aynı vardiya için sistemin hedef olarak beklediği puandır.
- Nasıl hesaplanır: Üretilen her TOÇ için referans RPM x süre hesaplanır ve sonra toplanır.
- Nasıl yorumlanır: İşçi Töç Skoru bu alana ne kadar yaklaşırsa ya da geçerse performans o kadar iyi olur.
- Gerçek örnek: 3.174,79 puan.

### Töç Ref.Ger.%

- Bu kolon neyi gösterir: Günlük performans yüzdesidir.
- Nasıl hesaplanır: Formül: İşçi Töç Skoru / Referans Töç Skoru x 100 = 2.852,75 / 3.174,79 x 100 = %89,86.
- Nasıl yorumlanır: Günlükte bakılacak en önemli alanlardan biridir. Prim çıkıp çıkmayacağı buna çok yakından bağlıdır.
- Gerçek örnek: %89,86 -> hedefin bu kadarına ulaşılmış.

### Prim Hak.%

- Bu kolon neyi gösterir: O vardiyada prim almak için geçmeniz gereken sınırdır.
- Nasıl hesaplanır: Bu eşik sistem tarafından aylık ve çok aylık kurallardan türetilir.
- Nasıl yorumlanır: Töç Ref.Ger.% bu değerin üstündeyse vardiya primi çıkar; altındaysa çıkmaz.
- Gerçek örnek: %80,84 -> günlük gerçekleşmeniz bunun üstündeyse prim doğar.

### Süre Verimliliği

- Bu kolon neyi gösterir: Vardiya süresinin ne kadarında makinenin çalıştığını gösterir.
- Nasıl hesaplanır: Formül: Çalışma Süresi / 7,5 x 100 = 6,13 / 7,5 x 100 = %81,7.
- Nasıl yorumlanır: Bu alan çalışma düzenini anlamak için önemlidir; ama prim kararında tek başına belirleyici değildir.
- Gerçek örnek: %81,7 -> vardiyanın büyük bölümü üretimle geçmiş.

### Metraj

- Bu kolon neyi gösterir: O vardiyada sizin üretiminize yazılan toplam metre bilgisidir.
- Nasıl hesaplanır: Vardiya boyunca size ait üretim metrajları toplanır.
- Nasıl yorumlanır: Yüksek metraj her zaman yüksek prim demek değildir; çünkü referans ve gerçekleşme ilişkisi birlikte değerlendirilir.
- Gerçek örnek: 24.868,19 metre.

### Üretilen Adet

- Bu kolon neyi gösterir: O vardiyada kaç parça ürün çıktığını gösterir.
- Nasıl hesaplanır: Vardiyadaki ürün adedi toplanır.
- Nasıl yorumlanır: Adet artışı üretim yoğunluğunu gösterir; ama metraj ve TOÇ yapısı birlikte düşünülmelidir.
- Gerçek örnek: 188 adet.

### Atık Kg

- Bu kolon neyi gösterir: O vardiyada oluşan fire/atık miktarıdır.
- Nasıl hesaplanır: Atık kayıtları kilogram olarak toplanır.
- Nasıl yorumlanır: Günlük tabloda bilgi amaçlı görünür; aylık net primde atık etkisi ayrıca hesaba girer.
- Gerçek örnek: 2,50 kg.

### Kazan. / Kayb. Işıl Para

- Bu kolon neyi gösterir: Vardiya sonunda kaç adet ışıl para kazandığınızı veya kaybettiğinizi gösterir.
- Nasıl hesaplanır: Prim çıktıysa pozitif adet yazılır. Prim çıkmadıysa kaybedilen TL, birim fiyata bölünür ve eksi adet olarak gösterilir.
- Nasıl yorumlanır: Artı değer vardiya primi oluştuğunu, eksi değer ise vardiyanın kayıpla kapandığını anlatır.
- Gerçek örnek: Prim çıkan örnek: %89,86 gerçekleşme ile +89,86 ışıl para. Prim çıkmayan örnek: 43,84 TL / 2,7486 = -15,95 ışıl para.

### Kazan. / Kayb. Prim TL

- Bu kolon neyi gösterir: Vardiyanın size TL olarak artısını veya eksisini gösterir.
- Nasıl hesaplanır: Prim çıktıysa Işıl Para x Birim Fiyat. Örnek: 89,8563 x 2,7486 = 246,98 TL. Prim çıkmadıysa kaybedilen tutar eksi yazar.
- Nasıl yorumlanır: İşçinin en hızlı okuyacağı günlük sonuç kolonudur. O vardiya size kaç TL yazdığını burada görürsünüz.
- Gerçek örnek: Prim çıkan örnek: +246,98 TL. Prim çıkmayan örnek: -43,84 TL.

## 5. Aylık Özeti İki Gerçek Örnekle Okuma

| Durum | Ay | Aylık Performans | Capa | Ham Prim TL | Kayıp TL | Net TL |
| --- | --- | --- | --- | --- | --- | --- |
| Pozitif ay | 2026-03 | %99,71 | %80,84 | 3.357,43 | 89,34 | 3.240,78 |
| Negatif ay | 2026-03 | %67,05 | %80,84 | 0,00 | 434,07 | -434,07 |

Pozitif ayda ham prim 3.357,43 TL'den başlayıp net 3.240,78 TL'ye inmiştir.
Negatif ayda ise ham prim 0,00 TL olduğu için ay sonu sonucu doğrudan -434,07 TL olmuştur.

## 6. Aylık Özet Kolonları

### Personelin Çalıştığı Gün

- Bu kolon neyi gösterir: Ay içinde fiilen geldiğiniz gün sayısıdır.
- Nasıl hesaplanır: Aynı ay içindeki benzersiz çalışılan günler sayılır.
- Nasıl yorumlanır: Devam durumunu anlamak için önemlidir; aylık düzeltmelerde dolaylı etkisi vardır.
- Gerçek örnek: Pozitif ay örneği: 12 gün.

### Fabrikanın Çalıştığı Gün

- Bu kolon neyi gösterir: Ayın tamamında fabrikada üretim yapılan gün sayısıdır.
- Nasıl hesaplanır: Aylık üretim takviminden gelir.
- Nasıl yorumlanır: Sizin çalıştığınız gün ile birlikte okunursa devam oranı daha net anlaşılır.
- Gerçek örnek: Pozitif ay örneği: 12 gün.

### Toplam Vardiya

- Bu kolon neyi gösterir: Ay boyunca kaç vardiya kaydınız olduğunu gösterir.
- Nasıl hesaplanır: Ay içindeki günlük satırlar toplanır.
- Nasıl yorumlanır: Aynı gün iki vardiya varsa sayı buna göre artar.
- Gerçek örnek: Pozitif ay örneği: 13 vardiya.

### Prim Hak Edilen Vardiya

- Bu kolon neyi gösterir: Aylık toplamda kaç vardiyada prim çıktığını gösterir.
- Nasıl hesaplanır: Günlük satırlarda prim hak edilen vardiyalar sayılır.
- Nasıl yorumlanır: Aylık sonucu anlamak için çok önemlidir. Sıfıra yakınsa ay sonu net primin düşmesi normaldir.
- Gerçek örnek: Pozitif ay örneği: 12 vardiya. Negatif ay örneği: 0 vardiya.

### Personel Aylık Performansı

- Bu kolon neyi gösterir: Ay boyunca bütün günlerin toplu performans yüzdesidir.
- Nasıl hesaplanır: Toplam Gerçek Skor / Toplam Referans Skor x 100 olarak hesaplanır.
- Nasıl yorumlanır: Aylık primin temel anahtarıdır. Capa sınırının üstüne çıkarsa ay artıya dönebilir.
- Gerçek örnek: Pozitif ay: %99,71. Negatif ay: %67,05.

### Prim Hak Etme Sınırı

- Bu kolon neyi gösterir: Ayı primli kapatmak için geçmeniz gereken aylık sınırdır.
- Nasıl hesaplanır: Sistem tarafından performans geçmişine göre üretilir.
- Nasıl yorumlanır: Aylık performans bu değerin altında kalıyorsa ay sonu net prim düşebilir veya eksi olabilir.
- Gerçek örnek: Bu örnek ayda sınır %80,84.

### Kritik Eşik

- Bu kolon neyi gösterir: Karnede uyarı ve risk okumak için kullanılan yardımcı eştir.
- Nasıl hesaplanır: Formül: Prim Hak Etme Sınırı - 10 = %80,84 - 10 = %70,84.
- Nasıl yorumlanır: Bu alan net primi doğrudan hesaplamaz; performansın riskli bölgeye girip girmediğini görmeye yarar.
- Gerçek örnek: Örneğin performans kritik eşiğin altına düşerse karnede uyarı hissi artar.

### Toplam Metraj

- Bu kolon neyi gösterir: Ay boyunca size yazılan toplam metre bilgisidir.
- Nasıl hesaplanır: Aydaki bütün günlük metrajlar toplanır.
- Nasıl yorumlanır: Yoğunluğu gösterir; ama tek başına primin yüksek olduğunu kanıtlamaz.
- Gerçek örnek: Pozitif ay örneği: 377.559,90 metre.

### Kazanılan Işıl Para

- Bu kolon neyi gösterir: Ay boyunca primli vardiyalardan gelen toplam ışıl para adedidir.
- Nasıl hesaplanır: Prim kazandıran vardiyalardaki pozitif adetler toplanır.
- Nasıl yorumlanır: Bu değer ne kadar yüksekse ham prim potansiyeli de genelde o kadar artar.
- Gerçek örnek: Pozitif ay örneği: 1.221,51 adet. Negatif ay örneği: 0,00 adet.

### Işıl Para Birim Fiyatı

- Bu kolon neyi gösterir: Bir adet ışıl paranın o ay kaç TL ettiğini gösterir.
- Nasıl hesaplanır: Sistem tarafından aylık performans kurallarından türetilir.
- Nasıl yorumlanır: Aynı ay içindeki günlük artı/eksi hesapların TL karşılığında bu değer kullanılır.
- Gerçek örnek: Bu örnek ayda 1 ışıl para = 2,7486 TL.

### Saat Devam Oranı

- Bu kolon neyi gösterir: Ay boyunca çalışılan saatin beklenen saate oranıdır.
- Nasıl hesaplanır: Toplam çalışma süresi, o ay çalışılması gereken saate bölünür.
- Nasıl yorumlanır: Bu oran düşükse, ham prim saat tarafından aşağı çekilir.
- Gerçek örnek: Pozitif ay: %89,62. Negatif ay: %81,94.

### Saat Bazlı Düzeltilmiş Prim TL

- Bu kolon neyi gösterir: Ham primin saat devamına göre düzeltilmiş hâlidir.
- Nasıl hesaplanır: Formül: Toplam Kazanılan Prim TL x Saat Devam Oranı = 3.357,43 x 0,89617 = 3.008,83 TL.
- Nasıl yorumlanır: Ham prim burada ilk kez kırpılabilir. Tam devam yoksa sonuç düşer.
- Gerçek örnek: Pozitif ay örneği: 3.008,83 TL.

### Gün Devam Oranı

- Bu kolon neyi gösterir: Çalışılan günün, fabrikanın çalıştığı gün sayısına oranıdır.
- Nasıl hesaplanır: Formül: 12 / 12 = 1,0000.
- Nasıl yorumlanır: Bu oran 1'e ne kadar yakınsa gün bazında kesinti o kadar az olur.
- Gerçek örnek: Pozitif ayda oran %100,00. Negatif ayda oran %100,00.

### Gün Bazlı Düzeltilmiş Prim TL

- Bu kolon neyi gösterir: Ham primin gün devam oranına göre düzeltilmiş hâlidir.
- Nasıl hesaplanır: Formül: Toplam Kazanılan Prim TL x Gün Devam Oranı = 3.357,43 x 1,0000 = 3.357,43 TL.
- Nasıl yorumlanır: Ay içinde eksik gün varsa ham prim burada aşağı iner.
- Gerçek örnek: Negatif ayda ham prim zaten 0,00 TL olduğu için sonuç da 0,00 TL olur.

### Atık Verimlilik Oranı

- Bu kolon neyi gösterir: Atığın primi ne kadar kırptığını gösteren katsayıdır.
- Nasıl hesaplanır: Oran 1'e ne kadar yakınsa atık etkisi o kadar azdır.
- Nasıl yorumlanır: Bu değer düştükçe prim aşağı çekilir.
- Gerçek örnek: Pozitif ay örneği: %99,19.

### Atık Düzeltmeli Prim TL

- Bu kolon neyi gösterir: Gün bazlı düzeltilmiş primin atık etkisi uygulandıktan sonraki hâlidir.
- Nasıl hesaplanır: Formül: 3.357,43 x 0,991866 = 3.330,12 TL.
- Nasıl yorumlanır: Ay sonu net primi hesaplarken kullanılan son artı değer budur.
- Gerçek örnek: Pozitif ayda 3.357,43 TL, atık etkisiyle 3.330,12 TL'ye iner.

### Kaybedilen Işıl Para

- Bu kolon neyi gösterir: Ay boyunca performans altı kalan vardiyalardan gelen toplam kayıp adedidir.
- Nasıl hesaplanır: Prim çıkmayan günlerde oluşan kayıplar ay sonunda toplanır.
- Nasıl yorumlanır: Bu alan yükseldikçe aylık net prim aşağı çekilir.
- Gerçek örnek: Pozitif ayda bile 32,50 adet kayıp olabilir. Negatif ayda bu değer 157,93 adede çıkmış.

### Kaybedilen TL

- Bu kolon neyi gösterir: Kaybedilen ışıl paranın TL karşılığıdır.
- Nasıl hesaplanır: Kaybedilen ışıl para, birim fiyatla TL'ye çevrilir.
- Nasıl yorumlanır: Net prim hesabında doğrudan düşülen kalem budur.
- Gerçek örnek: Pozitif ayda kayıp 89,34 TL. Negatif ayda kayıp 434,07 TL.

### Net Prim TL

- Bu kolon neyi gösterir: Ay sonunda cebinize artı ya da eksi olarak yansıyan son tutardır.
- Nasıl hesaplanır: Formül: Atık Düzeltmeli Prim TL - Kaybedilen TL. Pozitif ay: 3.330,12 - 89,34 = 3.240,78 TL. Negatif ay: 0,00 - 434,07 = -434,07 TL.
- Nasıl yorumlanır: Aylık karneyi okurken en son bakılacak alan budur.
- Gerçek örnek: Pozitif ay sonucu: 3.240,78 TL. Negatif ay sonucu: -434,07 TL.

## 7. Tam Hesap Örneği - Prim Çıkan Gün ve Ay

1. Günlük gerçek puan: 2.852,75
2. Günlük referans puan: 3.174,79
3. Günlük gerçekleşme: 2.852,75 / 3.174,79 x 100 = %89,86
4. Prim sınırı: %80,84
5. Vardiya sonucu: %89,86 sınırı geçtiği için +246,98 TL
6. Aylık ham prim: 3.357,43 TL
7. Gün devam etkisi: x 1,0000 -> 3.357,43 TL
8. Atık etkisi: x 0,991866 -> 3.330,12 TL
9. Kaybedilen TL düşülür: 3.330,12 - 89,34 = 3.240,78 TL

## 8. Tam Hesap Örneği - Prim Çıkmayan Gün ve Negatif Ay

1. Günlük gerçekleşme: %64,89
2. Prim sınırı: %80,84
3. Sınır geçilemediği için vardiya sonucu -43,84 TL olur.
4. Aylık ham prim 0,00 TL olduğu için gün ve atık düzeltmeleri de 0,00 TL seviyesinde kalır.
5. Ay sonu kayıp 434,07 TL olduğu için net sonuç -434,07 TL olur.

## 9. Sık Sorulan Sorular

- Aynı devir neden her zaman iyi sayılmıyor: Çünkü ürün değişince hedef referans da değişiyor.
- Süre verimliliği yüksek ama prim neden yok: Çünkü primi belirleyen asıl alan Töç gerçekleşme yüzdesidir.
- Günlükte artı gözüktü ama aylık net neden düştü: Çünkü ay sonunda devam oranı, atık etkisi ve kaybedilen TL birlikte uygulanır.
- Net prim neden eksi olabilir: Ay boyunca ham prim oluşmaz veya düşük kalırsa, kaybedilen TL net sonucu eksiye düşürebilir.
