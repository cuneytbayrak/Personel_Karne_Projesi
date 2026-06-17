"""
Personel Karne PDF Uretici - Ana Giris Noktasi

Kullanim:
    python main.py --isci "Yakup Aslan" --yil 2026 --ay 1
    python main.py --yil 2026 --ay 1 --tumIsci
"""

import argparse
import os
import sys
from pathlib import Path
import unicodedata

# Proje kokunden src modulu import
sys.path.insert(0, str(Path(__file__).parent))

from src.data_fetcher import (
    get_daily_data,
    get_monthly_summary,
    get_all_workers,
    get_cumulative_negative_prim,
)
from src.flexiva_run_result import FlexivaRunRecorder
from src.pdf_generator import generate_pdf, AYLAR
import json

AY_ISIMLERI_TR = {
    1: "Ocak",
    2: "Subat",
    3: "Mart",
    4: "Nisan",
    5: "Mayis",
    6: "Haziran",
    7: "Temmuz",
    8: "Agustos",
    9: "Eylul",
    10: "Ekim",
    11: "Kasim",
    12: "Aralik",
}


def _load_config() -> dict:
    config_path = Path(__file__).parent / "config.json"
    with open(config_path, encoding="utf-8") as f:
        return json.load(f)


def _normalize_worker_name(name: str) -> str:
    text = unicodedata.normalize("NFKD", name.strip())
    text = "".join(ch for ch in text if not unicodedata.combining(ch))
    text = text.replace("ı", "i").replace("I", "i")
    return text.casefold()


def _blacklist_set(cfg: dict) -> set[str]:
    workers = cfg.get("karne", {}).get("kara_liste_isciler", [])
    return {_normalize_worker_name(worker) for worker in workers}


def _is_blacklisted(isci: str, blacklist: set[str]) -> bool:
    return _normalize_worker_name(isci) in blacklist


def _output_path(karne_klasoru: str, yil: int, ay: int, isci: str) -> str:
    ay_str = AY_ISIMLERI_TR.get(ay, str(ay))
    klasor_adi = f"{ay_str}_{yil}"
    isci_dosya = isci.replace(" ", "_").replace("/", "-")
    path = Path(karne_klasoru) / klasor_adi / f"{isci_dosya}_{ay_str.upper()}_{yil}.pdf"
    return str(path)


def _birlestir_pdf(dosyalar: list[str], hedef_yol: str) -> None:
    from pypdf import PdfWriter

    writer = PdfWriter()
    for dosya in dosyalar:
        writer.append(dosya)
    os.makedirs(os.path.dirname(hedef_yol), exist_ok=True)
    with open(hedef_yol, "wb") as f:
        writer.write(f)
    print(f"[OK] Birlesik PDF olusturuldu: {hedef_yol}")


def _karne_olustur(
    isci: str, yil: int, ay: int, karne_klasoru: str, blacklist: set[str]
) -> str | None:
    if _is_blacklisted(isci, blacklist):
        print(f"\n-> {isci} | {AY_ISIMLERI_TR.get(ay, ay)} {yil}")
        print("   [ATLA] Kara listede, karne olusturulmayacak.")
        return None

    print(f"\n-> {isci} | {AY_ISIMLERI_TR.get(ay, ay)} {yil}")
    print("   Gunluk veri cekiliyor...")
    df_daily = get_daily_data(isci, yil, ay)
    print(f"   {len(df_daily)} satir bulundu.")

    print("   Aylik ozet cekiliyor...")
    monthly = get_monthly_summary(isci, yil, ay)

    if df_daily.empty and monthly is None:
        print(f"   [ATLA] Veri bulunamadi, PDF olusturulmadi.")
        return None

    print("   Birikimli prim hesaplaniyor...")
    birikmis_prim = get_cumulative_negative_prim(isci, yil, ay)

    output = _output_path(karne_klasoru, yil, ay, isci)
    generate_pdf(isci, yil, ay, df_daily, monthly, output, birikmis_prim=birikmis_prim)
    return output


def _run(args) -> tuple[list[str], list[str]]:
    generated_files: list[str] = []
    errors: list[str] = []

    cfg = _load_config()
    karne_klasoru = cfg["cikti"]["karne_klasoru"]
    blacklist = _blacklist_set(cfg)

    if args.tumIsci:
        print(
            f"Tum isciler icin karne uretiliyor: {AY_ISIMLERI_TR.get(args.ay, args.ay)} {args.yil}"
        )
        isciler = [
            isci
            for isci in get_all_workers(args.yil, args.ay)
            if not _is_blacklisted(isci, blacklist)
        ]
        if not isciler:
            raise RuntimeError("Belirtilen donem icin isci bulunamadi.")
        print(f"{len(isciler)} isci bulundu.")
        uretilen_dosyalar = []
        for isci in isciler:
            try:
                dosya = _karne_olustur(
                    isci, args.yil, args.ay, karne_klasoru, blacklist
                )
                if dosya:
                    uretilen_dosyalar.append(dosya)
                    generated_files.append(dosya)
            except Exception as e:
                message = f"{isci}: {e}"
                errors.append(message)
                print(f"   [HATA] {message}")

        if uretilen_dosyalar:
            ay_str = AY_ISIMLERI_TR.get(args.ay, str(args.ay))
            klasor_adi = f"{ay_str}_{args.yil}"
            birlestik = str(
                Path(karne_klasoru)
                / klasor_adi
                / f"TUM_KARNELER_{ay_str.upper()}_{args.yil}.pdf"
            )
            _birlestir_pdf(uretilen_dosyalar, birlestik)
            generated_files.append(birlestik)
    elif args.isci:
        dosya = _karne_olustur(args.isci, args.yil, args.ay, karne_klasoru, blacklist)
        if dosya:
            generated_files.append(dosya)
    else:
        raise ValueError("--isci veya --tumIsci parametrelerinden birini belirtin.")

    return generated_files, errors


def main():
    parser = argparse.ArgumentParser(
        description="Personel Performans Karnesi PDF Uretici"
    )
    parser.add_argument("--isci", type=str, help='Isci adi, ornek: "Yakup Aslan"')
    parser.add_argument("--yil", type=int, required=True, help="Yil, ornek: 2026")
    parser.add_argument("--ay", type=int, required=True, help="Ay (1-12), ornek: 1")
    parser.add_argument("--tumIsci", action="store_true", help="Tum isciler icin uret")
    args = parser.parse_args()

    recorder = FlexivaRunRecorder("Personel_Karne_MKRP")
    try:
        generated_files, errors = _run(args)
    except Exception as exc:
        recorder.write(
            status="failure",
            severity="error",
            exit_code=1,
            metrics={"rows_written": 0},
            error_type="runtime_error",
            error_details=str(exc),
            messages=[str(exc)],
        )
        raise

    recorder.add_artifacts(generated_files)
    if errors:
        recorder.write(
            status="partial",
            severity="warning",
            exit_code=0,
            metrics={"artifacts_written": len(generated_files), "errors": len(errors)},
            messages=errors,
        )
    else:
        recorder.write(
            status="success",
            severity="success",
            exit_code=0,
            metrics={"artifacts_written": len(generated_files)},
        )

    print("\nIslem tamamlandi.")


if __name__ == "__main__":
    main()
