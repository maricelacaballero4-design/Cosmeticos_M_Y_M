from http.server import BaseHTTPRequestHandler
from urllib.parse import parse_qs
from html import escape


# PRODUCTOS Y SUS PRECIOS Y COSTOS
PRODUCTOS = {
    "shampoo": {
        "nombre": "Shampoo Capilar",
        "precio": 25000,
        "costo": 14000
    },
    "crema_capilar": {
        "nombre": "Crema Capilar",
        "precio": 35000,
        "costo": 19600
    },
    "crema_facial": {
        "nombre": "Crema Facial",
        "precio": 45000,
        "costo": 25200
    }
}


# VALORES INICIALES
VALORES_INICIALES = {
    "producto_select": "shampoo",
    "precio_unitario": 25000,
    "cantidad": 1,
    "costo_unitario": 14000,
    "descuento_porcentaje": 0
}


def formato_cop(valor):
    """Convierte un número a pesos colombianos."""

    texto = "${:,.0f}".format(abs(valor)).replace(",", ".")

    if valor < 0 and round(valor) != 0:
        return "-" + texto

    return texto


def leer_numero(formulario, nombre, minimo=0, maximo=None):
    """Lee y valida los valores numéricos del formulario."""

    valor = formulario.get(
        nombre,
        [str(VALORES_INICIALES[nombre])]
    )[0]

    try:
        numero = float(valor)
    except (TypeError, ValueError):
        raise ValueError(
            f"El campo {nombre.replace('_', ' ')} debe contener un número."
        )

    if numero != numero or numero == float("inf") or numero == float("-inf"):
        raise ValueError("Ingresa valores numéricos válidos.")

    if numero < minimo:
        raise ValueError(
            f"El campo {nombre.replace('_', ' ')} no puede ser negativo."
        )

    if maximo is not None and numero > maximo:
        raise ValueError(
            f"El campo {nombre.replace('_', ' ')} no puede superar {maximo}."
        )

    return numero


def hacer_calculo(formulario):
    """Calcula subtotal, descuento, total y ganancia."""

    producto = formulario.get(
        "producto_select",
        ["shampoo"]
    )[0]

    if producto not in PRODUCTOS:
        raise ValueError("Selecciona un producto válido.")

    datos_producto = PRODUCTOS[producto]

    precio = leer_numero(formulario, "precio_unitario")
    cantidad = leer_numero(formulario, "cantidad", minimo=1)
    costo = leer_numero(formulario, "costo_unitario")
    porcentaje = leer_numero(
        formulario,
        "descuento_porcentaje",
        maximo=100
    )

    if cantidad != int(cantidad):
        raise ValueError("La cantidad debe ser un número entero.")

    subtotal = precio * cantidad

    descuento = subtotal * porcentaje / 100

    total = subtotal - descuento

    costo_total = costo * cantidad

    ganancia = total - costo_total

    return {
        "producto": datos_producto["nombre"],
        "precio": precio,
        "cantidad": int(cantidad),
        "costo": costo,
        "porcentaje": porcentaje,
        "subtotal": subtotal,
        "descuento": descuento,
        "total": total,
        "costo_total": costo_total,
        "ganancia": ganancia
    }


def mostrar_resultado(resultado):
    """Construye la página con los resultados de la calculadora."""

    estado_ganancia = (
        "Ganancia estimada"
        if resultado["ganancia"] >= 0
        else "Pérdida estimada"
    )

    return f"""
    <section class="panel calc-section">
        <h2>Resultados de tu cálculo</h2>

        <p>
            Producto:
            <strong>{escape(resultado["producto"])}</strong>
        </p>

        <p>
            Precio unitario:
            <strong>{formato_cop(resultado["precio"])}</strong>
        </p>

        <p>
            Cantidad:
            <strong>{resultado["cantidad"]}</strong>
        </p>

        <p>
            Costo unitario:
            <strong>{formato_cop(resultado["costo"])}</strong>
        </p>

        <hr>

        <div class="output-row">
            <span>Subtotal</span>
            <strong>{formato_cop(resultado["subtotal"])}</strong>
        </div>

        <div class="output-row">
            <span>Descuento</span>
            <strong>-{formato_cop(resultado["descuento"])}</strong>
        </div>

        <div class="output-row output-total">
            <span>Total a cobrar</span>
            <strong>{formato_cop(resultado["total"])}</strong>
        </div>

        <div class="output-row">
            <span>Costo total de los productos</span>
            <strong>{formato_cop(resultado["costo_total"])}</strong>
        </div>

        <div class="output-row">
            <span>{estado_ganancia}</span>
            <strong>{formato_cop(resultado["ganancia"])}</strong>
        </div>

        <p>
            El resultado es una estimación basada en los valores ingresados.
        </p>

        <a href="/#calculadora" class="btn">
            Volver a la calculadora
        </a>
    </section>
    """


def mostrar_error(mensaje):
    """Muestra un mensaje cuando los datos no son válidos."""

    return f"""
    <section class="panel calc-section">
        <h2>No se pudo realizar el cálculo</h2>
        <p>{escape(mensaje)}</p>
        <a href="/#calculadora" class="btn">
            Volver a intentarlo
        </a>
    </section>
    """


class handler(BaseHTTPRequestHandler):

    def do_POST(self):

        try:
            longitud = int(
                self.headers.get("Content-Length", 0)
            )

            datos = self.rfile.read(longitud).decode("utf-8")

            formulario = parse_qs(datos)

            resultado = hacer_calculo(formulario)

            contenido = mostrar_resultado(resultado)

        except ValueError as error:
            contenido = mostrar_error(str(error))

        except Exception:
            contenido = mostrar_error(
                "Ocurrió un inconveniente. Revisa los datos e inténtalo nuevamente."
            )

        self.responder(contenido)

    def responder(self, contenido):

        pagina = f"""
        <!DOCTYPE html>
        <html lang="es">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Resultados | Cosméticos M Y M</title>
            <link rel="stylesheet" href="/css/styles.css">
        </head>
        <body>
            <main class="container">
                {contenido}
            </main>
        </body>
        </html>
        """

        self.send_response(200)
        self.send_header(
            "Content-Type",
            "text/html; charset=utf-8"
        )
        self.end_headers()

        self.wfile.write(pagina.encode("utf-8"))