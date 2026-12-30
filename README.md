# Rehber Balonu

Ekranın üstünde duran küçük bir yapay zekâ rehber balonu (Windows, Python 3, ek kütüphane yok).

- Her yerinden sürüklenir, sağ alttaki ◢ ile büyütülür, ▼ ile gizlenir, gizliyken ✕ ile kapanır.
- "Buraya bas" halkası tıklamayı engellemez.
- Ctrl tuşuna tek başına basmak "adımı yaptım" demektir.

## Çalıştırma

    pythonw RehberBalonu.pyw

## Bağlama

Klasör: `%LOCALAPPDATA%\ClaudeYazi`

- `mesaj.txt`: balonda görünecek metin. İlk satır başlık; `@x,y` satırı halkanın yeri (1456 genişlikli ekran görüntüsüne göre); `KAPAT` programı kapatır.
- `soru.txt`: balona yazılanlar buraya satır satır eklenir.