# Flujo objetivo de la simulación de apendicectomía

Prototipo posterior del 14 de diciembre: [CAVIDAD_VALVULAS_CAMARA.md](CAVIDAD_VALVULAS_CAMARA.md) añade una cavidad rígida, hojas de válvula y cámara motorizada de ingeniería. Los instrumentos empiezan insertados; no implementa acceso por capas ni insuflación/sellado. El mecanismo de cámara es propio y no representa un ECM dVRK validado. La fase clínica completa de acceso sigue pendiente.

Avance experimental del 14 de diciembre: [PUERTOS_Y_CAMARA.md](PUERTOS_Y_CAMARA.md) añade collares físicos y una entrada geométrica de cámara. No completa la fila de acceso: siguen faltando pared por capas, apertura, válvulas e insuflación; tampoco hay ECM físico. La tabla siguiente conserva los requisitos de fase completa.

Petición incorporada el 10 de diciembre de 2026. Especificación de desarrollo en simulación, no instrucciones para intervenir a una persona ni protocolo clínico validado.

Reconfirmada el 11 de diciembre. `configs/appendectomy_requirements.json` desglosa las cinco fases en estructuras necesarias, medidas, variantes y evidencias de finalización. Es una especificación legible por herramientas, no un motor de procedimiento ni evidencia de que existan vasos, cierre o bolsa. Incluye capas de pared y válvulas, referencias del ciego, adherencias y fragilidad, continuidad vascular, cierre/fuga y contención/extracción por puerto. La ampliación de puentes conserva el ensayo de división aislado; no permite saltar esos requisitos.

El usuario solicita cinco fases: entrar, sujetar/despegar, controlar el mesoapéndice, cerrar/seccionar la base y extraer en bolsa. Se adoptan como escenario de referencia supervisado. No se impone una trayectoria única ni se considera que completar la división del tubo actual complete estas fases.

## Correspondencia con lo que existe

| Fase solicitada | Modelo y comprobación necesarios | Situación actual |
|---|---|---|
| 1. Entrar | Pared con piel, grasa, aponeurosis, músculo y peritoneo; apertura, puertos y válvulas, espacio de trabajo insuflado, acceso visible, restricciones de centro remoto y colisiones con pared/órganos | No implementado. Los centros remotos son marcas y la cámara es virtual; no hay incisión, trócares funcionales ni CO₂ físico |
| 2. Sujetar y despegar | Ciego, tenias y base identificables, geometrías ocultas/retrocecales, adherencias y fragilidad variables; agarre atraumático y tracción con fuerza/deformación/visibilidad medidas | Aproximación parcial: dos PSM, tubo masa-muelles con núcleo macizo y contacto de penalización elástico, control con estado exacto. No hay adherencias ni disección anatómica |
| 3. Mesoapéndice | Lámina deformable conectada al tubo y al ciego, red vascular y continuidad de flujo; control local antes de división, daño colateral y sangrado medibles | No implementado. El parche actual está separado y no es mesoapéndice; no convertir su contacto en una afirmación de hemostasia |
| 4. Base | Luz conectada al ciego; cierre verificable del lado retenido y control del segmento extraído; sección local condicionada al cierre y comprobación posterior de fuga | Solo existe un ensayo aislado de división topológica. No hay muñón cerrado ni prueba de estanqueidad. Un éxito del ensayo no autoriza esta fase |
| 5. Extraer | Bolsa con contención verificable, muestra dentro, cierre, paso por un puerto compatible y contacto/rotura/fuga medidos | No implementado; elevar el fragmento en la escena actual no equivale a embolsarlo ni extraerlo del abdomen |

## Orden de desarrollo y puertas entre fases

Primero cerrar los fallos de agarre/exposición del banco actual y guardar regresiones. Después modelar espacio abdominal y puertos funcionales sin simular todavía la penetración automática de la pared. Incorporar anatomía conectada y variantes; luego control vascular sintético y cierre de base con medidas independientes; finalmente extracción y bolsa. El acceso a través de capas y la insuflación requieren su propia física y validación y se desarrollarán como módulo supervisado, no como una animación que certifique acceso seguro.

El futuro modo de procedimiento debe bloquear una sección si faltan autorización, identificación de zona, observabilidad, agarre, control vascular o cierre verificado. Tras un corte parcial la topología no se restaura. Una parada exige revisión supervisada; no habrá reanudación automática. Las pruebas deben incluir cierre incompleto, vaso sin controlar, oclusión, pérdida de agarre, herramienta fuera de zona, bolsa rota y geometrías fuera del dominio. Estas puertas aún no están integradas en el ensayo aislado de corte: este permanece rotulado como banco de investigación, no modo de operación completa.

Se registrarán por fase tiempo simulado, contactos y fuerzas, deformación, visibilidad directa/contexto, colisiones y motivo de detención, además de las medidas específicas: continuidad vascular, cierre/fuga, grafo de separación y contención de la muestra. No bastan indicadores booleanos escritos por el propio planificador sin evidencia física.

## Laparoscopia y referencia robótica

Los tres orificios y diámetros descritos por el usuario se conservan como referencia laparoscópica aportada, no como geometría universal del da Vinci. La referencia Xi admite hasta tres instrumentos y endoscopio en cuatro brazos; la escena actual solo tiene dos Classic PSM y cámara virtual. El diseño de puertos, instrumentos y disposición deberá corresponder a esa configuración y revisarse con un especialista. No se añadirán brazos decorativos para aparentar capacidades.

Se mantendrá una ruta de referencia con control del meso y cierre antes de sección de base, pero el motor de tareas debe permitir variantes revisadas en lugar de llamar universal a una secuencia. La AEC describe combinaciones de instrumentos y variantes del orden según condiciones locales. Los métodos de cierre aportados (lazo, clips, grapadora) son familias futuras, no funcionalidades existentes ni reglas automáticas de elección.

## Referencias revisadas y aportadas

- [AEC: Opciones técnicas en la apendicectomía laparoscópica](https://www.aecirujanos.es/Opciones-Tecnicas-en-la-Apendicectomia-Laparoscopica_es_300_69_0_1_14.html): texto revisado; control de meso/base, extracción y variantes. No se ha revisado el vídeo íntegro.
- [Intuitive: presentación de Xi](https://isrg.intuitive.com/news-releases/news-release-details/intuitive-surgical-announces-new-da-vincir-xitm-surgical-system): endoscopio adaptable e instrumentos articulados; no valida nuestro PSM clásico.
- [NICE: alcance de sistemas robóticos](https://www.nice.org.uk/guidance/htg742/documents/final-scope): cuatro brazos para endoscopio y hasta tres instrumentos en X/Xi.
- [CST Setup aportado por el usuario](https://cstsetup.com/es/surgery/laparoscopic-appendectomy): no accesible en la revisión; no se atribuyen comprobaciones a su contenido.
- Los demás enlaces, vídeo y tabla aportados son material de requisitos pendiente de revisión especializada; no se dan por verificados todos sus detalles ni se convierten en reglas clínicas del controlador.

Siguiente implementación anatómica: puertos/espacio de trabajo y una lámina conectada con continuidad vascular sintética observable, manteniendo el banco actual como regresión. Las propiedades, cierres y criterios necesitan calibración; SOFA/LapGym u otro motor solo se evaluarán si aportan física y rendimiento adecuados al equipo.
