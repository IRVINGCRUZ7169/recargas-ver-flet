# productos.py (Versión 8: Implementación de Basic Auth + Adaptador TLS para TIGO)
import sys
import requests
import json
from datetime import datetime
import ssl
from requests.adapters import HTTPAdapter
from urllib3.poolmanager import PoolManager
import urllib3.util.ssl_
import urllib3.exceptions # Importar para suprimir advertencia

# Definición de URLs, nombres y credenciales
OPERADOR_INFO = {
    1: {
        "nombre": "CLARO",
        "url": "https://estacionpago.ehub.com.gt/Recargas.svc/ObtenerListaproductos",
        "credenciales": {}
    },
    3: {
        "nombre": "TIGO",
        "url": "https://envio.cellus.com.gt:3443/services/DispatchService.svc/ObtenerProductos",
        "credenciales": {
            "usuario": "YWWBcSdPkHtXcWru",
            "password": "S$$bct{pr`4S,KC*[^N[z*><yXz6Uf"
        } 
    }
}

# --- Adaptador personalizado para forzar TLS 1.2 y evitar verificación (Se mantiene) ---
class TlsAdapter(HTTPAdapter):
    def init_poolmanager(self, connections, maxsize, block=False, **pool_kwargs):
        ctx = ssl.create_default_context(ssl.Purpose.SERVER_AUTH)
        ctx.check_hostname = False
        ctx.verify_mode = ssl.CERT_NONE
        try:
             ctx.minimum_version = ssl.TLSVersion.TLSv1_2
        except AttributeError:
             pass 

        self.poolmanager = PoolManager(
            num_pools=connections,
            maxsize=maxsize,
            block=block,
            ssl_context=ctx,
            **pool_kwargs
        )
# -------------------------------------------------------------------------


def guardar_respuesta(data, operador_nombre):
    """Guarda la respuesta de la API de productos en un archivo JSON."""
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    nombre_archivo = f"{operador_nombre}_productos_{timestamp}.json"
    try:
        with open(nombre_archivo, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"✅ Productos de {operador_nombre} guardados en: {nombre_archivo}")
    except Exception as e:
        print(f"❌ Error al guardar el archivo JSON de productos: {e}")

def consultar_productos(codigo_operador):
    """Realiza la consulta a la API de productos para el operador dado."""
    try:
        codigo = int(codigo_operador)
    except ValueError:
        print(f"❌ Error: El código de operador '{codigo_operador}' no es un número válido.")
        return

    if codigo not in OPERADOR_INFO:
        print(f"❌ Error: Código de operador '{codigo}' no soportado (Solo 1=CLARO, 3=TIGO).")
        return

    info = OPERADOR_INFO[codigo]
    url = info["url"]
    nombre = info["nombre"]
    payload = info["credenciales"] # El payload es el cuerpo JSON con credenciales
    
    # Headers estándar
    headers = { 
        'Content-Type': 'application/json', 
        'User-Agent': 'EstacionPago/1.0',
    }
    
    print(f"Iniciando consulta de productos para {nombre} ({codigo}) en URL: {url}...")
    
    try:
        with requests.Session() as session:
            
            auth_data = None
            verify_ssl = True
            
            if codigo == 3:
                # TIGO: Aplicamos Adaptador TLS y configuramos Basic Auth
                session.mount('https://', TlsAdapter())
                verify_ssl = False
                
                # <--- CLAVE: Definir los datos de autenticación para el encabezado
                auth_data = (info["credenciales"]["usuario"], info["credenciales"]["password"])
                print("⚠️ TIGO (Cód 3): Aplicando Adaptador TLS + HTTP Basic Auth.")

            # Realizar la solicitud POST
            # requests añadirá el encabezado 'Authorization' si 'auth' está definido
            response = session.post(url, json=payload, headers=headers, timeout=15, verify=verify_ssl, auth=auth_data)
            
            if response.status_code == 200:
                try:
                    datos_respuesta = response.json()
                    guardar_respuesta(datos_respuesta, nombre)
                except json.JSONDecodeError:
                     print(f"❌ Error: Respuesta de API de productos no es JSON válido. Recibido: {response.text[:100]}...")
            else:
                print(f"❌ Error en la consulta de productos HTTP {response.status_code}: {response.text[:100]}...")
                
    except requests.exceptions.RequestException as e:
        print(f"❌ Error de red o timeout al consultar productos de {nombre}: {e}")
    except Exception as e:
        print(f"❌ Error inesperado durante la consulta: {e}")


if __name__ == "__main__":
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning) 
    
    if len(sys.argv) > 1:
        consultar_productos(sys.argv[1])
    else:
        print("❌ Uso: Se requiere el código de operador como argumento. Ej: python productos.py 1")