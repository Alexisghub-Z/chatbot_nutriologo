"""Script para resetear contraseña de usuario"""
from app.database import SessionLocal
from app.models import Usuario
from passlib.context import CryptContext

pwd_context = CryptContext(schemes=['bcrypt'], deprecated='auto')

def resetear_password():
    db = SessionLocal()

    try:
        # Buscar el usuario existente
        usuario = db.query(Usuario).filter(Usuario.email == 'alexiszarate274@gmail.com').first()

        if not usuario:
            print('❌ Usuario no encontrado')
            return

        # Cambiar la contraseña a 'admin123'
        nueva_password = 'admin123'
        usuario.password_hash = pwd_context.hash(nueva_password)
        db.commit()

        print('=' * 50)
        print('✅ Contraseña reseteada exitosamente!')
        print('=' * 50)
        print(f'Email: {usuario.email}')
        print(f'Nombre: {usuario.nombre}')
        print(f'Nueva contraseña: {nueva_password}')
        print('=' * 50)

    except Exception as e:
        print(f'❌ Error al resetear contraseña: {e}')
        db.rollback()
    finally:
        db.close()

if __name__ == '__main__':
    resetear_password()
