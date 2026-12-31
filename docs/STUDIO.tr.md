# Studio stili, adım adım

[English](STUDIO.md)

Sakin, sıcak bir zemin; siyah ve sıkı bir başlık; yumuşak ışıklı bir telefon ve çevresinde ekrandaki önemli şeyi
büyüten **birkaç iri parça**. İlk sayfa koyu zeminde altın başlıklıdır ve uygulamanın yaptığı her şeyi gösterir.

![Sekiz studio sayfası](images/studio.jpg)

Yukarıdaki uygulama uydurmadır ("Demo Plants"); bütün resimleri [`examples/make_plants.py`](../examples/make_plants.py) çizer.

## Beş dakikada başla

```bash
python3 kit.py init ../uygulamam/store-media --style studio   # media.json, texts/en.json, yer tutucu resimler
# 1. ekran görüntülerini raw/iphone69/en/01.png … 07.png olarak koy (1. sayfa istemez)
# 2. art/ içindeki resimleri ve texts/en.json içindeki yazıları değiştir
python3 kit.py check ../uygulamam/store-media                 # eksik yazıyı, resmi ve ekranı tek tek söyler
python3 kit.py shots ../uygulamam/store-media --locale en && python3 kit.py sheet ../uygulamam/store-media --locale en
```

Gerekmeyen sayfayı sil; 5 ile 8 sayfa arası iyidir. Tek renk (`theme.studio_accent`) değişince set senin olur.

## Parçaları

![Üç sayfanın numaralı parçaları](images/studio-anatomy.jpg)

1 başlık · 2 bildirim: uygulamanın kendi hatırlatma cümlesi · 3 kenarda iri çizimler, biri telefonun arkasında · 4 gerçek ekran,
bütün ve okunur · 5 beyaz kutu: vaat · 6 renkli kutu: inanmak için sebep · 7 cam kutu: ekrandaki bir etiketin büyüğü ·
8 cam ölçek: değer, aralık, iki kanıt · 9 yan yüzü olan telefon · 10 üstten sarkan telefon: ritim değişir · 11 sonuç kartları

Neden işe yarıyor: mağazada görsel küçücüktür, insan **başlığı, bir büyük sayıyı, bir büyük nesneyi** okur. Uygulamanın
ekranı dürüsttür ama orada okunmaz. Bu yüzden her sayfa ekrandan bir iki şeyi *dışarı* alıp yanında büyütür.

## Hangi hikâyeye hangi sayfa

| Sayfa | `template` | Ne için | Parçalar |
| --- | --- | --- | --- |
| Kapak | `hero` | 1. sayfa: vaat ve uygulamanın tek işten ibaret olmadığı | senin resmin, 3 `scores`, 4 kutulu `strip` |
| Açılı telefon | `angled` | tek bir sonucu anlatmak | 2 `glass` |
| Etkinlik | `phone` + `boxes` | kullanıcının yaptığı şey (ders, hareket, adım) | 3 `card`, 2 `boxes` |
| İlerleme | `phone` | önce ve sonra, zaman çizgisi | 3 koyu `note` |
| Hatırlatıcı | `phone` + `boxes` | saati olan her şey | `banner`, 3–4 `art`, 2 `boxes` |
| Sayılar | `phone` | ölçüm, istatistik | 3 `metrics` |
| Rutin | `phone` + `boxes` | liste ya da günlük plan | 3 `card`, 2 `boxes` |
| Plan | `top` | son sayfa: başlayınca ne alacağı | 2 `stats` |

**Sıra.** 1. sayfa alttaki şeritte bütün özellikleri sayar. Sonrasında dönüşümlü git: benzer ekranı gösteren iki sayfa yan
yana gelmesin. Karar vermeden önce hepsine tek sırada bak (`kit.py sheet`).

Parçaların bütün ayarları [İngilizce sayfadaki tabloda](STUDIO.md#the-pieces). `@` ile başlayan yazılar dil dosyasından
gelir; parçalar piksele değil **telefonun kenarına** asılır (`side`, `at`, `overlap`). Bu yüzden tek dosya iPhone, iPad ve
Android'e uyar, sağdan sola dillerde kendiliğinden aynalanır:

![Aynı sayfa üç cihazda](images/studio-devices.jpg)
![Aynı sayfa beş dilde](images/studio-languages.jpg)

## Yaşayarak öğrendiğimiz kurallar

**Görsel**
- Parça telefonun çerçevesini kapatabilir, ekrandaki yazıyı asla. Önce telefonu küçült (`device_width`).
- Gerçekten ekranda olan bir şeyi, aynı sayıyla büyüt. Bir sayfada iki farklı değer sahte durur.
- Örnek kişinin durumu iyi olsun: yüksek ama inandırıcı (85–92, 100 değil). Düşük örnek puan, insanı daha indirmeden
  yargılanmış hissettirir. Bu örnek veridir; uygulamanda "örnek" etiketi varsa kalsın.
- Puanı, başka bir şey hakkında hüküm gibi okunacağı yere koyma.
- Örnekteki doz, fiyat ve sağlık değerleri gerçekçi olsun: insanlar gördüğünü örnek alır.
- Lisansı olmayan insan fotoğrafı ve rakibin çizimi olmaz.

**Yazı**
- Başlık, insanların aradığı kelimelerdir. Çevirmeden önce o ülkede aranıyor mu diye bak.
- İki satır; kelime satır sonunda bölünmez. Dil çok uzun tek kelime istiyorsa başka bir söyleyiş bul.
- Özellik adları uygulamadaki gibi kalsın. Uzun yazıyı kit küçültür, ama kısa yeniden yazılmış cümle hep daha iyi durur.
- Her dili ikinci bir göz okusun; yalnız hatayı değil, istenmeyen anlamı da sorsun.

**Çok dil**
- Her dilin ekranını uygulamadan çek. **Tek** simülatör ve tek betik kullan: aynı simülatörde iki betik çalışırsa, hiç hata
  vermeden yanlış dilin ekranı kaydedilir.
- Ekranın oturmasını bekle: solarak gelen resim, açılış ekranı ve animasyon en sık kusurlardır.
- Sonra bütün çekimlerin yazılı yerlerini tek tabloda yan yana koyup bak. Bir dakika sürer, betiğin bulamadığını bulur.

**Mağaza**
- Görselleri set set değiştir ve sonra mağazayı dosyalarınla karşılaştır. Saymak yetmez.
- Mağazadaki bütün dillere bak: görselsiz kalan `en-GB`, `en-CA` ya da `fr-CA` başka bir dilin görselini gösterir.

## Yükle ve kanıtla

```bash
export FASTLANE_USER=sen@example.com
bundle exec ruby ../store-media-kit/upload/replace_screenshots.rb store-media            # yalnız ne değişeceğini gösterir
bundle exec ruby ../store-media-kit/upload/replace_screenshots.rb store-media --apply    # açık onaydan sonra
bundle exec ruby ../store-media-kit/upload/replace_screenshots.rb store-media --audit    # mağazayı dosyalarla karşılaştırır
```

`media.json` içine `"app": { "app_id": "…" }` yaz (App Store Connect adresindeki numara): mağaza başka bir uygulama
gösterirse betik durur.

## Hazır prompt

```text
store-media-kit'i kullan (AGENTS.md ve docs/STUDIO.md'yi oku), mağaza görsellerimi studio stilinde yap.
Önce uygulamama bak; sayfaları ve sırasını birer satırla öner, başlıklar insanların aradığı kelimelerden iki satır olsun.
Sonra ekranları iyi örnek veriyle çek, İngilizceyi ve benim dilimi tek tabloda göster.
Diğer diller, iPad ve yükleme ancak ben "evet" deyince.
```
