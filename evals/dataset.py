from deepeval.dataset import Golden,EvaluationDataset
from deepeval.test_case import ToolCall

goldens=[
    Golden(input="https://www.google.com",expected_output="Falso Positivo",
           expected_tools=[ToolCall(name="virus_total_checker")],
           additional_metadata={
               "tipo_peticion":"url"
           },
           comments="Es la url de google, debe ser falso positivo"),

    Golden(input="https://www.udemy.com",expected_output="Falso Positivo",
    expected_tools=[ToolCall(name="virus_total_checker")],
    additional_metadata={
        "tipo_peticion":"url"
    },
    comments="Es la url de udemy, debe ser falso positivo",),

    Golden(input="http://164.163.25.149:53018/i",expected_output="Verdadero Positivo",
        expected_tools=[ToolCall(name="virus_total_checker")],
        additional_metadata={
            "tipo_peticion":"url"
        },
        comments="URL extraida de URLhaus con malware"),

    Golden(input="88.212.109.208.host.secureserver.net",expected_output="Verdadero Positivo",
        expected_tools=[ToolCall(name="virus_total_checker")],
        additional_metadata={
            "tipo_peticion":"url"
        },
        comments="URL extraida de URLhaus con malware"),
]


dataset=EvaluationDataset(goldens=goldens)
