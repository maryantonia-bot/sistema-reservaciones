from flask import Flask, request, redirect, render_template_string
import sqlite3
import os

app = Flask(__name__)

DB_NAME = "reservaciones.db"

def conectar():
    return sqlite3.connect(DB_NAME)
    
def crear_tabla():
    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS reservaciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT,
            evento TEXT,
            asiento TEXT,
            horario TEXT,
            sala TEXT,
            metodo_pago TEXT,
            UNIQUE (evento, sala, horario, asiento)
        )
    """)

    cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS indice_asiento_unico
        ON reservaciones (evento, sala, horario, asiento)
    """)

    conexion.commit()
    conexion.close()

crear_tabla()


HTML = """
<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Sistema de Reservaciones</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #eef3f9;
    color: #243247;
}

header {
    background: linear-gradient(120deg, #102b50, #176b9b);
    color: white;
    padding: 30px 15px;
    text-align: center;
}

header h1 {
    margin: 0 0 8px;
}

header p {
    margin: 0;
    color: #d9eafa;
}

main {
    max-width: 1000px;
    margin: 30px auto;
    padding: 0 16px;
}

.card {
    background: white;
    padding: 25px;
    margin-bottom: 25px;
    border-radius: 15px;
    box-shadow: 0 5px 20px #152c4512;
}

h2 {
    color: #153b63;
    margin-top: 0;
}

.form-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
}

label {
    display: block;
    font-weight: bold;
    margin-bottom: 7px;
}

input, select {
    width: 100%;
    padding: 12px;
    border: 1px solid #cbd5e1;
    border-radius: 8px;
    background: white;
    font-size: 15px;
}

button {
    border: 0;
    border-radius: 8px;
    padding: 12px 18px;
    cursor: pointer;
    font-weight: bold;
}

.guardar {
    width: 100%;
    margin-top: 20px;
    background: #176b9b;
    color: white;
    font-size: 16px;
}

.guardar:hover {
    background: #104e76;
}

.mapa-asientos {
    display: grid;
    grid-template-columns: repeat(8, 1fr);
    gap: 10px;
    margin-top: 15px;
}

.asiento {
    background: #176bdb;
    color: white;
    min-height: 45px;
}

.asiento.ocupado {
    background: #dc2626;
    cursor: not-allowed;
}

.asiento.seleccionado {
    background: #16a34a;
}

.leyenda {
    display: flex;
    gap: 18px;
    flex-wrap: wrap;
    margin: 15px 0;
}

.leyenda span {
    display: flex;
    align-items: center;
    gap: 6px;
}

.color {
    width: 16px;
    height: 16px;
    border-radius: 4px;
    display: inline-block;
}

.azul { background: #176bdb; }
.rojo { background: #dc2626; }
.verde { background: #16a34a; }

.pantalla {
    background: #dce6f0;
    color: #153b63;
    text-align: center;
    padding: 10px;
    border-radius: 8px;
    margin: 20px 0;
    font-weight: bold;
}

table {
    width: 100%;
    border-collapse: collapse;
}

th, td {
    padding: 12px 9px;
    border-bottom: 1px solid #e5eaf0;
    text-align: left;
}

th {
    background: #eaf2f9;
    color: #153b63;
}

.cancelar {
    background: #fee2e2;
    color: #b42318;
}

.mensaje {
    padding: 12px;
    border-radius: 8px;
    background: #e0f2fe;
    color: #075985;
    margin-bottom: 18px;
}

.vacio {
    color: #64748b;
    text-align: center;
    padding: 20px;
}

footer {
    text-align: center;
    padding: 25px;
    color: #64748b;
}

@media (max-width: 650px) {
    .form-grid {
        grid-template-columns: 1fr;
    }

    .mapa-asientos {
        grid-template-columns: repeat(4, 1fr);
    }

    .tabla-contenedor {
        overflow-x: auto;
    }

    table {
        min-width: 650px;
    }
}
</style>
</head>
<body>

<header>
    <h1>Sistema de Reservaciones</h1>
    <p>Administra tus reservaciones de manera sencilla</p>
</header>

<main>
<section class="card">
    <h2>Nueva reservación</h2>

    {% if mensaje %}
    <div class="mensaje">{{ mensaje }}</div>
    {% endif %}

    <form method="POST" action="/registrar" id="formulario">
        <div class="form-grid">

            <div>
                <label>Nombre del cliente</label>
                <input type="text" name="nombre" required>
            </div>

            <div>
                <label>Evento</label>
                <input type="text" name="evento" id="evento" required>
            </div>

            <div>
                <label>Horario</label>
                <select name="horario" id="horario" required>
                    <option value="">Seleccionar horario</option>
                    <option>10:00 AM</option>
                    <option>1:00 PM</option>
                    <option>7:00 PM</option>
                </select>
            </div>

            <div>
                <label>Sala</label>
                <select name="sala" id="sala" required>
                    <option value="">Seleccionar sala</option>
                    <option>Sala 1</option>
                    <option>Sala 2</option>
                    <option>Sala 3</option>
                </select>
            </div>

            <div>
                <label>Método de pago</label>
                <select name="metodo_pago" required>
                    <option value="">Seleccionar método</option>
                    <option>Efectivo</option>
                    <option>Tarjeta</option>
                    <option>Transferencia</option>
                </select>
            </div>

        </div>

        <h2 style="margin-top:25px;">Selecciona tu asiento</h2>

        <div class="leyenda">
            <span><i class="color azul"></i> Disponible</span>
            <span><i class="color rojo"></i> Ocupado</span>
            <span><i class="color verde"></i> Seleccionado</span>
        </div>

        <div class="pantalla">PANTALLA</div>

        <div class="mapa-asientos">
            {% for asiento in asientos %}
            <button
                type="button"
                class="asiento"
                data-asiento="{{ asiento }}"
                onclick="seleccionarAsiento('{{ asiento }}')">
                {{ asiento }}
            </button>
            {% endfor %}
        </div>

        <input type="hidden" name="asiento" id="asiento" required>

        <p id="seleccionTexto">No has seleccionado ningún asiento.</p>

        <button class="guardar" type="submit">
            Registrar reservación
        </button>
    </form>
</section>

<section class="card">
    <h2>Reservaciones registradas</h2>

    {% if reservaciones %}
    <div class="tabla-contenedor">
    <table>
        <tr>
            <th>Nombre</th>
            <th>Evento</th>
            <th>Asiento</th>
            <th>Horario</th>
            <th>Sala</th>
            <th>Pago</th>
            <th>Acción</th>
        </tr>

        {% for r in reservaciones %}
        <tr>
            <td>{{ r[1] }}</td>
            <td>{{ r[2] }}</td>
            <td>{{ r[3] }}</td>
            <td>{{ r[4] }}</td>
            <td>{{ r[5] }}</td>
            <td>{{ r[6] }}</td>
            <td>
                <form method="POST" action="/cancelar/{{ r[0] }}">
                    <button class="cancelar" type="submit">
                        Cancelar
                    </button>
                </form>
            </td>
        </tr>
        {% endfor %}
    </table>
    </div>
    {% else %}
    <p class="vacio">Todavía no hay reservaciones registradas.</p>
    {% endif %}
</section>

</main>

<footer>
    Sistema de Reservaciones | Proyecto escolar
</footer>
<script>
const ocupaciones = {{ ocupaciones | tojson }};

let asientoSeleccionado = "";

function actualizarAsientos() {
    const evento = document.getElementById("evento").value.trim();
    const horario = document.getElementById("horario").value;
    const sala = document.getElementById("sala").value;

    asientoSeleccionado = "";
    document.getElementById("asiento").value = "";
    document.getElementById("seleccionTexto").textContent =
        "No has seleccionado ningún asiento.";

    document.querySelectorAll(".asiento").forEach(boton => {
        const asiento = boton.dataset.asiento;

        const ocupado = ocupaciones.some(r =>
            r[0] === evento &&
            r[1] === sala &&
            r[2] === horario &&
            r[3] === asiento
        );

        boton.classList.remove("ocupado", "seleccionado");
        boton.disabled = !(evento && horario && sala);

        if (ocupado) {
            boton.classList.add("ocupado");
            boton.disabled = true;
        }
    });
}

function seleccionarAsiento(asiento) {
    const boton = document.querySelector(
        '[data-asiento="' + asiento + '"]'
    );

    if (!boton || boton.disabled) return;

    document.querySelectorAll(".asiento").forEach(b => {
        b.classList.remove("seleccionado");
    });

    boton.classList.add("seleccionado");

    asientoSeleccionado = asiento;
    document.getElementById("asiento").value = asiento;

    document.getElementById("seleccionTexto").textContent =
        "Asiento seleccionado: " + asiento;
}

document.getElementById("evento").addEventListener(
    "input", actualizarAsientos
);

document.getElementById("horario").addEventListener(
    "change", actualizarAsientos
);

document.getElementById("sala").addEventListener(
    "change", actualizarAsientos
);

document.getElementById("formulario").addEventListener(
    "submit", function(e) {
        if (!asientoSeleccionado) {
            e.preventDefault();
            alert("Selecciona un asiento disponible.");
        }
    }
);

actualizarAsientos();
</script>

</body>
</html>
"""


def obtener_reservaciones():
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM reservaciones ORDER BY id DESC")
    datos = cursor.fetchall()
    conexion.close()
    return datos


@app.route("/")
def inicio():
    mensaje = request.args.get("mensaje", "")

    asientos = [
        fila + str(numero)
        for fila in ["A", "B", "C", "D", "E"]
        for numero in range(1, 9)
    ]

    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("""
        SELECT evento, sala, horario, asiento
        FROM reservaciones
    """)
    ocupaciones = cursor.fetchall()
    conexion.close()

    return render_template_string(
        HTML,
        reservaciones=obtener_reservaciones(),
        asientos=asientos,
        ocupaciones=ocupaciones,
        mensaje=mensaje
    )


@app.route("/registrar", methods=["POST"])
def registrar():
    nombre = request.form.get("nombre", "").strip()
    evento = request.form.get("evento", "").strip()
    asiento = request.form.get("asiento", "")
    horario = request.form.get("horario", "")
    sala = request.form.get("sala", "")
    metodo_pago = request.form.get("metodo_pago", "")

    if not all([nombre, evento, asiento, horario, sala, metodo_pago]):
        return redirect("/?mensaje=Completa todos los campos")

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
        SELECT id FROM reservaciones
        WHERE evento = ? AND sala = ? AND horario = ? AND asiento = ?
    """, (evento, sala, horario, asiento))

    ocupado = cursor.fetchone()

    if ocupado:
        conexion.close()
        return redirect("/?mensaje=Ese asiento ya está ocupado")

    cursor.execute("""
        INSERT INTO reservaciones
        (nombre, evento, asiento, horario, sala, metodo_pago)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (nombre, evento, asiento, horario, sala, metodo_pago))

    conexion.commit()
    conexion.close()
    return redirect("/?mensaje=Reservacion registrada correctamente")


@app.route("/cancelar/<int:id>", methods=["POST"])
def cancelar(id):
    conexion = conectar()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM reservaciones WHERE id = ?", (id,))
    conexion.commit()
    conexion.close()

    return redirect("/?mensaje=Reservacion cancelada correctamente")


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
