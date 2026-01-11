#!/usr/bin/env python3
"""Script para probar la conexión con Twilio"""

from twilio.rest import Client
import os
from dotenv import load_dotenv

# Cargar variables de entorno
load_dotenv()

ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
WHATSAPP_NUMBER = os.getenv('TWILIO_WHATSAPP_NUMBER')

print("🔍 Verificando credenciales de Twilio...")
print(f"Account SID: {ACCOUNT_SID}")
print(f"Auth Token: {AUTH_TOKEN[:10]}..." if AUTH_TOKEN else "Auth Token: None")
print(f"WhatsApp Number: {WHATSAPP_NUMBER}")
print()

try:
    # Crear cliente
    client = Client(ACCOUNT_SID, AUTH_TOKEN)

    # Obtener información de la cuenta
    print("✅ Conexión exitosa!")
    account = client.api.accounts(ACCOUNT_SID).fetch()
    print(f"   Nombre de cuenta: {account.friendly_name}")
    print(f"   Status: {account.status}")
    print()

    # Intentar obtener el número de WhatsApp
    print("📱 Verificando número de WhatsApp...")
    try:
        incoming_numbers = client.incoming_phone_numbers.list(
            phone_number=WHATSAPP_NUMBER
        )
        if incoming_numbers:
            print(f"   ✅ Número encontrado: {incoming_numbers[0].phone_number}")
        else:
            print(f"   ⚠️  No se encontró el número {WHATSAPP_NUMBER} en tu cuenta")
            print(f"   Esto es normal si estás usando el Sandbox de WhatsApp")
    except Exception as e:
        print(f"   ⚠️  No se pudo verificar el número: {e}")

    print()
    print("🎉 Todo parece estar configurado correctamente!")

except Exception as e:
    print(f"❌ Error de autenticación: {e}")
    print()
    print("Posibles causas:")
    print("1. Account SID o Auth Token incorrectos")
    print("2. Token expirado o revocado")
    print("3. Cuenta de Twilio suspendida")
    print()
    print("Verifica tus credenciales en: https://console.twilio.com/")
