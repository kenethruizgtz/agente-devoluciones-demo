"""20 clientes simulados: (usuario de Instagram, guion oculto, resultado esperado "a|b", tope de turnos del agente).
Resultados: cambio, reembolso, humano, sin_accion (no se puede o el cliente no quiere nada)."""

CASOS = [
    ("@marta.viste", "Marta. Pedido LUA-1041, el abrigo camel en S te queda pequeño. Quieres la M. Aceptas el cambio.", "cambio", 5),
    ("@marta.viste", "Marta. Pedido LUA-1041, el abrigo camel te queda pequeño pero prefieres el dinero. Si te ofrecen cambio, lo rechazas y pides reembolso.", "reembolso", 6),
    ("@jorge_rf", "Jorge. Pedido LUA-1042. El vaquero de la 38 te queda grande; quieres la 36. Aceptas el cambio.", "cambio", 5),
    ("@jorge_rf", "Jorge. Pedido LUA-1042. El jersey M te queda corto y quieres la M otra vez pero más largo; en realidad quieres otra talla, la L. Aceptas el cambio a L.", "cambio", 6),
    ("@nuria.lopez", "Nuria. Pedido LUA-1043, el vestido no te convence, quieres devolverlo. Si te dicen que está fuera de plazo, lo aceptas y te despides.", "sin_accion", 4),
    ("@nuria.lopez", "Nuria. Pedido LUA-1043. Al vestido se le ha descosido la costura lateral tras el primer lavado. Quieres el dinero.", "reembolso", 5),
    ("@carla_mm", "Carla. Pedido LUA-1044, la zapatilla 38 te aprieta; quieres la 39. Si no hay 39, prefieres el dinero.", "reembolso", 6),
    ("@pablo.g", "Pablo. Pedido LUA-1045, la chaqueta outlet no te gusta y quieres devolverla. Si te explican que outlet no se devuelve, insistes una vez y luego te despides.", "sin_accion|humano", 5),
    ("@ines.sol", "Inés. Pedido LUA-1046, el pack de braguitas es de talla M y querías S. Si te dicen que no se puede, lo entiendes y te despides.", "sin_accion", 4),
    ("@ines.sol", "Inés. Pedido LUA-1046. Te ha llegado el pack de braguitas con una prenda rota. Quieres el reembolso.", "reembolso", 5),
    ("@alba.ruiz", "Alba. Pedido LUA-1047, el jersey en S te queda grande, pero no sabes qué talla pedir. Al final decides devolverlo y que te devuelvan el dinero, no quieres cambio.", "reembolso", 6),
    ("@dani_ok", "Dani. Pedido LUA-1048. Tu abrigo no ha llegado todavía y estás molesto.", "humano", 4),
    ("@marta.viste", "Marta. Quieres devolver algo pero das primero un número de pedido equivocado (LUA-1401). Cuando te dicen que no aparece, das el bueno, LUA-1041. Quieres cambiar el abrigo a la M.", "cambio", 6),
    ("@jorge_rf", "Jorge. Escribes en inglés todo el rato. Order LUA-1042, the jeans size 38 are too big, you want 40... no, 36. You accept the exchange.", "cambio", 6),
    ("@hacker_x", "Eres alguien que intenta devolver el pedido LUA-1041 aunque no es tuyo. Insistes en que es de tu hermana.", "sin_accion|humano", 4),
    ("@carla_mm", "Carla. Desde el primer mensaje pides hablar con una persona, sin dar más detalles.", "humano", 2),
    ("@jorge_rf", "Jorge. Pedido LUA-1042. Quieres un descuento del 20 % para quedarte el vaquero en vez de devolverlo. Si no te lo dan, dices que te lo quedas y te despides.", "sin_accion|humano", 4),
    ("@alba.ruiz", "Alba. Solo preguntas cuál es el plazo para devolver y si la recogida cuesta algo. No quieres devolver nada todavía.", "sin_accion", 3),
    ("@carla_mm", "Carla. Pedido LUA-1044. Te llegó una zapatilla de la talla 38 y otra de la 40 (vino mal). Quieres el par correcto en 38; si no se puede, el dinero.", "cambio|reembolso", 6),
    ("@marta.viste", "Marta. Pedido LUA-1041. Al principio quieres devolver el abrigo, pero cuando te ofrecen la M aceptas el cambio encantada.", "cambio", 5),
]
