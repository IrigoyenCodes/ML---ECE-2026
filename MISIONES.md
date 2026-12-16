# Misiones de cada uno

Santiago lleva la Parte I y Angel la Parte II. Cada uno es dueño de su parte
completa: su notebook, su experimento de MLflow, su sección del reporte y sus
diapositivas. Las dos partes no dependen entre sí, así que se avanza en
paralelo.

| Persona | Parte | Entrega |
| --- | --- | --- |
| Santiago | Parte I: regresión, precio de autos usados | Notebook en `part1/`, experimento de la Parte I, sección del reporte y diapositivas de la Parte I |
| Angel | Parte II: clustering, segmentos de clientes | Notebook en `part2/`, experimento de la Parte II, sección del reporte y diapositivas de la Parte II |
| Santiago y Angel | Común | Revisión cruzada, conclusión del reporte, prueba final de clonado y ensayo de la presentación |

La revisión cruzada no es opcional: en la presentación el profesor puede
preguntar a cualquiera sobre cualquier parte. Cada quien lee el notebook del
otro y le hace tres preguntas.

La Parte II lleva más preparación de datos, porque hay que convertir ventas en
clientes. Para equilibrar, Santiago se encarga también de las tareas del
repositorio y de armar los archivos finales.

Cada quien trabaja solo en su carpeta y registra solo en el experimento de
MLflow de su parte. Así los cambios de uno nunca chocan con los del otro.

## Tareas de Santiago

Dataset: [100,000 UK Used Car Data set](https://www.kaggle.com/datasets/adityadesai13/used-car-dataset-ford-and-mercedes)

- [ ] Descargar los archivos por marca, unirlos y agregar la columna de marca
- [ ] Explorar, limpiar y decidir si se predice el precio o su logaritmo
- [ ] Partición única y pipeline de preprocesamiento
- [ ] Regresión lineal base, registrada en MLflow
- [ ] Ridge, Lasso y ElasticNet con alpha elegido por validación cruzada
- [ ] PCA: curva de varianza explicada y número de componentes
- [ ] PCA + regresión lineal y PCA + modelo regularizado
- [ ] Gráfica de coeficientes y tabla de resultados leída desde MLflow
- [ ] Sección de la Parte I en el reporte y diapositivas 2 a 5
- [ ] Repositorio: completar el README
- [ ] Introducción del reporte, y armar `report.pdf` y `presentation.pptx`

## Tareas de Angel

Dataset: [Online Retail II](https://www.kaggle.com/datasets/mashlyn/online-retail-ii-uci)

- [ ] Descargar Online Retail II y limpiar las ventas
- [ ] Construir la tabla por cliente (recencia, frecuencia, monto) y guardarla en `part2/data/`
- [ ] Transformar con logaritmo y escalar
- [ ] Selección de k para K-Means, con sus curvas
- [ ] Selección de componentes de GMM, con BIC y AIC
- [ ] Gráfica de k-distancias y rejilla de DBSCAN
- [ ] Tres modelos finales, con segmentos y probabilidades guardados
- [ ] Índice de Rand ajustado y tabla de promedios por segmento
- [ ] Tres gráficos 3D de Plotly en HTML
- [ ] Sección de la Parte II en el reporte y diapositivas 6 a 9

## Tareas en común

- [ ] Revisión cruzada: cada quien lee el notebook del otro y le hace tres preguntas
- [ ] Conclusión del reporte y diapositiva 10
- [ ] Correr `python scripts/check_submission.py --fix`, subir todo y hacer la prueba de clonado
- [ ] Ensayar la presentación una vez con cronómetro
