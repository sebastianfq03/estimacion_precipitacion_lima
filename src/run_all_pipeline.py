"""
Orquestador Maestro del Proyecto:
EVALUACIÓN COMPARATIVA EN ESCALA NATIVA DE PRECIPITACIÓN SATELITAL VS. ESTACIONES TERRESTRES EN LIMA REGIÓN (2020–2026)
Ejecuta secuencialmente las Fases 1, 2, 3, 4 y 5.
"""
from __future__ import annotations

import sys
import time
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from src.phase1_ingest_qc_native_extraction import run_phase1
from src.phase2_dual_evaluation_metrics import run_phase2
from src.phase3_zonification_decision_matrix import run_phase3
from src.phase4_spatial_integration_ked_uncertainty import run_phase4
from src.phase5_generate_cartography_and_report import run_phase5_figures


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    t0 = time.time()
    print("#" * 82)
    print("INICIANDO PIPELINE INTEGRAL ANA LIMA REGIÓN (ESCALA NATIVA ESTRICTA 2020-2026)")
    print("#" * 82)

    run_phase1()
    run_phase2()
    run_phase3()
    run_phase4()
    run_phase5_figures()

    elapsed = time.time() - t0
    print("\n" + "#" * 82)
    print(f"PIPELINE COMPLETADO EXITOSAMENTE EN {elapsed:.1f} SEGUNDOS.")
    print("#" * 82)


if __name__ == "__main__":
    main()
