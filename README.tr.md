[English](README.md) | Türkçe

# Türkiye'de asgari ücret artışları ve enflasyon

Her ocak ayında aynı soru konuşulur: yeni asgari ücret fiyatları yukarı iter mi? Verinin ne dediğini merak ettim, sonra sonucu Meksika ile karşılaştırdım.

## Veri

**Türkiye**

- **Asgari ücret:** Çalışma ve Sosyal Güvenlik Bakanlığı'nın yayımladığı aylık brüt asgari ücret, 2009–2026 (`data/minimum_wage.csv`). 2016'ya kadar yılda iki kez, sonra çoğunlukla yılda bir kez değişti; 2022 ve 2023'te temmuzda ara zam yapıldı.
- **Enflasyon:** TCMB'nin EVDS sisteminden aylık TÜFE (2003=100).
- **Döviz kuru:** Aylık ortalama USD/TRY, yine EVDS'den.
- **Fiyat grupları:** Temel mallar (giyim, otomobil, mobilya gibi; gıda ve enerji hariç), hizmetler ve lokanta-kafeler, yine EVDS'den.

Örneklem 2009 sonundan Kasım 2026'ya kadar, toplam 205 ay.

**Meksika**

- **Asgari ücret:** Resmi CONASAMI tablolarından günlük genel asgari ücret, 2008–2026 (`data/mexico_minimum_wage.csv`). Meksika'da 2015 sonuna kadar birkaç ücret bölgesi vardı; Mexico City'yi kapsayan A bölgesini kullandım. 2019'dan beri kuzey sınırında ayrı ve daha yüksek bir asgari ücret var; ülkenin geri kalanı için geçerli olanı kullandım.
- **Enflasyon:** OECD'den aylık TÜFE ve alt grupları.
- **Döviz kuru:** FRED'den aylık ortalama USD/MXN.

## Yöntem

Aylık enflasyonu, bu ayki ve son üç ayın her birindeki asgari ücret değişimine regres ediyorum. Böylece etkinin aylar içinde nasıl biriktiğini görebiliyorum. Fiyatları çok etkileyen iki şeyi de kontrol ediyorum:

- dolar kurundaki değişim (aynı ay ve üç gecikme)
- ay kuklaları, çünkü ocak enflasyonu her yıl zaten yüksek (vergi ve fiyat güncellemeleri)

Ayrıca geçen ayın enflasyonunu da ekleyen bir versiyon çalıştırıyorum. Türkiye için her şeyi 2010–2021 ve 2022–2026 dönemlerinde ayrı ayrı tekrarlıyorum. Standart hatalar Newey-West.

## Türkiye sonuçları

![%10'luk artışın etkisi](results/effect.png)

Bütün yılları birlikte kullanırsan, %10'luk bir asgari ücret artışı yürürlüğe girdiği ay yaklaşık **1.2 puan**, dört ayda toplam yaklaşık **2.9 puan** ek enflasyonla birlikte geliyor.

Ama bunun çoğu zamanlamadan kaynaklanıyor. En büyük üç artış (%40–55) 2022–2024'te, enflasyonun zaten başka sebeplerle çok yüksek olduğu yıllarda yapıldı. Her döneme ayrı bakınca etki **0.1 ile 0.6 puan** arasına iniyor ve istatistiksel olarak sıfırdan ayırt edilemiyor.

![Ocak artışları ve ocak enflasyonu](results/january.png)

Ocak grafiği bunu açıkça gösteriyor. 2022 öncesinde %29'luk artış (2016) ile %4'lük artış (2013) neredeyse aynı ocak enflasyonuyla geldi (%1.8 ve %1.6). Büyük sıçrama grupların içinde değil, iki grup arasında.

### Hangi fiyatlar tepki veriyor?

Asgari ücret fiyatları işçilik maliyeti üzerinden artırıyorsa, etkinin işçiliğin maliyette büyük pay tuttuğu lokanta ve hizmetlerde daha büyük, giyim ya da otomobil gibi mallarda küçük olması gerekir. Bu yüzden aynı modeli üç fiyat grubunda çalıştırdım.

![Fiyat gruplarına göre etki](results/sectors.png)

Her dönemde lokantalar ve hizmetler temel mallardan daha fazla tepki veriyor. 2022–2026 içinde %10'luk artıştan sonraki dört ayda lokanta fiyatları temel mallardan yaklaşık **2 puan daha fazla** artıyor ve bu fark istatistiksel olarak anlamlı. 2022 öncesinde fark aynı yönde ama bir şey söylemek için fazla gürültülü.

## Meksika ile kontrol

Türkiye'deki sorun, büyük artışlarla yüksek enflasyonun aynı zamana denk gelmesi. Meksika burada iyi bir karşılaştırma. Asgari ücret 2016'ya kadar yılda yaklaşık %4, 2017'de yaklaşık %10, 2019'dan beri de her yıl %12–22 arttı; enflasyon ise tek hanede kaldı. Büyük artışlar fiyatları gerçekten çok itseydi, Meksika'da bunu görmemiz gerekirdi.

![Meksika: ocak artışları ve ocak enflasyonu](results/mexico_january.png)

Pek görmüyoruz. Ocak 2019'da asgari ücret %16 arttı, fiyatlar %0.1 arttı. Ocak 2017 öne çıkıyor ama o ay akaryakıt fiyatlarına da sert zam yapılmıştı.

![Türkiye ve Meksika karşılaştırması](results/compare.png)

Aynı model Meksika'da %10'luk artış için dört ayda yaklaşık **0.4 puan** veriyor ve bu sıfırdan istatistiksel olarak ayırt edilemiyor. 2017'yi çıkarınca ya da geçen ayın enflasyonunu ekleyince de değişmiyor. Bu, Türkiye'de dönem içinde bulduğuma yakın, bütün yılları birlikte kullanınca çıkan 2.9 puandan ise çok uzak.

Fiyat grupları testini Meksika için düzgün tekrarlayamadım. OECD sadece toplam mal endeksini veriyor ve içinde gıda ile akaryakıt var, bu yüzden karşılaştırma bulanıklaşıyor. Rakamlar yine de `results/mexico.txt` dosyasında.

## Sonuç

İki ülkeden çıkardığım en iyi tahmin şu: %10'luk bir asgari ücret artışı sonraki birkaç ayda fiyatlara birkaç onda bir puan ekliyor, lokanta gibi işçiliği yoğun fiyatlarda daha fazla. Genel enflasyon tahminlerinin hiçbiri tek başına istatistiksel olarak anlamlı değil, ama hepsi aynı yere çıkıyor. Sadece Türkiye verisinden çıkan çok daha büyük rakam, artışların kendisinden değil, ne zaman yapıldıklarından geliyor.

## Sınırlılıklar

- Türkiye'de yaklaşık 25, Meksika'da 18 artış var; öğrenilecek fazla bir şey yok.
- Her artışın büyüklüğü geçmiş ve beklenen enflasyona bakılarak belirleniyor, yani neden-sonuç iki yönlü işliyor.
- 2022–2026'da Türkiye'de sadece yedi artış var; bir yıllık yeni veriyle bu rakamlar çok değişebilir.
- Türkiye'de hizmetlerin içinde 2022–2024'te yasal tavanı olan kira da var; bu yüzden lokantalar daha temiz bir karşılaştırma.
- Meksika tek bir karşılaştırma. Kolombiya ya da Macaristan gibi ülkeler eklemek sonucu güçlendirir.
- Değişimler log puan cinsinden; küçük artışlarda yüzdeye yakın, büyük artışlarda değil.

## Nasıl çalıştırılır

```
pip install -r requirements.txt
python fetch_data.py     # Türkiye, ücretsiz bir EVDS API anahtarı gerekiyor (.env, bkz. .env.example)
python fetch_mexico.py   # Meksika, anahtar gerekmiyor
python analysis.py
python mexico.py
```

Veri dosyaları zaten `data/` klasöründe, iki indirme adımını atlayabilirsin. Tüm tablolar `results/regression.txt`, `results/sectors.txt` ve `results/mexico.txt` dosyalarında.
