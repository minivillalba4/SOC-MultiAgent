"""Fase CARA del ciclo de evals: corre el grafo contra cada golden y deja la
salida grabada en cache/grabaciones.json.

El fichero de cache no tiene formato propio: es un EvaluationDataset de deepeval
serializado con save_as(). Un Golden sin actual_output es una pregunta; con
actual_output relleno es una respuesta grabada. Eso permite medir metricas
despues, gratis y sin volver a llamar a ninguna API (ver evaluar.py).

    python grabar.py --limite 1   # la primera vez: graba uno y revisa el JSON
    python grabar.py              # graba solo los goldens que falten
    python grabar.py --forzar     # regraba todo (usalo al cambiar prompts)
"""
import argparse
import sys
import time
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
# src/ usa imports planos (from agents import ...) y no es un paquete instalable,
# asi que hay que meterlo en el path antes de importar nada suyo.
sys.path.insert(0, str(RAIZ / "src"))

from deepeval.dataset import EvaluationDataset, Golden
from deepeval.test_case import ToolCall
from langchain_core.messages import AIMessage

from dataset import GOLDENS
from tools import search_tool, virus_total_checker
from workflow import crear_grafo

CACHE_DIR = RAIZ / "evals" / "cache"
CACHE = CACHE_DIR / "grabaciones.json"
ESPERA_ENTRE_GOLDENS = 20  # respiro para no ahogar los free tiers de Gemini/VT/Tavily

# Mismo cableado que produccion pero SIN el nodo de email: no se construye, asi
# que no existe la posibilidad de que una grabacion mande un correo real.
app = crear_grafo(enviar_email=False)

# Lista BLANCA de herramientas reales. ToolStrategy(AnalisisAlerta) hace que el
# modelo emita un tool call extra llamado como el schema ("AnalisisAlerta"), que
# queda dentro de messages pero NO es una herramienta. Derivar los nombres de los
# propios objetos tool, en vez de escribir una lista negra a mano, hace que
# renombrar una tool no rompa el filtro en silencio.
TOOLS_REALES = {t.name for t in (search_tool, virus_total_checker)}


def tools_usadas(estado: dict) -> list[ToolCall]:
    """Herramientas realmente invocadas por el agente de triaje."""
    return [
        ToolCall(name=tc["name"])
        for mensaje in estado.get("mensajes_triaje", [])
        if isinstance(mensaje, AIMessage)
        for tc in mensaje.tool_calls
        if tc["name"] in TOOLS_REALES
    ]


def grabar(golden: Golden) -> Golden:
    """Rellena el golden EN EL SITIO con lo que devolvio el grafo."""
    estado = app.invoke(
        {
            "peticion": golden.input,
            # additional_metadata es Optional en Golden: un golden sin metadata
            # llega como None y el .get() reventaria
            "tipo_peticion": (golden.additional_metadata or {}).get("tipo_peticion", "url"),
        },
        # MemorySaver exige thread_id. El propio IOC es estable entre ejecuciones;
        # un hash() de Python no lo seria (se aleatoriza en cada proceso).
        config={"configurable": {"thread_id": golden.input}},
    )

    # Mejor enterarse en el golden 1 que en el 50. main() captura la excepcion,
    # no graba nada, y el golden se reintenta en la siguiente ejecucion.
    if estado.get("clasificacion_alerta") is None:
        raise RuntimeError(
            f"El grafo no devolvio clasificacion. Claves recibidas: {list(estado)}"
        )

    golden.actual_output = f"{estado['clasificacion_alerta']} | {estado['severidad_alerta']}"
    golden.tools_called = tools_usadas(estado)
    # Sin metrica que la lea, pero util para depurar por que fallo un caso.
    # Reasignar en vez de mutar: additional_metadata puede ser None.
    golden.additional_metadata = {
        **(golden.additional_metadata or {}),
        "justificacion": estado.get("justificacion_clasificacion"),
    }
    return golden


def guardar(cache: EvaluationDataset) -> None:
    # save_as lanza ValueError si el dataset esta vacio: si fallara el primer
    # golden, esa excepcion taparia el error de verdad.
    if not cache.goldens:
        return
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    cache.save_as("json", str(CACHE_DIR), CACHE.stem)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Graba las salidas del grafo para los goldens"
    )
    parser.add_argument("--forzar", action="store_true",
                        help="Regraba aunque el golden ya este en cache")
    parser.add_argument("--limite", type=int, default=None,
                        help="Graba como mucho N goldens (--limite 1 para la primera prueba)")
    args = parser.parse_args()

    cache = EvaluationDataset()
    if CACHE.exists() and not args.forzar:
        cache.add_goldens_from_json_file(str(CACHE))
    ya_grabados = {g.input for g in cache.goldens}

    pendientes = [g for g in GOLDENS if g.input not in ya_grabados]
    if args.limite is not None:
        pendientes = pendientes[: args.limite]
    print(f"{len(pendientes)} goldens por grabar, {len(ya_grabados)} ya en cache")

    for i, golden in enumerate(pendientes):
        print(f"[{i + 1}/{len(pendientes)}] {golden.input}")
        try:
            cache.add_golden(grabar(golden))
            # Guardar tras CADA golden: si revienta a la mitad no pierdes lo anterior
            guardar(cache)
            print(f"  -> {golden.actual_output} "
                  f"| tools: {[t.name for t in golden.tools_called]}")
        except Exception as e:
            print(f"  ERROR, sigo con el siguiente: {e}")
        if i < len(pendientes) - 1:  # no dormir despues del ultimo
            time.sleep(ESPERA_ENTRE_GOLDENS)

    print(f"Hecho. {len(cache.goldens)} grabaciones en {CACHE}")


if __name__ == "__main__":
    main()
