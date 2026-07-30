"""Fase BARATA del ciclo de evals: mide lo ya grabado por grabar.py.

No importa nada de src/ ni llama a ninguna API: solo lee un JSON. Por eso
puedes cambiar metricas, umbrales o el expected_output y relanzar las veces que
quieras a coste cero. Cuando cambies un prompt del agente, regraba con
'python grabar.py --forzar'.

    python evaluar.py
"""
import os
import sys
from pathlib import Path

# deepeval imprime resultados con rich. En la consola de Windows (cp1252) el
# banner lleva caracteres que no se pueden codificar y revienta con
# UnicodeEncodeError antes de enseñarte nada.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")

# ToolCorrectnessMetric exige que esta variable exista al CONSTRUIRSE, aunque su
# calculo sea determinista y no llegue a llamar a OpenAI (comprobado: con clave
# falsa da el mismo score). Ojo: en el .env la variable se llama
# OPEN_AI_API_KEY, con un guion bajo de mas, y deepeval no la ve.
# Si algun dia usas una metrica con LLM juez (GEval, TaskCompletion...), aqui
# hara falta una clave de verdad o un modelo propio.
os.environ.setdefault("OPENAI_API_KEY", "no-se-usa-metricas-deterministas")

from deepeval import evaluate
from deepeval.dataset import EvaluationDataset, Golden
from deepeval.metrics import ExactMatchMetric, ToolCorrectnessMetric
from deepeval.test_case import LLMTestCase

CACHE = Path(__file__).resolve().parent / "cache" / "grabaciones.json"


def a_test_case(golden: Golden) -> LLMTestCase:
    """Un Golden ya grabado es un test case: solo hay que cambiarle el tipo."""
    return LLMTestCase(
        input=golden.input,
        # LLMTestCase.actual_output es str: nunca None aunque el golden lo traiga
        actual_output=golden.actual_output or "",
        expected_output=golden.expected_output,
        tools_called=golden.tools_called or [],
        expected_tools=golden.expected_tools or [],
    )


def main() -> None:
    if not CACHE.exists():
        raise SystemExit(
            f"No hay grabaciones en {CACHE}.\nEjecuta primero: python grabar.py"
        )

    dataset = EvaluationDataset()
    dataset.add_goldens_from_json_file(str(CACHE))

    evaluate(
        test_cases=[a_test_case(g) for g in dataset.goldens],
        metrics=[
            # Veredicto y severidad de una vez: expected_output es, por ejemplo,
            # "Verdadero Positivo | critica"
            ExactMatchMetric(),
            # should_exact_match=False (por defecto): comprueba que se llamaran
            # las tools esperadas, sin penalizar llamadas de mas. Ponlo a True
            # cuando quieras exigir el conjunto exacto.
            ToolCorrectnessMetric(include_reason=False),
        ],
    )


if __name__ == "__main__":
    main()
