import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from types import ModuleType
from typing import Any

from langchain_core.callbacks import BaseCallbackHandler
from langgraph.checkpoint.memory import MemorySaver

SRC = Path(__file__).resolve().parent.parent / "src"


def _cargar_modulo(nombre: str) -> ModuleType:
    """Carga src/<nombre>.py desde su ruta y lo registra en sys.modules con su
    nombre plano. src/ usa imports planos internos (from agents import ...),
    asi que hay que cargarlos en orden de dependencias para que esos imports
    encuentren el modulo ya registrado."""
    spec = importlib.util.spec_from_file_location(nombre, SRC / f"{nombre}.py")
    modulo = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = modulo  # visible para los imports internos de src
    spec.loader.exec_module(modulo)
    return modulo


# Orden de dependencias: tools necesita config; agents necesita tools, config
# y schema; executor necesita agents y tools; workflow necesita executor.
for _nombre in ["config", "schema", "tools", "agents", "executor", "workflow"]:
    _cargar_modulo(_nombre)

# Ya estan en sys.modules gracias al bucle de arriba: estos imports planos
# resuelven sin tocar sys.path
from config import RAIZ
from workflow import graph

CACHE = RAIZ / "evals" / "cache" / "grabaciones.json"
ESPERA_ENTRE_GOLDENS = 20  # respiro para no ahogar los free tiers de Gemini/VT/Tavily

# Mismo cableado que produccion, pero cortado ANTES del nodo de email.
# invoke() se pausa en "Envio Email" y, como nunca lo reanudamos,
# no se manda ningun correo real. El estado devuelto ya trae la
# clasificacion, la severidad y la justificacion.
app = graph.compile(
    checkpointer=MemorySaver(),
    interrupt_before=["Envio Email"],
)


class GrabadorDeHerramientas(BaseCallbackHandler):
    """Captura nombre, entrada y salida de cada tool call del agente."""

    def __init__(self) -> None:
        self.llamadas: list[dict[str, Any]] = []
        self._pendientes: dict[str, dict[str, Any]] = {}

    def on_tool_start(self, serialized, input_str, run_id=None, **kwargs):
        llamada = {
            # serialized suele traer el nombre, pero segun la version de
            # LangChain puede llegar vacio y venir por kwargs. Fallback gratis:
            "nombre_tool": (serialized or {}).get("name") or kwargs.get("name") or "desconocida",
            "argumentos": input_str,
            "salida": None,
        }
        self.llamadas.append(llamada)
        if run_id is not None:
            self._pendientes[str(run_id)] = llamada

    def on_tool_end(self, output, run_id=None, **kwargs):
        # Empareja la salida con su llamada por run_id (las tools pueden solaparse)
        llamada = self._pendientes.pop(str(run_id), None) if run_id else None
        if llamada is None and self.llamadas:
            llamada = self.llamadas[-1]
        if llamada is not None:
            llamada["salida"] = str(output)[:2000]

    def on_tool_error(self, error, run_id=None, **kwargs):
        llamada = self._pendientes.pop(str(run_id), None) if run_id else None
        if llamada is None and self.llamadas:
            llamada = self.llamadas[-1]
        if llamada is not None:
            llamada["salida"] = f"ERROR: {error}"


def ejecutar_golden(golden) -> tuple[dict, list[dict]]:
    grabador = GrabadorDeHerramientas()
    estado_inicial = {
        "peticion": golden.input,
        # additional_metadata es Optional en Golden: una fila de CSV con la
        # celda vacia llega como None y el .get() reventaria
        "tipo_peticion": (golden.additional_metadata or {}).get("tipo_peticion", "url"),
    }
    # Los callbacks del config se propagan a los agentes invocados dentro de los nodos.
    # Con interrupt_before el invoke vuelve pausado antes de "Envio Email".
    resultado = app.invoke(
        estado_inicial,
        config={
            "callbacks": [grabador],
            # MemorySaver exige thread_id en cada invocacion
            "configurable": {"thread_id": f"eval-{abs(hash(golden.input))}"},
        },
    )

    # Si interrupt_before no devolviera el estado poblado, mejor saberlo en el
    # golden 1 que en el 50. main() captura la excepcion, no guarda registro,
    # y el golden se reintenta en el siguiente run.
    if resultado.get("clasificacion_alerta") is None:
        raise RuntimeError(
            f"El grafo no devolvio clasificacion. Claves recibidas: {list(resultado)}"
        )

    return resultado, grabador.llamadas


def _como_lista(valor) -> list:
    """Normaliza a lista. Golden.expected_tools es Optional[List[ToolCall]],
    asi que el unico caso real es None -> []."""
    if valor is None:
        return []
    return valor if isinstance(valor, list) else [valor]


def construir_registro(golden, resultado: dict, llamadas: list[dict]) -> dict:
    return {
        "input": golden.input,
        "expected_output": golden.expected_output,
        "expected_tools": [t.name for t in _como_lista(golden.expected_tools)],
        "metadata": golden.additional_metadata,
        "actual_output": resultado.get("clasificacion_alerta"),
        "severidad": resultado.get("severidad_alerta"),
        "justificacion": resultado.get("justificacion_clasificacion"),
        "tools_called": [l["nombre_tool"] for l in llamadas],
        "llamadas_detalle": llamadas,
        "grabado_en": datetime.now(timezone.utc).isoformat(),
    }


def cargar_cache() -> list[dict]:
    if CACHE.exists():
        return json.loads(CACHE.read_text(encoding="utf-8"))
    return []


def guardar_cache(registros: list[dict]) -> None:
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(
        json.dumps(registros, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
