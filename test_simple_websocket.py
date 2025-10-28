#!/usr/bin/env python
"""
Script de prueba simple para WebSockets
Ejecutar: python test_simple_websocket.py
"""

import asyncio
import websockets
import json

async def test_simple_websocket():
    """Probar conexión WebSocket simple"""
    uri = "ws://localhost:8000/ws/test/"
    
    try:
        print("🔌 Conectando a WebSocket de prueba...")
        async with websockets.connect(uri) as websocket:
            print("✅ Conectado al WebSocket de prueba")
            
            # Enviar mensaje de prueba
            await websocket.send("Hola WebSocket!")
            
            # Escuchar mensajes
            async for message in websocket:
                data = json.loads(message)
                print(f"📨 Mensaje recibido: {data}")
                
                if data.get('type') == 'connection':
                    print("🎉 Conexión establecida correctamente!")
                elif data.get('type') == 'echo':
                    print(f"🔄 Echo recibido: {data.get('message')}")
                    break
                    
    except Exception as e:
        print(f"❌ Error conectando al WebSocket: {e}")
        print("\n🔧 Posibles soluciones:")
        print("1. Verificar que Redis esté ejecutándose: redis-cli ping")
        print("2. Verificar que el servidor Django esté ejecutándose")
        print("3. Verificar que no haya errores en la consola del servidor")

if __name__ == "__main__":
    print("🚀 Iniciando prueba simple de WebSocket...")
    print("⚠️  Asegúrate de que el servidor Django esté ejecutándose")
    print()
    
    asyncio.run(test_simple_websocket())
