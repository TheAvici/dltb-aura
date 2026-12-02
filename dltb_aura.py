# -*- coding: utf-8 -*-
"""
DLTB Aura - Dying Light: The Beast icin kucuk, acik kaynak "yakindaki zombiler" araci.

  F7  = Yakindaki zombileri YAKARAK OLDUR (yakma + tek vurus oldurme) ac/kapat
  F8  = Yakindaki zombileri DONDUR + OLDUR (Freeze&Kill)            ac/kapat
  F9  = Elinde silah varken esya alabilme (sag elle toplama)         ac/kapat
  F10 = Her seyi geri al ve cik

Nasil calisir:
  Oyunun gamedll_ph_x64_rwdi.dll modulunde iki kucuk kod parcasini bulur ve
  birkac byte'ini degistirir. Kapatinca / cikinca orijinal byte'lari geri yazar.
  Oyun dosyalarina ve kayitlarina HICBIR SEY yazmaz, sadece calisan oyunun bellegini degistirir.

Imza (signature) ve yama byte'lari acik kaynak DLTB.RIP projesinden alinmistir:
  https://github.com/VeryHardys/DLTB.RIP  (tesekkurler VeryHardys)

Gereken: Windows 10/11, 64-bit Python 3 (python.org). Ek paket gerekmez.
Sadece TEK KISILIK oyunda kullan. Kullanmadan once One Life kaydini yedekle.
"""
import ctypes, ctypes.wintypes as wt, re, struct, sys, time, atexit

if struct.calcsize("P") != 8:
    sys.exit("64-bit Python gerekiyor (python.org'dan 64-bit surumu kur).")

GAME_EXE = "dyinglightgame_x64_rwdi.exe"
GAME_DLL = "gamedll_ph_x64_rwdi.dll"

PATCHES = {
    "burn":   {"name": "Yakindaki zombileri yak",
               "sig": "0F 95 C0 C3 CC CC 48 81 E9", "off": 0, "new": bytes([0xB0, 0x01, 0xC3])},
    "onehit": {"name": "Tek vurusta oldurme",
               "sig": "74 ?? 48 8B 8E ?? ?? ?? ?? 48 85 C9 74 ?? 48 8B 09 EB ?? 49 8B CD 48 8B 01 FF 50 ?? 84 C0",
               "off": 0, "new": bytes([0x70])},
    "kill":   {"name": "Yakindaki zombileri dondur + oldur",
               "sig": "75 ?? 0F B6 C2 0F B6 4C 08", "off": 0, "new": bytes([0x71])},
    "rhand":  {"name": "Sag elle esya alma",
               "sig": "BB ?? ?? ?? ?? E8 ?? ?? ?? ?? 84 C0 0F 84 ?? ?? ?? ?? 48 8D 0D",
               "off": 1, "new": bytes([0x00, 0x00, 0x00, 0x00])},
}
# Tus -> (mod adi, birlikte acilip kapanan yamalar)
MODES = {
    0x76: ("Yakarak oldur (F7)", ["burn", "onehit"]),   # F7
    0x77: ("Dondur + oldur (F8)", ["kill"]),            # F8
    0x78: ("Sag elle esya alma (F9)", ["rhand"]),       # F9
}
KEY_EXIT = 0x79  # F10

k32 = ctypes.WinDLL("kernel32", use_last_error=True)
u32 = ctypes.WinDLL("user32", use_last_error=True)

TH32CS_SNAPPROCESS, TH32CS_SNAPMODULE, TH32CS_SNAPMODULE32 = 0x2, 0x8, 0x10
PROCESS_ACCESS = 0x0010 | 0x0020 | 0x0008 | 0x0400  # VM_READ | VM_WRITE | VM_OPERATION | QUERY_INFORMATION
MEM_COMMIT, PAGE_GUARD, PAGE_NOACCESS = 0x1000, 0x100, 0x01
EXEC_FLAGS = 0x10 | 0x20 | 0x40 | 0x80
PAGE_EXECUTE_READWRITE = 0x40
INVALID_HANDLE = ctypes.c_void_p(-1).value

class PROCESSENTRY32W(ctypes.Structure):
    _fields_ = [("dwSize", wt.DWORD), ("cntUsage", wt.DWORD), ("th32ProcessID", wt.DWORD),
                ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wt.DWORD),
                ("cntThreads", wt.DWORD), ("th32ParentProcessID", wt.DWORD),
                ("pcPriClassBase", wt.LONG), ("dwFlags", wt.DWORD), ("szExeFile", wt.WCHAR * 260)]

class MODULEENTRY32W(ctypes.Structure):
    _fields_ = [("dwSize", wt.DWORD), ("th32ModuleID", wt.DWORD), ("th32ProcessID", wt.DWORD),
                ("GlblcntUsage", wt.DWORD), ("ProccntUsage", wt.DWORD), ("modBaseAddr", ctypes.c_void_p),
                ("modBaseSize", wt.DWORD), ("hModule", ctypes.c_void_p),
                ("szModule", wt.WCHAR * 256), ("szExePath", wt.WCHAR * 260)]

class MBI(ctypes.Structure):
    _fields_ = [("BaseAddress", ctypes.c_void_p), ("AllocationBase", ctypes.c_void_p),
                ("AllocationProtect", wt.DWORD), ("PartitionId", wt.WORD), ("RegionSize", ctypes.c_size_t),
                ("State", wt.DWORD), ("Protect", wt.DWORD), ("Type", wt.DWORD)]

k32.CreateToolhelp32Snapshot.restype = ctypes.c_void_p
k32.CreateToolhelp32Snapshot.argtypes = [wt.DWORD, wt.DWORD]
k32.Process32FirstW.argtypes = k32.Process32NextW.argtypes = [ctypes.c_void_p, ctypes.POINTER(PROCESSENTRY32W)]
k32.Module32FirstW.argtypes = k32.Module32NextW.argtypes = [ctypes.c_void_p, ctypes.POINTER(MODULEENTRY32W)]
k32.OpenProcess.restype = ctypes.c_void_p
k32.OpenProcess.argtypes = [wt.DWORD, wt.BOOL, wt.DWORD]
k32.CloseHandle.argtypes = [ctypes.c_void_p]
k32.ReadProcessMemory.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, ctypes.POINTER(ctypes.c_size_t)]
k32.WriteProcessMemory.argtypes = k32.ReadProcessMemory.argtypes
k32.VirtualProtectEx.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_size_t, wt.DWORD, ctypes.POINTER(wt.DWORD)]
k32.VirtualQueryEx.restype = ctypes.c_size_t
k32.VirtualQueryEx.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(MBI), ctypes.c_size_t]
k32.GetExitCodeProcess.argtypes = [ctypes.c_void_p, ctypes.POINTER(wt.DWORD)]
u32.GetAsyncKeyState.restype = ctypes.c_short


def find_candidates():
    """Adinda dyinglight / thebeast / _rwdi gecen surecleri listeler (exe adi surume gore degisebiliyor)."""
    out = []
    snap = k32.CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0)
    if snap in (None, INVALID_HANDLE):
        return out
    try:
        e = PROCESSENTRY32W(); e.dwSize = ctypes.sizeof(e)
        ok = k32.Process32FirstW(snap, ctypes.byref(e))
        while ok:
            n = e.szExeFile.lower()
            if e.th32ProcessID > 4 and (n == GAME_EXE or "dyinglight" in n or "thebeast" in n or "_rwdi" in n):
                out.append(e.th32ProcessID)
            ok = k32.Process32NextW(snap, ctypes.byref(e))
    finally:
        k32.CloseHandle(snap)
    return out


def find_module(pid, name):
    snap = k32.CreateToolhelp32Snapshot(TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, pid)
    if snap in (None, INVALID_HANDLE):
        return None
    try:
        m = MODULEENTRY32W(); m.dwSize = ctypes.sizeof(m)
        ok = k32.Module32FirstW(snap, ctypes.byref(m))
        while ok:
            if m.szModule.lower() == name:
                return m.modBaseAddr, m.modBaseSize
            ok = k32.Module32NextW(snap, ctypes.byref(m))
    finally:
        k32.CloseHandle(snap)
    return None


def read(h, addr, n):
    buf = ctypes.create_string_buffer(n); got = ctypes.c_size_t()
    if not k32.ReadProcessMemory(h, addr, buf, n, ctypes.byref(got)):
        return None
    return buf.raw[:got.value]


def write(h, addr, data):
    old = wt.DWORD()
    if not k32.VirtualProtectEx(h, addr, len(data), PAGE_EXECUTE_READWRITE, ctypes.byref(old)):
        return False
    got = ctypes.c_size_t()
    ok = k32.WriteProcessMemory(h, addr, data, len(data), ctypes.byref(got))
    k32.VirtualProtectEx(h, addr, len(data), old.value, ctypes.byref(old))
    return bool(ok) and got.value == len(data)


def read_code(h, base, size):
    """Modulun sadece calistirilabilir (kod) bolgelerini okur."""
    buf = bytearray(size)
    addr, end = base, base + size
    mbi = MBI()
    while addr < end:
        if not k32.VirtualQueryEx(h, addr, ctypes.byref(mbi), ctypes.sizeof(mbi)):
            addr += 0x1000; continue
        rbase = mbi.BaseAddress or 0
        nxt = max(rbase + mbi.RegionSize, addr + 0x1000)
        if mbi.State == MEM_COMMIT and (mbi.Protect & EXEC_FLAGS) and not (mbi.Protect & (PAGE_GUARD | PAGE_NOACCESS)):
            s, e = max(addr, rbase), min(nxt, end)
            data = read(h, s, e - s)
            if data:
                buf[s - base:s - base + len(data)] = data
        addr = nxt
    return buf


def sig_to_regex(sig):
    parts = [b"." if t in ("?", "??") else re.escape(bytes([int(t, 16)])) for t in sig.split()]
    return re.compile(b"".join(parts), re.DOTALL)


def alive(h):
    code = wt.DWORD()
    return bool(k32.GetExitCodeProcess(h, ctypes.byref(code))) and code.value == 259  # STILL_ACTIVE


def main():
    print(__doc__.split("Nasil")[0])
    print("Oyun bekleniyor... (oyunu ac, ana menuye ya da oyuna gel)")
    pid = mod = None
    while not mod:
        for cand in find_candidates():
            mod = find_module(cand, GAME_DLL)
            if mod:
                pid = cand; break
        if not mod: time.sleep(2)
    base, size = mod
    h = k32.OpenProcess(PROCESS_ACCESS, False, pid)
    if not h:
        sys.exit("Oyuna erisilemedi. Komut istemini 'Yonetici olarak calistir' ile acip tekrar dene.")
    print(f"Oyun bulundu (PID {pid}). Kod taraniyor, birkac saniye surebilir...")
    code = read_code(h, base, size)

    for key, p in PATCHES.items():
        m = sig_to_regex(p["sig"]).search(code)
        if not m:
            p["addr"] = None
            print(f"  [X] {p['name']}: bulunamadi (oyun guncellenmis olabilir, bu ozellik kapali kalacak)")
            continue
        p["addr"] = base + m.start() + p["off"]
        p["orig"] = bytes(code[m.start() + p["off"]: m.start() + p["off"] + len(p["new"])])
        p["on"] = False
        print(f"  [OK] {p['name']} hazir")

    def restore():
        if not alive(h):
            return
        for p in PATCHES.values():
            if p.get("addr") and p.get("on"):
                write(h, p["addr"], p["orig"]); p["on"] = False
    atexit.register(restore)

    def set_patch(p, want):
        if not p.get("addr") or p["on"] == want:
            return True
        cur = read(h, p["addr"], len(p["new"]))
        if cur != (p["orig"] if want else p["new"]):
            print(f"  {p['name']}: bellek beklenenden farkli, guvenlik icin dokunulmadi"); return False
        if write(h, p["addr"], p["new"] if want else p["orig"]):
            p["on"] = want; return True
        print(f"  {p['name']}: yazilamadi (Yonetici olarak calistirmayi dene)"); return False

    def toggle(mode):
        title, ids = mode
        ps = [PATCHES[i] for i in ids if PATCHES[i].get("addr")]
        if not ps:
            print(f"  {title}: kullanilamiyor"); return
        want = not all(p["on"] for p in ps)
        for p in ps:
            set_patch(p, want)
        print(f"  {title}: {'ACIK' if want else 'kapali'}")

    print("\nF7 = yakarak oldur | F8 = dondur+oldur | F9 = sag elle esya alma | F10 = kapat ve cik\n")
    prev = {}
    keys = list(MODES.items()) + [(KEY_EXIT, None)]
    try:
        while alive(h):
            for vk, mode in keys:
                down = bool(u32.GetAsyncKeyState(vk) & 0x8000)
                if down and not prev.get(vk):
                    if mode is None:
                        print("Kapatiliyor..."); return
                    toggle(mode)
                prev[vk] = down
            time.sleep(0.05)
        print("Oyun kapandi.")
    finally:
        restore()
        k32.CloseHandle(h)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
