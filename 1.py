#Proyecto ASIX1. Base de datos del Hospital de Blanes
#Importamos librerias
import tkinter as tk
import os
from tkinter import messagebox, ttk
import sqlite3
import json
import xml.etree.ElementTree as ET
from xml.dom import minidom

FITXER_LOGIN = "credenciales.json"

#Seguridad para la clave.
def clave(texto):
    #Desplaza hacia adelante (+), cada caracter 4 posiciones.
    resultado=""
    #Recorremos
    for caracter in texto:
        resultado += chr(ord(caracter) +4)
    return resultado

def desencriptar_clave(texto):
    #Desplaza hacia atras (-),los caracteres 4 posiciones para recuperar la clave original
    resultado= ""
    for caracter in texto:
        resultado += chr(ord(caracter) -4)
    return resultado

#Base de Datos con SQLite3.
def base_datos():
    conexion = sqlite3.connect("hospital.db")
    cursor = conexion.cursor()
    
    #Aqui activamos soporte para claves primarias  y foraneas.
    cursor.execute("PRAGMA foreing_keys = ON;")
    
    #Tabla personal
    cursor.execute('''CREATE TABLE IF NOT EXISTS personal(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dni TEXT UNIQUE,
        nombre TEXT,
        apellido TEXT,
        rol TEXT,
        planta INTEGER)''')
    
    
    
    
    #Tabla enfermeria,
    cursor.execute(''' CREATE TABLE IF NOT EXISTS enfermeria(
        personal_id INTEGER PRIMARY KEY,
        tipo TEXT,
        medico_id INTEGER,
        FOREIGN KEY(personal_id) REFERENCES personal(id) ON DELETE CASCADE,
        FOREIGN KEY(medico_id) REFERENCES personal(id))''')
    
    
    #Tabla de pacientes
    cursor.execute(''' CREATE TABLE IF NOT EXISTS paciente(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        dni TEXT UNIQUE,
        nombre TEXT,
        apellido TEXT,
        tarjeta_sanitaria TEXT UNIQUE,
        dolencia TEXT)''')
    
    
    #Tabla salas(son los quirofanos y las habitaciones).
    
    cursor.execute(''' CREATE TABLE IF NOT EXISTS salas(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        tipo TEXT,
        numero INTEGER,
        planta INTEGER,
        UNIQUE(tipo, numero, planta))''')
      
    
    #Tabla Operaciones
      
    cursor.execute(''' CREATE TABLE IF NOT EXISTS operaciones(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        quirofano_id INTEGER,
        paciente_id INTEGER,
        medico_id INTEGER,
        enfermero_id INTEGER,
        data_hora TEXT,
        
        FOREIGN KEY(quirofano_id) REFERENCES salas(id),
        FOREIGN KEY(paciente_id) REFERENCES paciente(id),
        FOREIGN KEY(medico_id) REFERENCES personal(id),
        FOREIGN KEY(enfermero_id) REFERENCES personal(id))''')
   
    
    #Tabla visitas
    cursor.execute(''' CREATE TABLE IF NOT EXISTS visitas(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        paciente_id INTEGER,
        medico_id INTEGER,
        data_hora TEXT,
        FOREIGN KEY(paciente_id) REFERENCES paciente(id),
        FOREIGN KEY(medico_id) REFERENCES personal(id))''')
    conexion.commit()
    conexion.close()
    
    
    #Anexo 2, login con seguridad.
    
def registro_usuario():
    #Guardamos la contraseña "Passw0rd" cifrada en el archivo JSON.
    clave_segura= clave("Passw0rd")
    datos ={"Rebe": clave_segura}
    
    with open(FITXER_LOGIN, "w") as f:
        json.dump(datos, f, indent=4)
def verificar_login():
    usuario= entry_usuario.get()
    contraseña = entry_clave.get()
    
    if os.path.exists(FITXER_LOGIN):
    
        with open(FITXER_LOGIN, "r") as f:
            usuarios = json.load(f)
        
            if usuario in usuarios:
                clave_guardada= desencriptar_clave(usuarios[usuario])
                if contraseña == clave_guardada:
                   messagebox.showinfo("Exito, bienvenido!!!")
                   ventana_login.destroy()
                   root.deiconify()
            
                else:
                   messagebox.showerror("Error, Usuario o Contraseña incorrectos.")
            else:
                messagebox.showerror("Otro error.")
    else:
        messagebox.showerror("Error,credenciales no encontradas")
         
def abrir_login(ventana_principal):
    global ventana_login, entry_usuario, entry_clave
    ventana_principal.withdraw()
  
    registro_usuario()
    
    ventana_login = tk.Toplevel()
    ventana_login.title("Acceso Administrador.")
    ventana_login.geometry("300x200")
    
    ventana_login.protocol("WM_DELETE_WINDOW", ventana_principal.quit)
    
    tk.Label(ventana_login, text="Usuario: ", pady=5,).pack()
    entry_usuario= tk.Entry(ventana_login)
    entry_usuario.pack()
    
    tk.Label(ventana_login, text="Contraseña: ", pady=5).pack()
    entry_clave = tk.Entry(ventana_login, show="*")
    entry_clave.pack()
    
    tk.Button(ventana_login, text="Iniciar Sesion ", command=verificar_login, bg="#c1e0f0").pack(pady=17)
    
# Logica del mantenimiento(Anexo3).
def lista(tabla):  #Aqui una lista de los pacientes.
    for fila in tabla.get_children():
        tabla.delete(fila)
        
        conexion= sqlite3.connect("hospital.db")
        cursor=conexion.cursor()
        cursor.execute("Select id, nombre, dolencia FROM paciente")
        filas =cursor.fetchall()
        conexion.close()
        #Insertamos los datos
        for f in filas:
            tabla.insert("", tk.END, values=(f))
            
def guardar_paciente(tabla):
    nombre=entry_nombre.get()
    dolencia= entry_dolencia.get()
    dni = entry_dni.get()
    apellido= entry_apellido.get()
    ts = entry_ts.get()
    
    if nombre == "" or dolencia == "" or dni == "" or ts == "":
        messagebox.showwarning("Campos vacios, rellenar los espacios")
        return
    conexion = sqlite3.connect("hospital.db")
    cursor = conexion.cursor()
    cursor.execute(""" INSERT INTO paciente(dni, nombre, apellido, tarjeta_sanitaria, dolencia) VALUES (?, ?, ?, ?)""",(dni, nombre, apellido, ts, dolencia))
    conexion.commit()
    conexion.close()
    
    entry_nombre.delete(0, tk.END)
    entry_dolencia.delete(0, tk.END)
    entry_dni.delete(0, tk.END)
    entry_apellido.delete(0, tk.END)
    entry_ts.delete(0, tk.END)    
    
    messagebox.showinfo("Correcto", f"El paciente: {nombre} registrado en SQLite3")
    lista()
    
def guardar_personal():
    
    global entry_p_nombre,  entry_p_dni, entry_p_apellido
    nombre= entry_p_nombre.get()
    
    dni= entry_p_dni.get()
    nombre= entry_p_nombre.get()
    rol= entry_p_rol.get()
    planta= entry_p_planta.get()
    tipo_inf= combo_p_tipo_inf.get()
    medico_id= entry_p_medico_id.get()
    
    if rol == "Enfermero\a" and tipo_inf == "Dependiente" and medico_id == "":
        messagebox.showerror("Error de Validacion", "Un paciende dependiente de tener un medico asignado.")
        return
    conexion= sqlite3.connect("hospital.db")
    cursor=conexion.cursor()
    cursor.execute("INSERT INTO personal (dni, nombre, apellido, rol, planta) VALUES (?,?,?,?)", (dni, nombre, rol, planta))
    personal_id= cursor.lastrowid
    
    if rol == "Enfermero\a":
        m_id= int(medico_id) if medico_id != "" else None
        cursor.execute("INSERT INTO enfermeria (personal_id, tipo, medico_id) VALUES (?,?,?,?)", (personal_id, tipo_id, m_id))
        
        conexion.commit()
        conexion.close()
        messagebox.showinfo("Correcto. Personal registrado correctamente.")
        
        
#EXPORTACION DE DATOS
# JSON
def exportar_json():
    data_inici= entry_data_inici.get()
    data_fi=entry_data_inici.get()
    
    conexion= sqlite3.connect("hospital.db")
    cursor= conexion.cursor()
    
    cursor.execute("""SELECT v.id, v.data_hora, m.nombre, p.dni, p.nombre, p.apellido, p.tarjeta_sanitaria FROM visita v JOIN personal m ON v.medico_id = m.id
                   JOIN paciente p ON v.paciente_id = p.id
                   WHERE v.data_hora BETWEEN ? AND ? """,(data_inici, data_fi))
    filas= cursor.fetchall()
    conexion.close()
    
    datos = []
    for f in filas:
        datos.append({
            "id_visita": f,
            "dia": f,
            "medico_atiende": f,
            "paciente": {
                "dni": f,
                "nombre": f,
                "apellido": f,
                "tarjeta_sanitaria": f,
                
            }
        })
    with open("informe_hospital_json", "w", encondig="utf-8") as f:
        #Ahora la tabulacion "\n"
        json.dump(datos, f, indent="\t", ensure_ascii=False)
    messagebox.showinfo("JSON", "Visitas exportadas a informe_hospital_json")
    
    #Ahora exportacion XML
def exportar_xml():
    data_inici= entry_data_inicio.get()
    data_fi= entry_data_fin.get()
        
    conexion= sqlite3.connect("hospital.db")
        
    cursor.execute("""SELECT v.id, v.data_hora, m.nombre, p.dni, p.nombre, p.apellido, p.tarjeta_sanitaria FROM visita v JOIN  personal m ON v.medico_id = m.id JOIN paciente p ON v.paciente_id = p.id WHERE v.data_hora BETWEEN ? AND ? """,(data_inici, data_fi))
    filas= cursor.fetchall()
    conexion.close()
        
    root_xml= ET.Element("hospital.db")
    for f in filas:
        v= ET.SubElement(root_xml, "Visita")
        ET.SubElement(v, "ID_Visita").text = str(f[0])
        ET.SubElement(v, "Dia").text = str(f[1])
        ET.SubElement(v, "ID_Medico").text = str(f[2])
            
            
        p = ET.SubElement(v, "Paciente")
        ET.SubElement(v, "ID_Dni").text =str(f[3]) 
        ET.SubElement(v, "ID_Nombre").text =str(f[4])  
        ET.SubElement(v, "ID_Apellido").text =str(f[5]) 
        ET.SubElement(v, "ID_Tarjeta_sanitaria").text =str(f[6])
            
    xml_str = ET.tostring(root_xml, encoding="UTF-8")
    reparsed = minidom.parseString(xml_str)
    xml_indented= reparsed.toprettyxml(indent="\t")
        
    with open("archivo_hospital.xml", "w", encoding= "UTF-8") as f:
        f.write(xml_indented)
            
        messagebox.showinfo("XML", "Visitas exportadas a archivo_hospital.xml")
            
####Ahora la interfaz grafica con Tkinter.
base_datos()
root= tk.Tk()
root.title("Gestion del Hospital de Blanes")
root.geometry("700x500")

pestañas= ttk.Notebook(root)
pestañas.pack(fill=tk.BOTH, expand=True)

pestaña1= tk.Frame(pestañas)
pestaña2= tk.Frame(pestañas)
pestaña3= tk.Frame(pestañas)

pestañas.add(pestaña1, text= "Mantenimiento Paciente")
pestañas.add(pestaña2, text= "Mantenimiento Personal")
pestañas.add(pestaña3, text= "Exportacion y filtros")

########P1.Pacientes
tk.Label(pestaña1, text="DNI Paciente: ").pack()
entry_dni= tk.Entry(pestaña1)
entry_dni.pack()

tk.Label(pestaña1, text="Nombre del Paciente: ").pack()
entry_nombre= tk.Entry(pestaña1)
entry_nombre.pack()   

tk.Label(pestaña1, text="Apellidos del Paciente: ").pack()
entry_apellido= tk.Entry(pestaña1)
entry_apellido.pack()   
                   
tk.Label(pestaña1, text="Tarjeta sanitaria del Paciente: ").pack()
entry_ts= tk.Entry(pestaña1)
entry_ts.pack()       
    
    
tk.Label(pestaña1, text="Dolencia\Diagnostico: ").pack()
entry_dolencia= tk.Entry(pestaña1)
entry_dolencia.pack()   

tk.Button(pestaña1, text="Guardar Paciente", command=lambda:guardar_paciente(tabla), bg="#c1f0c1").pack(pady=5)

tabla= ttk.Treeview(pestaña1, columns=("ID", "Nombre", "Dolencia"), show="headings", height=5)
tabla.pack()
tabla.pack(pady=5, fill=tk.X, padx=12)
tabla.heading("ID", text="ID")
tabla.heading("Nombre", text="Nombre")
tabla.heading("Dolencia", text="Dolencia\Diagnostivo")
tabla.column("ID", width=60, anchor=tk.CENTER)
lista(tabla)
### P2.Personal

tk.Label(pestaña2, text="DNI Personal: ").pack()
entry_p_dni= tk.Entry(pestaña2)
entry_p_dni.pack()   

tk.Label(pestaña2, text="Nombre y apellidos: ").pack()
entry_nombre= tk.Entry(pestaña2)
entry_nombre.pack()   
                   
tk.Label(pestaña2, text="Rol del personal: ").pack()
combo_p_rol= ttk.Combobox(pestaña2, values=["Medico/a", "Enfermero/a", "Administrativo/a", "Limpieza"])
combo_p_rol.pack()   

tk.Label(pestaña2, text="Planta asignada: ").pack()
entry_p_planta= tk.Entry(pestaña2)
entry_p_planta.pack()   

tk.Label(pestaña2, text="Tipo de enfermeria(Enfermeros): ").pack()
combo_p_tipo_inf= ttk.Combobox(pestaña2, values=["Planta", "Dependiente"])
combo_p_tipo_inf.pack()       

tk.Label(pestaña2, text="ID del medico del que depende(solo si depende): ").pack()
entry_p_medico_id= tk.Entry(pestaña2)
entry_p_medico_id.pack()  

tk.Button(pestaña2, text="Dar de Alta Personal", command=guardar_personal, bg="#f0c1f0").pack(pady=10)

### P3.Exportacion
tk.Label(pestaña3, text="Filtro de fechas para exportacion (Formato: YYYY-MM--DD)", font=("Sans Serif", 11, "bold")).pack(padx=10)
tk.Label(pestaña3, text="Fecha de inicio: ").pack()
entry_data_inicio= tk.Entry(pestaña3)
entry_data_inicio.insert(0, "2026-01-01")
entry_data_inicio.pack()

tk.Label(pestaña3, text="Fecha de fin: ").pack()
entry_data_fin= tk.Entry(pestaña3)
entry_data_fin.insert(0, "2026-12-31")
entry_data_fin.pack()

frame_botones= tk.Frame(pestaña3)
frame_botones.pack(pady=20)
tk.Button(frame_botones, text="Exportar visitas a JSON", 
command=exportar_json, bg="#c1e0f0").pack(pady=5, fill=tk.X)
tk.Button(frame_botones, text="Exportar visitas a XML", 
command=exportar_xml, bg="#f0f0c1").pack(pady=5, fill=tk.X)

tk.Button(root, text="Salir", command=root.destroy, bg="#f0c1c1", font=("Calibri", 10, "bold")).pack(pady=10)

if __name__ == '__main__':
    base_datos()
    root= tk.Tk()
    root.title("Gestion del Hospital de Blanes")
    root.after(0, abrir_login)
    lista(tabla)
    root.after(100, lambda: abrir_login(root))
    root.mainloop()