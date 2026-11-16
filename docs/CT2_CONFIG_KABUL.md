# MarianMT -> CTranslate2 model dosyası ayrımı / kabul sözleşmesi

**Eski kritik hata**: `ct2-transformers-converter --copy_files config.json`
komutu, dönüştürücünün kendi `config.json` dosyasını orijinal Hugging Face
`config.json` ile değiştirebilir. Bu durumda `model.bin` dosyası olsa bile
CTranslate2 modeli yüklenmeyebilir.

## v0.7 onarımı

1. Resmî HF kaynak klasöründe `config.json` (`model_type=marian`) doğrulanır.
2. Dönüştürme `--copy_files` listesine `config.json` **eklenmez**.
3. Native dönüştürülmüş `config.json` korunur. Orijinal HF config ayrı
   `source_config.json` adıyla kopyalanır.
4. `MarianTokenizer.from_pretrained(...,local_files_only=True)` ile kaynak
   SentencePiece/Vocab dosyaları internet olmadan okunur.
5. Açılış tanılaması her iki config dosyasını ayırarak doğrular.
6. Gerçek model ağırlıkları indirildiğinde en az iki EN→TR cümleye nöral
   çıkarım yapılmadan yeni model etkinleştirilmez. Bir önceki model korunur.

## Gerçeklik sınırı

`windows/tests/test_ct2_config_collision_v07.py` sahte converter kullanır.
`windows/tests/test_semantic_model_smoke_v07.py` sahte translator kullanır.
Bu testler **gerçek model çıktılarını** doğrulamaz. `windows/diagnose.py
--prove` model yüklü Windows bilgisayarında gerçek yerel çıkarım denemesi
içindir.
