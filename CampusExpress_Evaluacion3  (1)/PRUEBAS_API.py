"""Pruebas reproducibles. Ejecutar solo contra una copia nueva del prototipo."""
import concurrent.futures
import json
import urllib.parse
import urllib.request
import urllib.error
import sys

base = (sys.argv[1] if len(sys.argv)>1 else "http://localhost:8080").rstrip("/") + "/api/"
def req(p, d=None, token="", fail=False):
    data = urllib.parse.urlencode(d).encode() if d is not None else None
    request = urllib.request.Request(base+p, data=data, headers={"Authorization": token})
    try:
        with urllib.request.urlopen(request) as response:
            result = json.load(response)
    except urllib.error.HTTPError as error:
        result = json.load(error)
        assert fail, result
        return result
    assert not fail, result
    return result

def login(email, password):
    return req("usuarios/login", {"email":email,"password":password})["token"]

def check(name, condition):
    assert condition, name
    print("OK:", name)

a=login("admin@uas.cl","Admin123")
t=login("estudiante@uas.cl","Campus123")
req("usuarios/login",{"email":"estudiante@uas.cl","password":"incorrecta"},fail=True)
req("menu/editar",{"id":1,"price":3000,"stock":1},a,True)
req("puntos-venta/seleccionar",{"id":1},a)
req("menu/editar",{"id":5,"price":2800,"stock":1},a,True)
req("sedes/nueva",{"name":"Sede Sur"},a)
req("sedes/nueva",{"name":"Sede Sur"},a,True)
req("puntos-venta/nuevo",{"campus":2,"name":"Casino Sur"},a)
req("puntos-venta/nuevo",{"campus":1,"name":"Casino Secundario"},a)
req("puntos-venta/nuevo",{"campus":1,"name":"Casino Secundario"},a,True)
check("Sedes y múltiples casinos",len(req("usuarios/yo",None,a)["points"])==4)
req("puntos-venta/seleccionar",{"id":3},a)
req("menu/nuevo",{"point":3,"name":"Plato Sur","desc":"Menú de prueba","price":5000,"stock":4},a)
check("Catálogo aislado",len(req("usuarios/yo",None,a)["products"])==1)
req("sedes/toggle",{"id":2},a)
req("pedidos",{"cart":"6:1"},t,True)
req("sedes/toggle",{"id":2},a)
req("puntos-venta/toggle",{"id":3},a)
req("pedidos",{"cart":"6:1"},t,True)
req("puntos-venta/toggle",{"id":3},a)
req("pedidos",{"cart":"1:1,6:1"},t,True)
req("usuarios/registro",dict(name="Alumno Prueba",email="prueba@uas.cl",rut="22222222-2",type="Estudiante",password="Prueba123",confirm="Prueba123",cert="demo.pdf"))
b=login("prueba@uas.cl","Prueba123")
req("pedidos",{"cart":"1:1"},b,True)
req("usuarios/verificar",{"email":"prueba@uas.cl"},a)
req("favoritos",{"id":1},t)
check("Favoritos independientes",req("usuarios/yo",None,b)["favorites"]==[])
req("puntos-venta/seleccionar",{"id":1},a)
req("menu/editar",{"id":1,"price":3000,"stock":1},a)
def reserve(token):
    try: return req("pedidos",{"cart":"1:1"},token)
    except AssertionError: return None
with concurrent.futures.ThreadPoolExecutor(2) as executor:
    results=list(executor.map(reserve,[t,b]))
check("Reserva concurrente de última unidad",sum(x is not None for x in results)==1)
idx=next(i for i,x in enumerate(results) if x)
owner=[t,b][idx]; other=[b,t][idx]; oid=results[idx]["id"]
req("pagos",{"id":oid,"method":"Webpay","outcome":"ok"},other,True)
req("pagos",{"id":oid,"method":"Webpay","outcome":"fail"},owner)
check("Pago rechazado no llega a cocina",req("usuarios/yo",None,a)["orders"]==[])
req("pagos",{"id":oid,"method":"Webpay","outcome":"ok"},owner)
req("pagos",{"id":oid,"method":"Webpay","outcome":"ok"},owner,True)
req("puntos-venta/seleccionar",{"id":3},a)
check("Pedidos y reportes fuera del casino no visibles",req("reportes",None,a)["orders"]==[])
req("pedidos/estado",{"id":oid},a,True)
req("puntos-venta/seleccionar",{"id":1},a)
for _ in range(3): req("pedidos/estado",{"id":oid},a)
req("pedidos/estado",{"id":oid},a,True)
check("Entrega y aislamiento de historial",req("usuarios/yo",None,owner)["orders"][0]["status"]=="ENTREGADO" and req("usuarios/yo",None,other)["orders"]==[])
check("Notificación de listo",any("Listo para retirar" in x["text"] for x in req("usuarios/yo",None,owner)["notices"]))
req("menu/editar",{"id":1,"price":3000,"stock":3},a)
o=req("pedidos",{"cart":"1:2"},owner)
req("pedidos/cancelar",{"id":o["id"]},owner)
check("Cancelación devuelve stock",req("usuarios/yo",None,owner)["products"][0]["stock"]==3)
req("usuarios/logout",{},a)
a=login("admin@uas.cl","Admin123")
check("Ubicación guardada tras nuevo login",req("usuarios/yo",None,a)["profile"]["workplace"]==1)
req("usuarios/registro",dict(name="Alumno Inválido",email="novalido@uas.cl",rut="22222222-3",type="Estudiante",password="Prueba123",confirm="Prueba123",cert="demo.pdf"),fail=True)
req("usuarios/registro",dict(name="Alumno Inválido",email="prueba@uas.cl",rut="22222222-2",type="Estudiante",password="Prueba123",confirm="Prueba123",cert="demo.pdf"),fail=True)
def rut_for(number):
    digits=str(number)
    total=sum(int(d)*(2+i%6) for i,d in enumerate(reversed(digits)))
    v=11-total%11
    return digits+"-"+("K" if v==10 else "0" if v==11 else str(v))
for i in range(8):
    req("usuarios/registro",dict(name="Alumno Demo "+str(i),email="demo"+str(i)+"@uas.cl",rut=rut_for(30000000+i),type="Estudiante",password="Prueba123",confirm="Prueba123",cert="demo.pdf"))
req("usuarios/registro",dict(name="Alumno Exceso",email="exceso@uas.cl",rut=rut_for(30000099),type="Estudiante",password="Prueba123",confirm="Prueba123",cert="demo.pdf"),fail=True)
check("Capacidad de 10 compradores y rechazo de excedente",len(req("usuarios/yo",None,a)["accounts"])==10)
print("TODAS LAS PRUEBAS DE API APROBADAS")
