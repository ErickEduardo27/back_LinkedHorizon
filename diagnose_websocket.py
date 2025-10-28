#!/usr/bin/env python
"""
Script de diagnóstico para WebSockets
Ejecutar: python diagnose_websocket.py
"""

import os
import sys
import django

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

def check_redis():
    """Verificar conexión a Redis"""
    print("🔍 Verificando Redis...")
    try:
        import redis
        r = redis.Redis(host='localhost', port=6379, db=0)
        result = r.ping()
        print(f"✅ Redis conectado: {result}")
        return True
    except Exception as e:
        print(f"❌ Error conectando a Redis: {e}")
        print("💡 Solución: Ejecutar redis-server.exe")
        return False

def check_channels():
    """Verificar configuración de Channels"""
    print("\n🔍 Verificando Channels...")
    try:
        from channels.layers import get_channel_layer
        channel_layer = get_channel_layer()
        print(f"✅ Channel layer: {channel_layer}")
        return True
    except Exception as e:
        print(f"❌ Error con Channels: {e}")
        return False

def check_imports():
    """Verificar imports necesarios"""
    print("\n🔍 Verificando imports...")
    try:
        from tickets.consumers import TicketConsumer
        from tickets.routing import websocket_urlpatterns
        print("✅ Imports de WebSocket OK")
        return True
    except Exception as e:
        print(f"❌ Error en imports: {e}")
        return False

def check_settings():
    """Verificar configuración en settings"""
    print("\n🔍 Verificando configuración...")
    try:
        from django.conf import settings
        print(f"✅ ASGI_APPLICATION: {settings.ASGI_APPLICATION}")
        print(f"✅ CHANNEL_LAYERS: {settings.CHANNEL_LAYERS}")
        print(f"✅ INSTALLED_APPS incluye channels: {'channels' in settings.INSTALLED_APPS}")
        return True
    except Exception as e:
        print(f"❌ Error en configuración: {e}")
        return False

def main():
    print("🚀 Diagnóstico de WebSockets")
    print("=" * 50)
    
    checks = [
        check_redis(),
        check_channels(),
        check_imports(),
        check_settings()
    ]
    
    print("\n📊 Resumen:")
    print("=" * 50)
    
    if all(checks):
        print("✅ Todo está configurado correctamente!")
        print("\n🔌 URLs de WebSocket disponibles:")
        print("   - ws://localhost:8000/ws/test/ (prueba simple)")
        print("   - ws://localhost:8000/ws/tickets/?token=TU_TOKEN")
    else:
        print("❌ Hay problemas en la configuración")
        print("\n🔧 Pasos para solucionar:")
        print("1. Instalar Redis: install_redis_windows.bat")
        print("2. Ejecutar Redis: redis-server.exe")
        print("3. Instalar dependencias: pip install -r requirements.txt")
        print("4. Reiniciar el servidor Django")

if __name__ == "__main__":
    main()
