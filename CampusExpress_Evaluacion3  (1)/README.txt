CAMPUS EXPRESS — Prototipo funcional para Evaluación 3
ASY4131 Arquitectura | Universidad Andina del Sur

EJECUCIÓN
1. Descomprime el ZIP completo.
2. Instala Java JDK 21 si no está disponible. No requiere Maven ni dependencias.
3. En Windows abre INICIAR_WINDOWS.bat. En Linux/macOS ejecuta:
   sh INICIAR_LINUX_MAC.sh
4. Abre http://localhost:8080 en Chrome, Firefox o Edge.
5. Para cerrar el servidor, utiliza Ctrl+C en la consola.

No abrir directamente web/index.html: el prototipo necesita el servidor Java.
No introducir datos personales, documentos ni tarjetas reales.

CUENTAS DEMO
Comprador: estudiante@uas.cl | Campus123
Administración: admin@uas.cl | Admin123

RECORRIDO DE DEMOSTRACIÓN
1. Desde Comprador, crea una cuenta ficticia con nombre, RUT válido,
   correo @uas.cl, tipo, certificado de prueba y contraseña confirmada.
   Ejemplo RUT válido: 22.222.222-2. Adjunta un PDF de prueba.
2. Inicia sesión. El usuario está pendiente de aprobación.
3. Abre otra ventana privada o un segundo perfil del navegador, entra
   como administrador. Selecciona Sede Central y Casino Central UAS,
   pulsa Guardar punto de venta y aprueba la documentación en Usuarios.
4. Regresa al comprador, marca favoritos, agrega platos y confirma.
5. Simula un pago rechazado y luego aprobado. Cocina recibe solo el aprobado.
6. En el administrador, avanza a En preparación, Listo y Entregado.
7. En el teléfono simulado, revisa ticket y notificaciones.
8. Cierra sesión y entra con otra cuenta: historial y favoritos son propios.
9. Reinicia el servidor: los datos persisten en campus-data.bin.

El límite es 10 compradores incluyendo la cuenta demo, más 1 administrador.
El comprador se presenta con marco de teléfono. El administrador tiene
una interfaz de escritorio. Ambas consumen la misma API REST.
Puede usarse un segundo perfil de navegador para mantener dos sesiones.

SEDES Y CASINOS
Inicialmente existe una sede con dos puntos de venta.
En administración, Puntos de venta permite crear sedes, registrar
varios casinos por sede, activar/desactivar y guardar la ubicación
de trabajo. Cocina, catálogo y reportes solo operan sobre el casino
guardado. El administrador general puede cambiar de ubicación.
El comprador elige una sede y un casino activo. No puede combinar
productos de distintos casinos en un mismo pedido.
La selección administrativa y las sedes quedan guardadas al reiniciar.

PRUEBAS
Se incluye PRUEBAS_API.py (opcional, requiere Python 3).
Ejecutar únicamente en una copia recién descomprimida y con el servidor
activo: python PRUEBAS_API.py http://localhost:8080
La prueba crea datos y pedidos de demostración.
La prueba API y la persistencia tras reinicio fueron verificadas.
Se incluye PRUEBAS_INTERFAZ.js (opcional, Node 18 o superior):
node PRUEBAS_INTERFAZ.js http://localhost:8080
Ejecutar en otra copia limpia. Verifica ambos scripts con DOM simulado
y API Java real: login, favoritos, carrito, pago, cocina y reportes.
La automatización del navegador no pudo ejecutarse en el entorno de
pruebas; se recomienda recorrer manualmente las dos interfaces.

ALCANCE TÉCNICO
Servidor Java 21 (HttpServer), HTTP local, API REST/JSON con formularios URL
encoded, tokens de sesión de 2 horas y roles validados en servidor.
Contraseñas PBKDF2 con sal. Persistencia local serializada de repositorios;
cada cuenta tiene favoritos, historial, notificaciones, métodos y perfil.
El carrito se conserva localmente por correo en el navegador.
Reserva atómica bajo monitor de Java, cancelación con devolución,
protección contra pago repetido, transiciones de pedido y stock negativo.
Pasarela, comprobación institucional, notificaciones push y certificados
son simulaciones; solo se registra el nombre del certificado elegido.
No se almacenan números completos de tarjeta ni CVV.
No se afirma cumplimiento de producción, HTTPS, pruebas de 300–500
pedidos concurrentes, despliegue Docker ni base de datos relacional.

PERSISTENCIA
El servidor crea campus-data.bin al iniciar. Conserva el estado entre
reinicios. No modificar este archivo manualmente. Las sesiones expiran
o se cierran al apagar el servidor. Para presentar desde cero, usa una
copia recién descomprimida del ZIP.
