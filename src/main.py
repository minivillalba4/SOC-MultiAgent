from workflow import compiled_graph

PETICION = input("IOC a analizar ")
TIPO_PETICION = input("Tipo de IOC (ip / url / hash): ")

config = {"configurable": {"thread_id": "1"}}

respuesta = compiled_graph.invoke({
    "peticion": PETICION,
    "tipo_peticion": TIPO_PETICION,
}, config=config)

print("==============================")
print("Clasificacion :", respuesta["clasificacion_alerta"])
print("Severidad     :", respuesta["severidad_alerta"])
print("Email enviado :", respuesta["email_enviado"])
print("==============================")