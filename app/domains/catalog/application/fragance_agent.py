import json
import logging
import math
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Dict, List

from app.domains.catalog.api.schemas import Perfume
from app.domains.catalog.ports.interfaces import LlmClient, PerfumeRepository

logger = logging.getLogger(__name__)


@dataclass
class PerfumeVector:
    amaderado: float
    citrico: float
    dulce: float
    frutal: float
    floral: float
    dia: float
    noche: float
    invierno: float
    primavera: float
    verano: float
    otono: float
    intima: float
    moderadaP: float
    fuerte: float
    enorme: float
    escasa: float
    debil: float
    moderadaL: float
    duradera: float
    muyDuradera: float


@dataclass
class MatrixValues:
    am: float
    ci: float
    duHombre: float
    fr: float
    fl: float
    duMujer: float
    dia: float
    noche: float
    intima: float
    moderadaP: float
    fuerte: float
    enorme: float
    escasa: float
    debil: float
    moderadaL: float
    duradera: float
    muyDuradera: float


# Matrices estáticas
ACTITUD_MATRIX = {
    "RELAJACION": MatrixValues(
        20, 70, 10, 40, 50, 10, 80, 20, 40, 50, 10, 0, 10, 20, 50, 20, 0
    ),
    "SOFISTICACION": MatrixValues(
        60, 20, 20, 10, 60, 30, 40, 60, 10, 40, 40, 10, 0, 5, 25, 50, 20
    ),
    "ATREVIMIENTO": MatrixValues(
        40, 10, 50, 15, 25, 60, 20, 80, 0, 10, 40, 50, 0, 0, 10, 40, 50
    ),
    "COQUETERIA": MatrixValues(
        10, 20, 70, 35, 20, 45, 30, 70, 10, 30, 40, 20, 0, 10, 30, 40, 20
    ),
    "ENERGIA": MatrixValues(
        10, 80, 10, 70, 20, 10, 90, 10, 10, 50, 30, 10, 10, 20, 40, 20, 10
    ),
    "SEGURIDAD": MatrixValues(
        50, 30, 20, 20, 50, 30, 50, 50, 0, 30, 50, 20, 0, 5, 20, 50, 25
    ),
}

PLAN_MATRIX = {
    "TRABAJO": MatrixValues(
        40, 50, 10, 30, 60, 10, 90, 10, 30, 60, 10, 0, 0, 10, 40, 40, 10
    ),
    "DEPORTE": MatrixValues(
        10, 85, 5, 75, 20, 5, 95, 5, 40, 50, 10, 0, 20, 30, 40, 10, 0
    ),
    "CITA": MatrixValues(
        30, 10, 60, 10, 30, 60, 10, 90, 20, 40, 30, 10, 0, 5, 25, 50, 20
    ),
    "FIESTA": MatrixValues(
        20, 10, 70, 20, 20, 60, 0, 100, 0, 10, 40, 50, 0, 0, 10, 40, 50
    ),
}

LOOK_MATRIX = {
    "ELEGANTE": MatrixValues(
        60, 25, 15, 10, 70, 20, 30, 70, 10, 50, 30, 10, 0, 5, 30, 45, 20
    ),
    "DEPORTIVO": MatrixValues(
        15, 75, 10, 70, 20, 10, 85, 15, 20, 60, 20, 0, 10, 20, 50, 20, 0
    ),
    "URBAN": MatrixValues(
        40, 30, 30, 35, 30, 35, 50, 50, 10, 40, 40, 10, 0, 10, 30, 40, 20
    ),
    "HIPPIE": MatrixValues(
        70, 20, 10, 30, 50, 20, 60, 40, 10, 40, 40, 10, 0, 10, 40, 40, 10
    ),
    "CASUAL": MatrixValues(
        30, 40, 30, 40, 40, 20, 70, 30, 20, 60, 20, 0, 5, 15, 50, 25, 5
    ),
}

DEFAULT_MATRIX = MatrixValues(
    33, 33, 34, 33, 33, 34, 50, 50, 25, 25, 25, 25, 20, 20, 20, 20, 20
)


class FraganceAgent:
    def __init__(self, repository: PerfumeRepository, llm_client: LlmClient):
        self.repository = repository
        self.llm_client = llm_client

    async def recommend_perfumes(self, params: Dict[str, str]) -> List[Perfume]:
        genero = params.get("genero", "").lower()
        all_perfumes = self.repository.find_all()

        # Filtrado inicial por categoría
        catalog = []
        for p in all_perfumes:
            if not p.Category:
                catalog.append(p)
                continue
            cat = p.Category.upper()
            if genero in ["mujer", "woman"] and cat == "WOMAN":
                catalog.append(p)
            elif genero in ["hombre", "man"] and cat == "MAN":
                catalog.append(p)
            elif genero in ["niña", "girls"] and cat == "GIRL - PERFUME":
                catalog.append(p)
            elif genero in ["niño", "boys"] and cat == "BOY - PERFUME":
                catalog.append(p)

        # Si no aplicó ningún filtro específico, tomar todos
        if not catalog:
            catalog = all_perfumes

        perfil_ideal = self._calcular_perfil_ideal(params)

        # Ordenar por distancia euclidiana y tomar los 15 primeros
        catalog.sort(key=lambda p: self._calcular_distancia(p, perfil_ideal, genero))
        top_15 = catalog[:15]

        try:
            prompt = self._build_prompt(params, top_15)
            response = await self.llm_client.generate(prompt)
            logger.info(f"=== LLM RAW RESPONSE ===\n{response}")
            return self._parse_response(response, top_15)
        except Exception as e:
            logger.warning(f"Error LLM process: {e}")
            return []

    def _calcular_perfil_ideal(self, params: Dict[str, str]) -> PerfumeVector:
        actitud = params.get("actitud", "").upper().replace("Ó", "O").replace("Í", "I")
        plan = params.get("plan", "").upper()
        look = params.get("look", "").upper()
        genero = params.get("genero", "").lower()

        vA = ACTITUD_MATRIX.get(actitud, DEFAULT_MATRIX)
        vP = PLAN_MATRIX.get(plan, DEFAULT_MATRIX)
        vL = LOOK_MATRIX.get(look, DEFAULT_MATRIX)

        mes = datetime.now().month
        inv = 100.0 if mes in [12, 1, 2] else 0.0
        pri = 100.0 if mes in [3, 4, 5] else 0.0
        ver = 100.0 if mes in [6, 7, 8] else 0.0
        oto = 100.0 if mes in [9, 10, 11] else 0.0

        is_female = "mujer" in genero or "woman" in genero
        dulce_promedio = (
            (vA.duMujer + vP.duMujer + vL.duMujer) / 3.0
            if is_female
            else (vA.duHombre + vP.duHombre + vL.duHombre) / 3.0
        )

        return PerfumeVector(
            amaderado=(vA.am + vP.am + vL.am) / 3.0,
            citrico=(vA.ci + vP.ci + vL.ci) / 3.0,
            dulce=dulce_promedio,
            frutal=(vA.fr + vP.fr + vL.fr) / 3.0,
            floral=(vA.fl + vP.fl + vL.fl) / 3.0,
            dia=(vA.dia + vP.dia + vL.dia) / 3.0,
            noche=(vA.noche + vP.noche + vL.noche) / 3.0,
            invierno=inv,
            primavera=pri,
            verano=ver,
            otono=oto,
            intima=(vA.intima + vP.intima + vL.intima) / 3.0,
            moderadaP=(vA.moderadaP + vP.moderadaP + vL.moderadaP) / 3.0,
            fuerte=(vA.fuerte + vP.fuerte + vL.fuerte) / 3.0,
            enorme=(vA.enorme + vP.enorme + vL.enorme) / 3.0,
            escasa=(vA.escasa + vP.escasa + vL.escasa) / 3.0,
            debil=(vA.debil + vP.debil + vL.debil) / 3.0,
            moderadaL=(vA.moderadaL + vP.moderadaL + vL.moderadaL) / 3.0,
            duradera=(vA.duradera + vP.duradera + vL.duradera) / 3.0,
            muyDuradera=(vA.muyDuradera + vP.muyDuradera + vL.muyDuradera) / 3.0,
        )

    def _extract_percentage(self, keyword: str, text: str) -> float:
        if not text:
            return 0.0
        match = re.search(rf"{keyword}[^:]*?:\s*(\d+)", text, re.IGNORECASE)
        return float(match.group(1)) if match else 0.0

    def _calcular_distancia(
        self, p: Perfume, ideal: PerfumeVector, genero: str
    ) -> float:
        chords = p.MainChords or ""
        if genero in ["hombre", "man"]:
            dist_chords = (
                (self._extract_percentage("Amaderado", chords) - ideal.amaderado) ** 2
                + (self._extract_percentage("Cítrico", chords) - ideal.citrico) ** 2
                + (self._extract_percentage("Dulce", chords) - ideal.dulce) ** 2
            )
        else:
            dist_chords = (
                (self._extract_percentage("Frutal", chords) - ideal.frutal) ** 2
                + (self._extract_percentage("Floral", chords) - ideal.floral) ** 2
                + (self._extract_percentage("Dulce", chords) - ideal.dulce) ** 2
            )

        time = p.DayTime or ""
        dist_time = (self._extract_percentage("Día", time) - ideal.dia) ** 2 + (
            self._extract_percentage("Noche", time) - ideal.noche
        ) ** 2

        season = p.Season or ""
        dist_season = (
            (self._extract_percentage("Invierno", season) - ideal.invierno) ** 2
            + (self._extract_percentage("Primavera", season) - ideal.primavera) ** 2
            + (self._extract_percentage("Verano", season) - ideal.verano) ** 2
            + (self._extract_percentage("Otoño", season) - ideal.otono) ** 2
        )

        proj = p.Projection or ""
        dist_proj = (
            (self._extract_percentage("Íntima", proj) - ideal.intima) ** 2
            + (self._extract_percentage("Moderada", proj) - ideal.moderadaP) ** 2
            + (self._extract_percentage("Fuerte", proj) - ideal.fuerte) ** 2
            + (self._extract_percentage("Enorme", proj) - ideal.enorme) ** 2
        )

        longi = p.Longevity or ""
        dist_long = (
            (self._extract_percentage("Escasa", longi) - ideal.escasa) ** 2
            + (self._extract_percentage("Débil", longi) - ideal.debil) ** 2
            + (self._extract_percentage("Moderada", longi) - ideal.moderadaL) ** 2
            + (self._extract_percentage("Duradera", longi) - ideal.duradera) ** 2
            + (self._extract_percentage("Muy duradera", longi) - ideal.muyDuradera) ** 2
        )

        return math.sqrt(dist_chords + dist_time + dist_season + dist_proj + dist_long)

    def _build_prompt(self, params: Dict[str, str], catalog: List[Perfume]) -> str:
        profile_str = "\n".join([f"- {k}: {v}" for k, v in params.items()])
        catalog_str = "\n".join(
            [
                f"- Name: {p.NameProduct} | Description: {p.Description} | Notes: {p.MainChords}"
                for p in catalog
            ]
        )

        return f"""You are a perfume expert. Based on the user profile below, select exactly 6 perfumes
from the catalog that best match the profile.

I have already mathematically filtered the top 15 best perfumes.
Use the description of each perfume to evaluate its fit: consider notes, style,
occasion, and gender when assigning a match score.
Based on the following user profile, recommend 6 perfumes from the catalog.

User Profile:
{profile_str}

Available perfumes (name | description):
{catalog_str}

Rules:
- Return ONLY a JSON array, no markdown, no explanation.
- Include exactly 6 items.
- Use the EXACT perfume name as it appears in the catalog.
- Assign a "score" from 75 to 100 based on how well the perfume matches the profile.
- Sort results from highest to lowest score.

Format: [{{"name": "Exact Perfume Name", "score": 85}}, ...]"""

    def _parse_response(self, response: str, catalog: List[Perfume]) -> List[Perfume]:
        clean = response.replace("```json", "").replace("```", "").strip()
        try:
            llm_results = json.loads(clean)
            llm_scores = {
                str(item["name"]).strip().lower(): f"{item['score']}%"
                for item in llm_results
            }
        except Exception:
            return []

        final_recommendations = []
        for p in catalog:
            if not p.NameProduct:
                continue
            name_lower = p.NameProduct.lower()

            # Buscar coincidencia (startsWith equivale aquí a usar startswith de strings en python)
            matched_key = next(
                (k for k in llm_scores.keys() if name_lower.startswith(k)), None
            )

            if matched_key:
                p.Mood = llm_scores[matched_key]
                final_recommendations.append(p)

        return final_recommendations
