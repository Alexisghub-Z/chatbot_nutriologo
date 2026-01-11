"""
Utilidades para calcular costos de mensajes de WhatsApp con Twilio
"""
from typing import Dict
from decimal import Decimal


class CalculadoraCostos:
    """
    Calcula costos de mensajes de WhatsApp según tarifas de Twilio y Meta

    Tarifas actuales (México):
    - Twilio: $0.005 por mensaje (fijo)
    - Meta plantilla servicio (fuera de ventana): $0.0085
    - Meta plantilla autenticación: $0.0305
    - Meta plantilla marketing: $0.0305
    - Meta formato libre (dentro de ventana): $0.00
    """

    # Tarifas fijas
    TARIFA_TWILIO = Decimal("0.005")

    # Tarifas de Meta por tipo (México)
    TARIFAS_META = {
        "servicio_fuera": Decimal("0.0085"),    # Recordatorios, notificaciones
        "servicio_dentro": Decimal("0.0"),      # Gratis en ventana de servicio
        "autenticacion": Decimal("0.0305"),     # Códigos OTP
        "marketing": Decimal("0.0305"),         # Promociones
        "formato_libre": Decimal("0.0"),        # Solo en ventana de servicio
    }

    @classmethod
    def calcular_costo_mensaje(
        cls,
        tipo_recordatorio: str,
        en_ventana_servicio: bool = False
    ) -> Dict[str, Decimal]:
        """
        Calcula el costo de un mensaje según su tipo y contexto

        Args:
            tipo_recordatorio: Tipo de mensaje ('seguimiento', 'cita_24h', 'checkin', 'conversacion')
            en_ventana_servicio: Si está dentro de la ventana de 24h del cliente

        Returns:
            Dict con costos desglosados
        """

        costo_twilio = cls.TARIFA_TWILIO

        # Determinar costo de Meta
        if tipo_recordatorio == "conversacion":
            # Mensajes de conversación normal (respuestas del bot)
            if en_ventana_servicio:
                costo_meta = cls.TARIFAS_META["formato_libre"]  # Gratis
            else:
                # Si no está en ventana, no debería poder enviar formato libre
                costo_meta = cls.TARIFAS_META["servicio_fuera"]

        elif tipo_recordatorio in ["seguimiento", "cita_24h", "checkin", "consulta"]:
            # Plantillas de servicio (recordatorios)
            if en_ventana_servicio:
                costo_meta = cls.TARIFAS_META["servicio_dentro"]  # Gratis
            else:
                costo_meta = cls.TARIFAS_META["servicio_fuera"]  # $0.0085

        elif tipo_recordatorio == "autenticacion":
            # Códigos de verificación
            costo_meta = cls.TARIFAS_META["autenticacion"]

        elif tipo_recordatorio == "marketing":
            # Mensajes promocionales
            costo_meta = cls.TARIFAS_META["marketing"]

        else:
            # Por defecto, asumir servicio fuera de ventana
            costo_meta = cls.TARIFAS_META["servicio_fuera"]

        costo_total = costo_twilio + costo_meta

        return {
            "costo_twilio": costo_twilio,
            "costo_meta": costo_meta,
            "costo_total": costo_total,
            "en_ventana_servicio": en_ventana_servicio
        }

    @classmethod
    def estimar_costo_mensual(
        cls,
        num_pacientes: int,
        frecuencia_seguimiento: int = 7,
        citas_por_paciente_mes: int = 2,
        mensajes_conversacion_mes: int = 6
    ) -> Dict[str, any]:
        """
        Estima el costo mensual para un número de pacientes

        Args:
            num_pacientes: Número de pacientes activos
            frecuencia_seguimiento: Días entre recordatorios de seguimiento
            citas_por_paciente_mes: Citas promedio por paciente al mes
            mensajes_conversacion_mes: Mensajes de conversación promedio por paciente

        Returns:
            Dict con estimación de costos
        """

        # Calcular cantidad de mensajes
        recordatorios_seguimiento = num_pacientes * (30 / frecuencia_seguimiento)
        recordatorios_cita = num_pacientes * citas_por_paciente_mes
        checkins_semanales = num_pacientes * 4  # 4 semanas
        mensajes_conversacion = num_pacientes * mensajes_conversacion_mes

        # Calcular costos (asumir que mayoría fuera de ventana)
        costo_seguimiento = recordatorios_seguimiento * float(cls.calcular_costo_mensaje("seguimiento", False)["costo_total"])
        costo_citas = recordatorios_cita * float(cls.calcular_costo_mensaje("cita_24h", False)["costo_total"])
        costo_checkins = checkins_semanales * float(cls.calcular_costo_mensaje("checkin", False)["costo_total"])

        # Conversaciones (50% dentro de ventana)
        mensajes_dentro_ventana = mensajes_conversacion * 0.5
        mensajes_fuera_ventana = mensajes_conversacion * 0.5
        costo_conversacion_dentro = mensajes_dentro_ventana * float(cls.calcular_costo_mensaje("conversacion", True)["costo_total"])
        costo_conversacion_fuera = mensajes_fuera_ventana * float(cls.calcular_costo_mensaje("conversacion", False)["costo_total"])
        costo_conversacion = costo_conversacion_dentro + costo_conversacion_fuera

        costo_total = costo_seguimiento + costo_citas + costo_checkins + costo_conversacion

        return {
            "num_pacientes": num_pacientes,
            "desglose": {
                "recordatorios_seguimiento": {
                    "cantidad": int(recordatorios_seguimiento),
                    "costo": round(costo_seguimiento, 2)
                },
                "recordatorios_cita": {
                    "cantidad": int(recordatorios_cita),
                    "costo": round(costo_citas, 2)
                },
                "checkins_semanales": {
                    "cantidad": int(checkins_semanales),
                    "costo": round(costo_checkins, 2)
                },
                "conversaciones": {
                    "cantidad": int(mensajes_conversacion),
                    "costo": round(costo_conversacion, 2)
                }
            },
            "total_mensajes": int(recordatorios_seguimiento + recordatorios_cita + checkins_semanales + mensajes_conversacion),
            "costo_total_mes": round(costo_total, 2),
            "costo_promedio_por_paciente": round(costo_total / num_pacientes, 4) if num_pacientes > 0 else 0
        }
