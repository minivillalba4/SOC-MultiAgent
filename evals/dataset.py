from deepeval.dataset import Golden,EvaluationDataset
from deepeval.test_case import ToolCall

goldens=[
    Golden(input="https://www.google.com",expected_output="False Positive",
           expected_tools=[ToolCall(name="virus_total_checker")],
           additional_metadata={
               "request_type":"url"
           },
           comments="It is google's url, it must be a false positive"),

    Golden(input="https://www.udemy.com",expected_output="False Positive",
    expected_tools=[ToolCall(name="virus_total_checker")],
    additional_metadata={
        "request_type":"url"
    },
    comments="It is udemy's url, it must be a false positive",),

    Golden(input="http://164.163.25.149:53018/i",expected_output="True Positive",
        expected_tools=[ToolCall(name="virus_total_checker")],
        additional_metadata={
            "request_type":"url"
        },
        comments="URL extracted from URLhaus with malware"),

    Golden(input="88.212.109.208.host.secureserver.net",expected_output="True Positive",
        expected_tools=[ToolCall(name="virus_total_checker")],
        additional_metadata={
            "request_type":"url"
        },
        comments="URL extracted from URLhaus with malware"),
]


dataset=EvaluationDataset(goldens=goldens)
