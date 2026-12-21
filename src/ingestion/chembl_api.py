import json
import time
from pathlib import Path

import requests


def fetch_chembl_activities(
    base_url,
    target_id,
    standard_type="IC50",
    page_size=1000,
    delay=0.3,
    timeout=60
):
    """
    Descarga todos los registros de actividad de ChEMBL
    para un target y tipo de actividad determinados.
    """

    url = f"{base_url.rstrip('/')}/activity.json"

    all_activities = []
    offset = 0
    total_count = None

    with requests.Session() as session:

        while total_count is None or offset < total_count:

            params = {
                "target_chembl_id": target_id,
                "standard_type": standard_type,
                "limit": page_size,
                "offset": offset
            }

            response = session.get(
                url,
                params=params,
                timeout=timeout
            )

            response.raise_for_status()

            payload = response.json()

            if total_count is None:
                total_count = payload["page_meta"]["total_count"]

            page = payload["activities"]

            if not page:
                break

            all_activities.extend(page)
            offset += len(page)

            print(
                f"Descargados: {len(all_activities)} / {total_count}"
            )

            if offset < total_count:
                time.sleep(delay)

    print("\nDescarga finalizada.")
    print("Total de registros descargados:", len(all_activities))

    return all_activities


def save_raw_activities(activities, output_path):
    """
    Guarda los registros originales de ChEMBL en formato JSONL.
    """

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as file:
        for activity in activities:
            file.write(
                json.dumps(activity, ensure_ascii=False) + "\n"
            )

    print("Archivo guardado correctamente:", output_path)
    print(
        "Tamaño del archivo (MB):",
        round(output_path.stat().st_size / (1024 ** 2), 2)
    )

    return output_path
