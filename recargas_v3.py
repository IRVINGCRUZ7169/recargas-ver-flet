import flet as ft
import requests
import json
import asyncio
from datetime import datetime
import subprocess  # Importar para ejecutar el script externo
import sys         # Importar para obtener la ruta del ejecutable de Python

# Tamaño del contenedor principal para un diseño más amplio y centrado
CONTENEDOR_WIDTH = 550
KEYPAD_SIZE = 110

def main(page: ft.Page):
    # Configuración de la página
    page.title = "Estacion de Pago 3.0 - Recargas"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.bgcolor = ft.Colors.BLUE_GREY_50
    # page.icon = "📱"  
    page.window_icon = "ruta/a/mi_icono.png"
    
    # Variable para almacenar el número ingresado
    numero_ingresado = ft.TextField(
        value="",
        text_size=40,
        text_align=ft.TextAlign.CENTER,
        read_only=True,
        border=ft.InputBorder.NONE,
        bgcolor=ft.Colors.WHITE,
        content_padding=30,
        hint_text="Ingrese un Max. de 8 dígitos",
        hint_style=ft.TextStyle(size=20, color=ft.Colors.GREY_400, weight=ft.FontWeight.NORMAL),
        text_style=ft.TextStyle(weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_GREY_900),
        cursor_color=ft.Colors.TRANSPARENT,
        width=CONTENEDOR_WIDTH * 0.9,
    )

    # Diálogo para mostrar resultados
    dialog_resultado = ft.AlertDialog(
        modal=True,
        title=ft.Text("Resultado de la Consulta", weight=ft.FontWeight.BOLD),
        content=ft.Text(""),
        actions_alignment=ft.MainAxisAlignment.END,
    )
    page.dialog = dialog_resultado 

    def cerrar_dialogo(e=None):
        dialog_resultado.open = False
        page.update()

    def continuar_recarga(e, codigo_operador):
        """Maneja la acción de confirmar la recarga y lanza productos.py."""
        
        # 1. Ejecutar el script externo
        try:
            # sys.executable obtiene la ruta del intérprete de Python en uso
            # subprocess.Popen inicia el script en un nuevo proceso
            subprocess.Popen([sys.executable, "productos.py", str(codigo_operador)])
            print(f"✅ Recarga confirmada. Lanzando productos.py con código: {codigo_operador}")
        except Exception as ex:
            print(f"❌ Error al intentar lanzar productos.py: {ex}")

        # 2. Limpiar la interfaz
        cerrar_dialogo()
        numero_ingresado.value = "" 
        numero_ingresado.hint_text = "Ingresa 8 dígitos"
        page.update()

    def configurar_dialogo(mensaje, status="CARGA", codigo_operador=None):
        """Configura el título, acciones y contenido del diálogo."""
        
        if status == "CARGA":
            dialog_resultado.title = ft.Row([
                ft.ProgressRing(width=20, height=20, stroke_width=2),
                ft.Text(" Consultando operador...", weight=ft.FontWeight.BOLD)
            ], spacing=10)
            dialog_resultado.actions = []

        elif status == "EXITO":
            dialog_resultado.title = ft.Text("✅ Operador Identificado", weight=ft.FontWeight.BOLD)
            
            # El on_click se define con una lambda que llama a continuar_recarga con el código
            dialog_resultado.actions = [
                ft.TextButton("Cancelar", on_click=cerrar_dialogo),
                ft.ElevatedButton(
                    "Confirmar Recarga", 
                    on_click=lambda e: continuar_recarga(e, codigo_operador), # <--- AQUÍ SE PASA EL CÓDIGO
                    bgcolor=ft.Colors.GREEN_600,
                    color=ft.Colors.WHITE,
                ),
            ]
            
        elif status == "ERROR":
            dialog_resultado.title = ft.Text("❌ Error en la Consulta", weight=ft.FontWeight.BOLD)
            dialog_resultado.actions = [
                ft.TextButton("Cerrar", on_click=cerrar_dialogo),
            ]
            
        dialog_resultado.content = ft.Text(mensaje, size=18)
        # Nota: dialog_resultado.open y page.update() se manejan en consultar_api

    # --- Lógica de Procesamiento y API (Funciones de utilidad) ---
    def buscar_operador_en_respuesta(datos_respuesta):
        posibles_variables = ['operador', 'operator', 'codigo', 'code', 'id', 'operatorId', 'carrier']
        # (Lógica de búsqueda se mantiene igual)
        # ... (cuerpo de la función) ...
        def buscar_en_objeto(obj, ruta=""):
            if isinstance(obj, dict):
                for clave, valor in obj.items():
                    if any(var in clave.lower() for var in posibles_variables) and valor is not None:
                        try:
                            if isinstance(valor, (int, float)) and int(valor) in [1, 3]:
                                return int(valor)
                            elif isinstance(valor, str) and valor.strip().isdigit() and int(valor.strip()) in [1, 3]:
                                return int(valor.strip())
                        except (ValueError, TypeError):
                            continue
                    resultado = buscar_en_objeto(valor, f"{ruta}.{clave}" if ruta else clave)
                    if resultado: return resultado
            elif isinstance(obj, list):
                for item in obj:
                    resultado = buscar_en_objeto(item, f"{ruta}[]")
                    if resultado: return resultado
            return None

        resultado = buscar_en_objeto(datos_respuesta)
        if resultado: return resultado
        
        def buscar_valores_numericos(obj):
            if isinstance(obj, dict):
                for valor in obj.values():
                    resultado = buscar_valores_numericos(valor)
                    if resultado: return resultado
            elif isinstance(obj, list):
                for item in obj:
                    resultado = buscar_valores_numericos(item)
                    if resultado: return resultado
            elif isinstance(obj, (int, float)) and int(obj) in [1, 3]:
                return int(obj)
            elif isinstance(obj, str) and obj.strip() in ['1', '3']:
                return int(obj.strip())
            return None
        return buscar_valores_numericos(datos_respuesta)


    def determinar_nombre_operador(codigo):
        if codigo == 1:
            return "CLARO 🔴"
        elif codigo == 3:
            return "TIGO 🟣"
        else:
            return f"Operador desconocido (Cód: {codigo})"

    def guardar_respuesta_api(respuesta, numero, nombre_archivo_consulta):
        try:
            nombre_archivo = f"recibido_{nombre_archivo_consulta}"
            datos_guardar = {
                "numero_consultado": numero,
                "fecha_respuesta": datetime.now().isoformat(),
                "respuesta_api": respuesta,
                "archivo_consulta_original": nombre_archivo_consulta
            }
            with open(nombre_archivo, 'w', encoding='utf-8') as archivo:
                json.dump(datos_guardar, archivo, ensure_ascii=False, indent=2)
            return nombre_archivo
        except Exception:
            return None

    def generar_json_consulta(numero):
        datos = { "telefono": numero, "fecha": datetime.now().strftime('%Y-%m-%d %H:%M:%S') }
        nombre_archivo = f"consulta_{numero}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        try:
            with open(nombre_archivo, 'w', encoding='utf-8') as archivo:
                json.dump(datos, archivo, ensure_ascii=False, indent=2)
            return nombre_archivo, datos
        except Exception:
            return None, None
            
    # --- LÓGICA DE CONEXIÓN ASÍNCRONA/SÍNCRONA ---

    def realizar_consulta_sincrona(numero):
        url = "https://estacionpago.ehub.com.gt/recargas.svc/ObtieneOperadorTelefono"
        nombre_archivo_consulta, datos_api = generar_json_consulta(numero)
        
        if not nombre_archivo_consulta:
            return {"tipo": "ERROR", "mensaje": "❌ Error al generar archivo de consulta"}

        try:
            headers = { 'Content-Type': 'application/json', 'User-Agent': 'EstacionPago/1.0' }
            response = requests.post(url, json=datos_api, headers=headers, timeout=10)
            
            if response.status_code == 200:
                try:
                    datos_respuesta = response.json()
                except json.JSONDecodeError:
                    error_msg = f"❌ Error: API devolvió respuesta no válida.\n\nRecibido: {response.text[:150]}..."
                    guardar_respuesta_api({"error": "JSONDecodeError", "respuesta_texto": response.text}, numero, nombre_archivo_consulta)
                    return {"tipo": "ERROR", "mensaje": error_msg}
                
                guardar_respuesta_api(datos_respuesta, numero, nombre_archivo_consulta)
                codigo_operador = buscar_operador_en_respuesta(datos_respuesta)
                
                if codigo_operador is not None:
                    operador = determinar_nombre_operador(codigo_operador)
                    mensaje = f"Número consultado:\n  **{numero}**\n\nOperador identificado:\n  **{operador}**"
                    # CAMBIO CLAVE: Devolver el código del operador
                    return {"tipo": "EXITO", "mensaje": mensaje, "codigo": codigo_operador} 
                else:
                    mensaje = f"Número consultado:\n  **{numero}**\n\nOperador:\n  **NO IDENTIFICADO**\n\n⚠️ Revisar archivo de respuesta para detalles."
                    return {"tipo": "ERROR", "mensaje": mensaje}
                
            else:
                error_msg = f"❌ Error en la consulta: Código HTTP {response.status_code}\n\nRespuesta: {response.text[:150]}..."
                guardar_respuesta_api({"error": f"HTTP {response.status_code}", "respuesta_texto": response.text}, numero, nombre_archivo_consulta)
                return {"tipo": "ERROR", "mensaje": error_msg}
                
        except requests.exceptions.Timeout:
            guardar_respuesta_api({"error": "Timeout"}, numero, nombre_archivo_consulta)
            return {"tipo": "ERROR", "mensaje": "❌ Error: Tiempo de espera agotado (10 segundos)."}
        except requests.exceptions.ConnectionError:
            guardar_respuesta_api({"error": "ConnectionError"}, numero, nombre_archivo_consulta)
            return {"tipo": "ERROR", "mensaje": "❌ Error de conexión: No se pudo conectar al servidor."}
        except Exception as e:
            guardar_respuesta_api({"error": "Exception", "detalles": str(e)}, numero, nombre_archivo_consulta)
            return {"tipo": "ERROR", "mensaje": f"❌ Error inesperado: {str(e)}"}


    async def consultar_api(numero):
        # 1. Configurar y Abrir el diálogo de carga
        configurar_dialogo("Conectando con el servidor de recargas...", status="CARGA")
        dialog_resultado.open = True 
        page.update() 
        
        try:
            # 2. Ejecutar la consulta pesada en segundo plano
            resultado = await asyncio.to_thread(realizar_consulta_sincrona, numero)
            print(f"Resultado de la API: {resultado}")
            
        except Exception as e:
            resultado = {"tipo": "ERROR", "mensaje": f"❌ Error al ejecutar proceso en background: {str(e)}"}
        
        # 3. Muestra el resultado final (éxito o error)
        # Se extrae el código si existe, si no, se pasa None
        codigo_op = resultado.get("codigo")
        configurar_dialogo(resultado["mensaje"], status=resultado["tipo"], codigo_operador=codigo_op)
        page.update() 


    # --- Lógica de Interfaz y Keypad (El resto se mantiene igual) ---

    def agregar_digito(digito):
        if len(numero_ingresado.value) < 8:
            numero_ingresado.value += str(digito)
            if len(numero_ingresado.value) == 1:
                numero_ingresado.hint_text = ""
            page.update()

    def borrar_ultimo(e):
        if numero_ingresado.value:
            numero_ingresado.value = numero_ingresado.value[:-1]
            if not numero_ingresado.value:
                numero_ingresado.hint_text = "Ingresa 8 dígitos"
            page.update()

    async def continuar(e):
        if len(numero_ingresado.value) == 8:
            await consultar_api(numero_ingresado.value)
        else:
            configurar_dialogo("❌ Ingresa exactamente 8 dígitos", status="ERROR")
            dialog_resultado.open = True
            page.update()

    def crear_boton_numero(texto, on_click=None, es_especial=False, es_continuar=False):
        # ... (cuerpo de la función) ...
        if es_continuar:
            bg_color = ft.Colors.GREEN_600
            text_color = ft.Colors.WHITE
            shadow_color = ft.Colors.GREEN_800
        elif es_especial:
            bg_color = ft.Colors.BLUE_GREY_200
            text_color = ft.Colors.BLUE_GREY_900
            shadow_color = ft.Colors.BLUE_GREY_400
        else:
            bg_color = ft.Colors.WHITE
            text_color = ft.Colors.BLUE_GREY_900
            shadow_color = ft.Colors.BLUE_GREY_400
        
        shadow_opacity_color = ft.Colors.with_opacity(0.6, shadow_color)
        
        return ft.Container(
            content=ft.Text(
                texto,
                size=32 if not es_especial else 26,
                weight=ft.FontWeight.BOLD,
                color=text_color,
                text_align=ft.TextAlign.CENTER,
            ),
            width=KEYPAD_SIZE,
            height=KEYPAD_SIZE,
            alignment=ft.alignment.center,
            bgcolor=bg_color,
            border=ft.border.all(1, ft.Colors.BLUE_GREY_200),
            border_radius=15,
            shadow=ft.BoxShadow(
                spread_radius=1,
                blur_radius=8,
                color=shadow_opacity_color, 
                offset=ft.Offset(2, 2),
            ),
            on_click=on_click,
            ink=True,
            animate_scale=ft.Animation(50, ft.AnimationCurve.EASE_OUT),
            on_hover=lambda e: setattr(e.control, 'scale', 0.95 if e.data == "true" else 1.0) or page.update(),
        )
    
    # Crear keypad numérico
    keypad = ft.Column(
        spacing=15,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Row(spacing=15, alignment=ft.MainAxisAlignment.CENTER, controls=[
                crear_boton_numero("1", lambda e: agregar_digito(1)),
                crear_boton_numero("2", lambda e: agregar_digito(2)),
                crear_boton_numero("3", lambda e: agregar_digito(3)),
            ]),
            ft.Row(spacing=15, alignment=ft.MainAxisAlignment.CENTER, controls=[
                crear_boton_numero("4", lambda e: agregar_digito(4)),
                crear_boton_numero("5", lambda e: agregar_digito(5)),
                crear_boton_numero("6", lambda e: agregar_digito(6)),
            ]),
            ft.Row(spacing=15, alignment=ft.MainAxisAlignment.CENTER, controls=[
                crear_boton_numero("7", lambda e: agregar_digito(7)),
                crear_boton_numero("8", lambda e: agregar_digito(8)),
                crear_boton_numero("9", lambda e: agregar_digito(9)),
            ]),
            ft.Row(spacing=15, alignment=ft.MainAxisAlignment.CENTER, controls=[
                crear_boton_numero("⌫", borrar_ultimo, es_especial=True),
                crear_boton_numero("0", lambda e: agregar_digito(0)),
                crear_boton_numero("✓", continuar, es_continuar=True),
            ]),
        ]
    )
    
    # Interfaz principal (El resto se mantiene igual)
    contenido_principal = ft.Column(
        spacing=35,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Text("📞 Consulta de Operador", size=32, weight=ft.FontWeight.W_900, color=ft.Colors.BLUE_GREY_900),
            
            ft.Container(
                content=numero_ingresado,
                margin=ft.margin.symmetric(vertical=15),
                padding=ft.padding.only(left=20, right=20),
                width=CONTENEDOR_WIDTH * 0.9,
                height=100,
                alignment=ft.alignment.center,
                bgcolor=ft.Colors.WHITE,
                border_radius=25,
                shadow=ft.BoxShadow(
                    spread_radius=1,
                    blur_radius=20,
                    color=ft.Colors.BLACK12,
                    offset=ft.Offset(0, 10),
                ),
            ),
            
            keypad,
        ]
    )
    
    # Contenedor principal para centrado en el navegador
    container_principal = ft.Container(
        content=contenido_principal,
        padding=40,
        margin=ft.margin.all(20),
        border_radius=30,
        width=CONTENEDOR_WIDTH,
        bgcolor=ft.Colors.WHITE,
        shadow=ft.BoxShadow(
            spread_radius=2,
            blur_radius=40,
            color=ft.Colors.with_opacity(0.4, ft.Colors.BLACK), 
            offset=ft.Offset(0, 15),
        ),
        alignment=ft.alignment.center,
    )
    
    # Layout responsivo
    def on_resize(e):
        if page.width < (CONTENEDOR_WIDTH + 40):
            container_principal.width = page.width - 40
            container_principal.padding = 30
        else:
            container_principal.width = CONTENEDOR_WIDTH
            container_principal.padding = 40
        page.update()
    
    page.on_resize = on_resize
    
    page.add(
        ft.Container(
            content=container_principal,
            alignment=ft.alignment.center,
            expand=True,
        )
    )
    
    on_resize(None)

# Ejecutar la aplicación
if __name__ == "__main__":
    ft.app(target=main, view=ft.WEB_BROWSER)