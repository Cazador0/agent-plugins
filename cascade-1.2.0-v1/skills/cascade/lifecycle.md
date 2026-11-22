# Lifecycle-менеджер памяти hybrid-router

Дата: 2026-05-09. Цель: динамическая загрузка/выгрузка спецмоделей с принципом 0-галлюцинаций.

## I. Бюджет памяти a local workstation

```
Total RAM:          128 GB
- macOS + сист.:     15 GB  (резерв)
- Hub Qwen3.6-35B:   22 GB  (always-on)
- KV-cache hub:       5 GB  (до 32K контекста)
═══════════════════════════
Динамический пул:    86 GB  (для спецмоделей)
```

## II. Состояния модели

```
┌─────────────────────────────────────────────────────┐
│  UNLOADED → LOADING → READY → BUSY → IDLE → EVICTED │
│                          ↑                ↓         │
│                          └────────────────┘         │
│                          (idle timer reset on use)  │
└─────────────────────────────────────────────────────┘
```

- **UNLOADED** — модель только на диске, в RAM нет
- **LOADING** — идёт mmap из SSD в RAM (5-15 сек для 22-35 GB модели)
- **READY** — в RAM, простаивает, ждёт задачу
- **BUSY** — выполняет задачу
- **IDLE** — задача завершена, модель в RAM, idle timer работает
- **EVICTED** — выгружена либо по idle timer, либо по запросу другой модели (LRU)

## III. Параметры lifecycle

| Параметр | Значение | Обоснование |
|----------|---------|-------------|
| Idle timer (default) | **300 сек (5 мин)** | Большинство задач последовательные, после 5 мин шанс снова использовать модель низок |
| Idle timer (тяжёлые: 120b, 122B, Scout, MMed) | **0 сек (сразу)** | Слишком тяжёлые держать впустую — выгружаем сразу после задачи |
| Idle timer (Coder при IDE-сессии) | **1800 сек (30 мин)** | Активная code-сессия — не выгружать без необходимости |
| Load timeout | **30 сек** | Если за 30 сек не загрузилась — fallback на другую модель |
| Concurrent loads | **1** | На a local workstation единый bandwidth — параллельная загрузка не быстрее |
| Pre-load threshold | **3 одинаковых задач подряд** | Если 3 раза подряд просили vision — держим VL хотя бы 30 мин |

## IV. LRU-policy (когда нужно освободить RAM)

При запросе спецмодели:
1. Считаем нужное место: `model_size + 5 GB (KV-cache reserve)`
2. Считаем свободное: `total - hub - kv_hub - active_specials`
3. Если свободного **достаточно** → загружаем сразу
4. Если **не хватает**:
   - Берём список IDLE спецмоделей
   - Сортируем по `last_used_ts` (по возрастанию)
   - Выгружаем по очереди пока не освободится `model_size + 5 GB`
   - Загружаем нужную

**Правило защиты hub:** Qwen3.6-35B-A3B-4bit никогда не идёт в LRU. Исключение — запрос Qwen3.5-122B (95 GB) или одновременно несколько крупных моделей: hub временно выгружается с пометкой "needs_reload_after".

## V. Hot-load матрица для типов задач

```yaml
task_type: vision_ocr
  primary: Qwen3.6-VL-oQ4
  needed_ram: 22 GB
  combined_with_hub: 44 GB (ok)
  fallback_if_busy: gpt-oss-120b (если уже загружен) — vision слабее но работает
  idle_timer: 300s
  trigger_keywords:
    - "OCR", "распозн", "скан", "PDF", "снимок", "фото"
    - "извлеки текст", "что на изображении"
    - "медкарта", "рентген", "МРТ", "КТ"

task_type: code_review
  primary: Qwen3-Coder-Next-8bit
  needed_ram: 35 GB
  combined_with_hub: 57 GB (ok)
  fallback_if_busy: Qwen3.6-35B (хуже но работает)
  idle_timer: 1800s (active IDE session)
  trigger_keywords:
    - "code review", "refactor", "рефактор", "проверь код"
    - расширения файлов: .ts/.py/.go/.rs/.java/.cpp
    - "исправь баг", "напиши тест"

task_type: rag_compliance
  primary: Granite-4.1-30B-4bit
  needed_ram: 22 GB
  combined_with_hub: 44 GB (ok)
  fallback_if_busy: hub Qwen3.6-35B (без IP-indemnity, отметить в audit)
  idle_timer: 300s
  trigger_keywords:
    - "compliance", "соответствие нормам", "152-ФЗ"
    - "договор", "RAG по документам"
    - "регламент", "политика"

task_type: reasoning_lite
  primary: gpt-oss-20b-mxfp4
  needed_ram: 18 GB
  combined_with_hub: 40 GB (ok)
  fallback_if_busy: hub Qwen3.6-35B (с явным CoT-промптом)
  idle_timer: 300s
  trigger_keywords:
    - "reasoning", "рассуждение", "обоснуй"
    - "пошагово", "step-by-step"
    - "research", "исследование"

task_type: reasoning_heavy_private
  primary: gpt-oss-120b-mxfp4
  needed_ram: 70 GB
  combined_with_hub: 92 GB (требует выгрузки доп. спецмоделей)
  preconditions:
    - confidential_data: true
    - tier: ">= 3"
    - opus_disallowed: true (приватность критична)
  fallback: Opus 4.7 (если приватность не критична)
  idle_timer: 0s (сразу выгрузить после задачи)

task_type: legal_premium_private
  primary: Qwen3.5-122B-A10B-6bit
  needed_ram: 95 GB
  combined_with_hub: 117 GB (выгрузить hub временно)
  preconditions:
    - legal_tier: ">= 4"
    - skill: "legal-corporate-ma-spa OR partner-review"
    - opus_disallowed: true
  fallback: Opus 4.7
  idle_timer: 0s
  hub_action: "unload_temporarily, reload_after"

task_type: massive_archive
  primary: Llama-4-Scout-17B-16E
  needed_ram: 65 GB
  combined_with_hub: 87 GB (ok, на грани)
  trigger:
    - input_size: ">= 300 страниц"
    - context_required: ">= 500K токенов"
  idle_timer: 0s

task_type: medical_diagnosis_ru
  primary: MMed-Llama-70B-4bit
  needed_ram: 50 GB
  combined_with_hub: 72 GB (ok)
  preconditions:
    - skill: "medical-results-analyzer"
    - language: "ru"
  fallback: Opus 4.7 (всегда параллельно для верификации)
  idle_timer: 0s
```

## VI. Алгоритм принятия решения (псевдокод)

```python
def route_task(request):
    # 1. Hub классифицирует
    classification = hub.classify(request)
    # → {task_type, tier, privacy, urgency, ram_estimate}
    
    # 2. Определяем нужную модель
    model = router_table.lookup(classification)
    
    # 3. Проверяем триггеры обязательного Opus
    if must_escalate_opus(classification):
        return run_on_opus(request)
    
    # 4. Проверяем триггеры zero-Opus
    if must_stay_local(classification):
        # gpt-oss-120b как замена Opus для приватности
        if classification.tier >= 3:
            model = "gpt-oss-120b"
    
    # 5. Менеджер памяти
    if not is_loaded(model):
        free_ram = check_free_ram()
        if free_ram < model.ram_required + 5_GB:
            evict_lru_until(model.ram_required + 5_GB)
        load_model(model)  # 5-15 сек
    
    # 6. Выполнение
    raw_result = model.execute(request)
    
    # 7. CoVe sanity-check в hub
    verified = hub.verify_cove(raw_result, request)
    
    # 8. Confidence-based decision
    if verified.confidence >= 0.85:
        result = verified.output
    elif verified.confidence >= 0.5:
        # Второй прогон на другой модели
        second = run_alternative_model(request)
        if agrees(verified, second):
            result = synthesize(verified, second)
        else:
            result = run_on_opus(request)  # эскалация при расхождении
    else:
        result = run_on_opus(request)  # confidence < 0.5
    
    # 9. Логирование
    audit_log(classification, model, verified, result)
    
    # 10. Запуск idle timer
    schedule_eviction(model, model.idle_timer)
    
    return result
```

## VII. Audit trail (формат лога)

`~/.claude/logs/router/YYYY-MM-DD.jsonl`:

```json
{
  "ts": "2026-05-09T15:32:01Z",
  "request_hash": "sha256:abc...",
  "task_type": "vision_ocr",
  "tier": 2,
  "privacy": "internal",
  "models_used": [
    {"name": "Qwen3.6-VL-oQ4", "phase": "primary", "ram_at_load": 49, "duration_ms": 3200, "confidence": 0.92},
    {"name": "Qwen3.6-35B-A3B-4bit", "phase": "verify_cove", "duration_ms": 800, "confidence": 0.94}
  ],
  "escalated_to_opus": false,
  "escalation_reason": null,
  "ram_peak_gb": 49,
  "ram_after_eviction_gb": 27,
  "total_duration_ms": 4200
}
```

## VIII. Smoke-test при первом запуске

Перед прод-использованием маршрутизатора пользователь запускает:
```bash
python3 scripts/smoke_test.py
```

Тест проверяет:
1. Hub Qwen3.6-35B-A3B-4bit грузится за <30 сек, отвечает на тестовый промпт
2. Каждая спецмодель грузится по очереди (VL → Granite → Coder → gpt-oss-20b → gpt-oss-120b)
3. Lifecycle: load → unload → reload без memory leak
4. Concurrent: hub + 1 спецмодель работают параллельно
5. LRU eviction: при заполнении RAM выгружается LRU-модель
6. Audit trail записывается корректно

## IX. Параметры hub для классификации

Hub Qwen3.6-35B классифицирует запрос в одну из категорий:

```yaml
classification_schema:
  task_type:
    enum: [vision_ocr, code_review, rag_compliance, reasoning_lite, 
           reasoning_heavy_private, legal_premium_private, massive_archive,
           medical_diagnosis_ru, general]
  tier:
    type: integer
    range: [1, 5]
  privacy:
    enum: [public, internal, confidential, privileged]
  urgency:
    enum: [real-time, batch]
  ram_estimate_gb:
    type: integer
  must_escalate_opus:
    type: boolean
    reasons: [tier_3_plus, sanctions, criminal, client_facing_doc, hard_check_fail, medical_diagnosis]
  must_stay_local:
    type: boolean
    reasons: [linkedin_agent, internal_seo_content, ocr_only]
```

## X. Реализация в Python (минимальный stub)

```python
# scripts/router.py
import time, json, hashlib
from pathlib import Path
from typing import Dict, Any
import mlx_lm  # MLX framework

LOG_DIR = Path.home() / ".claude" / "logs" / "router"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# Singleton hub-модель
_hub = None
_loaded_specials = {}  # name → (model, last_used_ts)

def get_hub():
    global _hub
    if _hub is None:
        _hub = mlx_lm.load("Qwen3.6-35B-A3B-4bit")
    return _hub

def load_special(name: str, ram_required_gb: int):
    free = get_free_ram_gb()
    if free < ram_required_gb + 5:
        evict_lru_until(ram_required_gb + 5)
    model = mlx_lm.load(name)
    _loaded_specials[name] = (model, time.time())
    return model

def evict_lru_until(needed_gb: int):
    while get_free_ram_gb() < needed_gb and _loaded_specials:
        oldest = min(_loaded_specials.items(), key=lambda x: x[1][1])
        del _loaded_specials[oldest[0]]
        # MLX автоматически освободит RAM при сборке мусора

def route(request: Dict) -> Dict:
    hub = get_hub()
    classification = hub.classify(request)
    
    if classification["must_escalate_opus"]:
        return {"action": "escalate_opus", "reason": classification["escalation_reason"]}
    
    model_name = pick_model(classification)
    if model_name not in _loaded_specials:
        load_special(model_name, classification["ram_estimate_gb"])
    
    raw = _loaded_specials[model_name][0].generate(request)
    verified = hub.verify_cove(raw, request)
    
    if verified["confidence"] >= 0.85:
        result = verified["output"]
    else:
        # Эскалация / второй прогон
        result = handle_low_confidence(request, verified)
    
    log_audit(classification, model_name, verified, result)
    return result
```

## XI. Что доделать (когда дойдут руки)

- [ ] Реальный `smoke_test.py` для проверки железа
- [ ] Wrapper для LM Studio API (если используется вместо raw MLX)
- [ ] Telegram/Slack уведомления при эскалации Opus (для аудита бюджета)
- [ ] Dashboard через Grafana для мониторинга usage
- [ ] A/B-тестирование: сравнение качества Qwen3.6-35B vs Opus на одинаковых задачах для калибровки confidence порогов

---

## XII. Hot-load матрица v1.1 — расширение под 9 функциональных типов

К базовым 8 task_type из §V добавляются 5 новых ролей. Все они обязательны при наличии триггеров. Идентификаторы стабильны для аудит-лога.

```yaml
task_type: structured_json
  primary: Nemotron-Cascade-2-30B-A3B-MLX
  type: TYPE_7_AGENTIC
  needed_ram: 35 GB
  combined_with_hub: 57 GB (ok)
  fallback_if_busy: hub Qwen3.6-35B + Pydantic-валидация (помечать в audit "structured_fallback")
  idle_timer: 300s
  trigger_keywords:
    - "JSON по схеме", "structured output", "function call", "tool call"
    - "graphify", "knowledge graph", "извлеки сущности"
    - "MCP-агент", "Gmail send", "Notion create", "Calendar event"
    - "ETL", "конвертация", "JSON Schema"
  invariants:
    - все JSON-выходы обязательны проходят Pydantic-валидацию
    - при schema_validation FAIL → 1 повторная попытка с явным prompt-fix → если снова FAIL → эскалация Opus

task_type: agent_fast
  primary: GLM-4.7-Flash-MLX-5.5bit
  type: TYPE_7_AGENTIC + TYPE_8_EDGE
  needed_ram: 22 GB
  combined_with_hub: 44 GB (ok)
  fallback_if_busy: Gemma-4-E4B (если задача очень короткая) или hub
  idle_timer: 180s (агрессивная выгрузка для real-time нагрузок)
  trigger_keywords:
    - "Yandex Metrika", "первичный отчёт", "real-time"
    - "чат-бот сайта", "ответь пользователю быстро"
    - "SEO мета", "title", "description"

task_type: edge_realtime
  primary: Gemma-4-E4B-it-bf16
  type: TYPE_8_EDGE
  needed_ram: 10 GB
  combined_with_hub: 32 GB (ok)
  fallback_if_busy: Qwen3.5-9B (22 GB)
  idle_timer: 600s (10 мин — лёгкая модель, не жалко RAM)
  trigger_keywords:
    - "автокомплит", "IDE completion"
    - "grammar", "опечатка", "правописание"
    - "классификация письма", "Slack triage"
    - длина запроса < 500 символов И tier == 1
  invariants:
    - НЕ использовать для legal/medical/finance — даже Tier 1 (риск галлюцинаций выше)

task_type: eu_legal_draft
  primary: Mistral-Medium-3.5-128B-4bit
  type: TYPE_9_DOMAIN
  needed_ram: 80 GB
  combined_with_hub: 102 GB (требует выгрузки спецмоделей)
  preconditions:
    - jurisdiction: ["FR", "DE", "IT", "ES", "BE", "CH", "NL", "AT", "LU"]
    - language: ["fr", "de", "it", "es"]
  fallback: Opus 4.7 (всегда финальная верификация)
  idle_timer: 0s (тяжёлая, выгружать сразу)
  trigger_keywords:
    - "GDPR", "DSGVO", "RGPD"
    - "EU договор", "Bundesgerichtshof", "BGH", "Cour de cassation"
    - "немецкое право", "французское право", "итальянское право"
  invariants:
    - финальный документ клиенту EU — ВСЕГДА Opus (R-3 в SKILL.md, эскалация Opus #3)
    - локально только черновик + reasoning

task_type: stem_science
  primary: Gemma-4-31B-it-bf16
  type: TYPE_9_DOMAIN
  needed_ram: 68 GB
  combined_with_hub: 90 GB (на грани, требует свободы пула)
  preconditions:
    - domain: ["physics", "chemistry", "biology_molecular", "math_advanced", "engineering"]
  fallback: gpt-oss-120b
  idle_timer: 0s
  trigger_keywords:
    - "научная статья", "PubMed paper", "arXiv"
    - "квантовая", "молекулярная биология", "термодинамика"
    - "доказательство теоремы", "численное моделирование"
  invariants:
    - формулы и численные данные обязательно проходят Schema-validation
    - сравнение результатов с источником (DOI / arXiv ID) обязательно
```

## XIII. Правила выбора квантизации (R-7, R-8 из SKILL.md)

**Иерархия предпочтений** при наличии нескольких вариантов одной модели:

```python
QUANTIZATION_PRIORITY = [
    "oQ4",        # Лучший баланс качества/размера — первый выбор
    "5.5bit",     # Аналог oQ4 у других вендоров
    "UD",         # Unsloth Dynamic — критичные слои в высокой точности
    "mxfp4",      # MLX-оптимизированный — для gpt-oss/GLM
    "mxfp8",      # MLX 8-bit — для GLM-4.5-Air
    "8bit",       # Fallback при подозрении на потерю качества
    "6bit",       # Промежуточный — для Qwen3.5-122B
    "4bit",       # Стандартный
    "bf16",       # ТОЛЬКО для fine-tuning или калибровки confidence
]

FORBIDDEN = [
    "nvfp4",                # NVIDIA FP4 — требует CUDA
    "safetensors_no_mlx",   # 3-5x медленнее
    "model_size > available_ram * 0.7",  # swap → деградация 100x
]
```

**Применение в `pick_model()`:**
```python
def pick_quantization(model_name: str, candidates: List[str]) -> str:
    """Возвращает имя квантизации с наивысшим приоритетом из доступных."""
    for q in QUANTIZATION_PRIORITY:
        for c in candidates:
            if q in c:
                return c
    raise NoSuitableQuantizationError(model_name)
```

## XIV. Формула расчёта tok/s (R-9 из SKILL.md)

```python
def estimate_tokens_per_second(model_size_gb: float, active_params_ratio: float = 1.0) -> float:
    """
    Оценка скорости генерации на a local workstation.
    
    bandwidth: 500 GB/s (a local workstation unified memory)
    active_params_ratio: для MoE = active/total (например, 3/35 = 0.086)
                        для dense = 1.0
    overhead: 0.27 (эмпирически для MLX, учитывает memory access patterns)
    """
    bandwidth = 500  # GB/s
    active_size = model_size_gb * active_params_ratio
    if active_size <= 0:
        raise ValueError("active_size must be > 0")
    theoretical = bandwidth / active_size
    practical = theoretical * 0.27
    return practical

# Примеры:
# Qwen3.6-35B-A3B-4bit: estimate(22, 3/35) = 500/(22*0.086) * 0.27 ≈ 71 tok/s (факт ~90)
# gpt-oss-120b-mxfp4:    estimate(70, 5/120) = 500/(70*0.0417) * 0.27 ≈ 46 tok/s (факт ~50)
# Qwen3-Coder-Next-8bit: estimate(35, 3/80) = 500/(35*0.0375) * 0.27 ≈ 103 tok/s (факт 28 — точная плотная dense часть выше!)
```

**Правило R-10 в коде:**
```python
def is_routable(model_name: str, model_size_gb: float, active_ratio: float) -> bool:
    """Если расчётный tok/s < 10 — модель не маршрутизируется без --force."""
    tps = estimate_tokens_per_second(model_size_gb, active_ratio)
    return tps >= 10.0
```

## XV. Реестр моделей на диске (R-5..R-13, 4 TB SSD)

**Конфигурация железа:** SSD 4 TB → диск не лимитирует. Все модели лежат в одной общей папке моделей. Маршрутизация определяется триггерами задачи и lifecycle-менеджером, а не местом хранения.

**Каталог состояния** (хранится в `disk_state.yaml`):

```yaml
disk_budget_gb: 4000        # a local workstation 4 TB SSD
reserve_for_data_gb: 3100   # рабочие файлы, datasets, кэши, обучение
budget_for_models_gb: 900   # с большим запасом

base_set:  # Правило R-11 — приоритет ротации в RAM, ~119 GB
  - name: Qwen3.6-35B-A3B-4bit
    size_gb: 22
    role: HUB_ALWAYS_ON
    type: TYPE_1
  - name: Qwen3.6-35B-A3B-VL-oQ4
    size_gb: 22
    role: HOT_LOAD
    type: TYPE_4
  - name: Granite-4.1-30B-4bit
    size_gb: 22
    role: HOT_LOAD
    type: TYPE_5
  - name: Qwen3-Coder-Next-8bit
    size_gb: 35
    role: HOT_LOAD
    type: TYPE_3
  - name: gpt-oss-20b-mxfp4
    size_gb: 18
    role: HOT_LOAD
    type: TYPE_2_LITE

extended_set:  # Правило R-12 — Tier 4–5 / forensic / long-context, ~330 GB
  - name: gpt-oss-120b-mxfp4
    size_gb: 70
    role: HOT_LOAD_HEAVY
    type: TYPE_2_FRONTIER
  - name: Qwen3.5-122B-A10B-6bit
    size_gb: 95
    role: HOT_LOAD_FLAGSHIP
    type: TYPE_2_PREMIUM
    note: "выгрузка хаба обязательна; топ-reasoning 128K ctx"
  - name: Llama-4-Scout-17B-16E-MLX
    size_gb: 65
    role: HOT_LOAD_HEAVY
    type: TYPE_6_LONGCTX
    note: "стандарт long-context: 17B + 10M ctx, 30 ток/с"
  - name: MiniMax-M2.5-JANG_3L
    size_gb: 100
    role: HOT_LOAD_FLAGSHIP
    type: TYPE_6_PREMIUM_LONGCTX
    note: |
      230B MoE + 1M+ ctx, 5–8 ток/с — premium для глубокого reasoning.
      Использовать когда 17B Llama-4-Scout не хватает по глубине reasoning,
      а Qwen3.5-122B (128K ctx) недостаточен по контексту.
    triggers:
      - input_tokens >= 500_000
      - quality_priority == "max"
      - latency_priority == "batch"

reference_set:  # Правило R-12-bis — fine-tuning эталоны, ~75 GB
  - name: Qwen3.6-35B-A3B-bf16
    size_gb: 75
    role: REFERENCE
    type: TYPE_1_REFERENCE
    note: "эталон для калибровки confidence-порогов, fine-tuning, A/B-тестов квантизации"
    triggers:
      - "task_type in [fine_tuning, calibration, ab_test_quality, research_reference]"
      - "explicit flag --use-bf16-reference"
    not_routed_in_production: true

on_demand:  # Правило R-13 — установка по подтверждённым триггерам
  - name: Nemotron-Cascade-2-30B-A3B-MLX
    size_gb: 35
    role: HOT_LOAD
    type: TYPE_7_AGENTIC
    install_when: "graphify/MCP-агенты в активной разработке"
    priority: HIGH
  - name: GLM-4.7-Flash-MLX-5.5bit
    size_gb: 22
    role: HOT_LOAD
    type: TYPE_7_AGENTIC + TYPE_8_EDGE
    install_when: "Yandex Metrika MCP / real-time чат-бот сайта"
    priority: MEDIUM
  - name: Gemma-4-E4B-it-bf16
    size_gb: 10
    role: HOT_LOAD
    type: TYPE_8_EDGE
    install_when: "IDE-автокомплит, grammar-check, классификация писем"
    priority: MEDIUM
  - name: MMed-Llama-3.1-70B-4bit
    size_gb: 50
    role: HOT_LOAD_HEAVY
    type: TYPE_9_MEDICAL
    install_when: "medical-results-analyzer в продакшне"
    priority: LOW
  - name: Mistral-Medium-3.5-128B-4bit
    size_gb: 80
    role: HOT_LOAD_HEAVY
    type: TYPE_9_EU
    install_when: "первый EU-юрисдикционный кейс"
    priority: LOW
  - name: Gemma-4-31B-it-bf16
    size_gb: 68
    role: HOT_LOAD_HEAVY
    type: TYPE_9_STEM
    install_when: "STEM-проекты появляются регулярно"
    priority: LOW
  - name: RadFM
    size_gb: 100
    role: ARCHIVE_HEAVY
    type: TYPE_9_RADIOLOGY
    install_when: "медицинский анализатор требует foundation-модель радиологии"
    note: "по решению пользователя НЕ использовать в текущей конфигурации"
    priority: OPT

to_delete:  # Правило R-5 — только устаревшее / физически непригодное
  - name: MiniMax-M2.7-MLX-120GB
    size_gb: 130
    reason: "Не запустится на 128 GB (нужен рабочая станция Ultra 256+ GB). Опционально оставить как архив на будущее железо."
    optional: true
  - name: Qwen3.5-35B-A3B-bf16
    size_gb: 75
    reason: "Устаревшая версия 3.5; актуальный эталон — 3.6-bf16"
```

**Скрипт чистки** (`scripts/disk_cleanup.sh` — TODO):
```bash
#!/usr/bin/env bash
# Удаляет ТОЛЬКО устаревшее. Premium-модели и эталоны не трогает.
set -euo pipefail
MODELS_DIR="${HOME}/.cache/lm-studio/models"  # или путь LM Studio / MLX
declare -a TO_DELETE=(
    "Qwen3.5-35B-A3B-bf16"        # устаревшая 3.5; есть 3.6-bf16
    # MiniMax-M2.7-MLX-120GB      # опционально — раскомментировать если рабочая станция Ultra не планируется
)
for m in "${TO_DELETE[@]}"; do
    if [[ -d "$MODELS_DIR/$m" ]]; then
        echo "Удалить $m? (~$(du -sh "$MODELS_DIR/$m" | cut -f1))"
        read -r ans
        [[ "$ans" == "y" ]] && rm -rf "$MODELS_DIR/$m"
    fi
done
# НЕ удаляем:
# - MiniMax-M2.5-JANG_3L (premium long-context 230B + 1M ctx)
# - Qwen3.6-35B-A3B-bf16 (эталон fine-tuning / калибровка)
```

## XVI. Pre-load policy (R-17)

**Правило:** автоматический pre-load (без явной задачи) применяется **только к base_set** (5 моделей). Тяжёлые модели (`HOT_LOAD_HEAVY`, `HOT_LOAD_FLAGSHIP`, `ARCHIVE_HEAVY`) грузятся всегда on-demand с явным триггером — даже если 3 раза подряд просили задачу этого типа.

**Обоснование:** случайная серия из 3-х Tier 5 partner-review подряд не должна занять 95 GB RAM на следующие 30 минут.

```python
def can_preload(model: str) -> bool:
    role = disk_state.get(model)["role"]
    return role in ["HUB_ALWAYS_ON", "HOT_LOAD"]
```
