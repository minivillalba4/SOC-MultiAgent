import argparse
import time

from dataset import GOLDENS
from grabador import (
    CACHE,
    ESPERA_ENTRE_GOLDENS,
    cargar_cache,
    construir_registro,
    ejecutar_golden,
    guardar_cache,
)


def main() -> None:
    parser = argparse.ArgumentParser(description="Graba las salidas del grafo para los goldens")
    parser.add_argument("--forzar", action="store_true",
                        help="Regraba aunque el golden ya este en cache")
    args = parser.parse_args()

    grabaciones = [] if args.forzar else cargar_cache()
    ya_grabados = {r["input"] for r in grabaciones}

    pendientes = [g for g in GOLDENS if g.input not in ya_grabados]
    print(f"{len(pendientes)} goldens por grabar, {len(ya_grabados)} ya en cache")

    for i, golden in enumerate(pendientes):
        print(f"[{i + 1}/{len(pendientes)}] {golden.input}")
        try:
            resultado, llamadas = ejecutar_golden(golden)
            grabaciones.append(construir_registro(golden, resultado, llamadas))
            # Guardar tras CADA golden: si revienta a la mitad no pierdes lo anterior
            guardar_cache(grabaciones)
            print(f"  -> {resultado.get('clasificacion_alerta')} "
                  f"| tools: {[l['nombre_tool'] for l in llamadas]}")
        except Exception as e:
            print(f"  ERROR, sigo con el siguiente: {e}")
        if i < len(pendientes) - 1:  # no dormir despues del ultimo
            time.sleep(ESPERA_ENTRE_GOLDENS)

    print(f"Hecho. {len(grabaciones)} grabaciones en {CACHE}")


if __name__ == "__main__":
    main()
