<div align="center">
  <img src="logo.png" alt="Prism Crew V-Slice Studio Logo" width="140" />
  <h1>PRISM CREW // FNF V-Slice Chart & Audio Studio</h1>
  <p><strong>Friday Night Funkin' V-Slice (0.8.6+) mod geliştiricileri için tasarlanmış hepsi-bir-arada Chart Ayırıcı, Akıllı Vokal Parçalayıcı ve Görselleştirici Stüdyosu.</strong></p>

  <p>
    <img src="https://shields.io" alt="Python" />
    <img src="https://shields.io" alt="V-Slice 0.8.6" />
    <img src="https://shields.io" alt="Prism Crew" />
    <img src="https://shields.io" alt="Windows" />
  </p>
</div>

---

## ✨ Öne Çıkan Özellikler

* **🎯 5 Farklı Chart Dönüştürme Modu:**
  * **İki Ayrı Dosya (`Player + Opponent`):** Tek chart dosyasından ayrı ayrı `_player.json` ve `_opponent.json` çıktıları üretir.
  * **Sadece Player (`0-3`) / Sadece Opponent (`4-7`):** İstenen tarafın notalarını izole eder.
  * **Play as Opponent:** Rakip notalarını sağ şeride (`0-3`) taşıyarak rakip olarak oynamanızı sağlar.
  * **Tarafları Değiştir (Swap Sides):** Boyfriend ve Opponent şeritlerini eksiksiz yer değiştirir.
* **🎙️ Akıllı Vokal Ayırıcı (`Voices.ogg` -> `Voices-bf.ogg` & `Voices-opponent.ogg`):**
  * Tek parça `Voices.ogg` dosyasını charttaki nota zamanlamalarına göre otomatik böler.
  * **Çakışma Önleyici (Smart Boundary):** Ardışık sıralarda iki tarafın seslerinin birbirine taşmasını önlemek için orta noktadan temiz kesim yapar.
* **🎹 Canlı Chart Sahnesi & Kristal Sprite Motoru:**
  * Özel **Prism Crew** kristal ok ve uzun nota kuyruğu (hold trail) kaplamaları.
  * `*-metadata.json` dosyasından otomatik **BPM** algılama ve **Ölçü (Measure) Izgarası**.
  * **Dahili Hitsound Motoru:** Harici ses dosyasına ihtiyaç duymadan senkron kontrolü için tıklama sesi.
  * **Çok Kanallı Ses Mikseri:** `Inst`, `Voices`, `BF` ve `Opp` kanallarını ayrı ayrı açıp kapatma (Mute/Solo) ve sahneye tıklayarak anında sarma (Seek).
* **🎨 10 Özel Stüdyo Teması:** `Prism Crew (Signature)` başta olmak üzere 10 farklı koyu/açık tema paleti ve gömülü `VCR OSD Mono` yazı tipi.

---

## 🚀 Kurulum ve Çalıştırma

### 1. Hazır `.exe` İle Çalıştırma (Önerilen)
1. Sağ taraftaki **[Releases](../../releases)** bölümünden en güncel **`VSliceStudio.exe`** dosyasını indirin.
2. Herhangi bir Python veya kütüphane kurulumuna gerek kalmadan doğrudan çalıştırın.
*(Not: Vokal ayırma ve şarkı sarma özellikleri için sisteminizde **FFmpeg** kurulu olmalıdır: `winget install Gyan.FFmpeg`)*

### 2. Kaynak Koddan Çalıştırma
```bash
# 1. Depoyu klonlayın
git clone https://github.com
cd VSlice-Studio

# 2. Gerekli paketleri kurun (veya kurulum.bat dosyasını çalıştırın)
pip install pygame-ce pydub audioop-lts

# 3. Uygulamayı başlatın (veya r.bat dosyasına çift tıklayın)
python main.py
```

---

## 📦 Tek Tıkla `.exe` Derleme

Projeyi kendi bilgisayarınızda tek dosya `.exe` haline getirmek için ana dizindeki **`e.bat`** dosyasına çift tıklamanız yeterlidir. PyInstaller tüm modülleri, `VCR OSD.ttf` fontunu, `icon.ico` simgesini ve kristal nota sprite'larını tek bir **`VSliceStudio.exe`** içine paketler.

---

## 📁 Proje Yapısı

```text
VSlice Studio/
├── core/                  # Chart işleyici, ses oynatıcı, vokal ayırıcı, hitsound ve sprite motoru
├── themes/                # Prism Crew ve diğer 9 özel renk teması
├── ui/                    # Ana pencere ve dinamik chart görselleştirici arayüzü
├── main.py                # Uygulama giriş noktası
├── r.bat                  # Hızlı başlatıcı
├── e.bat                  # Tek tıkla PyInstaller .exe derleyici
├── kurulum.bat            # Bağımlılık yükleyici
├── VCR OSD.ttf            # Özel piksel stüdyo fontu
└── icon.ico               # Çok katmanlı uygulama ikonu
```

---

<div align="center">
  <sub><strong>Prism Crew</strong> tarafından Friday Night Funkin' mod topluluğu için geliştirilmiştir.</sub>
</div>
