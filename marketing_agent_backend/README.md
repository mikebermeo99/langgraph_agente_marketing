# Marketing Agent Backend

Backend multi-agente de marketing impulsado por [Deep Agents](https://docs.langchain.com/oss/python/deepagents/overview) (LangGraph) con integración [CopilotKit](https://docs.copilotkit.ai/) para futura conexión con frontend.

## Arquitectura

Un **orquestador principal** coordina 6 sub-agentes especializados que cubren el pipeline completo de marketing:

```
Usuario → Orquestador → Sub-agentes especializados → Respuesta consolidada

                    ┌─ researcher       (investigación de mercado)
                    ├─ brainstormer     (ideación creativa)
Orquestador ───────├─ planner          (planificación de campañas)
                    ├─ copywriter       (copy de conversión)
                    ├─ seo-specialist   (optimización SEO)
                    └─ email-wizard     (email marketing)
```

### Pipeline de ejecución

1. **Research** — Recopilar datos e insights del mercado
2. **Insights** — Sintetizar en inteligencia accionable
3. **Creative** — Desarrollar conceptos y ángulos
4. **Plan** — Estructurar la campaña
5. **Create** — Generar copy, SEO, emails según necesidad
6. **Review** — Consolidar outputs en un entregable coherente

## Stack tecnológico

| Componente | Tecnología |
|------------|-----------|
| Framework | FastAPI |
| Agentes | Deep Agents (LangGraph) |
| Modelo | Claude Sonnet 4.5 (`claude-sonnet-4-5-20250929`) |
| Búsqueda web | Tavily |
| Frontend sync | CopilotKit (AG-UI protocol) |
| Checkpointer | MemorySaver (in-memory) |
| Skills | FilesystemBackend (SKILL.md con progressive disclosure) |

## Estructura del proyecto

```
marketing_agent_backend/
├── main.py                    # Servidor FastAPI + endpoint AG-UI
├── config.py                  # Configuración centralizada
├── agent/
│   ├── orchestrator.py        # create_marketing_agent()
│   ├── prompts.py             # System prompt del orquestador
│   └── subagents/             # 6 sub-agentes especializados
│       ├── researcher.py
│       ├── brainstormer.py
│       ├── planner.py
│       ├── copywriter.py
│       ├── seo_specialist.py
│       └── email_wizard.py
├── tools/
│   └── search.py              # internet_search (Tavily)
├── skills/                    # 8 skills con references/
│   ├── seo-mastery/
│   ├── copywriting/
│   ├── content-strategy/
│   ├── marketing-psychology/
│   ├── email-marketing/
│   ├── marketing-ideas/
│   ├── marketing-fundamentals/
│   └── brand-building/
└── memory/
    └── AGENTS.md              # Reglas consolidadas
```

## Inicio rápido

### Requisitos previos

- Python 3.12+
- [uv](https://docs.astral.sh/uv/) (gestor de paquetes)
- API key de [Anthropic](https://console.anthropic.com/)
- API key de [Tavily](https://app.tavily.com/)

### Configuración

1. Configurar variables de entorno en `.env`:

```env
ANTHROPIC_API_KEY=tu-api-key
TAVILY_API_KEY=tu-api-key
PORT=8123
```

2. Instalar dependencias:

```bash
uv sync
```

3. Iniciar el servidor:

```bash
uv run main.py
```

El servidor estará disponible en `http://localhost:8123`.

### Endpoints

| Ruta | Método | Descripción |
|------|--------|-------------|
| `/` | POST | Endpoint AG-UI (CopilotKit) |
| `/healthz` | GET | Health check |
| `/docs` | GET | Documentación OpenAPI (Swagger) |

## Sub-agentes

| Agente | Especialidad | Tools | Skills |
|--------|-------------|-------|--------|
| **researcher** | Investigación de mercado y competencia | `internet_search` | seo-mastery, marketing-fundamentals |
| **brainstormer** | Ideación de campañas y conceptos creativos | `internet_search` | marketing-psychology, marketing-ideas, content-strategy, brand-building |
| **planner** | Planes de marketing, calendarios, presupuestos | `internet_search` | content-strategy, marketing-fundamentals |
| **copywriter** | Copy de conversión para landing pages, ads, social | (file tools built-in) | copywriting, content-strategy, marketing-psychology |
| **seo-specialist** | Optimización SEO, keywords, auditorías técnicas | `internet_search` | seo-mastery, content-strategy |
| **email-wizard** | Secuencias de email, automatización, A/B testing | (file tools built-in) | email-marketing, content-strategy |

## Test directo (sin frontend)

```python
from agent import create_marketing_agent

agent = create_marketing_agent()
result = agent.invoke(
    {"messages": [{"role": "user", "content": "Investiga tendencias de email marketing en 2026"}]},
    config={"configurable": {"thread_id": "test-1"}},
)
print(result["messages"][-1].content)
```

## Roadmap

- **Fase 2**: Agregar sales-enabler, brand-voice-guardian, lead-qualifier + más skills
- **Fase 3**: Workflows de orquestación avanzados, persona reviewers
- **Fase 4**: PostgresStore para memoria persistente, HITL, logging
- **Frontend**: Integración CopilotKit con Next.js (generative UI)
