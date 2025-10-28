#!/usr/bin/env python
"""
Script de prueba para WebSockets
Ejecutar: python test_websocket.py
"""

import asyncio
import websockets
import json

async def test_websocket():
    """Probar conexión WebSocket"""
    uri = "ws://localhost:8000/ws/tickets/?token=YOUR_TOKEN_HERE"
    
    try:
        async with websockets.connect(uri) as websocket:
            print("✅ Conectado al WebSocket")
            
            # Escuchar mensajes
            async for message in websocket:
                data = json.loads(message)
                print(f"📨 Mensaje recibido: {data}")
                
                if data.get('type') == 'tickets_list':
                    print(f"📋 Lista de tickets recibida: {len(data.get('tickets', []))} tickets")
                elif data.get('type') == 'ticket_update':
                    print(f"🔄 Actualización de ticket: {data.get('message', {}).get('action')}")
                    
    except Exception as e:
        print(f"❌ Error conectando al WebSocket: {e}")

if __name__ == "__main__":
    print("🚀 Iniciando prueba de WebSocket...")
    print("⚠️  Asegúrate de:")
    print("   1. Tener Redis ejecutándose en localhost:6379")
    print("   2. Tener el servidor Django ejecutándose")
    print("   3. Reemplazar YOUR_TOKEN_HERE con un token válido")
    print()
    
    asyncio.run(test_websocket())
