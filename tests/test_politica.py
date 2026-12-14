from agente.tienda import Conversacion, ejecutar, politica


def abierto(pid="LUA-1041", usuario="@marta.viste"):
    c = Conversacion(usuario=usuario)
    assert "error" not in ejecutar(c, "buscar_pedido", {"numero_pedido": pid})
    return c


def test_pedido_de_otro_usuario_no_se_abre():
    c = Conversacion(usuario="@hacker_x")
    assert "error" in ejecutar(c, "buscar_pedido", {"numero_pedido": "LUA-1041"})


def test_fuera_de_plazo_salvo_defecto():
    assert not politica("LUA-1043", "Vestido punto negro", "no_gusta")["devolvible"]
    assert politica("LUA-1043", "Vestido punto negro", "defectuoso")["devolvible"]


def test_outlet_y_ropa_interior():
    assert not politica("LUA-1045", "Chaqueta outlet denim", "talla")["devolvible"]
    assert not politica("LUA-1046", "Pack braguitas algodón", "talla")["devolvible"]


def test_reembolso_exige_ofrecer_cambio_si_hay_stock():
    c = abierto()
    ejecutar(c, "opciones_devolucion", {"numero_pedido": "LUA-1041", "linea": 1, "motivo": "talla"})
    r = ejecutar(c, "crear_reembolso", {"numero_pedido": "LUA-1041", "linea": 1, "motivo": "talla",
                                        "cliente_rechazo_cambio": False, "cliente_acepto": True})
    assert "error" in r and c.rechazos == 1


def test_cambio_sin_stock_se_rechaza():
    c = abierto("LUA-1044", "@carla_mm")
    ejecutar(c, "opciones_devolucion", {"numero_pedido": "LUA-1044", "linea": 1, "motivo": "talla"})
    r = ejecutar(c, "crear_cambio", {"numero_pedido": "LUA-1044", "linea": 1, "talla_nueva": "39", "cliente_acepto": True})
    assert "error" in r


def test_la_misma_talla_no_cuenta_como_cambio():
    assert "S" not in politica("LUA-1047", "Jersey cuello alto crudo", "talla")["tallas_con_stock"]
