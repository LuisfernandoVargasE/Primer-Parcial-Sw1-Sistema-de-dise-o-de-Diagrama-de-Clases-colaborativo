


import google.generativeai as genai
import os
import json # Para manejar la respuesta JSON


GOOGLE_API_KEY = "AIzaSyD1gNn3pHWdWm7MhAexDXRdpmxJdOWamt0"

if GOOGLE_API_KEY is None:
    raise ValueError("La variable de entorno GOOGLE_API_KEY no está configurada.")

genai.configure(api_key=GOOGLE_API_KEY)


model = genai.GenerativeModel('models/gemma-3n-e4b-it') #version anterior
#model = genai.GenerativeModel('models/gemini-1.5-pro') #models/gemini-1.5-pro
#model = genai.GenerativeModel('models/gemini-1.5-flash') # Modelo más rápido y confiable



# --- 3. El Prompt Maestro (para el modelo de IA) ---
CLASS_VISIBILITY = ["public", "private", "protected", "package"]
CLASS_STEREOTYPES = ["abstract", "interface", "enumeration", "utility", "entity", "service", "controller", "repository", "dto", "component"]

# Tipos de relaciones UML
UML_RELATIONSHIPS = [
    "association",           # Asociación simple
    "aggregation",          # Agregación (diamante vacío)
    "composition",          # Composición (diamante lleno)
    "inheritance",          # Herencia/Generalización
    "realization",          # Realización (interfaz)
    "dependency",           # Dependencia
    "association_one_to_one",    # Asociación 1:1
    "association_one_to_many",   # Asociación 1:*
    "association_many_to_many"   # Asociación *:*
]

# Tipos de datos UML estándar
UML_DATA_TYPES = [
    "String", "Int", "Boolean", "Float", "Double", "Date", "Time", 
    "DateTime", "Character", "Byte", "Short", "Long", "BigDecimal",
    "Collection", "List", "Set", "Map", "Array", "void"
]

def generate_uml_class_diagram_json(user_prompt: str) -> str:
    """
    Genera un JSON de diagrama de clases UML basado en el prompt del usuario.

    Args:
        user_prompt: La descripción del sistema o dominio que el usuario desea modelar.

    Returns:
        Una cadena JSON que representa el diagrama de clases UML completo.
    """
    print(f"🔍 Generando UML para prompt: {user_prompt}")
    
    master_prompt = f"""
    Genera un JSON con elementos UML para una pizarra digital.

    ESTRUCTURA REQUERIDA:
        "elementos": [
            {{
                "tipo": "",
                "id": Date.now() + Math.random(), 
                "name": "Usuario",
                "x": 100,
                "y": 100,
                "w": 170,
                "h": 150,
                "attributes": ["+ nombre: String"],
                "methods": ["+ getNombre(): String"]
            }}
        ]
    }}

    REGLAS:
    - Solo usa tipos: "Class", "Association", "Composition", "Aggregation"
    - Para clases: incluye "tipo" que siempre sera "Class", "id" único, "name", "x", "y", "w", "h", "attributes"[] que son los atributos de la clase, "methods"[] que son los métodos de la clase
    - Para relaciones: incluye "tipo" que puede ser "Association", "Composition", "Aggregation", "from" que sera el id de la clase origen, "to" que sera el id de la clase destino, "label", "multOrigen" que puede ser '1' o '*', "multDestino" que puede ser '1' o '*'
    - Si la relación es de tipo "Composition" o "Aggregation", el atributo "label" estará vacio y el atributo "multOrigen" sera '1' y el atributo "multDestino" sera '*'
    - Atributos formato: "+ nombre: Tipo"
    - Métodos formato: "+ nombre(): TipoRetorno"

    Sistema a modelar: {user_prompt}

    Responde SOLO con el JSON válido, sin explicaciones.
    """
    
    try:
        print("🤖 Enviando prompt a Gemini...")
        response = model.generate_content(master_prompt)
        print(f"✅ Respuesta recibida: {len(response.text)} caracteres")
        
        # La respuesta puede contener texto adicional, intentar parsear solo el JSON
        json_output = response.text.strip()
        print(f"📝 Texto crudo: {json_output[:200]}...")
        
        # Asegúrate de que solo sea JSON válido. A veces los modelos añaden comentarios o ```json
        if json_output.startswith("```json"):
            json_output = json_output[7:]
        if json_output.endswith("```"):
            json_output = json_output[:-3]

        print("🔍 Intentando parsear JSON...")
        # Validar que la salida sea JSON
        json.loads(json_output) # Esto lanzará un error si no es JSON válido
        print("✅ JSON válido generado")
        return json_output
    except Exception as e:
        print(f"❌ Error al generar JSON: {e}")
        # Aquí podrías retornar un JSON de error o manejarlo de otra manera
        return json.dumps({"error": "No se pudo generar el JSON de UML", "details": str(e)})

# --- 4. Ejemplo de uso en tu sistema (ej. una API REST) ---
from flask import Flask, request, jsonify
from flask_cors import CORS


app = Flask(__name__)
CORS(app)

@app.route('/generate_uml_diagram', methods=['POST'])
def generate_uml_diagram_endpoint():
    print("🚀 Endpoint /generate_uml_diagram llamado")
    data = request.json
    user_prompt = data.get('prompt')
    print(f"📝 Prompt recibido: {user_prompt}")

    if not user_prompt:
        print("❌ Error: No se proporcionó prompt")
        return jsonify({"error": "Se requiere un 'prompt' en el cuerpo de la solicitud"}), 400

    print("🔄 Generando UML...")
    uml_json_string = generate_uml_class_diagram_json(user_prompt)

    try:
        print("🔍 Parseando respuesta...")
        # Intentar devolver el JSON parseado si es válido
        parsed_json = json.loads(uml_json_string)
        print("✅ JSON válido, enviando respuesta")
        return jsonify(parsed_json)
    except json.JSONDecodeError as e:
        print(f"❌ Error parseando JSON: {e}")
        # Si la respuesta del modelo no fue un JSON válido, devolverla como texto o un error
        return jsonify({"error": "El modelo no pudo generar un JSON válido", "response_text": uml_json_string}), 500


if __name__ == '__main__':
    # Para ejecutar este ejemplo, necesitas Flask instalado: pip install Flask
    # Y la clave de API configurada.
    # En un entorno de producción, usarías un servidor WSGI como Gunicorn/uWSGI
    # y configurarías el puerto y el host de forma segura.
    print("Iniciando servidor Flask en [http://127.0.0.1:5000](http://127.0.0.1:5000)")
    print("Envía solicitudes POST a /generate_uml_diagram con un JSON: {\"prompt\": \"Tu descripción del sistema aquí\"}")
    app.run(debug=True) # debug=True solo para desarrollo