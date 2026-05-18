from datetime import date

import requests
from django.conf import settings

# Maps football-data.org 3-letter TLA to ISO 3166-1 alpha-2 for flag emoji rendering.
_TLA_TO_ISO2 = {
    "ARG": "AR",
    "AUS": "AU",
    "BEL": "BE",
    "BRA": "BR",
    "CMR": "CM",
    "CAN": "CA",
    "CHL": "CL",
    "CHN": "CN",
    "COL": "CO",
    "CRC": "CR",
    "HRV": "HR",
    "ECU": "EC",
    "EGY": "EG",
    "ENG": "GB",
    "FRA": "FR",
    "GHA": "GH",
    "DEU": "DE",
    "GRE": "GR",
    "HON": "HN",
    "IRN": "IR",
    "IRQ": "IQ",
    "IRL": "IE",
    "ISR": "IL",
    "ITA": "IT",
    "CIV": "CI",
    "JAM": "JM",
    "JPN": "JP",
    "JOR": "JO",
    "KEN": "KE",
    "KOR": "KR",
    "MAR": "MA",
    "MEX": "MX",
    "NLD": "NL",
    "NZL": "NZ",
    "NGA": "NG",
    "NOR": "NO",
    "PAN": "PA",
    "PAR": "PY",
    "PER": "PE",
    "POL": "PL",
    "POR": "PT",
    "QAT": "QA",
    "ROU": "RO",
    "SAU": "SA",
    "SEN": "SN",
    "SRB": "RS",
    "SLO": "SI",
    "RSA": "ZA",
    "ESP": "ES",
    "SUI": "CH",
    "TUN": "TN",
    "TUR": "TR",
    "UKR": "UA",
    "URU": "UY",
    "USA": "US",
    "VEN": "VE",
    "WAL": "GB",
    "ALG": "DZ",
    "BOL": "BO",
    "CUB": "CU",
    "GUA": "GT",
    "KWT": "KW",
    "LBN": "LB",
    "MLI": "ML",
    "OMN": "OM",
    # 2026 WC — FIFA TLAs differ from IOC codes in our original mapping
    "AUT": "AT",  # Austria
    "BIH": "BA",  # Bosnia-Herzegovina
    "CPV": "CV",  # Cape Verde
    "COD": "CD",  # Congo DR
    "CRO": "HR",  # Croatia
    "CUR": "CW",  # Curaçao
    "GER": "DE",  # Germany
    "HAI": "HT",  # Haiti
    "NED": "NL",  # Netherlands
    "KSA": "SA",  # Saudi Arabia
    "SCO": "GB",  # Scotland (no individual flag emoji)
    "SWE": "SE",  # Sweden
    "URY": "UY",  # Uruguay (alt TLA)
    "UZB": "UZ",  # Uzbekistan
}

_STATUS_MAP = {
    "SCHEDULED": "scheduled",
    "TIMED": "scheduled",
    "IN_PLAY": "in_progress",
    "PAUSED": "in_progress",
    "FINISHED": "finished",
    "POSTPONED": "scheduled",
    "SUSPENDED": "scheduled",
    "CANCELLED": "scheduled",
}

COMPETITION_CODE = "WC"


class FootballDataClient:
    BASE_URL = "https://api.football-data.org/v4"

    @classmethod
    def _headers(cls) -> dict:
        return {"X-Auth-Token": settings.FOOTBALL_DATA_API_KEY}

    @classmethod
    def _get(cls, path: str, params: dict = None) -> dict:
        response = requests.get(
            f"{cls.BASE_URL}{path}",
            headers=cls._headers(),
            params=params or {},
            timeout=10,
        )
        response.raise_for_status()
        return response.json()

    @classmethod
    def _parse_match(cls, raw: dict) -> dict:
        home_tla = raw["homeTeam"].get("tla") or ""
        away_tla = raw["awayTeam"].get("tla") or ""
        score = raw.get("score", {}).get("fullTime", {})
        return {
            "external_id": str(raw["id"]),
            "home_team": raw["homeTeam"].get("name") or "",
            "home_team_code": _TLA_TO_ISO2.get(home_tla, home_tla[:2].upper()),
            "away_team": raw["awayTeam"].get("name") or "",
            "away_team_code": _TLA_TO_ISO2.get(away_tla, away_tla[:2].upper()),
            "match_datetime": raw["utcDate"],
            "stage": raw.get("stage", ""),
            "group": raw.get("group") or "",
            "status": _STATUS_MAP.get(raw.get("status", ""), "scheduled"),
            "home_score": score.get("home"),
            "away_score": score.get("away"),
        }

    @classmethod
    def get_world_cup_matches(cls) -> list[dict]:
        data = cls._get(f"/competitions/{COMPETITION_CODE}/matches")
        return [cls._parse_match(m) for m in data.get("matches", [])]

    @classmethod
    def get_finished_matches_for_date(cls, target_date: date) -> list[dict]:
        date_str = target_date.isoformat()
        data = cls._get(
            f"/competitions/{COMPETITION_CODE}/matches",
            params={"status": "FINISHED", "dateFrom": date_str, "dateTo": date_str},
        )
        return [cls._parse_match(m) for m in data.get("matches", [])]
