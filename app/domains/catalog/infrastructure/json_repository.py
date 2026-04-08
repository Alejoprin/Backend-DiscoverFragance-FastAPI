import json
from pathlib import Path
from typing import List

from app.domains.catalog.api.schemas import Perfume
from app.domains.catalog.ports.interfaces import PerfumeRepository


class JsonPerfumeRepository(PerfumeRepository):
    def __init__(self):
        self.perfumes: List[Perfume] = []
        self._load_perfumes()

    def _load_perfumes(self):
        # Ruta dinámica a app/data/perfumes_zara.json
        base_path = Path(__file__).resolve().parent.parent.parent.parent
        file_path = base_path / "data" / "perfumes_zara.json"

        try:
            with open(file_path, "r", encoding="utf-8") as f:
                root = json.load(f)

            # Iterar sobre las claves que te interesan
            categories = ["PerfumeMan", "PerfumeWoman", "PerfumeBoys", "PerfumeGirls"]
            for cat in categories:
                if cat in root:
                    for node in root[cat]:
                        self.perfumes.append(self._parse_perfume(node))

            print(f"=== PERFUMES LOADED: {len(self.perfumes)} ===")
        except Exception as e:
            raise RuntimeError(f"Failed to load perfumes from JSON: {e}")

    def _parse_perfume(self, node: dict) -> Perfume:
        # Extraemos capacities
        capacities = (
            [str(c) for c in node.get("Capacity", [])]
            if isinstance(node.get("Capacity"), list)
            else []
        )

        # Formateo de MainChords
        mc = node.get("MainChords", {})
        main_chords = None
        if mc:
            main_chords = (
                f"Amaderado: {mc.get('am', 0)}% | Cítrico: {mc.get('ci', 0)}% | "
                f"Dulce: {mc.get('du', 0)}% | Frutal: {mc.get('fr', 0)}% | Floral: {mc.get('fl', 0)}%"
            )

        # Formateo de DayTime
        dt = node.get("DayTime", {})
        day_time = (
            f"Día: {dt.get('di', 0)}% | Noche: {dt.get('no', 0)}%" if dt else None
        )

        # Formateo de Season
        s = node.get("Season", {})
        season = (
            (
                f"Invierno: {s.get('in', 0)}% | Primavera: {s.get('pr', 0)}% | "
                f"Verano: {s.get('ve', 0)}% | Otoño: {s.get('ot', 0)}%"
            )
            if s
            else None
        )

        # Formateo de Projection
        pj = node.get("Projection", {})
        projection = (
            (
                f"Íntima: {pj.get('int', 0)}% | Moderada: {pj.get('mod', 0)}% | "
                f"Fuerte: {pj.get('fue', 0)}% | Enorme: {pj.get('eno', 0)}%"
            )
            if pj
            else None
        )

        # Formateo de Longevity
        long_data = node.get("Longevity", {})
        longevity = (
            (
                f"Escasa: {long_data.get('esc', 0)}% | Débil: {long_data.get('deb', 0)}% | Moderada: {long_data.get('mod', 0)}% | "
                f"Duradera: {long_data.get('dur', 0)}% | Muy duradera: {long_data.get('mdu', 0)}%"
            )
            if long_data
            else None
        )

        # Validamos y creamos el modelo Pydantic
        # Nota: Si falta ProductLink lo ponemos como None para evitar errores de validación
        return Perfume(
            NameProduct=node.get("NameProduct", ""),
            Price=float(node.get("Price", 0.0)),
            Description=node.get("Description", ""),
            Image=node.get("Image"),
            Capacity=capacities,
            Mood=node.get("Mood", ""),
            ProductLink=node.get("ProductLink") or "https://zara.com",
            Category=node.get("Category", ""),
            MainChords=main_chords,
            DayTime=day_time,
            Season=season,
            Projection=projection,
            Longevity=longevity,
        )

    def find_all(self) -> List[Perfume]:
        return self.perfumes
