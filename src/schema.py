from typing import Literal
from pydantic import BaseModel,Field

class PeticionIOC(BaseModel):
    peticion: str = Field(description="El IOC concreto que se ha analizado, tal y como se envio a VirusTotal (por ejemplo '8.8.8.8', 'https://ejemplo.com' o un hash SHA-256)")
    tipo_peticion: Literal['ip', 'url', 'hash'] = Field(description="Tipo del IOC analizado: 'ip', 'url' o 'hash'")


class ioc(PeticionIOC):
    maliciosos: int = Field(description="Numero de motores antivirus de VirusTotal que han marcado el IOC como malicioso")
    sospechosos: int = Field(description="Numero de motores que lo han marcado como sospechoso sin llegar a malicioso")
    inofensivos: int = Field(description="Numero de motores que lo han marcado como inofensivo o limpio")
    sin_detectar: int = Field(description="Numero de motores que no han detectado nada sobre el IOC")
    total: int = Field(description="Numero total de motores que han analizado el IOC. Debe ser la suma de los cuatro campos anteriores")


class AnalisisAlerta(BaseModel):
    alertas:list[ioc]=Field(description="Un elemento por cada IOC extraido de la alerta y analizado con virus_total_checker. Si un IOC no se pudo consultar, no lo incluyas aqui y menciona el fallo en la justificacion")
    clasificacion_alerta:Literal["Falso Positivo","Verdadero Positivo"]=Field(description="Veredicto del triaje. Marca 'Verdadero Positivo' si hay evidencia real de amenaza en los resultados de las herramientas. Ante evidencia contradictoria, prima la deteccion")
    severidad:Literal["baja","media","alta","critica"]=Field(description="Severidad de la alerta segun el numero de detecciones maliciosas, el tipo de amenaza y su capacidad de propagacion. Si la clasificacion es 'Falso Positivo', usa 'baja'")
    justificacion:list[str]=Field(description="""Enumera los motivos que han hecho que esta alerta sea clasificada como falso positivo o verdadero positivo, teniendo el tipo de severidad que tiene,
    adjuntando las referencias de VirusTotal y de Tavily que te han llevado a ese razonamiento""")


class TratamientoAlerta(BaseModel):
    medidas_cp:str=Field(description="Medidas de contencion aplicables de forma inmediata por el equipo de seguridad (bloqueos, aislamiento de equipos, revocacion de credenciales). Deben ser accionables y concretas, no genericas")
    medidas_lp:str=Field(description="Medidas de fortalecimiento a largo plazo para evitar que la amenaza se repita (cambios de arquitectura, politicas, hardening, formacion). Distinguelas claramente de las de contencion inmediata")
    justificacion:list[str]=Field(description="""Enumera los motivos por los cuales le van a llevar a cabo las acciones correctivas a largo plazo y a corto plazo que has propuesto,
    adjuntando tambien la referencia a la busqueda web TavilySearch como referencia para fundamentar tu razonamiento""")


class NotificacionAlerta(BaseModel):
    destinatario:str=Field(description="Direccion de correo a la que se ha enviado el informe del incidente")
    cuerpo_email:str=Field(description="Contenido completo del email tal y como se envio, sin reescribir ni resumir")
