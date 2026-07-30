from deepeval.test_case import LLMTestCase, ToolCall

from grabador import cargar_cache


def registro_a_test_case(registro: dict) -> LLMTestCase:
    """Convierte una fila de grabaciones.json en un LLMTestCase listo para medir."""
    return LLMTestCase(
        input=registro["input"],
        # LLMTestCase.actual_output es str: nunca None aunque el registro lo traiga
        actual_output=registro["actual_output"] or "",
        expected_output=registro["expected_output"],
        tools_called=[ToolCall(name=n) for n in registro["tools_called"]],
        expected_tools=[ToolCall(name=n) for n in registro["expected_tools"]],
        metadata={
            **(registro["metadata"] or {}),        # tipo_peticion + severidad esperada
            "severidad_real": registro["severidad"],  # la que devolvio el pipeline
        },
    )


def cargar_test_cases() -> list[LLMTestCase]:
    """Lee la cache y devuelve los test cases SIN llamar a ninguna API."""
    return [registro_a_test_case(r) for r in cargar_cache()]
