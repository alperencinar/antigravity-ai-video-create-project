# 🎞️ Örnek Proje Şablonu (`sample-creator-reel`)

Bu klasör, yeni bir Reels projesi oluşturduğunda `projects/<proje-adin>/` içinde yer alması gereken temiz yapılandırmayı gösterir:

1. Bu klasörü `projects/ilk-videom/` altına kopyala:
   ```bash
   cp -r examples/sample-creator-reel projects/ilk-videom
   ```
2. Kendi stüdyo/oda referans fotoğrafını `projects/ilk-videom/scene_reference.jpg` olarak ekle.
3. Prompt manifestini oluştur:
   ```bash
   python3 skills/video-create-orchestrator/scripts/orchestrate.py plan \
     --product-name "KendiMarkan" \
     --product-type creator \
     --value-prop "Kendi değer önerin" \
     --parts 4 \
     --scene-ref "@SAHNE_REFERANS.png" \
     --voice-clone "@Me" \
     --flow-ingredient "Me" \
     --dir projects/ilk-videom
   ```
4. Google Flow üzerinden üretilen `part1.mp4 .. part4.mp4` kliplerini her parça sonrası `verify-part` ile doğrulayıp `orchestrate.py run --dir projects/ilk-videom` ile kurguyu tamamla!
