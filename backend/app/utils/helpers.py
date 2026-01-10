from datetime import datetime, timedelta
from typing import Optional
import pytz
from app.config import settings


def get_timezone():
    """Retorna la zona horaria configurada"""
    return pytz.timezone(settings.TIMEZONE)


def get_now() -> datetime:
    """Retorna el datetime actual en la zona horaria configurada"""
    tz = get_timezone()
    return datetime.now(tz)


def get_today():
    """Retorna la fecha actual (sin hora) en la zona horaria configurada"""
    return get_now().date()


def format_telefono(telefono: str) -> str:
    """
    Formatea un número de teléfono para WhatsApp

    Args:
        telefono: Número de teléfono

    Returns:
        Número formateado para WhatsApp (con +)
    """
    # Remover espacios y caracteres especiales excepto +
    cleaned = ''.join(c for c in telefono if c.isdigit() or c == '+')

    # Asegurar que empiece con +
    if not cleaned.startswith('+'):
        # Asumir que es México (+52) si no tiene código de país
        if len(cleaned) == 10:
            cleaned = '+52' + cleaned
        else:
            cleaned = '+' + cleaned

    return cleaned


def dias_desde(fecha: Optional[datetime]) -> Optional[int]:
    """
    Calcula los días transcurridos desde una fecha

    Args:
        fecha: Fecha de referencia

    Returns:
        Número de días desde la fecha, o None si la fecha es None
    """
    if fecha is None:
        return None

    now = get_now()

    # Asegurar que fecha tenga timezone
    if fecha.tzinfo is None:
        tz = get_timezone()
        fecha = tz.localize(fecha)

    delta = now - fecha
    return delta.days


def calcular_imc(peso_kg: float, altura_m: float) -> float:
    """
    Calcula el IMC (Índice de Masa Corporal)

    Args:
        peso_kg: Peso en kilogramos
        altura_m: Altura en metros

    Returns:
        IMC calculado
    """
    if altura_m <= 0:
        raise ValueError("La altura debe ser mayor a 0")

    imc = peso_kg / (altura_m ** 2)
    return round(imc, 2)


def clasificacion_imc(imc: float) -> str:
    """
    Clasifica el IMC según estándares de la OMS

    Args:
        imc: Índice de Masa Corporal

    Returns:
        Clasificación del IMC
    """
    if imc < 18.5:
        return "Bajo peso"
    elif 18.5 <= imc < 25:
        return "Peso normal"
    elif 25 <= imc < 30:
        return "Sobrepeso"
    elif 30 <= imc < 35:
        return "Obesidad grado I"
    elif 35 <= imc < 40:
        return "Obesidad grado II"
    else:
        return "Obesidad grado III"


def es_hora_laboral(hora: Optional[datetime] = None) -> bool:
    """
    Verifica si una hora está dentro del horario laboral (9am - 8pm)

    Args:
        hora: Hora a verificar (si es None, usa la hora actual)

    Returns:
        True si está dentro del horario laboral
    """
    if hora is None:
        hora = get_now()

    hour = hora.hour
    return 9 <= hour < 20


def siguiente_hora_laboral() -> datetime:
    """
    Retorna la próxima hora laboral disponible

    Returns:
        Datetime de la próxima hora laboral
    """
    now = get_now()

    if now.hour < 9:
        # Si es antes de las 9am, retornar hoy a las 9am
        return now.replace(hour=9, minute=0, second=0, microsecond=0)
    elif now.hour >= 20:
        # Si es después de las 8pm, retornar mañana a las 9am
        tomorrow = now + timedelta(days=1)
        return tomorrow.replace(hour=9, minute=0, second=0, microsecond=0)
    else:
        # Si estamos en horario laboral, retornar la hora actual
        return now


def es_dia_laboral(fecha: Optional[datetime] = None) -> bool:
    """
    Verifica si una fecha es día laboral (Lunes a Viernes)

    Args:
        fecha: Fecha a verificar (si es None, usa la fecha actual)

    Returns:
        True si es día laboral
    """
    if fecha is None:
        fecha = get_now()

    # 0 = Lunes, 6 = Domingo
    return fecha.weekday() < 5
