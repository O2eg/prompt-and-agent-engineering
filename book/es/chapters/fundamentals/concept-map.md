# Apéndice. Cómo se relacionan los temas de este libro {#vi}

Selecciona un término o una tarea de ingeniería para abrir la sección correspondiente.

!!! map-legend ""
    - **Arquitectura**{.cat-arch}
    - **Entrenamiento**{.cat-train}
    - **Ingeniería de prompts**{.cat-prompt}
    - **Generación**{.cat-gen}
    - **Calidad y seguridad**{.cat-quality}
    - **RAG y datos**{.cat-rag}
    - **Enfoques actuales**{.cat-modern}
    - **Prácticas en producción**{.cat-prod}

!!! concept-group cat-arch "Arquitectura del modelo"
    - [1. Transformer](#1-transformer)
    - [2. Tokens y subpalabras](#2-token-subword)
    - [3. Tokenizador](#3-tokenizer-tokenization)
    - [4. BPE](#4-bpe-byte-pair-encoding)
    - [5. BOS / EOS / PAD](#5-bos-eos-pad-tokens)
    - [6. Embeddings](#6-embedding)
    - [7. Codificación posicional](#7-positional-encoding)
    - [8. Atención](#8-attention-self-attention)
    - [9. Atención multicabeza](#9-multi-head-attention)
    - [10. La caché KV](#10-kv-cache)
    - [11. Ventana de contexto](#11-context-window)
    - [12. Perplejidad](#12-perplexity)
    - [Logits y softmax](#logits)

!!! concept-group cat-gen "Generación e inferencia"
    - [13. Inferencia](#13-inference)
    - [14. Prefill y decode](#14-prefill-decode-phases)
    - [15. Latencia y TTFT](#15-latency-ttft-time-to-first-token)
    - [16. Rendimiento del servidor](#16-throughput-tokenssec)
    - [17. Procesamiento por lotes y lotes continuos](#17-batch-size-continuous-batching)
    - [18. Decodificación especulativa](#18-speculative-decoding)
    - [19. Búsqueda por haces](#19-beam-search)
    - [20. Probabilidad de un token](#20-token-probability-log-probability)
    - [Muestreo](#sampling)

!!! concept-group cat-train "Entrenamiento y adaptación"
    - [Cómo aprende un modelo a predecir el siguiente token](#pretraining-next-token)
    - [21. Ajuste para seguir instrucciones](#21-instruction-tuning-instruction-following)
    - [22. RLHF / DPO / PPO](#22-rlhf-dpo-ppo)
    - [23. Ajuste fino y LoRA](#23-fine-tuning-lora-qlora)
    - [24. Cuantización](#24-quantization-gguf-gptq-awq-exl2)
    - [25. Destilación de conocimiento](#25-distillation)
    - [26. MoE](#26-mixture-of-experts-moe)
    - [27. Olvido catastrófico](#27-catastrophic-forgetting)
    - [28. Sobreajuste y subajuste](#28-overfitting-underfitting)
    - [29. Pruebas de referencia](#29-benchmark-mmlu-humaneval-gsm8k)
    - [29a. Cómo influyen los datos de entrenamiento en el comportamiento del modelo](#29a-training-data)

!!! concept-group cat-prompt "Ingeniería de prompts en la práctica"
    - [Cómo convertir una petición en una tarea verificable](#task-acceptance)
    - [Cómo distinguir las instrucciones de los datos en los mensajes del modelo](#messages-trust)
    - [30. Plantilla de prompt](#30-prompt-template-chat-template)
    - [31. Prompt de sistema](#31-system-prompt)
    - [32. Con ejemplos o sin ellos](#32-few-shot-zero-shot-one-shot)
    - [33. Aprendizaje en contexto](#33-in-context-learning-icl)
    - [34. Cadena de razonamiento](#34-chain-of-thought-cot)
    - [34a. Técnicas avanzadas para redactar prompts](#34a-advanced-prompting)
    - [35. Conversaciones de varios turnos](#35-multi-turn-single-turn)
    - [35a. Gestión del contexto en conversaciones largas](#35a-context-management)
    - [36. Límites de tokens y de solicitudes](#36-token-limit-rate-limit)
    - [37. Caché de prompts](#37-prompt-caching)

!!! concept-group cat-quality "Calidad y seguridad"
    - [38. Alucinaciones](#38-hallucination)
    - [39. Respuestas fundamentadas en fuentes](#39-grounding)
    - [42. Salida estructurada](#42-structured-output)
    - [Reintentos, idempotencia y cuándo detener a un agente](#tool-idempotency)
    - [43. Uso de herramientas](#43-tool-use-function-calling)
    - [44. Flujos de trabajo con agentes](#44-agentic-workflow)
    - [45. Infraestructura de apoyo al modelo](#45-scaffold-orchestration)
    - [46. Alineación](#46-alignment)
    - [47. Medidas de protección](#47-guardrails)
    - [48. Filtro de seguridad](#48-safety-filter-content-moderation)
    - [49. Inyección de prompts](#49-prompt-injection)
    - [50. Evasión de restricciones (jailbreak)](#50-jailbreak)
    - [50a. Privacidad y filtraciones de datos personales (PII)](#50a-data-privacy)

!!! concept-group cat-rag "RAG y gestión de datos"
    - [Cómo diagnosticar un fallo de RAG y comprobar una cita](#rag-evidence)
    - [40. RAG](#40-rag-retrieval-augmented-generation)
    - [41. División de documentos en fragmentos](#41-chunking)
    - [41a. Modelos de embeddings y bases de datos vectoriales](#41a-embedding-models-vector-db)
    - [41b. Reordenación de resultados y búsqueda híbrida](#41b-reranking)
    - [Cómo mantener actualizado el índice de RAG y respetar los permisos de acceso](#rag-document-lifecycle)
    - [Ventana de contexto](#11-context-window)
    - [54. Posición de la información (Lost in the Middle)](#54-lost-in-middle)

!!! concept-group cat-modern "Enfoques actuales"
    - [51. Modelos de razonamiento](#51-reasoning-models)
    - [52. Modelos multimodales](#52-multimodal)
    - [60. MCP](#60-mcp)

!!! concept-group cat-prod "Prácticas en producción"
    - [Cómo evaluar el propio conjunto de pruebas](#eval-verifier-quality)
    - [Comparación por pares de prompts con un conjunto de datos reservado](#eval-paired-holdout)
    - [Cómo comprobar la calibración del clasificador y decidir cuándo pedir ayuda a una persona](#calibration-abstention)
    - [Cómo investigar una respuesta incorrecta del modelo tras el despliegue](#observability-trace)
    - [53. Evaluación de respuestas](#53-evals)
    - [55. Encadenamiento de prompts](#55-prompt-chaining)
    - [56. Coste de los tokens](#56-token-economics)
    - [57. Selección de modelos](#57-model-selection)
    - [58. Versionado de prompts](#58-prompt-versioning)
    - [59. Gestión de errores](#59-error-handling)
    - [Cómo desplegar un asistente de IA y cuándo volver a la versión anterior](#production-rollout)

!!! concept-group cat-prod topic-catalog "Desarrollo de software con agentes"
    <button class="topic-toggle-all" type="button" data-collapse="Contraer todo" hidden>Expandir todo</button>

    !!! topic-column ""
        !!! topic-category "Cómo definir y planificar una tarea"
            - [El modelo, las herramientas y el bucle del agente](#agent-loop)
            - [Cómo elegir un enfoque para una tarea con un agente](#agent-methods)
            - [Desarrollo basado en especificaciones](#agent-spec)
            - [Cuándo pedir un plan antes de modificar el código](#agent-research-plan)
            - [Cómo revisar el planteamiento de una tarea antes de implementarla](#agent-spec-challenge)
            - [Cuándo defender una decisión de diseño y cuándo reconsiderarla](#agent-design-decision)
            - [Cuándo dar instrucciones precisas y cuándo pedir alternativas](#agent-design-brief)
            - [Cómo la insistencia en una implementación concreta puede causar un problema de diseño](#agent-design-pressure)
            - [Cómo comprobar una objeción del agente y justificar tu decisión](#agent-design-evidence)
            - [¿Qué decisiones puedes delegar en un agente?](#agent-delegation-scope)

        !!! topic-category "Qué competencias conservar y cómo ejercitarlas"
            - [¿Qué competencias de ingeniería conviene seguir practicando en la era de la IA?](#agent-core-skills)
            - [Qué recordar, qué consultar y qué practicar por tu cuenta](#agent-skill-priorities)
            - [Cómo elegir una habilidad para practicar en tu próxima tarea](#agent-skill-practice)
            - [Cómo distinguir entre delegar y perder autonomía](#agent-independence)

        !!! topic-category "El repositorio, AGENTS.md y las habilidades del agente"
            - [Cómo preparar un repositorio para trabajar con un agente](#agent-harness)
            - [Dónde colocar AGENTS.md y qué reglas incluir](#agent-repo-instructions)
            - [Estructura del proyecto y archivos que genera el agente](#agent-project-records)
            - [Cuándo usar una habilidad del agente y qué incluir en SKILL.md](#agent-skills)
            - [Qué comprobar antes de actualizar una habilidad del agente](#agent-skill-provenance)

        !!! topic-category "Documentación del proyecto"
            - [Cómo mantener al día la documentación del proyecto al trabajar con agentes](#agent-docs)
            - [Cuándo actualizar las especificaciones, las instrucciones y la documentación de arquitectura](#agent-docs-timing)
            - [Cómo repartir el trabajo de documentación entre AGENTS.md, las habilidades del agente y la CI](#agent-docs-rules)
            - [Cómo detectar archivos Markdown desactualizados o contradictorios](#agent-docs-audit)

        !!! topic-category "De una buena implementación a una regla del proyecto"
            - [Cómo extraer reglas de ingeniería de un proyecto existente con ayuda de un agente](#agent-reusable-rules)
            - [Cómo pedir al agente que busque buenos ejemplos para el código nuevo](#agent-rule-examples)
            - [Cómo distinguir una convención del proyecto de una excepción heredada](#agent-rule-exceptions)
            - [Cómo convertir un ejemplo de código en una regla, una habilidad y una comprobación](#agent-rule-adoption)

        !!! topic-category "Entornos de trabajo (harnesses), automatización y costes"
            - [Cómo automatizar las comprobaciones de un programa de línea de comandos](#agent-script-workshop)
            - [Cómo crear un harness para el proyecto a partir de los scripts temporales del agente](#agent-harness-growth)
            - [Harness para API, harness para UI y otras formas de probar el sistema](#agent-harness-interfaces)
            - [Cómo medir el ahorro de tokens que aporta un harness](#agent-harness-cost)
            - [Cómo medir el efecto de modificar las reglas del proyecto o una habilidad del agente](#agent-workflow-eval)
            - [Cómo medir el esfuerzo del equipo desde la asignación de la tarea hasta la aceptación](#agent-team-effort)

        !!! topic-category "Velocidad de desarrollo, integración continua y entornos de prueba"
            - [Cómo acelerar el desarrollo con agentes desde el primer cambio hasta las pruebas en preproducción](#agent-feedback-cycle)
            - [Cómo medir el tiempo entre un cambio de código y el resultado de una prueba](#agent-cycle-timing)
            - [Cómo seleccionar pruebas para los componentes modificados](#agent-affected-tests)
            - [Por qué se reconstruyen las imágenes de contenedor y se vuelven a descargar las dependencias](#agent-cycle-cache)
            - [Cómo probar el sistema en local, en CI y en preproducción](#agent-test-environments)
            - [Cómo desplegar un incremento en una máquina virtual para probarlo](#agent-stage-delivery)
            - [Cómo agilizar las comprobaciones con el harness del proyecto](#agent-cycle-harness)

        !!! topic-category "Tokens, contexto y compactación"
            - [Cómo usa el agente los tokens y la ventana de contexto](#agent-context)
            - [Cuándo compactar la conversación y cuándo iniciar otra](#agent-compact)
            - [Qué guardar antes de compactar el contexto y qué comprobar después](#agent-compact-check)

        !!! topic-category "Herramientas, permisos y fallos"
            - [Qué acciones puede realizar el agente](#agent-action-permissions)
            - [Cómo identifica el servicio externo a quien realiza la llamada](#agent-tool-identity)
            - [Ejercicio. Compara dos herramientas de búsqueda de pedidos para un agente](#agent-tool-evals)
            - [Cómo averiguar el resultado de una operación tras perder la conexión](#agent-recovery)

        !!! topic-category "Colaboración y traspaso de tareas"
            - [Por qué varios agentes pueden cambiar el sistema más rápido de lo que tardas en entenderlo](#agent-review-capacity)
            - [Cómo delegar una pregunta de investigación en un subagente](#agent-delegate-research)
            - [Cómo continuar si el agente deja de estar disponible](#agent-execution)
            - [Un registro en Markdown por sesión del agente](#agent-work-journal)
            - [Cómo reanudar el trabajo a partir del registro de una sesión anterior](#agent-resume-journal)
            - [Cómo continuar por tu cuenta sin el agente ni el historial del chat](#agent-human-handoff)

        !!! topic-category "Cómo cambiar de modelo o de cliente del agente"
            - [Cómo evitar depender de un modelo o de un cliente de agentes concreto](#agent-portability)
            - [Cómo trasladar la configuración del cliente al repositorio](#agent-portable-workflow)
            - [Cómo probar un modelo nuevo y prepararse para volver al anterior](#agent-switch-trial)

        !!! topic-category "Cómo trabajar en equipo con IA"
            - [Cómo organizar el uso de la IA en un equipo](#agent-team-policy)
            - [Cómo acordar las tareas, los datos y las herramientas que se usarán con la IA](#agent-team-data)
            - [¿Quién asume la responsabilidad cuando los agentes escriben y revisan el código?](#agent-team-ownership)
            - [Cómo estimar los plazos de entrega con un agente y comprobar la estimación](#agent-team-deadlines)

    !!! topic-column ""
        !!! topic-category "Cobertura de pruebas y trabajo autónomo del agente"
            - [Cómo mejorar la calidad del código con la cobertura de pruebas](#agent-coverage)
            - [Cómo interpretar los informes de cobertura de líneas y ramas](#agent-coverage-report)
            - [Cómo detectar un error con una cobertura del 100 % en coverage.py](#agent-coverage-lab)
            - [Cómo fijar un objetivo de cobertura y valorar las nuevas pruebas](#agent-coverage-target)
            - [Cuándo asignar al agente una tarea autónoma de larga duración](#agent-autonomy)
            - [¿Qué tareas puede realizar un agente sin supervisión constante?](#agent-autonomy-fit)
            - [Cómo pedir al agente que aumente la cobertura de pruebas hasta un porcentaje concreto](#agent-autonomy-coverage)
            - [Cómo fijar límites de tiempo y reanudar una tarea interrumpida](#agent-autonomy-run)

        !!! topic-category "Depuración, pruebas, aceptación y revisión"
            - [Qué hacer si el agente sigue modificando el código y el fallo persiste](#agent-debug-hypotheses)
            - [Pruebas de aceptación desde la perspectiva del usuario](#agent-acceptance)
            - [Cómo comprobar si las pruebas de aceptación detectan un fallo de búsqueda](#agent-independent-verification)
            - [¿Detectan errores las pruebas que escribe el agente?](#agent-test-audit)
            - [Cómo organizar una revisión de código independiente en función del riesgo](#agent-cross-review)
            - [¿Hay que leer cada línea de código que escribe el agente?](#agent-review-depth)
            - [Cómo comprobar que entiendes la corrección del agente](#agent-review-prediction)

        !!! topic-category "Interfaces gráficas de usuario (UI) y bibliotecas de componentes"
            - [Cómo mantener la coherencia de la interfaz gráfica de usuario (UI) al trabajar con agentes](#agent-ui-consistency)
            - [Por qué un kit de UI no basta para que los diálogos de la aplicación sean coherentes](#agent-ui-composition)
            - [Cómo pedir al agente un diálogo que encaje en tu aplicación](#agent-ui-brief)
            - [Cómo revisar el aspecto de un diálogo con un agente](#agent-ui-review)
            - [Cómo usan las pruebas de regresión visual las capturas de referencia](#agent-ui-golden)
            - [Cuándo ampliar el kit de UI y cómo revisar las pantallas de la aplicación](#agent-ui-audit)

        !!! topic-category "Desarrollo incremental y estabilización"
            - [Cómo desarrollar una funcionalidad en varias sesiones con un agente](#agent-multi-session)
            - [Cuándo iniciar el siguiente incremento y cuándo detenerse](#agent-entropy-routine)
            - [Cuándo pausar el desarrollo para entender qué ha cambiado](#agent-pause)
            - [Cuándo reducir el ritmo de desarrollo y cómo retomar las nuevas funcionalidades](#agent-development-pace)
            - [¿Qué requisitos de publicación hay que cumplir aunque se agote el plazo?](#agent-quality-gates)

        !!! topic-category "Cuándo es suficiente y conviene parar"
            - [Good enough - cuándo dejar de mejorar una funcionalidad](#agent-good-enough)
            - [Por qué «mejóralo otra vez» puede convertirse en una tarea interminable](#agent-improvement-loop)
            - [Cómo derivar los requisitos de las condiciones reales de uso](#agent-real-constraints)
            - [Criterios de finalización, KISS y YAGNI](#agent-done-criteria)
            - [Rendimientos decrecientes - ¿qué aportaría otra iteración?](#agent-diminishing-returns)
            - [¿Qué sugerencias del agente conviene llevar a la práctica?](#agent-improvement-triage)
            - [Cómo limitar el número de iteraciones y detener al agente a tiempo](#agent-iteration-budget)
            - [Cómo definir el criterio de suficiencia en AGENTS.md y en la tarea del agente](#agent-good-enough-rules)

        !!! topic-category "Cómo mantener una visión de conjunto del sistema"
            - [Cómo seguir entendiendo el sistema cuando los agentes lo modifican a gran velocidad](#agent-system-understanding)
            - [Cómo unos pocos cambios pueden dificultar la comprensión de la arquitectura](#agent-system-drift)
            - [Señales de que estás perdiendo la visión de conjunto del proyecto](#agent-understanding-signals)
            - [Cómo mantener un mapa de componentes y decisiones de arquitectura](#agent-architecture-map)
            - [Cómo hacer inventario de un proyecto con agentes](#agent-system-inventory)
            - [Cómo volver a entender un sistema que ha crecido](#agent-rebuild-understanding)

        !!! topic-category "Código redundante y refactorización"
            - [Cómo controlar la entropía de la base de código](#agent-code-entropy)
            - [Cómo reconocer la complejidad innecesaria](#agent-complexity)
            - [Cómo detectar código redundante sin fusionar reglas distintas](#agent-growth-duplicates)
            - [Cómo comprobar que el código está en desuso antes de eliminarlo](#agent-dead-code)
            - [Cuándo refactorizar y cuándo seguir desarrollando funcionalidades](#agent-growth-timing)
            - [Cómo usar el historial de Git para localizar código costoso de modificar](#agent-growth-history)
            - [Cómo saber si ha merecido la pena refactorizar](#agent-growth-lab)

        !!! topic-category "Evolución del código y de la arquitectura"
            - [Cómo gestionar con un agente el crecimiento de una base de código de 10 000 líneas a un millón](#agent-codebase-growth)
            - [Cómo dividir un módulo y gestionar sus dependencias](#agent-growth-boundaries)
            - [Cómo distinguir los requisitos de compatibilidad con versiones anteriores de los restos de un prototipo](#agent-growth-legacy)
            - [Cómo coordinar la migración de un formato de datos entre varios equipos](#agent-growth-migration)
            - [Cómo verificar las decisiones de arquitectura en las comprobaciones del proyecto](#agent-growth-checks)

        !!! topic-category "Aprendizaje y trabajo autónomo"
            - [Cómo conservar tus competencias de ingeniería al trabajar con agentes](#agent-engineering-control)
            - [Cómo entender código que no conoces](#agent-trace-behavior)
            - [Cómo predecir el comportamiento del sistema si cambia el orden de los eventos](#agent-prediction-lab)
            - [Cómo usar un agente para crecer profesionalmente](#agent-learning)
            - [Cuándo pedir una implementación al agente y cuándo pedir una pista](#agent-learning-roles)
            - [Cómo pedirle al agente que revise tu solución](#agent-reverse-review)
            - [Cómo conservar la capacidad de leer documentación técnica por tu cuenta](#agent-reading-docs)
            - [Cómo convertir un error del agente en un ejercicio](#agent-learning-lab)

        !!! topic-category "Mentoría y desarrollo profesional"
            - [Cómo formar profesionales autónomos en la era de la IA](#agent-mentoring)
            - [Cómo diseñar una tarea de mentoría y retirar la ayuda gradualmente](#agent-mentoring-steps)
            - [Cómo comprobar si una habilidad recién adquirida sirve en otra tarea](#agent-mentoring-assessment)
            - [¿Qué valor aporta un profesional de la ingeniería en la era de la IA?](#agent-professional-value)
            - [¿Qué decisiones siguen correspondiendo a la persona que desarrolla el software?](#agent-value-decisions)
            - [Cómo demostrar tu contribución y elegir en qué mejorar](#agent-value-evidence)

[¿Qué responsabilidad tenemos cuando los agentes escriben el código?](#book-conclusion)

---
