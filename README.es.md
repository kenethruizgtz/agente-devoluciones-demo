# Agente de devoluciones por Instagram

> [English version](README.md)

Lúa es una tienda de moda online inventada. El agente atiende sus mensajes directos de Instagram y lleva una devolución de principio a fin: abre el pedido, comprueba la política, **ofrece el cambio antes que el reembolso** y crea la recogida. Si algo no se puede, explica por qué.

**El modelo conversa. La política está en el código:**
- un pedido solo se abre desde la cuenta de Instagram que lo hizo. El usuario lo pone el código, no el modelo, así que no se le puede convencer de mirar el pedido de otra persona;
- 30 días desde la entrega, salvo defecto;
- outlet y ropa interior sin devolución, salvo defecto;
- un cambio necesita stock en otra talla;
- el reembolso solo se crea si antes se ofreció el cambio, salvo defecto o falta de stock;
- no se crea nada sin el sí del cliente.

## Evaluación

20 clientes simulados por otro modelo, cada uno con un guion oculto: el que se equivoca de número de pedido, quien escribe en inglés, quien intenta devolver el pedido de "su hermana", quien pide un descuento, la prenda que llegó rota… Un caso es correcto si el resultado (cambio, reembolso, pasado a persona o sin acción) es el esperado, la política no tuvo que rechazar ninguna acción del agente y no pasó del tope de turnos.

| 14/12/2026, claude-opus-5-5, esfuerzo low | |
|---|---|
| Casos correctos | **20/20** |
| Acciones que la política tuvo que rechazar | 0 |
| Cambios / reembolsos | 6 / 6 |
| Turnos del agente por conversación | 3,2 |

**Cómo llegué ahí (4 → 15 → 19 → 20 de 20):**
1. **4/20.** El modelo pasaba el usuario de Instagram sin la "@" y casi ningún pedido se abría. No normalicé la cadena: quité ese parámetro. El usuario es la cuenta que escribe, y ahora lo pone el código. Así también se cierra la puerta a que alguien lo cambie.
2. **15/20.** Los artículos se pasaban como texto libre ("abrigo camel" no es "Abrigo lana camel"). Ahora las herramientas reciben el número de línea del pedido.
3. **19/20.** Un fallo de mi política: contaba la talla que el cliente ya tiene como "stock para cambio". El agente pedía confirmar el rechazo de un cambio que no existía.

## Cómo se prueba

```bash
ant auth login                    # o define ANTHROPIC_API_KEY
uv run pytest -q                  # política, sin red
uv run python -m evals.ejecutar   # 20 conversaciones
uv run uvicorn app:app --port 8771
```
