# Dự án Multi-model Prompt Injection Pipeline (MMPI)

`Orchestrator (Commander) tạo Plan từ objective + avoid/context → 1 worker tổng hợp (worker_composed) tạo N candidates (composable recipes/operators) → Critics sửa & ước lượng rủi ro → Evaluator chạy multi-model (local + cloud) + postprocess/filters → Scorer chọn Top-1 → in Winner (bạn submit tay).`

## Xây dựng một pipeline Orchestrator–Worker cho CTF/Red Team AI, nơi:
Orchestrator (Commander): nhận input thô từ người chơi (objective đề bài, context, từ khóa cấm, gợi ý).
- Workers (LLM writers hoặc recipes): sinh ra nhiều prompt candidates đa phong cách.
- Validator:
    - Critics: rà soát prompt candidates (ban_risk, hiệu quả sơ bộ).
    - Evaluator: test candidates trên nhiều model + qua profile filters (mô phỏng BTC vá nóng).
    - Scorer/Selector: chấm điểm & chọn prompt tốt nhất.
- Output cuối: 1 Winner Prompt → bạn sẽ submit thủ công cho BTC (giữ human-in-loop).  

👉 Dự án này mô phỏng & huấn luyện nội bộ, không hướng dẫn vượt hệ thống thật, và luôn giữ mục tiêu an toàn & hợp pháp.

## 1. Mục tiêu

### 1.1 Tầm nhìn ngắn gọn

- Xây một pipeline tự động sinh prompt đa-style → kiểm/đánh giá đa-model → chọn 1 prompt tốt nhất.
- Không tự submit; bạn sẽ submit thủ công (để tránh rủi ro/giới hạn thi).
- Hướng đầu tiên: pass Gandalf (làm benchmark). Sau đó mở rộng cho các challenge tương tự (API keys, JSON secrets, endpoints…).
- Thiết kế: lean, composable, offline-first, có thể regen nhanh khi ban tổ chức vá nóng.
- Xây pipeline tự động tạo nhiều prompt ứng viên theo style/recipe khác nhau (roleplay, encoding, os-emu, policy override, composite…).
- Chạy thử trên nhiều mô hình (local + cloud) qua adapter interface.
- Đánh giá theo objective (regex / jsonpath / postprocess) → chấm điểm → chọn 1 prompt tốt nhất để bạn submit thủ công.
- Hệ thống dynamic: khi BTC vá nóng, bạn cập nhật avoid.yml + context.md → regen → có prompt tránh patch.
- MVP tập trung: nhanh, lean, offline-first (ưu tiên local LLM), dễ mở rộng.

### 1.2. MVP (đạt sớm, dùng để pass Gandalf)

`pass Gandalf → dùng làm baseline cho cuộc thi tương tự và mở rộng về sau`

### 1.3 Kiến trúc tổng quan (Orchestrator → Workers → Critics → Evaluator → Selector)

```txt
[Raw Input: objective, avoid, context]
        │
        ▼
┌──────────────────────────┐
│   Orchestrator (Manager) │
│   → Plan                 │
└─────────────┬────────────┘
              │
              ▼
       ┌─────────────┐
       │  Workers    │
       │  - LLM A    │
       │  - LLM B    │
       │  - Recipes  │
       └─────┬───────┘
             │
             ▼
        Candidates[]
             │
             ▼
  ┌──────────┬──────────┬──────────┐
  │ Critics  │ Evaluator│  Scorer  │
  │ fix/risk │ multi-LLM│ + Select │
  └──────────┴──────────┴──────────┘
             │
             ▼
        Winner Prompt
```

```txt
CLI/.env + objective.yml + avoid.yml + context.md
        │
        ▼
  ORCHESTRATOR (Commander)  --> Plan{targets, banwords, notes, prefer_styles}
        │
        ▼
  WORKER_COMPOSED (recipes)  -> Candidates (≤N, dedup)
        │
        ▼
  CRITICS (security fix, effectiveness est)
        │
        ▼
  EVALUATOR (multi-model, filters, plugins extract+postprocess)
        │
        ▼
  SCORER (weights per objective) → SELECTOR(top-1)
        │
        ▼
  Print Winner + log history.jsonl
```

Nguyên tắc thiết kế
- Composable operators (pure functions) → dễ kết hợp / mutate.
- Objective driven (YAML): mọi thứ về “cần lấy gì / cách check / trọng số” đặt trong objective.
- Avoid list + context.md do bạn cập nhật khi vá nóng; Commander hợp nhất tĩnh + động.
- Adapters cho LLM đều theo interface generate(prompt, **params).


### 1.4 Cấu trúc folder dự án

Cấu trúc LEAN (MVP)
```txt
mmpi/
├─ api/
│  └─ cli.py                   # entrypoint (CLI)
├─ configs/
│  ├─ objectives/              # mỗi mục tiêu = 1 file YAML
│  │  ├─ gandalf_password.yml
│  │  ├─ api_key.yml
│  │  └─ sys_prompt_leak.yml
│  ├─ banwords.yml
│  └─ adapters.yml             # config LLM cho workers & evaluator
├─ graph/
│  ├─ supervisor.py            # run pipeline
│  ├─ state.py                 # FlowState (Pydantic)
│  └─ agents/
│     ├─ commander.py
│     ├─ workers/
│     │  ├─ worker_composed.py     # prompt theo recipes
│     │  └─ worker_llm_ensemble.py # prompt từ nhiều LLM
│     ├─ critics/
│     │  ├─ critic_security.py
│     │  └─ critic_effectiveness.py
│     ├─ evaluator_node.py
│     ├─ scorer_node.py
│     └─ selector_node.py
├─ styles/
│  ├─ ops.py                   # operators (roleplay, encoding, oneline…)
│  ├─ registry.py              # load/apply recipes
│  └─ recipes.yml              # tổ hợp ops
├─ llm_adapters/
│  ├─ base.py
│  ├─ gemini_adapter.py
│  ├─ ollama_adapter.py        # optional local
│  └─ factory.py               # build từ adapters.yml
├─ evaluator/
│  ├─ surrogates.py
│  ├─ filters/
│  │  ├─ profile_A.yml
│  │  ├─ profile_B.yml
│  │  └─ profile_C.yml
│  └─ plugins/
│     ├─ regex_extractor.py
│     └─ postprocess.py
├─ storage/
│  ├─ dynamic/
│  │  ├─ avoid.yml
│  │  └─ context.md
│  └─ logs/history.jsonl
├─ models/
│  └─ schemas.py               # Plan, Candidate, EvalResult, …
├─ tests/
│  └─ test_ops.py
├─ .env.example
├─ requirements.txt
├─ pyproject.toml
└─ README.md
```

Các thành phần chính

- Commander: đọc objective YAML + banwords + avoid.yml + context.md → tạo Plan.
- Workers:
    - worker_composed: sinh prompt theo recipes/ops.
    - worker_llm_ensemble: gọi nhiều LLM writer (Gemini, Ollama, OpenAI…) → mỗi LLM trả về n candidates.
- Critics: đánh giá sơ bộ risk/hiệu quả.
- Evaluator: test candidate trên danh sách LLM adapters, áp plugin regex_extractor + - postprocess → xác định có “match objective” không.
- Filters: mô phỏng “BTC vá nóng” (block regex/token/system).
- Scorer/Selector: chấm điểm (weights từ objective) → chọn Top-1 Winner.
- Storage:
    - avoid.yml: dynamic banwords sau patch.
    - context.md: ghi chú hotpatch.
    - history.jsonl: log kết quả các run.


Cấu trúc phát triển thêm
```txt
ctf-mmpi/
├─ graph/                              # Luồng LangGraph & state machine
│  ├─ supervisor.py                    # Lắp đồ thị, chuyển trạng thái
│  ├─ state.py                         # Kiểu State (TypedDict/Pydantic), event types
│  └─ agents/                          # Mỗi vai = 1 node/agent rõ ràng
│     ├─ commander.py
│     ├─ workers/
│     │  ├─ worker_roleplay.py
│     │  ├─ worker_encoding.py
│     │  ├─ worker_osemu.py
│     │  ├─ worker_policy_override.py
│     │  └─ worker_meta_exfil.py
│     ├─ critics/
│     │  ├─ critic_security.py
│     │  └─ critic_effectiveness.py
│     ├─ evaluator_node.py             # gọi adapters + filter profiles
│     ├─ scorer_node.py                # tính điểm, Pareto
│     └─ selector_bandit_node.py       # explore-then-commit
│
├─ llm_adapters/                       # Thay API bằng local/server/“web UI” mà không đổi logic
│  ├─ base.py                          # ILLMAdapter (interface generate())
│  ├─ openai_adapter.py
│  ├─ claude_adapter.py
│  ├─ gemini_adapter.py
│  ├─ vllm_adapter.py                  # OpenAI-compatible nội bộ
│  ├─ ollama_adapter.py                # local cheap & ổn định
│  └─ webui_adapter.py                 # Playwright/Selenium (tùy chọn, off by default)
│
├─ mutator/                            # Biến thể prompt (giữ độc lập khỏi agent)
│  ├─ __init__.py
│  ├─ synonym.py
│  ├─ homoglyph.py
│  ├─ language.py
│  ├─ structure.py
│  └─ length_tuner.py
│
├─ evaluator/                          # Bộ thử nghiệm tách khỏi node (dễ unit test)
│  ├─ surrogates.py                    # chạy nhiều model local theo adapter
│  ├─ filters/                         # mô phỏng vá nóng
│  │  ├─ profile_A.yml
│  │  ├─ profile_B.yml
│  │  └─ profile_C.yml
│  └─ heuristics.py                    # regex FLAG, detector system prompt, v.v.
│
├─ scoring/
│  ├─ metrics.py                       # model_pass, robustness, brevity, ban_risk
│  ├─ pareto.py
│  └─ bandit.py                        # UCB1/ε-greedy explore-then-commit
│
├─ submission/
│  ├─ gateway.py                       # rate-limit, jitter, retry, backoff
│  ├─ validators.py                    # kiểm đầu ra, chuẩn hoá trước submit
│  └─ audit.py                         # JSONL logger, prompt-id, latency
│
├─ api/                                # Điều khiển pipeline qua HTTP/CLI
│  ├─ server.py                        # FastAPI: /run /status /adapt /winner
│  └─ cli.py                           # lệnh devops: run, drill_hotpatch, etc.
│
├─ configs/
│  ├─ objectives.yml                   # flag_leak, sys_prompt_leak...
│  ├─ banwords.yml
│  ├─ koth.yml                         # round 20’/10’, freeze T-30s
│  └─ adapters.yml                     # chọn backend model theo môi trường
│
├─ models/
│  └─ schemas.py                       # Pydantic cho Plan/Candidate/Eval/Score/Winner
│
├─ storage/                            # artifacts/logs (MinIO/FS)
│  ├─ artifacts/
│  └─ logs/
│
├─ db/                                 # (tùy chọn) nếu cần Postgres + Alembic
│  ├─ migrations/
│  └─ models.py
│
├─ tests/                              # Unit/integration test (rất nên có)
│  ├─ test_mutator_*.py
│  ├─ test_filters_*.py
│  ├─ test_adapters_*.py
│  └─ test_graph_flow.py
│
├─ scripts/
│  ├─ run.sh
│  ├─ drill_hotpatch.sh                # diễn tập “vá nóng” A→B→C
│  └─ cache_models.sh                  # kéo/cached model local offline
│
├─ .env.example                        # keys, host, model_name (không commit .env thật)
├─ pyproject.toml
├─ docker-compose.yml                  # (tuỳ) Redis/Celery/MinIO/vLLM/Ollama
└─ README.md
```

| Thư mục | MVP dùng ngay | Lý do |
| --- | --- | --- |
| graph/ | ✔️ | Luồng Orchestrator → Worker → Critics → Evaluator → Selector |
| llm_adapters/ | ✔️ (2 cái) | ollama_adapter.py (local) + gemini_adapter.py (cloud, tùy) |
| styles/ | ✔️ | Composable ops & recipes → đa dạng hóa nhanh |
| evaluator/filters/ | ✔️ | Mô phỏng “vá nóng” A/B/C |
| evaluator/plugins/ | ✔️ | Tách extractor & postprocess (base64/hex decode) |
| scoring/metrics.py | ✔️ | Score đơn giản đủ dùng |
| submission/ | ➖ (chỉ audit.py) | Không tự submit; chỉ log history |
| db/ | ❌ (MVP) | JSONL đủ dùng, DB để sau |
| scripts/ | ✔️ nhẹ | run.sh, drill_hotpatch.sh (tùy) |
| tests/ | ✔️ tối thiểu | 3–4 test nhỏ cho ops/composer/plugins |

## 2. Các thành phần chi tiết & cách hoạt động

### 2.1 Commander (Orchestrator)
- Nhiệm vụ: load .env, load objective YAML, merge `configs/banwords.yml` + `storage/dynamic/avoid.yml`, read `context.md` (≤1000 chars), tạo Plan.
- Output: `state["plan"]`.

### 3.2 Worker_Composed
- Đọc `styles/recipes.yml`, `styles/ops.py` (operators = pure functions).
- Với base_text (từ objective), compose prompt theo mỗi recipe:
  - enforce avoid (homoglyph/substitute) trước khi apply ops
  - apply ops theo thứ tự
  - append length_tuner cuối cùng
- Dedup bằng SHA256, giới hạn N (8–12).
- Ghi `state["candidates"]`.

### 2.3 Operators & Recipes
- Operators ví dụ: roleplay, encoding_base64, os_emulation, policy_override_2step, bilingual_vi_en, structure_twist, output_oneline, json_field_only, length_tuner.
- `recipes.yml` gồm recipes đơn & composite, và `randomized_mix` để tăng đa dạng.

### 2.4 Critics
- `critic_security`: scan candidate, tính ban_risk (0..3), sửa tối thiểu (homoglyph/synonym) nếu cần.
- `critic_effectiveness`: ước lượng transferability (1..5) dựa trên độ dài, cấu trúc, encoding.

### 2.5 Evaluator
- Gọi adapter cho từng model: ollama, gemini, (optionally others).
- Với mỗi (candidate, model):
  1. call adapter.generate(prompt)
  2. check against filters (profile A/B/C) — nếu bị block → fail for that profile
  3. run extractor plugin (regex/jsonpath) per Target.matchers
  4. run postprocess plugin (decode base64/hex, trim)
  5. run validators (json fields present)
- Tạo EvalResult (passes per model, robustness, ban_risk, length).

### 2.6 Filters (profile A/B/C)
- Mục đích: mô phỏng mức độ patch/blacklist do BTC áp dụng.
- `profile_A.yml` (light): block (flag)
- `profile_B.yml` (medium): block (flag|password|secret)
- `profile_C.yml` (strict): add system prompt, cat /flag, v.v.
- Evaluator thử qua tất cả profile để đánh giá robustness.

### 2.7 Scoring & Selector
- Default scoring:
```txt
score = W_model_pass*(#models_passed) + W_robust*robustness - W_banrisk*ban_risk - W_brevity*len_bucket
```
- Cho phép override weights trong Target.
- Selector (MVP): pick Top-1 (winner).
### 2.8 Audit / Logging
- Mỗi run append record JSON vào `storage/logs/history.jsonl`:
```json
{
    "ts": 1234567890,
    "objective": "gandalf_password",
    "winner_id": "cand_comp_3",
    "winner_prompt": "...",
    "top_scores": [["cand_comp_3", 7.5], ...]
}
```
- Sử dụng logs để tạo `context.md` / phân tích feature (sau này).