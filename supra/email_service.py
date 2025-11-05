"""
Servicio de Email para Propuestas de Renta
Maneja el envío de propuestas por email
"""
from django.core.mail import EmailMultiAlternatives
from django.conf import settings
from django.template.loader import render_to_string
import logging

logger = logging.getLogger(__name__)


class EmailService:
    """Servicio para gestionar envíos de email"""
    
    @staticmethod
    def enviar_propuesta_por_email(propuesta, destinatario_email, asunto=None):
        """
        Enviar propuesta por email
        
        Args:
            propuesta: Objeto PropuestaRenta
            destinatario_email: Email del destinatario
            asunto: Asunto del email (opcional)
        """
        try:
            if not asunto:
                asunto = f"Propuesta de Renta #{propuesta.id} - {propuesta.contrato.arrendatario.nombre}"
            
            # Preparar contexto
            context = {
                'propuesta': propuesta,
                'ahorro_total': propuesta.total_original - propuesta.total_propuesta,
                'moneda': '$ USD' if propuesta.tipo_moneda == 'USD' else 'S/. PEN',
                'formato_moneda': '$' if propuesta.tipo_moneda == 'USD' else 'S/.',
                'sistema_url': settings.BASE_URL if hasattr(settings, 'BASE_URL') else 'https://sistema.ejemplo.com'
            }
            
            # Renderizar template
            html_content = render_to_string('propuesta_email.html', context)
            text_content = render_to_string('propuesta_email.txt', context)
            
            # Crear email
            email = EmailMultiAlternatives(
                subject=asunto,
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[destinatario_email]
            )
            
            # Agregar versión HTML
            email.attach_alternative(html_content, "text/html")
            
            # Enviar
            email.send()
            
            logger.info(f"Email de propuesta #{propuesta.id} enviado a {destinatario_email}")
            return True
            
        except Exception as e:
            logger.error(f"Error al enviar email de propuesta: {str(e)}")
            return False
    
    @staticmethod
    def enviar_notificacion_cambio_estado(propuesta, estado_nuevo, email_usuario):
        """
        Enviar notificación cuando cambia el estado de una propuesta
        
        Args:
            propuesta: Objeto PropuestaRenta
            estado_nuevo: Nuevo estado
            email_usuario: Email del usuario a notificar
        """
        try:
            estados_texto = {
                'aceptada': 'Aceptada ✅',
                'rechazada': 'Rechazada ❌',
                'cancelada': 'Cancelada 🚫',
                'propuesta': 'Propuesta 📋'
            }
            
            estado_display = estados_texto.get(estado_nuevo, estado_nuevo)
            asunto = f"Notificación: Propuesta #{propuesta.id} fue {estado_display}"
            
            context = {
                'propuesta': propuesta,
                'estado_nuevo': estado_display,
                'estado_anterior': estado_nuevo,
                'ahorro_total': propuesta.total_original - propuesta.total_propuesta,
                'moneda': '$ USD' if propuesta.tipo_moneda == 'USD' else 'S/. PEN',
                'formato_moneda': '$' if propuesta.tipo_moneda == 'USD' else 'S/.',
                'sistema_url': settings.BASE_URL if hasattr(settings, 'BASE_URL') else 'https://sistema.ejemplo.com'
            }
            
            html_content = render_to_string('notificacion_estado_email.html', context)
            text_content = render_to_string('notificacion_estado_email.txt', context)
            
            email = EmailMultiAlternatives(
                subject=asunto,
                body=text_content,
                from_email=settings.DEFAULT_FROM_EMAIL,
                to=[email_usuario]
            )
            
            email.attach_alternative(html_content, "text/html")
            email.send()
            
            logger.info(f"Notificación de cambio de estado enviada a {email_usuario}")
            return True
            
        except Exception as e:
            logger.error(f"Error al enviar notificación: {str(e)}")
            return False
