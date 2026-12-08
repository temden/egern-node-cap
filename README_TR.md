# Egern – policy başına 60 node otomatik sınırı

Bu paket, doğrudan abonelik kullanan her policy kaynağını indirir, mevcut ülke/isim filtresini uygular ve ilk 60 eşleşen node'u ayrı dosyaya yazar. GitHub Actions bunu 6 saatte bir tekrarlar.

## Kurulum
1. GitHub hesabında `egern-node-cap` adında **Public** bir repository oluştur.
2. ZIP içindeki tüm dosyaları repository ana dizinine yükle. `.github/workflows/update.yml` yolunu koru.
3. GitHub → **Actions** bölümünde `Update Egern subscriptions (60 nodes per policy)` workflow'unu açıp **Run workflow** çalıştır.
4. İlk çalışma başarılı olunca `generated/` klasöründe policy başına dosyalar ve `REPORT.txt` oluşur.
5. Egern'e bu paketteki `Egern_Config_Hiz_Guvenilirlik_Optimize.yaml` dosyasını aktar. Abonelik URL'leri `temden/egern-node-cap` deposuna göre ayarlanmıştır.

## Sınırın kapsamı
- 13 doğrudan abonelik policy'si ayrı ayrı en fazla 60 node üretir.
- `IptvMixEurope`, `AI`, `Local`, `GitHub`, `Microsoft`, `Spark` gibi başka policy'leri referans alan gruplar yeni abonelik kaynağı değildir; bunlar kaynak policy'lerin üstünde seçim/yönlendirme yapar.
- Kaynakta 60'tan az uygun node varsa bulunanların tamamı kalır.
- Kaynak indirme/ayrıştırma hatasında workflow başarısız olur; boş listeyi başarılı diye yayımlamaz.
- Önceki `OpenRayUSA` 1–50 numara filtresi kaldırıldı; gerçek sınır ilk 60 uygun node üzerinden uygulanır.

## Otomatik yenileme
Workflow her 6 saatte bir çalışır. Actions ekranından elle de çalıştırılabilir.

## Gizlilik
Public repository içindeki `generated/` dosyaları herkese açık olur. Proxy bağlantı bilgileri de herkesçe görülebilir. Kaynaklar zaten public olsa bile bunu bilerek kullan.
