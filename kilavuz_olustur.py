"""
Performans Karnesi Kullanim Kilavuzu PDF Uretici

Kullanim:
    python kilavuz_olustur.py               # canli veritabanindan veri cekerek uretir
    python kilavuz_olustur.py --snapshot    # mevcut snapshot ile uretir (DB baglantisi gerekmez)
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.kullanim_kilavuzu import build_kullanim_kilavuzu


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Performans Karnesi Kullanim Kilavuzu PDF Uretici"
    )
    parser.add_argument(
        "--snapshot",
        action="store_true",
        help="Mevcut snapshot kullan (veritabani baglantisi gerekmez)",
    )
    args = parser.parse_args()

    if args.snapshot:
        print("Mevcut snapshot kullaniliyor...")
    else:
        print("Canli veritabanindan veri cekiliyor...")

    result = build_kullanim_kilavuzu(from_snapshot=args.snapshot)
    print(f"[OK] PDF olusturuldu: {result['pdf_path']}")


if __name__ == "__main__":
    main()
