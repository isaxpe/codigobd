import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# --- 1. Lógica de Base de Datos ---

def conectar_db():
    """Crea la conexión y la tabla si no existe."""
    conexion = sqlite3.connect("clinica.db")
    cursor = conexion.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS citas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            paciente TEXT NOT NULL,
            fecha TEXT NOT NULL,
            tratamiento TEXT NOT NULL,
            doctor TEXT NOT NULL
        )
    ''')
    conexion.commit()
    return conexion

def guardar_cita():
    """Inserta un nuevo registro en la base de datos."""
    paciente = entry_paciente.get()
    fecha = entry_fecha.get()
    tratamiento = entry_tratamiento.get()
    doctor = "gallegos" # Usuario del sistema en sesión
    
    if not paciente or not fecha or not tratamiento:
        messagebox.showwarning("Advertencia", "Todos los campos son obligatorios")
        return

    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute("INSERT INTO citas (paciente, fecha, tratamiento, doctor) VALUES (?, ?, ?, ?)", 
                   (paciente, fecha, tratamiento, doctor))
    conexion.commit()
    conexion.close()
    
    # Limpiar campos y actualizar tabla
    limpiar_campos()
    actualizar_tabla()
    messagebox.showinfo("Éxito", "Cita registrada correctamente")

def actualizar_tabla():
    """Lee los datos de SQLite y los muestra en la tabla (Treeview)."""
    # Limpiar la tabla actual
    for fila in tabla.get_children():
        tabla.delete(fila)
        
    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute("SELECT * FROM citas")
    filas = cursor.fetchall()
    conexion.close()
    
    # Insertar los datos frescos
    for fila in filas:
        tabla.insert("", "end", values=fila)

def limpiar_campos():
    entry_paciente.delete(0, tk.END)
    entry_fecha.delete(0, tk.END)
    entry_tratamiento.delete(0, tk.END)

def eliminar_cita():
    """Elimina el registro seleccionado en la tabla."""
    seleccion = tabla.selection()
    if not seleccion:
        messagebox.showwarning("Advertencia", "Selecciona una cita de la tabla para eliminar")
        return
        
    # Obtener el ID del registro seleccionado
    item = tabla.item(seleccion)
    id_cita = item['values'][0]
    
    conexion = conectar_db()
    cursor = conexion.cursor()
    cursor.execute("DELETE FROM citas WHERE id = ?", (id_cita,))
    conexion.commit()
    conexion.close()
    
    actualizar_tabla()
    messagebox.showinfo("Éxito", "Cita eliminada")

# --- 2. Interfaz Gráfica (Tkinter) ---

# Inicializar DB
conectar_db()

ventana = tk.Tk()
ventana.title("Gestor de Citas Clínicas")
ventana.geometry("600x450")

# Frame para el formulario
frame_form = tk.LabelFrame(ventana, text="Registrar Nueva Cita", padx=10, pady=10)
frame_form.pack(fill="x", padx=10, pady=10)

tk.Label(frame_form, text="Paciente:").grid(row=0, column=0, pady=5, sticky="e")
entry_paciente = tk.Entry(frame_form, width=30)
entry_paciente.grid(row=0, column=1, pady=5, padx=5)

tk.Label(frame_form, text="Fecha (DD/MM/AAAA):").grid(row=1, column=0, pady=5, sticky="e")
entry_fecha = tk.Entry(frame_form, width=30)
entry_fecha.grid(row=1, column=1, pady=5, padx=5)

tk.Label(frame_form, text="Tratamiento:").grid(row=2, column=0, pady=5, sticky="e")
entry_tratamiento = tk.Entry(frame_form, width=30)
entry_tratamiento.grid(row=2, column=1, pady=5, padx=5)

btn_guardar = tk.Button(frame_form, text="Guardar Cita", command=guardar_cita, bg="#4CAF50", fg="white")
btn_guardar.grid(row=3, columnspan=2, pady=10)

# Frame para la tabla
frame_tabla = tk.Frame(ventana)
frame_tabla.pack(fill="both", expand=True, padx=10, pady=5)

# Configuración del Treeview (Tabla)
columnas = ("ID", "Paciente", "Fecha", "Tratamiento", "Atiende")
tabla = ttk.Treeview(frame_tabla, columns=columnas, show="headings")

# Definir encabezados
for col in columnas:
    tabla.heading(col, text=col)
    tabla.column(col, width=100) # Ajuste de ancho

tabla.pack(fill="both", expand=True)

# Botón para eliminar
btn_eliminar = tk.Button(ventana, text="Eliminar Seleccionado", command=eliminar_cita, bg="#f44336", fg="white")
btn_eliminar.pack(pady=10)

# Cargar los datos al iniciar
actualizar_tabla()

if __name__ == "__main__":
    ventana.mainloop()