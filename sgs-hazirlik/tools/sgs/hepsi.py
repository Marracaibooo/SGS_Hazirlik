"""SGS soru paketlerini üretir → src/dersler/<kod>.json (konu testleri) + src/dersler/genel.json (20 tam deneme).
Kullanım (proje kökünden):  python3 tools/sgs/hepsi.py
SMMM'den gelen dersler tools/smmm üreticileriyle, SGS'ye özgü dersler tools/sgs/sgs_<kod>.py üreticileriyle kurulur;
henüz üreticisi olmayan dersler atlanır ve tam denemelerde eksik olarak gösterilir. Üreticiler sabit tohumla çalışır."""
import importlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from dersler import DERS, DERSLER, KOK  # noqa: E402  (tools/smmm de sys.path'e eklenir)
import sgs_duzen as D  # noqa: E402

DERS_DIR = KOK / 'src' / 'dersler'


def kaynak(kod):
    tur, mod = DERS[kod]['kaynak']
    if tur == 'smmm':
        m = importlib.import_module(mod)
    else:
        if not (pathlib.Path(__file__).parent / f'sgs_{kod}.py').exists():
            return None
        m = importlib.import_module(f'sgs_{kod}')
    qs, *_ = m.uret()
    for q in qs:
        q.pop('c', None)  # SMMM yeterlilik çıkmış soru işareti SGS'de anlamsız
    return qs, m.meta()


def main():
    paylar = {}
    for d in DERSLER:
        r = kaynak(d['kod'])
        if r is None:
            print(f"{d['kod']:10} üretici henüz yok")
            continue
        paylar[d['kod']] = D.ders_duzenle(d['kod'], *r)
    D.genel_olustur(paylar)
    for f in DERS_DIR.glob('*.json'):
        if f.stem not in paylar and f.stem != 'genel':
            f.unlink()
            print('silindi', f.name)


if __name__ == '__main__':
    main()
