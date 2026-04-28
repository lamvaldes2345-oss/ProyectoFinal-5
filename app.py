# -*- coding: utf-8 -*-
from flask import Flask, render_template, request, redirect, url_for
import pyodbc

app = Flask(__name__)
app.secret_key = 'clave_secreta_olympus'

def get_db_connection():
    conn_str = (
        'Driver={SQL Server};'
        'Server=.\\SQLEXPRESS;'
        'Database=OlympusCloudDB;'
        'UID=sa;'
        'PWD=12345;'
        'TrustServerCertificate=yes;'
    )
    return pyodbc.connect(conn_str)

@app.route('/', methods=['GET', 'POST'])
@app.route('/registro', methods=['GET', 'POST'])    
def index():
    if request.method == 'POST':
        nombre = request.form['nombre']
        correo = request.form['correo']
        plan_texto = request.form['plan']
        password = request.form['password']

        # Validacion de seguridad
        if len(password) < 8:
            return "La contrasena es muy corta. Minimo 8 caracteres. <a href='/'>Volver</a>"

        # Mapeo de Plan de texto a ID numerico para SQL
        planes_dict = {"basico": 1, "premium": 2, "olympus": 3}
        plan_id = planes_dict.get(plan_texto, 1)

        try:
            conn = get_db_connection()
            cursor = conn.cursor()
            # Insertamos en las columnas exactas de tu tabla
            query = """
                INSERT INTO Usuarios (NombreCompleto, Correo, Contrasena, PlanID) 
                VALUES (?, ?, ?, ?)
            """
            cursor.execute(query, (nombre, correo, password, plan_id))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except Exception as e:
            return f"Error al registrar: {e}"

    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        correo = request.form['correo']
        password = request.form['password']
        
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM Usuarios WHERE Correo = ? AND Contrasena = ?", (correo, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            return redirect(url_for('dashboard'))
        else:
            return "Usuario o contrasena incorrectos. <a href='/login'>Volver</a>"
            
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

if __name__ == '__main__':
    app.run(debug=True)