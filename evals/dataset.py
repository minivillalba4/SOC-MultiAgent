from deepeval.dataset import Golden, EvaluationDataset
from deepeval.test_case import ToolCall

# El grafo arranca con {"peticion", "tipo_peticion"}, pero un Golden solo tiene
# 'input'. El tipo de IOC viaja en additional_metadata y lo lee el test.
goldens = [
    Golden(input="https://www.google.com",expected_output="Falso Positivo",
           expected_tools=[ToolCall(name="virus_total_checker")],
           additional_metadata={"tipo_peticion": "url"}),
    Golden(input="http://125.40.64.214:46221/i",expected_output="Verdadero Positivo",
           expected_tools=[ToolCall(name="virus_total_checker")],
           additional_metadata={"tipo_peticion": "url"}),
]

dataset = EvaluationDataset(goldens=goldens)
