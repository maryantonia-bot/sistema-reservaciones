from flask import Flask, request, redirect, 
render_template_string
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
            metodo_pago TEXT
        )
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
    background: linear-gradient(120deg, #102b50, 
#176b9b);
    color: white;
    padding: 30px 15px;
    text-align: center;
}
header h1 { 
    margin: 0 0 8px; 
}
header p { 
    margin: 0; color: 
    #d9eafa; 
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
.guardar:hover { background: #104e76; }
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
    .form-grid { grid-template-columns: 1fr; }
    .tabla-contenedor { overflow-x: auto; }
    table { min-width: 650px; }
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

    <form method="POST" action="/registrar">
        <div class="form-grid">

            <div>
                <label>Nombre del cliente</label>
                <input type="text" name="nombre" required>
            </div>

            <div>
                <label>Evento</label>
                <input type="text" name="evento" required>
            </div>

            <div>
                <label>Asiento</label>
                <select name="asiento" required>
                    <option value="">Seleccionar asiento</option>
                    {% for asiento in asientos %}
                    <option value="{{ asiento }}">{{ asiento }}</option>
                    {% endfor %}
                </select>
            </div>

            <div>
                <label>Horario</label>
                <select name="horario" required>
                    <option value="">Seleccionar horario</option>
                    <option>10:00 AM</option>
                    <option>1:00 PM</option>
                    <option>7:00 PM</option>
                </select>
            </div>

            <div>
                <label>Sala</label>
                <select name="sala" required>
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
    return render_template_string(
        HTML,
        reservaciones=obtener_reservaciones(),
        asientos=asientos,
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
