import streamlit as st
import random
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from collections import defaultdict

# --- CONFIGURACIÓN VIA SECRETS ---
# En la nube no escribimos contraseñas en el código.
# Las leeremos de la configuración del servidor (ver paso más abajo).
try:
    GMAIL_USER = st.secrets["GMAIL_USER"]
    GMAIL_PASSWORD = st.secrets["GMAIL_PASSWORD"]
    EMAIL_DESTINO = st.secrets["EMAIL_DESTINO"].split(",") # Separados por coma
except:
    # Valores por defecto por si lo corres en local sin configurar secrets
    GMAIL_USER = "error@config.com"
    GMAIL_PASSWORD = "error"
    EMAIL_DESTINO = []

# --- BASE DE DATOS (50 recetas) ---
RECIPE_DB = [
    # --- POLLO Y AVES ---
    {
        "name": "Pollo al Ajillo con Boniato",
        "protein": "Pollo",
        "ingredients": [{"item": "Muslos de Pollo", "qty": 2, "unit": "ud"}, {"item": "Ajo", "qty": 4, "unit": "dientes"}, {"item": "Boniato", "qty": 1, "unit": "ud"}, {"item": "Vino Blanco", "qty": 30, "unit": "ml"}],
        "instructions": "1. Dorar el pollo. 2. Añadir mucho ajo laminado. 3. Desglasar con vino. 4. Servir con boniato asado en dados."
    },
    {
        "name": "Fajitas de Pollo en Lechuga",
        "protein": "Pollo",
        "ingredients": [{"item": "Pechuga de Pollo", "qty": 150, "unit": "g"}, {"item": "Pimientos Tricolor", "qty": 100, "unit": "g"}, {"item": "Cebolla", "qty": 0.5, "unit": "ud"}, {"item": "Cogollos Lechuga", "qty": 3, "unit": "hojas"}],
        "instructions": "1. Saltear pollo y verduras en tiras con comino y pimentón. 2. Servir sobre las hojas de lechuga como tacos."
    },
    {
        "name": "Brochetas de Pollo y Calabacín",
        "protein": "Pollo",
        "ingredients": [{"item": "Pechuga de Pollo", "qty": 150, "unit": "g"}, {"item": "Calabacín", "qty": 0.5, "unit": "ud"}, {"item": "Tomates Cherry", "qty": 6, "unit": "ud"}],
        "instructions": "1. Montar brochetas alternando pollo y verduras. 2. Hacer a la plancha o barbacoa con hierbas provenzales."
    },
    {
        "name": "Pollo Asado al Limón y Romero",
        "protein": "Pollo",
        "ingredients": [{"item": "Cuarto de Pollo", "qty": 1, "unit": "ud"}, {"item": "Limón", "qty": 1, "unit": "ud"}, {"item": "Romero", "qty": 1, "unit": "rama"}],
        "instructions": "1. Frotar pollo con limón y romero. 2. Hornear 45 min a 200ºC hasta que la piel esté crujiente."
    },
    {
        "name": "Wok de Pollo y Anacardos",
        "protein": "Pollo",
        "ingredients": [{"item": "Pollo troceado", "qty": 150, "unit": "g"}, {"item": "Anacardos", "qty": 20, "unit": "g"}, {"item": "Brócoli", "qty": 100, "unit": "g"}, {"item": "Aminos de Coco", "qty": 15, "unit": "ml"}],
        "instructions": "1. Tostar anacardos. 2. Saltear pollo y brócoli. 3. Mezclar todo con salsa de coco/soja."
    },
    {
        "name": "Pechuga rellena de Espinacas",
        "protein": "Pollo",
        "ingredients": [{"item": "Pechuga entera", "qty": 1, "unit": "ud"}, {"item": "Espinacas", "qty": 50, "unit": "g"}, {"item": "Nueces", "qty": 10, "unit": "g"}],
        "instructions": "1. Abrir pechuga tipo libro. 2. Rellenar con espinacas salteadas y nueces. 3. Cerrar y hornear 20 min."
    },
    {
        "name": "Estofado de Pavo con Calabaza",
        "protein": "Pavo",
        "ingredients": [{"item": "Estofado de Pavo", "qty": 150, "unit": "g"}, {"item": "Calabaza", "qty": 150, "unit": "g"}, {"item": "Caldo de Pollo", "qty": 200, "unit": "ml"}],
        "instructions": "1. Sellar carne. 2. Añadir calabaza y caldo. 3. Cocer a fuego lento 30-40 min."
    },
    {
        "name": "Albóndigas de Pollo y Manzana",
        "protein": "Pollo",
        "ingredients": [{"item": "Carne picada Pollo", "qty": 150, "unit": "g"}, {"item": "Manzana", "qty": 0.5, "unit": "ud"}, {"item": "Huevo", "qty": 0.5, "unit": "ud"}],
        "instructions": "1. Mezclar carne con manzana rallada y huevo. 2. Hornear las bolas 20 min a 180ºC."
    },
    {
        "name": "Alitas de Pollo Crujientes",
        "protein": "Pollo",
        "ingredients": [{"item": "Alitas de Pollo", "qty": 300, "unit": "g"}, {"item": "Pimentón", "qty": 5, "unit": "g"}, {"item": "Ajo en polvo", "qty": 5, "unit": "g"}],
        "instructions": "1. Adobar alitas. 2. Cocinar en Airfryer u horno a 200ºC durante 25 min."
    },
    {
        "name": "Sopa de Pollo y Verduras",
        "protein": "Pollo",
        "ingredients": [{"item": "Pollo desmenuzado", "qty": 100, "unit": "g"}, {"item": "Caldo de Huesos", "qty": 300, "unit": "ml"}, {"item": "Zanahoria/Apio", "qty": 100, "unit": "g"}],
        "instructions": "1. Calentar caldo. 2. Añadir verduras picadas y pollo cocido. 3. Cocinar 15 min."
    },

    # --- TERNERA ---
    {
        "name": "Ropa Vieja (Versión Paleo)",
        "protein": "Ternera",
        "ingredients": [{"item": "Falda de Ternera", "qty": 150, "unit": "g"}, {"item": "Pimiento Rojo", "qty": 0.5, "unit": "ud"}, {"item": "Tomate frito s/azúcar", "qty": 100, "unit": "g"}],
        "instructions": "1. Cocer carne hasta que se deshaga y deshebrar. 2. Sofreír pimiento y mezclar con carne y tomate."
    },
    {
        "name": "Filete con Puré de Coliflor",
        "protein": "Ternera",
        "ingredients": [{"item": "Filete Ternera", "qty": 150, "unit": "g"}, {"item": "Coliflor", "qty": 200, "unit": "g"}, {"item": "Ghee/Aceite", "qty": 10, "unit": "g"}],
        "instructions": "1. Cocer coliflor y triturar con ghee, sal y pimienta. 2. Hacer filete a la plancha."
    },
    {
        "name": "Calabacines Rellenos de Carne",
        "protein": "Ternera",
        "ingredients": [{"item": "Calabacín Redondo", "qty": 2, "unit": "ud"}, {"item": "Carne Picada", "qty": 120, "unit": "g"}, {"item": "Cebolla", "qty": 0.5, "unit": "ud"}],
        "instructions": "1. Vaciar calabacines. 2. Sofreír carne y el interior del calabacín. 3. Rellenar y hornear 20 min."
    },
    {
        "name": "Carpaccio de Ternera",
        "protein": "Ternera",
        "ingredients": [{"item": "Carpaccio Ternera", "qty": 120, "unit": "g"}, {"item": "Rúcula", "qty": 50, "unit": "g"}, {"item": "Nueces", "qty": 10, "unit": "g"}, {"item": "Limón", "qty": 1, "unit": "ud"}],
        "instructions": "1. Disponer carne en plato. 2. Añadir rúcula, nueces, mucho limón y aceite de oliva."
    },
    {
        "name": "Guiso de Ternera con Alcachofas",
        "protein": "Ternera",
        "ingredients": [{"item": "Ternera para guisar", "qty": 150, "unit": "g"}, {"item": "Corazones Alcachofa", "qty": 100, "unit": "g"}, {"item": "Caldo", "qty": 200, "unit": "ml"}],
        "instructions": "1. Sellar carne. 2. Añadir caldo y cocer 40 min. 3. Añadir alcachofas al final."
    },
    {
        "name": "Salteado de Ternera y Espárragos",
        "protein": "Ternera",
        "ingredients": [{"item": "Tiras de Ternera", "qty": 150, "unit": "g"}, {"item": "Espárragos Trigueros", "qty": 100, "unit": "g"}, {"item": "Ajo", "qty": 2, "unit": "dientes"}],
        "instructions": "1. Saltear espárragos troceados. 2. Añadir carne a fuego fuerte con ajo picado."
    },
    {
        "name": "Pastel de Carne y Boniato",
        "protein": "Ternera",
        "ingredients": [{"item": "Carne Picada", "qty": 150, "unit": "g"}, {"item": "Boniato", "qty": 1, "unit": "ud"}, {"item": "Tomate triturado", "qty": 50, "unit": "g"}],
        "instructions": "1. Sofreír carne con tomate. 2. Cocer y machacar boniato. 3. Poner carne en molde, cubrir con puré y gratinar."
    },
    {
        "name": "Churrasco con Chimichurri",
        "protein": "Ternera",
        "ingredients": [{"item": "Churrasco Ternera", "qty": 200, "unit": "g"}, {"item": "Perejil/Orégano/Ajo", "qty": 10, "unit": "g"}, {"item": "Vinagre", "qty": 10, "unit": "ml"}],
        "instructions": "1. Hacer carne a la parrilla/plancha. 2. Mezclar hierbas con aceite y vinagre para la salsa."
    },
    {
        "name": "Ternera con Setas y Bambú",
        "protein": "Ternera",
        "ingredients": [{"item": "Filete Ternera", "qty": 150, "unit": "g"}, {"item": "Setas Variadas", "qty": 100, "unit": "g"}, {"item": "Brotes Bambú", "qty": 50, "unit": "g"}],
        "instructions": "1. Cortar todo en tiras. 2. Saltear en wok muy caliente con un poco de aceite."
    },
    {
        "name": "Pimientos Rellenos",
        "protein": "Ternera",
        "ingredients": [{"item": "Pimientos Piquillo", "qty": 6, "unit": "ud"}, {"item": "Carne Picada", "qty": 120, "unit": "g"}, {"item": "Cebolla", "qty": 0.25, "unit": "ud"}],
        "instructions": "1. Sofreír carne y cebolla. 2. Rellenar pimientos. 3. Calentar en sartén o microondas."
    },

    # --- CERDO ---
    {
        "name": "Lomo con Manzana y Canela",
        "protein": "Cerdo",
        "ingredients": [{"item": "Lomo de Cerdo", "qty": 150, "unit": "g"}, {"item": "Manzana", "qty": 1, "unit": "ud"}, {"item": "Canela", "qty": 2, "unit": "g"}],
        "instructions": "1. Dorar lomo. 2. Añadir gajos de manzana y canela. 3. Tapar y cocinar hasta que la manzana ablande."
    },
    {
        "name": "Costillas al Horno con Especias",
        "protein": "Cerdo",
        "ingredients": [{"item": "Costillar Cerdo", "qty": 300, "unit": "g"}, {"item": "Pimentón/Comino", "qty": 10, "unit": "g"}, {"item": "Ensalada Coleslaw", "qty": 100, "unit": "g"}],
        "instructions": "1. Frotar especias en costillas. 2. Hornear 1h a 180ºC. 3. Servir con ensalada de col."
    },
    {
        "name": "Solomillo al Whisky (Sin harina)",
        "protein": "Cerdo",
        "ingredients": [{"item": "Solomillo Cerdo", "qty": 150, "unit": "g"}, {"item": "Whisky/Coñac", "qty": 30, "unit": "ml"}, {"item": "Ajo", "qty": 4, "unit": "dientes"}],
        "instructions": "1. Sellar medallones. 2. Sofreír ajos enteros. 3. Añadir licor y reducir salsa."
    },
    {
        "name": "Salteado de Cerdo y Piña",
        "protein": "Cerdo",
        "ingredients": [{"item": "Magro de Cerdo", "qty": 150, "unit": "g"}, {"item": "Piña natural", "qty": 100, "unit": "g"}, {"item": "Pimiento Verde", "qty": 0.5, "unit": "ud"}],
        "instructions": "1. Saltear carne y pimiento. 2. Añadir piña al final para caramelizar un poco."
    },
    {
        "name": "Carnitas en Hoja de Lechuga",
        "protein": "Cerdo",
        "ingredients": [{"item": "Aguja de Cerdo", "qty": 150, "unit": "g"}, {"item": "Naranja/Lima", "qty": 1, "unit": "ud"}, {"item": "Cogollos Lechuga", "qty": 3, "unit": "ud"}],
        "instructions": "1. Cocinar carne lentamente con zumo cítrico hasta que se deshebre. 2. Servir en hojas de lechuga con salsa."
    },
    {
        "name": "Chuletas con Repollo Salteado",
        "protein": "Cerdo",
        "ingredients": [{"item": "Chuletas Sajonia", "qty": 2, "unit": "ud"}, {"item": "Repollo", "qty": 150, "unit": "g"}, {"item": "Pimentón", "qty": 5, "unit": "g"}],
        "instructions": "1. Cortar repollo en juliana y saltear con pimentón. 2. Hacer chuletas a la plancha."
    },
    {
        "name": "Cerdo al Curry Rojo",
        "protein": "Cerdo",
        "ingredients": [{"item": "Magro troceado", "qty": 150, "unit": "g"}, {"item": "Pasta Curry Rojo", "qty": 10, "unit": "g"}, {"item": "Leche de Coco", "qty": 100, "unit": "ml"}],
        "instructions": "1. Dorar carne. 2. Añadir curry y leche de coco. 3. Cocinar 15 min a fuego medio."
    },
    {
        "name": "Secreto Ibérico con Pimientos",
        "protein": "Cerdo",
        "ingredients": [{"item": "Secreto Ibérico", "qty": 150, "unit": "g"}, {"item": "Pimientos Padrón", "qty": 100, "unit": "g"}, {"item": "Sal Maldón", "qty": 2, "unit": "g"}],
        "instructions": "1. Hacer secreto a la plancha sin aceite (suelta grasa). 2. Freír pimientos en esa grasa."
    },
    {
        "name": "Butifarra con Setas",
        "protein": "Cerdo",
        "ingredients": [{"item": "Butifarra fresca", "qty": 150, "unit": "g"}, {"item": "Setas/Rovellons", "qty": 150, "unit": "g"}, {"item": "Ajo/Perejil", "qty": 5, "unit": "g"}],
        "instructions": "1. Trocear butifarra y saltear. 2. Añadir setas y cocinar hasta que no quede agua."
    },
    {
        "name": "Brochetas de Cerdo Morunas",
        "protein": "Cerdo",
        "ingredients": [{"item": "Pincho Moruno", "qty": 150, "unit": "g"}, {"item": "Cebolla", "qty": 0.5, "unit": "ud"}, {"item": "Pimiento", "qty": 0.5, "unit": "ud"}],
        "instructions": "1. Ensartar carne adobada con verduras. 2. Hacer a la plancha fuerte."
    },

    # --- PESCADO Y MARISCO ---
    {
        "name": "Bacalao con Salsa de Tomate",
        "protein": "Pescado",
        "ingredients": [{"item": "Lomo Bacalao", "qty": 1, "unit": "ud"}, {"item": "Salsa Tomate Casera", "qty": 100, "unit": "g"}, {"item": "Pimiento Rojo", "qty": 50, "unit": "g"}],
        "instructions": "1. Sofreír pimiento. 2. Añadir tomate. 3. Cocinar bacalao dentro de la salsa 8 min."
    },
    {
        "name": "Lubina a la Espalda",
        "protein": "Pescado",
        "ingredients": [{"item": "Lubina abierta", "qty": 1, "unit": "ud"}, {"item": "Ajo", "qty": 3, "unit": "dientes"}, {"item": "Guindilla", "qty": 1, "unit": "ud"}, {"item": "Vinagre", "qty": 10, "unit": "ml"}],
        "instructions": "1. Hornear lubina 15 min. 2. Sofreír ajos y guindilla. 3. Echar sofrito y vinagre sobre el pescado."
    },
    {
        "name": "Tataki de Atún con Sésamo",
        "protein": "Pescado",
        "ingredients": [{"item": "Lomo de Atún Rojo", "qty": 150, "unit": "g"}, {"item": "Sésamo", "qty": 10, "unit": "g"}, {"item": "Aguacate", "qty": 0.5, "unit": "ud"}],
        "instructions": "1. Rebozar atún en sésamo. 2. Marcar en sartén 10 seg por lado. 3. Cortar y servir con aguacate."
    },
    {
        "name": "Pulpo a la Parrilla con Boniato",
        "protein": "Marisco",
        "ingredients": [{"item": "Pata Pulpo Cocida", "qty": 1, "unit": "ud"}, {"item": "Boniato", "qty": 1, "unit": "ud"}, {"item": "Pimentón", "qty": 5, "unit": "g"}],
        "instructions": "1. Asar boniato. 2. Marcar pulpo en parrilla. 3. Servir con aceite y pimentón (Estilo gallego paleo)."
    },
    {
        "name": "Mejillones al Vapor con Limón",
        "protein": "Marisco",
        "ingredients": [{"item": "Mejillones frescos", "qty": 500, "unit": "g"}, {"item": "Limón", "qty": 1, "unit": "ud"}, {"item": "Laurel", "qty": 1, "unit": "hoja"}],
        "instructions": "1. Limpiar mejillones. 2. Poner en olla con un dedo de agua, limón y laurel. 3. Tapar hasta que abran."
    },
    {
        "name": "Ceviche de Corvina",
        "protein": "Pescado",
        "ingredients": [{"item": "Corvina fresca", "qty": 150, "unit": "g"}, {"item": "Lima", "qty": 2, "unit": "ud"}, {"item": "Cebolla Morada", "qty": 0.25, "unit": "ud"}, {"item": "Cilantro", "qty": 5, "unit": "g"}],
        "instructions": "1. Cortar pescado en dados. 2. Macerar en zumo de lima 20 min. 3. Añadir cebolla y cilantro picados."
    },
    {
        "name": "Sardinas Asadas con Ensalada",
        "protein": "Pescado",
        "ingredients": [{"item": "Sardinas", "qty": 6, "unit": "ud"}, {"item": "Tomate", "qty": 1, "unit": "ud"}, {"item": "Pepino", "qty": 0.5, "unit": "ud"}],
        "instructions": "1. Hacer sardinas a la plancha con sal gorda. 2. Acompañar de ensalada fresca."
    },
    {
        "name": "Calamares en su Tinta (Sin arroz)",
        "protein": "Marisco",
        "ingredients": [{"item": "Calamares", "qty": 200, "unit": "g"}, {"item": "Tinta Calamar", "qty": 1, "unit": "sobre"}, {"item": "Cebolla", "qty": 1, "unit": "ud"}],
        "instructions": "1. Pochar mucha cebolla. 2. Añadir calamar y tinta disuelta. 3. Cocer lento 30 min."
    },
    {
        "name": "Trucha con Jamón",
        "protein": "Pescado",
        "ingredients": [{"item": "Trucha asalmonada", "qty": 1, "unit": "ud"}, {"item": "Jamón Serrano", "qty": 2, "unit": "lonchas"}, {"item": "Almendras laminadas", "qty": 10, "unit": "g"}],
        "instructions": "1. Poner jamón dentro de la trucha. 2. Cerrar y hacer a la plancha/horno con almendras por encima."
    },
    {
        "name": "Pastel de Pescado y Calabaza",
        "protein": "Pescado",
        "ingredients": [{"item": "Merluza/Bacalao", "qty": 150, "unit": "g"}, {"item": "Calabaza", "qty": 100, "unit": "g"}, {"item": "Huevo", "qty": 1, "unit": "ud"}],
        "instructions": "1. Cocer pescado y calabaza. 2. Desmigar y mezclar con huevo batido. 3. Cuajar al baño maría o microondas."
    },

    # --- HUEVOS Y VEGETARIANO (PALEO) ---
    {
        "name": "Shakshuka (Huevos en Tomate)",
        "protein": "Huevo",
        "ingredients": [{"item": "Huevos", "qty": 2, "unit": "ud"}, {"item": "Tomate triturado", "qty": 150, "unit": "g"}, {"item": "Pimiento/Cebolla", "qty": 100, "unit": "g"}, {"item": "Comino", "qty": 2, "unit": "g"}],
        "instructions": "1. Hacer sofrito de verduras y tomate especiado. 2. Cascar huevos encima. 3. Tapar hasta que cuajen."
    },
    {
        "name": "Tortilla de Calabacín (Sin Patata)",
        "protein": "Huevo",
        "ingredients": [{"item": "Huevos", "qty": 2, "unit": "ud"}, {"item": "Calabacín", "qty": 1, "unit": "ud"}, {"item": "Cebolla", "qty": 0.5, "unit": "ud"}],
        "instructions": "1. Pochar calabacín y cebolla muy lento. 2. Mezclar con huevo batido. 3. Cuajar tortilla."
    },
    {
        "name": "Huevos Rellenos de Atún y Aguacate",
        "protein": "Huevo",
        "ingredients": [{"item": "Huevos Cocidos", "qty": 2, "unit": "ud"}, {"item": "Lata Atún", "qty": 0.5, "unit": "ud"}, {"item": "Aguacate", "qty": 0.5, "unit": "ud"}],
        "instructions": "1. Mezclar yemas con aguacate machacado y atún. 2. Rellenar las claras."
    },
    {
        "name": "Revuelto de Ajetes y Gambas",
        "protein": "Huevo",
        "ingredients": [{"item": "Huevos", "qty": 2, "unit": "ud"}, {"item": "Ajetes tiernos", "qty": 50, "unit": "g"}, {"item": "Gambas peladas", "qty": 50, "unit": "g"}],
        "instructions": "1. Saltear ajetes y gambas. 2. Añadir huevos batidos y remover hasta cuajar suave."
    },
    {
        "name": "Frittata de Espinacas y Champiñones",
        "protein": "Huevo",
        "ingredients": [{"item": "Huevos", "qty": 2, "unit": "ud"}, {"item": "Espinacas", "qty": 50, "unit": "g"}, {"item": "Champiñones", "qty": 50, "unit": "g"}],
        "instructions": "1. Saltear verduras. 2. Cubrir con huevo en sartén apta para horno. 3. Gratinar 5 min."
    },
    {
        "name": "Huevos al Plato con Chorizo",
        "protein": "Huevo",
        "ingredients": [{"item": "Huevos", "qty": 2, "unit": "ud"}, {"item": "Chorizo (Sin aditivos)", "qty": 30, "unit": "g"}, {"item": "Salsa Tomate", "qty": 50, "unit": "g"}],
        "instructions": "1. Poner tomate caliente en cazuela. 2. Poner huevos y chorizo. 3. Hornear hasta cuajar clara."
    },
    {
        "name": "Tortilla de Bacalao",
        "protein": "Huevo",
        "ingredients": [{"item": "Huevos", "qty": 2, "unit": "ud"}, {"item": "Bacalao desalado", "qty": 50, "unit": "g"}, {"item": "Pimiento Verde", "qty": 0.5, "unit": "ud"}],
        "instructions": "1. Saltear pimiento y bacalao desmigado. 2. Cuajar tortilla jugosa."
    },
    {
        "name": "Pastel de Verduras y Huevo",
        "protein": "Huevo",
        "ingredients": [{"item": "Huevos", "qty": 2, "unit": "ud"}, {"item": "Zanahoria/Calabacín", "qty": 150, "unit": "g"}, {"item": "Harina Almendra", "qty": 20, "unit": "g"}],
        "instructions": "1. Rallar verduras. 2. Mezclar con huevo y harina. 3. Hornear en moldes de muffin 20 min."
    },
    {
        "name": "Huevos Benedictinos sobre Portobello",
        "protein": "Huevo",
        "ingredients": [{"item": "Huevos Poché", "qty": 2, "unit": "ud"}, {"item": "Portobellos Gigantes", "qty": 2, "unit": "ud"}, {"item": "Jamón cocido extra", "qty": 2, "unit": "lonchas"}],
        "instructions": "1. Asar champiñones (base). 2. Poner jamón y huevo poché encima."
    },
    {
        "name": "Crema de Calabacín con Huevo Poché",
        "protein": "Huevo",
        "ingredients": [{"item": "Calabacín", "qty": 200, "unit": "g"}, {"item": "Caldo", "qty": 100, "unit": "ml"}, {"item": "Huevo", "qty": 1, "unit": "ud"}],
        "instructions": "1. Cocer y triturar calabacín. 2. Servir con un huevo poché en el centro."
    }
]

DIAS_SEMANA = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
CATEGORY_MAP = {"Carnicería": ["Pollo", "Ternera", "Cerdo", "Jamón", "Carne"], "Pescadería": ["Salmón", "Merluza", "Gambas"], "Frutas y Verduras": ["Aguacate", "Espinacas", "Calabacín", "Limón", "Boniato", "Verduras"], "Huevos": ["Huevos"], "Despensa": ["Tomate", "Leche Coco", "Curry"]}

# --- FUNCIONES ---

def get_category(ingredient_name):
    for cat, items in CATEGORY_MAP.items():
        for item in items:
            if item.lower() in ingredient_name.lower(): return cat
    return "Otros"

def generate_menu(days):
    available = RECIPE_DB.copy()
    random.shuffle(available)
    plan = {}
    for day in days:
        if len(available) < 2: available = RECIPE_DB.copy(); random.shuffle(available)
        lunch = available.pop(0)
        dinner = next((m for i, m in enumerate(available) if m['protein'] != lunch['protein']), available[0])
        if dinner in available: available.remove(dinner)
        plan[day] = {"Comida": lunch, "Cena": dinner}
    return plan

def generate_shopping_list(plan, people):
    totals = {}
    for day, meals in plan.items():
        for tipo in ['Comida', 'Cena']:
            for ing in meals[tipo]['ingredients']:
                key = (ing['item'], ing['unit'])
                totals[key] = totals.get(key, 0) + (ing['qty'] * people)
    
    categorized = defaultdict(list)
    for (name, unit), qty in totals.items():
        cat = get_category(name)
        qty_display = int(qty) if qty % 1 == 0 else round(qty, 2)
        categorized[cat].append(f"{name}: {qty_display} {unit}")
    
    text = f"🛒 *LISTA DE COMPRA ({people} pers)*\n"
    for cat in ["Frutas y Verduras", "Carnicería", "Pescadería", "Huevos", "Despensa", "Otros"]:
        if cat in categorized and categorized[cat]:
            text += f"\n*{cat.upper()}*\n" + "\n".join([f"- {x}" for x in categorized[cat]]) + "\n"
    return text

def format_whatsapp(plan, shop_list):
    msg = "📅 *MENÚ SEMANAL* 🥑\n\n"
    for d, m in plan.items(): msg += f"*{d}*: ☀️ {m['Comida']['name']} | 🌙 {m['Cena']['name']}\n"
    return msg + "\n" + shop_list

def format_email(plan, shop_list):
    html = "MENÚ DETALLADO\n\n" + shop_list + "\n\nRECETAS:\n"
    for d, m in plan.items():
        for t in ['Comida', 'Cena']:
            html += f"{d} - {t}: {m[t]['name']}\nPasos: {m[t]['instructions']}\n\n"
    return html

# --- INTERFAZ WEB ---

st.set_page_config(page_title="Planificador Paleo", page_icon="🥑", layout="wide")
st.title("🥑 Generador de Menús Paleo (Nube)")

st.sidebar.header("Configuración")
num_people = st.sidebar.slider("Personas", 1, 10, 4)

if 'plan' not in st.session_state: st.session_state.plan = None
if 'shopping_list' not in st.session_state: st.session_state.shopping_list = None

if st.button("🎲 Generar Menú", use_container_width=True):
    st.session_state.plan = generate_menu(DIAS_SEMANA)
    st.session_state.shopping_list = generate_shopping_list(st.session_state.plan, num_people)
    st.success("¡Menú creado!")

if st.session_state.plan:
    col_menu, col_list = st.columns([0.6, 0.4])
    
    with col_menu:
        st.subheader("📅 Tu Semana")
        for day, meals in st.session_state.plan.items():
            st.markdown(f"**{day}**")
            with st.expander(f"☀️ {meals['Comida']['name']}"):
                st.write(meals['Comida']['instructions'])
            with st.expander(f"🌙 {meals['Cena']['name']}"):
                st.write(meals['Cena']['instructions'])
            st.divider()

    with col_list:
        st.subheader("🛒 Lista de Compra")
        st.text_area("Copia esto", st.session_state.shopping_list, height=500)

    st.markdown("---")
    st.subheader("📤 Acciones")
    
    c1, c2 = st.columns(2)
    
    with c1:
        # NUEVO: En vez de enviar automático, mostramos el texto listo para copiar
        st.info("📱 Para WhatsApp")
        msg = format_whatsapp(st.session_state.plan, st.session_state.shopping_list)
        st.code(msg, language="text") 
        st.caption("Haz clic en el icono de copiar arriba a la derecha del cuadro ↑ y pégalo en WhatsApp.")

    with c2:
        st.info("📧 Para Email")
        if st.button("Enviar Email Ahora"):
            try:
                body = format_email(st.session_state.plan, st.session_state.shopping_list)
                msg = MIMEMultipart()
                msg['From'] = GMAIL_USER
                msg['To'] = ", ".join(EMAIL_DESTINO)
                msg['Subject'] = f"Menú Paleo Semanal"
                msg.attach(MIMEText(body, 'plain'))
                server = smtplib.SMTP('smtp.gmail.com', 587)
                server.starttls()
                server.login(GMAIL_USER, GMAIL_PASSWORD)
                server.sendmail(GMAIL_USER, EMAIL_DESTINO, msg.as_string())
                server.quit()
                st.success("¡Email enviado!")
            except Exception as e:
                st.error(f"Error: {e}. Revisa los 'Secrets'.")