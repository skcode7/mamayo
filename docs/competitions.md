# Competencias

Registro de resultados oficiales de carreras. Es información propia, no proviene de
COROS; la API no descubre carreras ni inventa datos faltantes.

## Modelo

Cada competencia guarda fecha, nombre, disciplina, distancia, tiempo oficial, ritmo,
puesto general, puesto de categoría, categoría, ubicación, URL, notas y un vínculo
opcional con una actividad.

El ritmo se calcula a partir del tiempo y la distancia si no se envía. La clave lógica
es `(fecha, nombre normalizado, distancia)`; una importación repetida actualiza la
competencia existente.

## CSV

Encabezados obligatorios: `date`, `name`. El resto es opcional:

```csv
date,name,discipline,distance_km,time,pace,overall_position,category_position,category,location,event_url,notes
2024-05-05,Media Maratón de Quito,running,21.0975,1:35:20,,120,15,M40,Quito,https://example.com,Buenas sensaciones
2023-11-12,Carrera del Parque,trail,10,45:30,,50,,,,,
```

- Fecha: `YYYY-MM-DD`.
- Tiempo y ritmo: `H:MM:SS` o `MM:SS`.
- Distancia: kilómetros, con punto o coma decimal.
- Las filas inválidas se omiten y se devuelven con número de línea.
- La importación no aborta por una fila mala.

## Endpoints

```bash
curl -X POST "http://localhost:8000/competitions" \
  -H "Content-Type: application/json" \
  -d '{"date":"2024-05-05","name":"Media Maratón","discipline":"running","distance_meters":21098,"official_time_seconds":5720}'

curl "http://localhost:8000/competitions?limit=50"

curl -X POST "http://localhost:8000/competitions/import" \
  -F "file=@competencias.csv"

curl -X POST "http://localhost:8000/competitions/1/link" \
  -H "Content-Type: application/json" -d '{"activity_id":1}'
```

## Vínculo con actividad

El vínculo es opcional. Se valida que la actividad exista, que su fecha coincida con
la competencia y que la disciplina sea compatible cuando se conoce el deporte. Si la
actividad se borra, la competencia se conserva sin vínculo.

## Alcance

No se scrapean resultados oficiales ni se corrigen tiempos automáticamente. El
historial se carga manualmente o por CSV y queda disponible para el dashboard y el
coach.
