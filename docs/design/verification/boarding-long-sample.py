from apps.sales.checkin import boarding_pdf
from apps.sales.tests.test_boarding_pass import sample_ticket
x=sample_ticket('PRIMERA_CLASE')
x.viajero.nombres='Ángela María Alejandra José '*3
x.viajero.apellidos='Muñoz Núñez Fernández '*3
x.vuelo.ruta.origen.nombre='San José de la Ciudad de los Ángeles del Río Grande'
x.vuelo.ruta.destino.nombre='Santa María de la Concepción de los Altos de España'
open('/tmp/boarding-long.pdf','wb').write(boarding_pdf(x))
