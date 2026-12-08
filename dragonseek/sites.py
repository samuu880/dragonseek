
import json
from pathlib import Path


def load_sites():
    path = (
            Path(__file__).resolve().parent.parent
                    / "sites.json"
                        )

                            with path.open(encoding="utf-8") as file:
                                    sites = json.load(file)

                                        if not isinstance(sites, list):
                                                raise ValueError("Database social non valido.")

                                                    for site in sites:
                                                            if not isinstance(site, dict):
                                                                        raise ValueError("Voce social non valida.")

                                                                                if not isinstance(site.get("name"), str):
                                                                                            raise ValueError("Nome social mancante.")

                                                                                                    if not isinstance(site.get("url"), str):
                                                                                                                raise ValueError("URL social mancante.")

                                                                                                                        if "{username}" not in site["url"]:
                                                                                                                                    raise ValueError("Template username mancante.")

                                                                                                                                        return sites
                                                                                                                                        