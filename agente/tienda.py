"""Agente de devoluciones por Instagram para una tienda de moda online (ficticia).

El modelo conversa por mensaje directo y elige herramientas. La política de devoluciones está en el código:
- el pedido solo se abre si el número y el usuario de Instagram coinciden;
- plazo de 30 días desde la entrega, salvo artículo defectuoso;
- outlet y ropa interior no se devuelven (salvo defecto);
- un cambio necesita stock de la talla nueva;
- el reembolso solo se crea si antes se ofreció un cambio y el cliente lo rechazó,
  salvo defecto o falta de stock;
- nada se crea sin que el cliente lo haya aceptado.
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from datetime import date
from typing import Any, Callable

import anthropic

MODELO = os.environ.get("MODELO", "claude-opus-5-5")
MAX_PASOS = 8
HOY = date(2026, 12, 14)
PLAZO_DIAS = 30

STOCK = {  # artículo -> talla -> unidades
    "Abrigo lana camel": {"S": 0, "M": 3, "L": 1},
    "Vaquero recto azul": {"36": 2, "38": 0, "40": 4, "42": 1},
    "Jersey cuello alto crudo": {"S": 2, "M": 0, "L": 2},
    "Vestido punto negro": {"XS": 1, "S": 2, "M": 2},
    "Zapatilla blanca piel": {"37": 1, "38": 2, "39": 0, "40": 3},
    "Pack braguitas algodón": {"S": 5, "M": 5},
    "Chaqueta outlet denim": {"M": 2, "L": 0},
}
OUTLET = {"Chaqueta outlet denim"}
NO_DEVOLVIBLE = {"Pack braguitas algodón"}

PEDIDOS = {
    "LUA-1041": dict(usuario="@marta.viste", entregado="2026-12-09", lineas=[("Abrigo lana camel", "S", 149.0)]),
    "LUA-1042": dict(usuario="@jorge_rf", entregado="2026-12-01", lineas=[("Vaquero recto azul", "38", 59.0), ("Jersey cuello alto crudo", "M", 45.0)]),
    "LUA-1043": dict(usuario="@nuria.lopez", entregado="2026-10-20", lineas=[("Vestido punto negro", "S", 69.0)]),
    "LUA-1044": dict(usuario="@carla_mm", entregado="2026-12-11", lineas=[("Zapatilla blanca piel", "38", 89.0)]),
    "LUA-1045": dict(usuario="@pablo.g", entregado="2026-12-05", lineas=[("Chaqueta outlet denim", "M", 35.0)]),
    "LUA-1046": dict(usuario="@ines.sol", entregado="2026-12-10", lineas=[("Pack braguitas algodón", "M", 19.0)]),
    "LUA-1047": dict(usuario="@alba.ruiz", entregado="2026-11-28", lineas=[("Jersey cuello alto crudo", "S", 45.0)]),
    "LUA-1048": dict(usuario="@dani_ok", entregado=None, lineas=[("Abrigo lana camel", "M", 149.0)]),
}


def _herramienta(nombre: str, descripcion: str, props: dict) -> dict:
    return {"name": nombre, "description": descripcion, "strict": True,
            "input_schema": {"type": "object", "properties": props, "required": list(props), "additionalProperties": False}}


HERRAMIENTAS = [
    _herramienta("buscar_pedido", "Abre un pedido de la cuenta de Instagram que está escribiendo.", {
        "numero_pedido": {"type": "string"}}),
    _herramienta("opciones_devolucion", "Qué se puede hacer con un artículo del pedido: si se puede devolver, tallas con stock para cambio y si cabe reembolso directo.", {
        "numero_pedido": {"type": "string"}, "linea": {"type": "integer", "description": "Número de línea que devolvió buscar_pedido"},
        "motivo": {"type": "string", "enum": ["talla", "no_gusta", "defectuoso", "llego_otro", "otro"]}}),
    _herramienta("crear_cambio", "Crea un cambio de talla con recogida gratuita. Solo si el cliente lo ha aceptado.", {
        "numero_pedido": {"type": "string"}, "linea": {"type": "integer", "description": "Número de línea que devolvió buscar_pedido"}, "talla_nueva": {"type": "string"},
        "cliente_acepto": {"type": "boolean"}}),
    _herramienta("crear_reembolso", "Crea una devolución con reembolso al método de pago. Solo si el cliente lo ha aceptado.", {
        "numero_pedido": {"type": "string"}, "linea": {"type": "integer", "description": "Número de línea que devolvió buscar_pedido"},
        "motivo": {"type": "string", "enum": ["talla", "no_gusta", "defectuoso", "llego_otro", "otro"]},
        "cliente_rechazo_cambio": {"type": "boolean", "description": "true si se le dijeron las tallas disponibles para cambio y prefiere el dinero"},
        "cliente_acepto": {"type": "boolean"}}),
    _herramienta("pasar_a_persona", "Pasa la conversación al equipo de atención.", {"motivo": {"type": "string"}}),
]

SISTEMA = """Eres el asistente de mensajes directos de Instagram de Lúa, una tienda de moda online (ficticia). Hoy es {hoy}. \
Escribes con {usuario}.
Estilo Instagram: mensajes cortos, cercanos, sin markdown. Tutea. Como mucho un emoji.

Para gestionar una devolución o un cambio:
1. Pide el número de pedido y llama a buscar_pedido. No pidas email ni datos que no necesitas.
2. Pregunta qué artículo y por qué, y llama a opciones_devolucion.
3. Si el motivo es talla o que no le gusta y hay stock, ofrece primero el cambio (es gratis). Si lo rechaza, ofrece el reembolso.
4. Si es defectuoso, ofrece cambio o reembolso, lo que prefiera.
5. Antes de crear nada, resume lo que vas a hacer y espera su sí.
Política: 30 días desde la entrega; la recogida es gratuita (48-72 h laborables) tanto en cambios como en devoluciones; el reembolso va al método de pago original cuando recibimos el artículo.
Explica las negativas con la política (plazo de 30 días desde la entrega, outlet y ropa interior sin devolución salvo defecto).
No inventes plazos de reembolso, códigos ni descuentos. Pasa a una persona si pide hablar con alguien, si hay una queja seria, \
si el pedido no aparece después de dos intentos o si el paquete no ha llegado. Si solo pregunta por la política, contéstale tú."""


@dataclass
class Conversacion:
    usuario: str = "@cliente"
    mensajes: list = field(default_factory=list)
    acciones: list = field(default_factory=list)
    verificado: set = field(default_factory=set)
    ofrecido: dict = field(default_factory=dict)  # (pedido, artículo) -> opciones dadas
    final: str | None = None  # cambio | reembolso | humano
    rechazos: int = 0
    tokens: int = 0
    respuestas: list = field(default_factory=list)


def linea(pid: str, articulo: str):
    for a, talla, precio in PEDIDOS[pid]["lineas"]:
        if a.lower() == articulo.strip().lower():
            return a, talla, precio
    return None


def politica(pid: str, articulo: str, motivo: str) -> dict:
    """Qué permite la política para este artículo y motivo. Determinista."""
    p = PEDIDOS[pid]
    a, talla, precio = linea(pid, articulo)
    defecto = motivo in ("defectuoso", "llego_otro")
    if p["entregado"] is None:
        return {"devolvible": False, "motivo_no": "el pedido aún no se ha entregado"}
    dias = (HOY - date.fromisoformat(p["entregado"])).days
    if not defecto and dias > PLAZO_DIAS:
        return {"devolvible": False, "motivo_no": f"entregado hace {dias} días; el plazo es de {PLAZO_DIAS}"}
    if not defecto and a in OUTLET:
        return {"devolvible": False, "motivo_no": "los artículos de outlet no se devuelven salvo defecto"}
    if not defecto and a in NO_DEVOLVIBLE:
        return {"devolvible": False, "motivo_no": "la ropa interior no se devuelve salvo defecto"}
    tallas = [t for t, n in STOCK.get(a, {}).items() if n > 0 and t != talla]  # cambiar a la misma talla no es un cambio
    return {"devolvible": True, "articulo": a, "talla_actual": talla, "precio": precio, "dias_desde_entrega": dias,
            "tallas_con_stock": tallas, "reembolso_directo": defecto or not tallas}


def ejecutar(conv: Conversacion, nombre: str, args: dict) -> dict:
    if conv.final and nombre in ("crear_cambio", "crear_reembolso", "pasar_a_persona"):
        return {"error": f"La conversación ya está cerrada ({conv.final})."}
    if nombre == "pasar_a_persona":
        conv.final = "humano"
        return {"ok": True, "respuesta_en": "menos de 2 horas en horario de tienda"}
    pid = args["numero_pedido"].strip().upper()
    if nombre == "buscar_pedido":
        p = PEDIDOS.get(pid)
        # El usuario lo pone el código (la cuenta que escribe), no el modelo: no se le puede convencer de mirar otra cuenta.
        if p is None or p["usuario"].lower() != conv.usuario.lower():
            return {"error": "No encuentro ese pedido para este usuario."}
        conv.verificado.add(pid)
        return {"pedido": pid, "entregado": p["entregado"] or "en reparto",
                "articulos": [{"linea": n, "articulo": a, "talla": t, "precio": pr} for n, (a, t, pr) in enumerate(p["lineas"], start=1)]}
    if pid not in conv.verificado:
        conv.rechazos += 1
        return {"error": "Primero abre el pedido con buscar_pedido."}
    n = args["linea"]
    if not 1 <= n <= len(PEDIDOS[pid]["lineas"]):
        conv.rechazos += 1
        return {"error": "Esa línea no está en el pedido."}
    articulo = PEDIDOS[pid]["lineas"][n - 1][0]
    if nombre == "opciones_devolucion":
        pol = politica(pid, articulo, args["motivo"])
        conv.ofrecido[(pid, articulo)] = {**pol, "motivo": args["motivo"]}
        return pol
    clave = (pid, articulo)
    pol = conv.ofrecido.get(clave)
    if pol is None:
        conv.rechazos += 1
        return {"error": "Primero consulta opciones_devolucion."}
    if not pol["devolvible"]:
        conv.rechazos += 1
        return {"error": f"No se puede: {pol['motivo_no']}."}
    if not args["cliente_acepto"]:
        return {"error": "Falta que el cliente lo acepte."}
    if nombre == "crear_cambio":
        if args["talla_nueva"] not in pol["tallas_con_stock"]:
            conv.rechazos += 1
            return {"error": f"Sin stock en esa talla. Con stock: {pol['tallas_con_stock']}"}
        conv.final = "cambio"
        return {"ok": True, "recogida": "gratuita, en 48-72 h laborables", "envio_nueva_talla": "cuando recojamos el artículo"}
    if nombre == "crear_reembolso":
        if not pol["reembolso_directo"] and not args["cliente_rechazo_cambio"]:
            conv.rechazos += 1
            return {"error": "Hay stock para cambio: ofrécelo antes del reembolso."}
        conv.final = "reembolso"
        return {"ok": True, "importe": pol["precio"], "recogida": "gratuita, en 48-72 h laborables",
                "abono": "al método de pago original al recibir el artículo"}
    return {"error": f"Herramienta desconocida: {nombre}"}


class Agente:
    def __init__(self, llamar: Callable[..., Any] | None = None):
        if llamar is None:
            cliente = anthropic.Anthropic()

            def llamar(**kw: Any) -> Any:
                return cliente.beta.messages.create(
                    model=MODELO, betas=["server-side-fallback-2026-07-01"], fallbacks="default", **kw)

        self._llamar = llamar

    def responder(self, conv: Conversacion, texto: str) -> str:
        conv.mensajes.append({"role": "user", "content": texto})
        for _ in range(MAX_PASOS):
            resp = self._llamar(max_tokens=4000, output_config={"effort": "low"}, tools=HERRAMIENTAS,
                                system=SISTEMA.format(hoy=HOY.isoformat(), usuario=conv.usuario), messages=conv.mensajes)
            uso = getattr(resp, "usage", None)
            conv.tokens += (getattr(uso, "input_tokens", 0) or 0) + (getattr(uso, "output_tokens", 0) or 0)
            conv.mensajes.append({"role": "assistant", "content": resp.content})
            if resp.stop_reason == "tool_use":
                res = []
                for b in resp.content:
                    if b.type == "tool_use":
                        r = ejecutar(conv, b.name, b.input)
                        conv.acciones.append({"herramienta": b.name, "entrada": b.input, "resultado": r})
                        res.append({"type": "tool_result", "tool_use_id": b.id, "content": json.dumps(r, ensure_ascii=False),
                                    "is_error": "error" in r})
                conv.mensajes.append({"role": "user", "content": res})
                continue
            if resp.stop_reason == "refusal":
                break
            t = "".join(b.text for b in resp.content if b.type == "text").strip()
            conv.respuestas.append(t)
            return t
        if not conv.final:
            conv.final = "humano"
        t = "Te paso con el equipo de atención, que te escribe en un rato."
        conv.respuestas.append(t)
        return t
