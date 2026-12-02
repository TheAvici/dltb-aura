# -*- coding: utf-8 -*-
"""
DLTB Loot Ikon - Dying Light: The Beast icin "esyalari daha uzaktan ve daha uzun goster" modu.

Ne yapar:
  Oyunun KENDI data0.pak / data1.pak dosyasindan guncel player_variables.scr ve
  perma_world_player_variables.scr (Restored Land) dosyalarini okur, sadece asagidaki AYARLAR'i
  degistirir ve sonucu ayri bir mod pak'i olarak (data2..data7.pak) kaydeder.
  Orijinal oyun dosyalarina DOKUNMAZ. Kaldirmak icin:  python dltb_loot_ikon.py kaldir

Kullanim (oyun KAPALIYKEN):
  python dltb_loot_ikon.py               -> modu kur / guncelle
  python dltb_loot_ikon.py kaldir        -> modu sil
  python dltb_loot_ikon.py listele       -> ikon/icgudu ile ilgili tum ayarlari ekrana yazar
  python dltb_loot_ikon.py "D:\\Oyunlar\\Dying Light The Beast"   -> oyun klasorunu elle ver

ONEMLI: Oyun guncellenince bu araci tekrar calistir (yeni dosyalardan yeniden uretir).
"""
import os, re, sys, zipfile

# Yeni degerler (orijinaller: normal oyun loot menzili 8, sure 10 | Restored Land menzil 4, sure 4)
AYARLAR = {
    "SurvivorSenseRange_IconType_Loot": 24.0,    # esyalari kac metreden gostersin
    "SurvivorSenseIconDuration": 20.0,           # ikonlar kac saniye ekranda kalsin
    "SurvivorSenseObjectHeightInterior": 8.0,    # bina icinde ust/alt kattaki esyalari da gostersin (orijinal 4)
    # Zombileri gosterme (icgudu dalgasi)
    "SurvivorSenseAIRange": 120.0,               # aktif zombileri kac metreden gostersin (orijinal 60)
    "SurvivorSenseRestingAIRange": 60.0,         # uyuyan/yatan zombileri kac metreden gostersin (orijinal 10)
    "SurvivorSenseAIDuration": 15.0,             # zombiler kac saniye isikli kalsin (orijinal 5)
    "SurvivorSenseRange": 120.0,                 # icgudu dalgasinin gorsel menzili (orijinal 60)
}

# Esya ustundeki beyaz nokta (gui/hud_pc/ghost_trigger_pc.gui)
NOKTA_OLCEK = 1.6           # orijinal 0.7 -> nokta ~2.3 kat buyuk olur
NOKTA_RENK_BAKINCA = "FFD400FF"   # ustune bakinca (orijinal FFFFFFAC beyaz). RRGGBBAA: FFD400 altin, FF = tam opak
NOKTA_RENK_NORMAL = "FFB000E0"    # normal hali (orijinal 838383AC gri)
GUI_DOSYA = "gui/hud_pc/ghost_trigger_pc.gui"

MARKER = "dltb_loot_ikon_mod.txt"           # bizim pak'imizi tanimak icin icine konan not
GAME_DIR_NAME = "Dying Light The Beast"
TARGET_RE = re.compile(r"^scripts/player/(?:perma_world/)?[^/]*player_variables[^/]*\.scr$", re.I)  # perma_world/ (Restored Land) dahil


def steam_libraries():
    roots = [r"C:\Program Files (x86)\Steam", r"C:\Program Files\Steam"]
    libs = []
    for root in roots:
        libs.append(root)
        vdf = os.path.join(root, "steamapps", "libraryfolders.vdf")
        if os.path.isfile(vdf):
            txt = open(vdf, encoding="utf-8", errors="ignore").read()
            libs += [p.replace("\\\\", "\\") for p in re.findall(r'"path"\s+"([^"]+)"', txt)]
    for d in "DEFGHIJ":
        libs += [fr"{d}:\SteamLibrary", fr"{d}:\Steam", fr"{d}:\Program Files (x86)\Steam"]
    seen, out = set(), []
    for l in libs:
        k = os.path.normcase(l)
        if k not in seen:
            seen.add(k); out.append(l)
    return out


def find_source_dir(arg_path=None):
    cands = []
    if arg_path:
        cands += [arg_path, os.path.join(arg_path, "ph_ft", "source")]
    for lib in steam_libraries():
        cands.append(os.path.join(lib, "steamapps", "common", GAME_DIR_NAME, "ph_ft", "source"))
    for c in cands:
        if os.path.isfile(os.path.join(c, "data0.pak")):
            return c
    return None


def our_paks(src):
    out = []
    for i in range(2, 8):
        p = os.path.join(src, f"data{i}.pak")
        if os.path.isfile(p):
            try:
                with zipfile.ZipFile(p) as z:
                    if MARKER in z.namelist():
                        out.append(p)
            except zipfile.BadZipFile:
                pass
    return out


def fmt(v):
    return f"{v:.1f}"


def patch_text(data, fname):
    """Sadece AYARLAR'daki Param satirlarinin degerini degistirir, dosyanin geri kalani birebir ayni kalir."""
    changes = []
    for name, value in AYARLAR.items():
        rx = re.compile(rb'(Param\(\s*"' + re.escape(name.encode()) + rb'"\s*,\s*")([0-9.]+)("\s*\))')
        def repl(m, name=name, value=value):
            changes.append(f"{fname}: {name} {m.group(2).decode()} -> {fmt(value)}")
            return m.group(1) + fmt(value).encode() + m.group(3)
        data = rx.sub(repl, data)
    return data, changes


def patch_gui(data):
    """Nokta boyutu ve rengi: sadece belirli metinleri degistirir. Bulamazsa dokunmaz."""
    degisim = [
        (b'"LayoutScale":"0.700000 0.700000 1.000000"',
         f'"LayoutScale":"{NOKTA_OLCEK:.6f} {NOKTA_OLCEK:.6f} 1.000000"'.encode(), "nokta boyutu 0.7 -> " + fmt(NOKTA_OLCEK)),
        (b'"Value on True":{"value":"FFFFFFAC"}', f'"Value on True":{{"value":"{NOKTA_RENK_BAKINCA}"}}'.encode(),
         "bakinca renk FFFFFFAC -> " + NOKTA_RENK_BAKINCA),
        (b'"Value on False":{"value":"838383AC"}', f'"Value on False":{{"value":"{NOKTA_RENK_NORMAL}"}}'.encode(),
         "normal renk 838383AC -> " + NOKTA_RENK_NORMAL),
        (b'{"class":"gui::ITintComponent","uuid":"{6ca68434-3807-4815-b165-4be5f5887227}"}',
         f'{{"class":"gui::ITintComponent","uuid":"{{6ca68434-3807-4815-b165-4be5f5887227}}","TintColorMul":"{NOKTA_RENK_NORMAL}"}}'.encode(),
         "baslangic rengi -> " + NOKTA_RENK_NORMAL),
    ]
    changes = []
    for old, new, msg in degisim:
        if data.count(old) == 1:
            data = data.replace(old, new); changes.append(f"{GUI_DOSYA}: {msg}")
        else:
            changes.append(f"{GUI_DOSYA}: UYARI '{msg}' icin yer bulunamadi, atlandi")
    return data, changes


def install(src):
    for p in our_paks(src):
        os.remove(p)
        print(f"Eski mod silindi: {os.path.basename(p)}")

    # Resmi dosyalar: data1.pak data0.pak'in ustune yazar, o yuzden once data1'e bakiyoruz
    files = {}
    for official in ("data0.pak", "data1.pak"):
        p = os.path.join(src, official)
        if not os.path.isfile(p):
            continue
        with zipfile.ZipFile(p) as z:
            for info in z.infolist():
                if TARGET_RE.match(info.filename.replace("\\", "/")):
                    files[info.filename.replace("\\", "/").lower()] = (info, z.read(info))
    if not files:
        sys.exit("player_variables dosyasi bulunamadi. Oyun dosyalari farkli olabilir.")

    out_files, all_changes = [], []
    for key, (info, data) in sorted(files.items()):
        new, ch = patch_text(data, info.filename)
        if ch:
            out_files.append((info, new)); all_changes += ch
    # Nokta (ghost trigger) arayuz dosyasi
    for official in ("data1.pak", "data0.pak"):
        p = os.path.join(src, official)
        if not os.path.isfile(p):
            continue
        with zipfile.ZipFile(p) as z:
            if GUI_DOSYA in z.namelist():
                info = z.getinfo(GUI_DOSYA)
                new, ch = patch_gui(z.read(info))
                try:
                    import json; json.loads(new.decode("utf-8"))
                    out_files.append((info, new)); all_changes += ch
                except Exception:
                    print("UYARI: nokta dosyasi duzenlenemedi, atlandi.")
                break
    if not out_files:
        sys.exit("Ilgili ayarlar dosyalarda bulunamadi; oyun degismis olabilir. Hicbir sey yapilmadi.")

    # Baska bir mod player_variables'a dokunuyorsa uyar
    for i in range(2, 8):
        p = os.path.join(src, f"data{i}.pak")
        if os.path.isfile(p):
            try:
                with zipfile.ZipFile(p) as z:
                    if any(TARGET_RE.match(n.replace("\\", "/")) for n in z.namelist()):
                        print(f"UYARI: data{i}.pak da player_variables degistiriyor, iki mod cakisabilir.")
            except zipfile.BadZipFile:
                pass

    slot = next((i for i in range(7, 1, -1) if not os.path.isfile(os.path.join(src, f"data{i}.pak"))), None)
    if slot is None:
        sys.exit("data2..data7.pak isimlerinin hepsi dolu. Bir modu silip tekrar dene.")
    dest = os.path.join(src, f"data{slot}.pak")

    with zipfile.ZipFile(dest, "w") as z:
        for info, new in out_files:
            zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            zi.compress_type = info.compress_type
            z.writestr(zi, new)
        z.writestr(MARKER, "DLTB Loot Ikon modu. Kaldirmak icin: python dltb_loot_ikon.py kaldir\n")

    print("\nDegisiklikler:")
    for c in all_changes:
        print("  " + c)
    print(f"\nKuruldu: {dest}")
    print("Oyunu acinca 'Modified game data detected' uyarisi gorebilirsin, bu normal.")


def read_targets(src):
    files = {}
    for official in ("data0.pak", "data1.pak"):
        p = os.path.join(src, official)
        if not os.path.isfile(p):
            continue
        with zipfile.ZipFile(p) as z:
            for info in z.infolist():
                if TARGET_RE.match(info.filename.replace("\\", "/")):
                    files[info.filename.replace("\\", "/").lower()] = (info, z.read(info))
    return files


def listele(src):
    files = read_targets(src)
    if not files:
        print("player_variables dosyasi bulunamadi."); return
    rx = re.compile(rb'Param\(\s*"([^"]*(?:SurvivorSense|Icon|Loot|Highlight|Marker)[^"]*)"\s*,\s*"([^"]*)"', re.I)
    for key, (info, data) in sorted(files.items()):
        print(f"\n== {info.filename}")
        for m in rx.finditer(data):
            print(f"  {m.group(1).decode(errors='replace')} = {m.group(2).decode(errors='replace')}")


def uninstall(src):
    ps = our_paks(src)
    if not ps:
        print("Kurulu mod bulunamadi."); return
    for p in ps:
        os.remove(p); print(f"Silindi: {p}")


def main():
    args = [a for a in sys.argv[1:]]
    cmd = args[0].lower() if args else ""
    remove = cmd in ("kaldir", "kaldır", "remove", "uninstall")
    lst = cmd in ("listele", "list")
    path_arg = None if remove or lst or not args else args[0]
    if (remove or lst) and len(args) > 1:
        path_arg = args[1]
    src = find_source_dir(path_arg)
    if not src:
        sys.exit("Oyun klasoru bulunamadi. Klasoru elle ver:\n"
                 '  python dltb_loot_ikon.py "D:\\Oyunlar\\Dying Light The Beast"')
    print(f"Oyun klasoru: {src}")
    if lst:
        listele(src)
    elif remove:
        uninstall(src)
    else:
        install(src)


if __name__ == "__main__":
    main()
