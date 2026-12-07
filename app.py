from flask import Flask, request, redirect, render_template_string
import sqlite3

app = Flask(__name__)

def conectar():
    return sqlite3.connect("reservaciones.db")

def crear_tabla():
    conexion = conectar()
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS reservaciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT,
            evento TEXT,
            asiento TEXT,
            horario TEXT,
            sala TEXT,
            metodo_pago TEXT
        )
    """)
    conexion.commit()
    conexion.close()

crear_tabla()

pagina = """
<h1>Sistema de reservaciones</h1>

<h2>Registrar reservación</h2>

<form method="POST" action="/reservar">
    Nombre:<br>
    <input name="nombre" required><br><br>

    Evento:<br>
    <input name="evento" required><br><br>

    Asiento:<br>
    <select name="asiento">
        {% for fila in "ABCDE" %}
            {% for numero in range(1, 9) %}
                <option>{{ fila }}{{ numero }}</option>
            {% endfor %}
        {% endfor %}
    </select><br><br>

    Horario:<br>
    <select name="horario">
        <option>10:00 AM</option>
        <option>1:00 PM</option>
        <option>7:00 PM</option>
    </select><br><br>

    Sala:<br>
    <select name="sala">
        <option>Sala 1</option>
        <option>Sala 2</option>
        <option>Sala 3</option>
    </select><br><br>

    Método de pago:<br>
    <select name="metodo_pago">
        <option>Efectivo</option>
        <option>Tarjeta</option>
        <option>Transferencia</option>
    </select><br><br>

    <button type="submit">Registrar reservación</button>
</form>

<p>{{ mensaje }}</p>

<hr>
<h2>Reservaciones registradas</h2>

{% for r in reservaciones %}
    <p>
        {{ r[1] }} | {{ r[2] }} | Asiento {{ r[3] }} |
        {{ r[4] }} | {{ r[5] }} | {{ r[6] }}

        <form method="POST" action="/cancelar/{{ r[0] }}">
            <button type="submit">Cancelar</button>
        </form>
    </p>
{% else %}
    <p>No hay reservaciones registradas.</p>
{% endfor %}
"""

@app.route("/")
def inicio():
    conexion = conectar()
    reservaciones = conexion.execute(
        "SELECT * FROM reservaciones"
    ).fetchall()
    conexion.close()
    return render_template_string(
        pagina, reservaciones=reservaciones, mensaje=""
    )

@app.route("/reservar", methods=["POST"])
def reservar():
    datos = (
        request.form["nombre"],
        request.form["evento"],
        request.form["asiento"],
        request.form["horario"],
        request.form["sala"],
        request.form["metodo_pago"]
    )

    conexion = conectar()

    ocupado = conexion.execute("""
        SELECT id FROM reservaciones
        WHERE evento = ? AND sala = ? AND horario = ? AND asiento = ?
    """, (datos[1], datos[4], datos[3], datos[2])).fetchone()

    if ocupado:
        conexion.close()
        return "Ese asiento ya está ocupado. Regresa e intenta con otro."

    conexion.execute("""
        INSERT INTO reservaciones
        (nombre, evento, asiento, horario, sala, metodo_pago)
        VALUES (?, ?, ?, ?, ?, ?)
    """, datos)

    conexion.commit()
    conexion.close()
    return redirect("/")

@app.route("/cancelar/<int:id>", methods=["POST"])
def cancelar(id):
    conexion = conectar()
    conexion.execute("DELETE FROM reservaciones WHERE id = ?", (id,))
    conexion.commit()
    conexion.close()
    return redirect("/")

if __name__ == "__main"__:
    app.run()
