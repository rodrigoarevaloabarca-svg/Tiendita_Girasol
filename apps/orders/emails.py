from django.core.mail import send_mail
from django.conf import settings


def send_order_confirmation_email(order):
    user = order.user
    items = order.items.all()

    items_html = ""
    for item in items:
        items_html += f"""
        <tr>
            <td style="padding: 10px; border: 1px solid #ddd;">{item.product_name}</td>
            <td style="padding: 10px; border: 1px solid #ddd; text-align: center;">{item.quantity}</td>
            <td style="padding: 10px; border: 1px solid #ddd; text-align: right;">${int(item.product_price)}</td>
            <td style="padding: 10px; border: 1px solid #ddd; text-align: right;">${int(item.subtotal)}</td>
        </tr>
        """

    html_message = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #6b5b00, #fdd800); padding: 20px; text-align: center; color: white; }}
            .content {{ padding: 20px; background: #f6f6f9; }}
            table {{ width: 100%; border-collapse: collapse; margin: 20px 0; }}
            th {{ background: #6b5b00; color: white; padding: 10px; }}
            .total {{ font-size: 18px; font-weight: bold; color: #6b5b00; }}
            .footer {{ text-align: center; padding: 20px; color: #666; font-size: 12px; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Tiendita Girasol</h1>
                <p>Confirmación de Pedido</p>
            </div>
            <div class="content">
                <h2>Hola {user.first_name}!</h2>
                <p>Tu pedido ha sido recibido exitosamente.</p>
                
                <h3>Detalles del Pedido</h3>
                <p><strong>Número de pedido:</strong> {order.order_number}</p>
                <p><strong>Fecha:</strong> {order.created_at.strftime("%d/%m/%Y %H:%M")}</p>
                
                <table>
                    <thead>
                        <tr>
                            <th>Producto</th>
                            <th>Cantidad</th>
                            <th>Precio Unit.</th>
                            <th>Subtotal</th>
                        </tr>
                    </thead>
                    <tbody>
                        {items_html}
                    </tbody>
                </table>
                
                <p class="total">Total: ${int(order.total_amount)} (IVA incl.)</p>
                
                <h3>Datos de Envío</h3>
                <p><strong>Nombre:</strong> {order.shipping_name}</p>
                <p><strong>Dirección:</strong> {order.shipping_address}</p>
                <p><strong>Ciudad:</strong> {order.shipping_city}</p>
                <p><strong>Teléfono:</strong> {order.shipping_phone}</p>
            </div>
            <div class="footer">
                <p>Gracias por tu compra en Tiendita Girasol</p>
                <p>contacto@tienditagirasol.cl | www.tienditagirasol.cl</p>
            </div>
        </div>
    </body>
    </html>
    """

    try:
        send_mail(
            subject=f"Confirmación de Pedido {order.order_number} - Tiendita Girasol",
            message=f"Hola {user.first_name}! Tu pedido {order.order_number} ha sido recibido. Total: ${int(order.total_amount)}",
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[user.email, settings.DEFAULT_FROM_EMAIL],
            html_message=html_message,
            fail_silently=False,
        )
        return True
    except Exception as e:
        print(f"Error sending email: {e}")
        return False
