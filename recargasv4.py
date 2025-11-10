import flet as ft
import requests
import json
import asyncio
from datetime import datetime
import os 

# Definición del código de operador (Usado para simulación de consulta)
CODIGO_OPERADOR_TIGO = 3 

# Lista de productos simulados (Mock Data) para avanzar con la UI.
MOCK_TIGO_PRODUCTS = [
    {"descripcion": "Super Recarga 50", "valor_enviar": 50.00, "foto_url": "💰"},
    {"descripcion": "Paquete Ilimitado Q100", "valor_enviar": 100.00, "foto_url": "🚀"},
    {"descripcion": "Recarga 25 Internet", "valor_enviar": 25.00, "foto_url": "📶"},
    {"descripcion": "Super Paquete Tigo 15", "valor_enviar": 15.00, "foto_url": "🎁"},
    {"descripcion": "Paquete Llamadas USA", "valor_enviar": 75.00, "foto_url": "📞"},
    {"descripcion": "Recarga 10", "valor_enviar": 10.00, "foto_url": "💸"},
]

# Definición de un color primario personalizado
PRIMARY_COLOR = ft.Colors.INDIGO_600 
SECONDARY_COLOR = ft.Colors.TEAL_400


def main(page: ft.Page):
    # Configuración de la página para dispositivos móviles y tema personalizado
    page.title = "Recarga y Consulta de Productos | Personalizado"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 0
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.bgcolor = ft.Colors.INDIGO_50 
    
    # Aplicar un tema personalizado para todos los FilledButton
    page.theme = ft.Theme(
        color_scheme_seed=PRIMARY_COLOR,
    )
    
    # ------------------ ESTADO GLOBAL DE LA APP ------------------
    page.data = {"is_loading": True} # Usamos page.data para el estado de carga
    
    # ------------------ Variables de Estado ------------------
    
    # Variable para almacenar el número ingresado
    numero_ingresado = ft.TextField(
        value="",
        text_size=32,
        text_align=ft.TextAlign.CENTER,
        read_only=True,
        border=ft.InputBorder.NONE,
        bgcolor=ft.Colors.INDIGO_50, 
        content_padding=25,
        hint_text="Ingresa 8 dígitos",
        hint_style=ft.TextStyle(size=18, color=ft.Colors.GREY_500, weight=ft.FontWeight.NORMAL),
        text_style=ft.TextStyle(weight=ft.FontWeight.W_800, color=ft.Colors.BLACK), 
        max_length=8
    )

    # Contenedor para la columna principal de contenido
    content_column = ft.Column(
        controls=[], 
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        alignment=ft.MainAxisAlignment.START,
        expand=True
    )
    
    # Botón principal de acción (usando el color primario)
    confirm_button = ft.FilledButton(
        text="Consultar Productos",
        icon=ft.Icons.SEARCH,
        style=ft.ButtonStyle(
            shape=ft.RoundedRectangleBorder(radius=15),
            padding=ft.padding.symmetric(vertical=15, horizontal=30),
            bgcolor=PRIMARY_COLOR, 
        ),
        disabled=True,
        on_click=None 
    )

    # ------------------ Diálogos y Lógica de Respuesta ------------------

    # Diálogo para mostrar resultados (Ajustado con colores)
    dialog_resultado = ft.AlertDialog(
        modal=True,
        title=ft.Text("Resultado de la Consulta", color=PRIMARY_COLOR),
        content=ft.Text(""),
        actions=[
            ft.TextButton("Cerrar", on_click=lambda e: cerrar_dialogo(e), style=ft.ButtonStyle(color=PRIMARY_COLOR)),
        ],
        actions_alignment=ft.MainAxisAlignment.END,
    )

    def cerrar_dialogo(e):
        dialog_resultado.open = False
        page.update()
        
    def show_dialog(title, content):
        dialog_resultado.title = ft.Text(title, color=PRIMARY_COLOR)
        dialog_resultado.content = ft.Text(content)
        dialog_resultado.open = True
        page.update()

    # ------------------ Funciones de la Grilla de Productos ------------------

    def select_product(e):
        """Función llamada al seleccionar un botón de producto."""
        product_value = e.control.data  # ValorEnviar del producto
        product_name = e.control.tooltip
        
        # Lógica final de envío de recarga
        show_dialog(
            "Recarga Lista para Enviar",
            f"El producto '{product_name}' (Q{product_value:.2f}) se enviará al número: {numero_ingresado.value}. \n\n(Aquí iría la llamada a la API de 'Enviar Recarga')"
        )
        # Volver al Keypad después de seleccionar
        show_keypad_view()
        
    def create_product_grid(products_data):
        """Genera la grilla de botones de productos basada en los datos JSON."""
        products = []
        
        for product in products_data:
            foto_display = product.get("foto_url", "🎁") 
            
            # Botón/Tarjeta optimizada para toque
            card = ft.Container(
                content=ft.Column(
                    [
                        # Foto Placeholder (Emoji grande)
                        ft.Text(foto_display, size=48, text_align=ft.TextAlign.CENTER),
                        # Descripción
                        ft.Text(product["descripcion"], size=16, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
                        # Valor a Enviar con color secundario
                        ft.Text(f"Q{product['valor_enviar']:.2f}", size=14, color=SECONDARY_COLOR, weight=ft.FontWeight.W_600, text_align=ft.TextAlign.CENTER),
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=5
                ),
                # Estilo de tarjeta con hover y tap (ink=True)
                width=100, 
                height=150,
                padding=10,
                margin=ft.margin.symmetric(horizontal=5),
                border_radius=15,
                bgcolor=ft.Colors.WHITE,
                ink=True, # Efecto visual al tocar
                shadow=ft.BoxShadow(
                    spread_radius=0,
                    blur_radius=15,
                    color=ft.Colors.BLACK12,
                    offset=ft.Offset(0, 8),
                ),
                # Lógica de toque
                on_click=select_product, 
                data=product["valor_enviar"],
                tooltip=product["descripcion"],
            )
            products.append(card)

        # Usamos GridView para el diseño responsivo de la grilla
        return ft.GridView(
            controls=products,
            runs_count=0, 
            max_extent=160, 
            spacing=15,
            run_spacing=15,
            padding=5,
            expand=True 
        )

    # ------------------ Lógica de Vistas (Keypad vs. Grid) ------------------

    def show_keypad_view():
        """Muestra la vista del teclado numérico."""
        numero_ingresado.value = "" 
        confirm_button.text = "Consultar Productos"
        confirm_button.icon = ft.Icons.SEARCH
        confirm_button.disabled = True
        confirm_button.on_click = consultar_productos_action
        
        # Limpiar y rellenar la columna de contenido con la vista del teclado
        content_column.controls.clear()
        content_column.controls.extend([
            ft.Text("Ingresa el número a recargar", size=18, color=ft.Colors.GREY_600),
            ft.Container(
                content=numero_ingresado,
                border_radius=15,
                shadow=ft.BoxShadow(
                    spread_radius=1,
                    blur_radius=10,
                    color=ft.Colors.BLACK12,
                    offset=ft.Offset(0, 5),
                ),
            ),
            keypad,
            ft.Container(height=20),
            confirm_button,
        ])
        page.update()

    def show_products_view(products_data):
        """Muestra la grilla de productos basada en los datos pasados."""
        confirm_button.text = "Volver al Teclado"
        confirm_button.icon = ft.Icons.ARROW_BACK
        confirm_button.on_click = lambda e: show_keypad_view() 
        confirm_button.disabled = False 
        
        # El título muestra el número al que se recargará
        content_column.controls.clear()
        content_column.controls.extend([
            ft.Text(
                f"Productos TIGO para: {numero_ingresado.value}", 
                size=20, 
                weight=ft.FontWeight.BOLD, 
                color=PRIMARY_COLOR, 
                text_align=ft.TextAlign.CENTER
            ),
            ft.Container(height=10),
            create_product_grid(products_data),
            ft.Container(height=20),
            confirm_button,
        ])
        page.update()
        
    def consultar_productos_action(e):
        """
        Esta función ahora simula la lectura del JSON y pasa los datos a la vista de grilla.
        """
        if len(numero_ingresado.value) != 8:
            show_dialog("Error", "Por favor, ingresa un número de teléfono de 8 dígitos.")
            return
        
        products_data = MOCK_TIGO_PRODUCTS 
        
        if products_data:
            show_products_view(products_data)
        else:
            show_dialog(
                "Error de Productos",
                "No se pudo cargar la lista de productos (JSON vacío o error de lectura)."
            )


    # ------------------ Keypad Lógica ------------------

    def on_key_click(e):
        key = e.control.data
        current_value = numero_ingresado.value
        
        if key == "DEL":
            numero_ingresado.value = current_value[:-1]
        elif key == "OK":
            consultar_productos_action(e)
            return
        elif len(current_value) < 8 and key.isdigit():
            numero_ingresado.value += key
        
        # Habilita o deshabilita el botón principal
        confirm_button.disabled = len(numero_ingresado.value) != 8
        page.update()

    # Definición de las teclas (Mejorando el estilo de los botones del teclado)
    keys = [
        ["1", "2", "3"],
        ["4", "5", "6"],
        ["7", "8", "9"],
        [ft.Icons.BACKSPACE_OUTLINED, "0", ft.Icons.CHECK_CIRCLE_OUTLINE]
    ]

    keypad_buttons = []
    for row in keys:
        key_row = []
        for key in row:
            is_action_key = not isinstance(key, str) or not key.isdigit()
            
            # --- CORRECCIÓN AQUÍ: Usar ft.MaterialState directamente ---
            button_style = ft.ButtonStyle(
                shape=ft.RoundedRectangleBorder(radius=15),
                bgcolor=ft.Colors.WHITE if not is_action_key else ft.Colors.INDIGO_50, 
                # Se utiliza ft.MaterialState.HOVERED
                overlay_color={ft.MaterialState.HOVERED: ft.Colors.INDIGO_100}, 
                padding=ft.padding.all(15)
            )
            
            button_content = None 
            keypad_data = None 

            # Botón de Confirmación/Acción
            if key == ft.Icons.CHECK_CIRCLE_OUTLINE:
                keypad_data = "OK"
                button_content = ft.Icon(key, color=SECONDARY_COLOR, size=30) 
            # Botón de Borrar
            elif key == ft.Icons.BACKSPACE_OUTLINED:
                keypad_data = "DEL"
                button_content = ft.Icon(key, color=ft.Colors.RED_600, size=30)
            # Teclas Numéricas
            elif isinstance(key, str) and key.isdigit():
                keypad_data = key
                button_content = ft.Text(
                    key, 
                    size=24, 
                    weight=ft.FontWeight.BOLD,
                    color=ft.Colors.BLACK 
                )
            
            if button_content is not None and keypad_data is not None:
                key_row.append(
                    ft.Container(
                        ft.FilledButton(
                            content=button_content,
                            on_click=on_key_click,
                            data=keypad_data,
                            style=button_style,
                        ),
                        expand=True
                    )
                )
        keypad_buttons.append(ft.Row(key_row, spacing=15, alignment=ft.MainAxisAlignment.CENTER))

    keypad = ft.Column(keypad_buttons, spacing=15)
    
    # ------------------ Splash Screen Personalizado ------------------
    
    def create_splash_screen():
        """
        Crea la vista del splash screen personalizada con un logo simulado.
        En una app real, reemplazarías el ft.Icon con ft.Image(src='assets/mi_logo.png').
        """
        return ft.Container(
            content=ft.Column(
                [
                    # Logo simulado (usa un icono o una imagen real aquí)
                    ft.Icon(
                        ft.Icons.RECHARGE_SMARTPHONE,
                        size=100, 
                        color=PRIMARY_COLOR
                    ),
                    ft.Text("Recarga Móvil", size=30, weight=ft.FontWeight.BOLD, color=PRIMARY_COLOR),
                    ft.Container(height=20),
                    # Indicador de carga
                    ft.ProgressRing(width=30, height=30, stroke_width=4, color=SECONDARY_COLOR),
                    ft.Container(height=10),
                    ft.Text("Cargando servicios...", color=ft.Colors.GREY_600),
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                alignment=ft.MainAxisAlignment.CENTER,
                expand=True
            ),
            alignment=ft.alignment.center,
            expand=True,
            bgcolor=ft.Colors.WHITE,
        )

    # ------------------ Layout Principal ------------------

    # Contenedor principal de la aplicación (la vista normal)
    container_principal = ft.Container(
        content=content_column,
        padding=40,
        margin=ft.margin.all(20),
        border=ft.border.all(1, ft.Colors.INDIGO_100), 
        border_radius=25,
        width=400,
        bgcolor=ft.Colors.WHITE,
        shadow=ft.BoxShadow(
            spread_radius=2,
            blur_radius=30,
            color=ft.Colors.INDIGO_200, 
            offset=ft.Offset(0, 10),
        ),
        alignment=ft.alignment.top_center,
    )
    
    # Contenedor que alberga la vista actual (Splash o App)
    main_view = ft.Container(
        content=create_splash_screen(),
        expand=True,
        alignment=ft.alignment.center,
    )
    
    # ------------------ Inicialización de la Aplicación ------------------
    
    # Función asíncrona para simular la carga y cambiar de vista
    async def initialize_app():
        # Simula un tiempo de carga (ej. conectarse a la API o DB)
        await asyncio.sleep(2)  
        
        # Una vez cargado, cambiamos el estado
        page.data["is_loading"] = False
        
        # Reemplazamos el contenido de main_view con la vista de la aplicación
        main_view.content = container_principal
        
        # Iniciamos la vista del teclado y actualizamos la página
        show_keypad_view()
        page.update()

    # Layout responsivo
    def on_resize(e):
        # Esta función debe manejar el redimensionamiento del contenido visible (container_principal)
        if page.width < 500:
            container_principal.width = page.width - 40
            container_principal.padding = 30
        else:
            container_principal.width = 400
            container_principal.padding = 40
        page.update()
    
    page.on_resize = on_resize
    page.dialog = dialog_resultado
    
    # Agregar el contenedor principal (que inicialmente tiene el splash)
    page.add(main_view)
    
    # Iniciar el proceso de carga asíncrona
    page.run_task(initialize_app)
    
ft.app(target=main)