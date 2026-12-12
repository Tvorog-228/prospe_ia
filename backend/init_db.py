import sqlite3

def init_database():
    conn = sqlite3.connect("prospe.db")
    cursor = conn.cursor()

    # 1. Crear tabla de platos
    cursor.execute("DROP TABLE IF EXISTS platos")
    cursor.execute("""
        CREATE TABLE platos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nombre TEXT NOT NULL,
            categoria TEXT NOT NULL,
            precio REAL NOT NULL,
            etiqueta TEXT,
            descripcion_carta TEXT,
            ingredientes_completos TEXT NOT NULL,
            alergenos TEXT NOT NULL
        )
    """)

    # 2. Crear tabla de reservas
    cursor.execute("DROP TABLE IF EXISTS reservas")
    cursor.execute("""
        CREATE TABLE reservas (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            fecha TEXT NOT NULL,
            hora TEXT NOT NULL,
            comensales INTEGER NOT NULL,
            nombre_cliente TEXT NOT NULL,
            telefono TEXT NOT NULL,
            notas TEXT
        )
    """)

    # 3. Datos enriquecidos de la carta de Prospe
    platos_prospe = [
        # ENTRANTES
        (
            "Hummus de remolacha",
            "entrantes",
            9.00,
            "Vegano",
            "Remolacha asada, tahini artesanal, comino, limón. Con pan de masa madre tostado.",
            "garbanzos cocidos, remolacha asada, tahini (pasta de sésamo), zumo de limón, ajo confitado, comino molido, aceite de oliva virgen extra, sal marina, pan de masa madre (harina de trigo, agua, sal, levadura madre)",
            "gluten, sésamo"
        ),
        (
            "Burrata con tomates",
            "entrantes",
            12.00,
            "Top ventas",
            "Burrata fresca, tomates cherry de temporada, pesto de albahaca y aceite de oliva virgen extra.",
            "queso burrata fresca (leche de vaca pasteurizada, nata, cuajo), tomates cherry de temporada, albahaca fresca, piñones tostados, queso parmesano, ajo fresco, aceite de oliva virgen extra, pimienta negra",
            "lácteos, frutos secos (piñones)"
        ),
        (
            "Tartar de atún",
            "entrantes",
            16.00,
            "Chef rec.",
            "Atún de almadraba, aguacate, pepino, miso blanco y sésamo tostado. Servido frío.",
            "lomo de atún rojo de almadraba, aguacate, pepino, cebolleta fresca, pasta de miso blanco (soja, arroz), salsa de soja sin gluten, aceite de sésamo, semillas de sésamo tostado, zumo de lima, jengibre rallado",
            "pescado, soja, sésamo"
        ),
        # PRINCIPALES
        (
            "Green Bowl",
            "principales",
            14.00,
            "Vegano",
            "Quinoa, kale salteado, aguacate, edamame, pepino, semillas de girasol y aderezo de tahini-limón.",
            "quinoa blanca y roja, col kale salteada con ajo, aguacate, habas de edamame, pepino, cebolla morada encurtida, semillas de girasol, tahini, zumo de limón, aceite de oliva virgen extra, sirope de agave",
            "soja, sésamo"
        ),
        (
            "Salmón a la plancha",
            "principales",
            19.00,
            "Top ventas",
            "Salmón salvaje, coliflor asada, salsa de yogur con eneldo y alcaparras, chips de remolacha.",
            "lomo de salmón salvaje, coliflor asada, yogur griego natural, eneldo fresco, alcaparras, ajo en polvo, ralladura de limón, remolacha deshidratada, aceite de oliva virgen extra, sal",
            "pescado, lácteos"
        ),
        (
            "Pollo de corral",
            "principales",
            16.00,
            "Chef rec.",
            "Muslo de pollo marinado, bulgur con hierbas frescas, zanahoria glaseada y tzatziki casero.",
            "contramuslo de pollo de corral deshuesado, marinada (ajo, cebolla, pimentón dulce, limón, tomillo), trigo bulgur, perejil, menta fresca, zanahoria baby glaseada con miel, salsa tzatziki (yogur griego, pepino, ajo, aceite de oliva)",
            "gluten, lácteos"
        ),
        (
            "Pasta con setas",
            "principales",
            15.00,
            "Vegetariano",
            "Pasta integral artesanal, setas silvestres, mantequilla de trufa, parmesano y tomillo fresco.",
            "pasta integral de trigo duro (contiene huevo), boletus y setas de temporada, chalota (cebolla), ajo, mantequilla con trufa negra, queso parmesano curado, vino blanco para cocinar, tomillo fresco, pimienta negra",
            "gluten, huevo, lácteos, sulfitos"
        ),
        # POSTRES
        (
            "Cheesecake vasca",
            "postres",
            7.00,
            "Top ventas",
            "Tarta de queso cremoso al horno, caramelizada por fuera, suave por dentro. Con compota de frutos rojos.",
            "queso crema, nata líquida para montar, huevos camperos, azúcar, harina de maíz (maicena), extracto de vainilla, compota casera de frambuesas, arándanos y fresas",
            "lácteos, huevo"
        ),
        (
            "Brownie de chocolate",
            "postres",
            8.00,
            "Vegetariano",
            "Cacao al 72%, crujiente por fuera y húmedo por dentro. Con helado de vainilla de Madagascar.",
            "chocolate negro 72% cacao, mantequilla, huevos camperos, azúcar moreno, harina de trigo, nueces pecanas, sal en escamas, bola de helado de vainilla de Madagascar (leche, nata, yema de huevo, vainilla)",
            "gluten, lácteos, huevo, frutos secos (nueces)"
        ),
        # BEBIDAS
        (
            "Limonada de jengibre",
            "bebidas",
            4.50,
            "Sin alcohol",
            "Zumo de limón natural, jengibre fresco, jarabe de agave y agua con gas. Refrescante y energizante.",
            "zumo de limón recién exprimido, raíz de jengibre fresco prensado, sirope de agave ecológico, agua mineral con gas, hojas de hierbabuena",
            "ninguno"
        ),
        (
            "Spritz de naranja",
            "bebidas",
            9.00,
            "Cocktail",
            "Aperol, prosecco, soda, naranja sanguina y romero fresco. El aperitivo de la casa.",
            "licor Aperol, vino espumoso Prosecco D.O.C., soda, zumo y rodaja de naranja sanguina, rama de romero fresco (contiene alcohol)",
            "sulfitos"
        ),
        (
            "Vinos naturales",
            "bebidas",
            5.00,
            "Vino",
            "Selección de pequeños productores: blancos, tintos y naranjos. Carta completa disponible.",
            "uva ecológica fermentada con levaduras autóctonas sin filtrar ni sulfitos añadidos (precio por copa desde 5€; blancos, tintos y brisados/naranjos)",
            "sulfitos (naturales)"
        )
    ]

    cursor.executemany("""
        INSERT INTO platos (nombre, categoria, precio, etiqueta, descripcion_carta, ingredientes_completos, alergenos)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, platos_prospe)

    conn.commit()
    conn.close()
    print("Base de datos 'prospe.db' generada con éxito con 12 platos.")

if __name__ == "__main__":
    init_database()
