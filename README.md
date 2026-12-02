# DLTB Aura

Small, open-source single-player tools for **Dying Light: The Beast** (Steam, Windows).
Plain Python scripts — no `.exe`, no network access, nothing hidden.

> **Türkçe açıklama aşağıda.**

## Tools

| File | What it does |
|---|---|
| `dltb_aura.py` | While the game runs: **F7** burn + one-hit kill nearby enemies, **F8** freeze & kill nearby enemies, **F9** pick up items with a weapon in hand, **F10** undo everything and exit. Patches a few bytes in game memory and restores them on exit. Writes nothing to disk. |
| `dltb_loot_ikon.py` | Run with the game **closed**. Builds a local mod pak from *your own* game files: longer survivor-sense range for loot and enemies, longer icon duration, bigger gold loot dot. Works in Restored Land too. `kaldir` removes it. |

## Requirements
- Windows 10/11, Steam version of the game
- 64-bit Python 3 from python.org (no extra packages)

## Usage
1. Install Python (tick **"Add Python to PATH"**).
2. Download this repo (**Code → Download ZIP**) and extract it anywhere.
3. Aura: start the game, then double-click **`Aura_Baslat.bat`** (asks for admin rights — needed to edit game memory).
4. Loot mod: close the game, double-click **`Loot_Mod_Kur.bat`**. Remove with **`Loot_Mod_Kaldir.bat`**. Re-run after game updates.

If a feature prints `bulunamadi` (not found), the game was updated and that feature stays off — the game is not touched.

## ⚠️ Read before use
- **Single-player only.** Do not use in co-op.
- Back up your saves first (`Steam\userdata\<id>\3008130\remote\out\save`).
- Mods may break Restored Land / One Life runs if the game crashes — back up.
- Use at your own risk. Not affiliated with Techland. See `CREDITS.md`.

---

## Türkçe

**Dying Light: The Beast** için küçük, açık kaynak, **tek kişilik** araçlar. Sadece Python dosyası; `.exe` yok, internete bağlanmaz.

### Araçlar
- **`dltb_aura.py`** (oyun açıkken): **F7** yakarak + tek vuruşta öldür, **F8** yakındakileri dondur + öldür, **F9** elinde silahla eşya al, **F10** her şeyi geri al ve çık. Kapatınca oyunun belleğini eski haline getirir, diske hiçbir şey yazmaz.
- **`dltb_loot_ikon.py`** (oyun kapalıyken): Senin kendi oyun dosyalarından mod üretir. Eşya/zombi algılama menzilini ve ikon süresini artırır, eşya noktasını büyütüp altın rengi yapar. Restored Land'de de çalışır.

### Kurulum
1. python.org'dan 64-bit Python kur, **"Add Python to PATH"** kutusunu işaretle.
2. Repoyu indir (**Code → Download ZIP**), bir klasöre çıkar.
3. Aura: oyunu aç, **`Aura_Baslat.bat`** dosyasına çift tıkla (yönetici izni ister).
4. Loot modu: oyunu kapat, **`Loot_Mod_Kur.bat`** çalıştır. Kaldırmak için **`Loot_Mod_Kaldir.bat`**. Oyun güncellenince tekrar çalıştır.

### Uyarılar
- **Sadece tek kişilik oyunda kullan**, co-op'ta kullanma.
- Kullanmadan önce kayıtlarını yedekle.
- Kullanım riski sana aittir. Techland ile bağlantısı yoktur.
