import sqlite3
import json

DB_PATH = "prospe.db"
INFO_PATH = "info_general.json"

def buscar_platos(ingrediente_o_nombre: str = "", excluir_alergeno: str = "", categoria: str = "") -> str:
    """Busca platos en la base de datos por nombre/ingrediente, categoría o excluyendo alérgenos."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    query = "SELECT nombre, categoria, precio, etiqueta, ingredientes_completos, alergenos FROM platos WHERE 1=1"
    params = []

    if categoria:
        query += " AND LOWER(categoria) = LOWER(?)"
        params.append(categoria.strip())

    if ingrediente_o_nombre:
        query += " AND (LOWER(nombre) LIKE LOWER(?) OR LOWER(ingredientes_completos) LIKE LOWER(?))"
        termino = f"%{ingrediente_o_nombre.strip()}%"
        params.extend([termino, termino])

    if excluir_alergeno:
        query += " AND LOWER(alergenos) NOT LIKE LOWER(?)"
        params.append(f"%{excluir_alergeno.strip()}%")

    cursor.execute(query, params)
    resultados = [dict(row) for row in cursor.fetchall()]
    conn.close()

    if not resultados:
        return json.dumps({"mensaje": "No se encontraron platos con esos criterios."}, ensure_ascii=False)
    
    return json.dumps(resultados, ensure_ascii=False)

def gestionar_reserva(accion: str, fecha: str, hora: str, comensales: int, nombre: str = "", telefono: str = "") -> str:
    """Comprueba disponibilidad o registra una nueva reserva en SQLite."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Comprobar ocupación en esa fecha y hora (máximo 10 reservas por turno)
    cursor.execute("SELECT COUNT(*) FROM reservas WHERE fecha = ? AND hora = ?", (fecha, hora))
    reservas_existentes = cursor.fetchone()[0]

    if accion == "comprobar":
        conn.close()
        if reservas_existentes < 10:
            return json.dumps({"disponible": True, "mensaje": f"Hay mesa libre el {fecha} a las {hora} para {comensales} personas."})
        return json.dumps({"disponible": False, "mensaje": f"Lo sentimos, estamos completos el {fecha} a las {hora}."})

    elif accion == "crear":
        if reservas_existentes >= 10:
            conn.close()
            return json.dumps({"exito": False, "mensaje": "No queda disponibilidad para esa hora."})
        if not nombre.strip() or not telefono.strip():
            conn.close()
            return json.dumps({"exito": False, "mensaje": "Falta el nombre o el teléfono del cliente para confirmar."})

        cursor.execute("""
            INSERT INTO reservas (fecha, hora, comensales, nombre_cliente, telefono)
            VALUES (?, ?, ?, ?, ?)
        """, (fecha, hora, comensales, nombre.strip(), telefono.strip()))
        reserva_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return json.dumps({
            "exito": True,
            "id_reserva": reserva_id,
            "mensaje": f"Reserva #{reserva_id} confirmada a nombre de {nombre} para {comensales} personas el {fecha} a las {hora}."
        }, ensure_ascii=False)

    conn.close()
    return json.dumps({"error": "Acción no válida. Usa 'comprobar' o 'crear'."})

def obtener_info_restaurante() -> str:
    """Devuelve horarios, dirección, contacto y políticas generales de Prospe."""
    with open(INFO_PATH, "r", encoding="utf-8") as f:
        return f.read()
