# Proyecto: Word2Rhythm — Generador de ritmo/música a partir de patrones de texto

## Objetivo

Aplicación que transforma palabras/frases en sonido (percusión/MIDI) en base a:
- Patrones de letras y sílabas
- Sonoridad fonética (vocales abiertas/cerradas, consonantes oclusivas, etc.)
- Repetición de sílabas o palabras
- Ritmo y acentuación natural de las palabras

**Ejemplo guía**: la entrada "pa pa pa" debe generar 3 golpes de batería (ej. 3 golpes de kick/snare en pulsos regulares), reflejando la repetición silábica como pulso rítmico.

## Estado del proyecto

Fase de **prototipado / prueba de concepto**. El objetivo inmediato es validar si el mapeo fonética→ritmo suena musicalmente coherente antes de invertir en una arquitectura robusta.

## Decisiones técnicas ya tomadas

- **Lenguaje para el prototipo**: Python (elegido por rapidez de iteración y madurez del ecosistema MIDI/audio).
- **Generación MIDI**: `mido` — construcción de eventos MIDI (note_on/note_off) evento a evento, encaja con el mapeo sílaba→golpe.
- **Síntesis/reproducción de audio**: `pyfluidsynth` (bindings de FluidSynth) + un SoundFont (`.sf2`) de batería, para que el MIDI generado suene realmente por el altavoz, no solo se escriba en archivo.
- **Silabeo en español**: pendiente de elegir librería (candidatas: `pyphen`, reglas fonéticas propias). El silabeo en castellano difiere del inglés, hay que tratarlo con cuidado.
- **Alternativas descartadas por ahora**: `pretty_midi` y `music21` quedan como opción para fases posteriores si se necesita análisis musical de más alto nivel (teoría musical, piano rolls). `DryWetMidi` (.NET) queda como opción para una fase 2 de productización con arquitectura N-Capas, una vez validado el concepto.

## Flujo funcional propuesto

```
Texto de entrada
   → Tokenización (palabras)
   → Silabeo (división en sílabas)
   → Análisis fonético (sonoridad, tipo de consonante/vocal, acento, repetición)
   → Mapeo a eventos rítmicos (qué sílaba dispara qué instrumento/golpe, con qué duración)
   → Construcción de secuencia MIDI (mido)
   → Síntesis y reproducción (pyfluidsynth + SoundFont)
```

## Preferencias del desarrollador (aplicar en fases posteriores, no bloqueante en el prototipo)

- Arquitecto de software .NET, con fuerte enfoque en principios SOLID y arquitecturas limpias / N-Capas.
- En el prototipo Python no es prioritario aplicar capas estrictas, pero sí mantener una separación clara de responsabilidades (silabeo / análisis fonético / mapeo rítmico / generación MIDI / reproducción) para facilitar una futura migración a una arquitectura en capas (Domain / Application / Infrastructure) si el proyecto avanza a fase 2, posiblemente en .NET con `DryWetMidi`.

## Referencias / prior art (contexto de mercado)

- **TypeDrummer** (Kyle Stetz): mapea cada letra a una muestra de batería (26 en total), recorre las letras a 120bpm fijo. Enfoque letra-por-letra, sin noción de sílaba ni fonética real.
- **LangoRhythm**: generador de texto a música, concepto similar, menos documentado.
- **Pedagogía musical (Orff-Schulwerk)**: técnica clásica de usar palabras de 1-2 sílabas para enseñar ritmo, aplaudiendo el patrón silábico. Confirma la validez pedagógica de sílaba→pulso, aunque no está automatizado.
- Diferenciador de este proyecto: análisis fonético real (sonoridad, acento, repetición semántica) para inferir el mapeo instrumento/golpe, en vez de un mapeo letra→sonido arbitrario.

## Primeros pasos sugeridos en Claude Code

1. Crear entorno virtual e instalar dependencias: `pip install mido pyfluidsynth`
2. Conseguir/descargar un SoundFont `.sf2` con muestras de batería para pruebas locales.
3. Implementar un silabeador básico en español (empezar simple: reglas de vocales/consonantes, iterar después).
4. Implementar el mapeo más simple posible primero: cada sílaba repetida = 1 golpe de kick a tempo fijo (replicar el caso "pa pa pa" = 3 golpes).
5. Verificar reproducción de sonido real por el altavoz vía FluidSynth.
6. Iterar añadiendo variables fonéticas (sonoridad, acento) para diversificar el instrumento/velocity del golpe.
