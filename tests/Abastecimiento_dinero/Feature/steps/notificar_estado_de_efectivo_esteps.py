import behave.runner
from behave import given, when, then
from src.entidades.operador import Operador
from src.entidades.atm import ATM
from src.entidades.subcelda import Subcelda
from src.entidades.notificador import Notificador

@given("que existe un operador autorizado registrado en el sistema")
def step_impl(context: behave.runner.Context):
    context.operador = Operador()
    assert context.operador.es_autorizado() is True
    context.notificador = Notificador()
    context.notificador.activar()

@given('tiene asignado el cajero "{atm_nombre}"')
def step_impl(context: behave.runner.Context, atm_nombre: str):
    context.atm = ATM(atm_nombre)
    context.operador.asignar_atm(context.atm)
    assert context.atm.operador_asignado == context.operador

@given('el cajero "{atm_nombre}" está activo')
def step_impl(context: behave.runner.Context, atm_nombre: str):
    assert context.atm.nombre == atm_nombre
    context.atm.activar()
    assert context.atm.esta_activo() is True

@given('el cajero "{atm_nombre}" tiene la siguiente capacidad por subcelda:')
def step_impl(context: behave.runner.Context, atm_nombre: str):
    assert context.atm.nombre == atm_nombre
    for fila in context.table:
        tipo_billete = int(fila["tipo_billete"])
        cantidad_maxima = int(fila["cantidad_maxima"])
        monto_minimo = int(fila["monto_minimo"])
        subcelda = Subcelda(
            tipo_billete=tipo_billete,
            cantidad_maxima=cantidad_maxima,
            monto_minimo=monto_minimo
        )
        context.atm.configurar_capacidad(subcelda)
        subcelda_registrada = context.atm.obtener_subcelda(tipo_billete)
        assert subcelda_registrada.cantidad_maxima == cantidad_maxima
        assert subcelda_registrada.monto_minimo == monto_minimo

@given("que las subceldas del cajero {atm_nombre} contienen:")
def step_impl(context: behave.runner.Context, atm_nombre: str):
    assert context.atm.nombre == atm_nombre
    for fila in context.table:
        tipo_billete = int(fila["tipo_billete"])
        cantidad_actual = int(fila["cantidad_actual"])
        subcelda = context.atm.obtener_subcelda(tipo_billete)
        subcelda.establecer_cantidad(cantidad_actual)
        assert subcelda.cantidad_actual == cantidad_actual

@when("el sistema verifica el efectivo disponible por subcelda")
def step_impl(context: behave.runner.Context):
    context.atm.verificar_efectivo_por_subcelda(
        context.notificador
    )

@then('el sistema actualiza el estado del sistema a "{estado}" y envía el siguiente mensaje al operador')
def step_impl(context: behave.runner.Context, estado: str):
    assert context.atm.estado == estado
    assert context.notificador.notificacion_enviada() is True
    notificacion = context.notificador.obtener_ultima_notificacion()
    assert notificacion.destinatario == context.operador
    assert notificacion.atm_nombre == context.atm.nombre
    mensaje_esperado = context.text.strip().strip('"')
    assert notificacion.mensaje == mensaje_esperado

@when("el sistema verifica el efectivo disponible")
def step_impl(context: behave.runner.Context):
    context.atm.verificar_efectivo(
        context.notificador
    )

@then("el sistema envía una notificación al operador autorizado")
def step_impl(context: behave.runner.Context):
    assert context.notificador.notificacion_enviada() is True
    notificacion = context.notificador.obtener_ultima_notificacion()
    assert notificacion.destinatario == context.operador
    assert notificacion.atm_nombre == context.atm.nombre
    mensaje_esperado = context.text.strip().strip('"')
    assert notificacion.mensaje == mensaje_esperado