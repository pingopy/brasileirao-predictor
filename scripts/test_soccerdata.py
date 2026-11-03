"""Prova local de acesso; nao valida a qualidade esportiva dos dados."""
import argparse
import json
import logging
import platform
from datetime import datetime, timezone
from importlib.metadata import version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--league", help="Identificador exato exibido por --list-leagues")
    parser.add_argument("--season", type=int, default=2025)
    parser.add_argument("--list-leagues", action="store_true")
    args = parser.parse_args()
    if not args.list_leagues and not args.league:
        parser.error("Informe --list-leagues ou --league com um identificador confirmado.")

    run_id = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    output = ROOT / "data" / "validation" / "soccerdata" / run_id
    output.mkdir(parents=True, exist_ok=False)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    report = {"started_at": run_id, "python": platform.python_version(),
              "league": args.league, "season": args.season, "status": "started"}
    try:
        import soccerdata as sd

        report["soccerdata_version"] = version("soccerdata")
        report["pandas_version"] = version("pandas")
        leagues = list(sd.FBref.available_leagues())
        write_json(output / "available_leagues.json", leagues)
        if args.list_leagues:
            for league in leagues:
                print(league)
            report["status"] = "leagues_listed"
            return 0
        if args.league not in leagues:
            raise ValueError("Liga nao anunciada pelo conector; consulte --list-leagues.")

        source = sd.FBref(leagues=args.league, seasons=args.season,
                          data_dir=ROOT / "data" / "cache" / "soccerdata" / "FBref")
        source.read_seasons().to_csv(output / "seasons.csv")
        schedule = source.read_schedule()
        if schedule.empty:
            raise ValueError("Calendario vazio.")
        schedule.to_csv(output / "schedule.csv")
        report.update({
            "status": "downloaded_not_validated",
            "rows": len(schedule),
            "columns": [str(c) for c in schedule.columns],
            "index_names": [str(n) for n in schedule.index.names],
            "duplicate_index_rows": int(schedule.index.duplicated().sum()),
            "missing_values": {str(k): int(v) for k, v in schedule.isna().sum().items()},
        })
        logging.info("Calendario recebido: %s linhas. Qualidade ainda nao validada.", len(schedule))
        return 0
    except Exception as exc:
        report.update({"status": "failed", "error_type": type(exc).__name__})
        logging.error("Falha: %s. Revise o erro local antes de compartilhar.", type(exc).__name__)
        logging.debug("Detalhes locais", exc_info=True)
        print(str(exc))
        return 1
    finally:
        write_json(output / "report.json", report)
        print(f"Arquivos locais: {output}")


if __name__ == "__main__":
    raise SystemExit(main())
