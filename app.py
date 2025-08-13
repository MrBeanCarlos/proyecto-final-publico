
from flask import Flask,render_template,redirect,url_for,request,Response
import random,csv,io
from datetime import datetime

app = Flask(__name__)

empleados = []
turnos_mañana = ['6:00-14:00','7:00-15:00','8:00-16:00','9:00-17:00']
turnos_tarde = ['14:00-22:00','15:00-23:00','16:00-00:00']
descansos_posibles = ['Lunes', 'Martes', 'Miércoles', 'Jueves','Viernes', 'Sábado','Domingo']

@app.route("/")
def index():
    mensaje = request.args.get("mensaje")
    return render_template('index.html',empleados=empleados, mensaje=mensaje, turnos_mañana=turnos_mañana, turnos_tarde=turnos_tarde)

@app.route('/agregar',methods=["POST"])
def agregar():
    nombre = request.form.get("nombre")
    turno = request.form.get("turno")
    descanso = request.form.get("descanso")

    if not nombre:
        return redirect(url_for("index", mensaje="Tienes que poner un nombre"))
    
    if any(emp["nombre"].lower() == nombre for emp in empleados):
        return redirect(url_for("index", mensaje="Ya hay alguien con ese nombre"))
    
    if not turno:
        cat = random.choice(['mañana','tarde'])
        if cat == 'mañana':
            turno = random.choice(turnos_mañana)
        else:
            turno = random.choice(turnos_tarde)
    else:
        if turno in turnos_mañana:
            cat = 'mañana'
        elif turno in turnos_tarde:
            cat = 'tarde'
        else:
            cat = random.choice(['mañana','tarde'])

    if not descanso:
        descanso = random.choice(descansos_posibles)

    empleados.append({"nombre":nombre,"turno":turno,"descanso":descanso,"cat_turno":cat,"no_rotar":False})

    return redirect(url_for("index"))

@app.route('/eliminar/<nombre>',methods=["POST"])
def eliminar(nombre):
    for indice, empleado in enumerate(empleados):
        if empleado["nombre"].lower() == nombre.lower():
            del empleados[indice]
    return redirect(url_for('index'))

@app.route('/no_rotar/<nombre>', methods=['POST'])
def no_rotar(nombre):
    for empleado in empleados:
        if empleado['nombre'].lower() == nombre.lower():
            empleado['no_rotar'] = 'no_rotar' in request.form
    return redirect(url_for('index'))

@app.route('/rotar')
def rotar():
    for empleado in empleados:
        if empleado.get('no_rotar'):
            continue

        if empleado['cat_turno'] == 'mañana':
            empleado['cat_turno'] = 'tarde'
            empleado['turno'] = random.choice(turnos_tarde)

        else:
            empleado['cat_turno'] = 'mañana'
            empleado['turno'] = random.choice(turnos_mañana)
    return redirect(url_for('index'))

@app.route('/editar/<nombre>', methods=['GET', 'POST'])
def editar(nombre):
    for empleado in empleados:
        if empleado['nombre'].lower() == nombre.lower():
            if request.method == 'POST':
                empleado['nombre'] = request.form.get('nombre')
                empleado['turno'] = request.form.get('turno')
                empleado['descanso'] = request.form.get('descanso')
                empleado['no_rotar'] = 'no_rotar' in request.form
                return redirect(url_for('index'))
            return render_template('editar.html', empleado=empleado)
    return redirect(url_for('index'))

@app.route('/descargar_csv')
def descargar_csv():
    output = io.StringIO()
    writer = csv.writer(output)
    enc = ['Nombre','Turno','Descanso','Lunes','Martes','Miércoles','Jueves','Viernes','Sábado','Domingo']
    writer.writerow(enc)

    for emp in empleados:
        fila = [emp['nombre'],emp['turno'],emp['descanso']]
        for dia in ['Lunes','Martes','Miércoles', 'Jueves','Viernes','Sábado','Domingo']:
            if dia == emp['descanso']:
                fila.append('Descanso')
            else:
                fila.append(emp['turno'])
        writer.writerow(fila)

    csv_data = output.getvalue()
    output.close()
    filename = f'Horario {datetime.now().strftime("%Y-%m-%d")}.csv'

    return Response(csv_data,mimetype='text/csv',headers={'Content-Disposition': f'attachment;filename={filename}'})
    
if __name__ == "__main__":
    app.run(debug=True)