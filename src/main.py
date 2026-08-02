from workflow import compiled_graph

REQUEST = input("IOC to analyze ")
REQUEST_TYPE = input("IOC type (ip / url / hash): ")

config = {"configurable": {"thread_id": "1"}}

response = compiled_graph.invoke({
    "request": REQUEST,
    "request_type": REQUEST_TYPE,
}, config=config)

print("==============================")
print("Classification :", response["alert_classification"])
print("Severity       :", response["alert_severity"])
print("Email sent     :", response["email_sent"])
print("==============================")
