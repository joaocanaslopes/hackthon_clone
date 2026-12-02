# EucaNutri Desktop Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** A Windows desktop app for RAIZ technicians to analyse a eucalyptus stand, record a diagnostic visit offline, classify a leaf photo and export a report of the likely nutrient deficiency and alternative causes.

**Architecture:** PySide6 (Qt Widgets) UI over a local SQLite store. A sync layer talks to Supabase over HTTPS (Auth, PostgREST, Storage, RPC) with the technician's session token: it downloads a snapshot of the read tables and uploads queued visits idempotently. Pure-Python modules (history summary, key engine, report) are unit-tested without Qt.

**Tech Stack:** Python 3.12, PySide6 (Widgets + QtWebEngine), httpx, keyring, pyproj, shapely, torch/torchvision (CPU), Pillow, reportlab; tests with pytest, pytest-qt, respx; packaging with PyInstaller.

**Spec:** `docs/superpowers/specs/2026-12-02-desktop-app-design.md`

## Global Constraints

- All code under `desktop_app/`; package `eucanutri_app`; tests under `desktop_app/tests/`. Run everything from `desktop_app/`.
- UI text in Portuguese (pt-PT, as in the database); code identifiers follow the database's Portuguese names.
- Never embed a service/secret key. Config holds only `supabase_url` and the **publishable** key, read from `%APPDATA%\EucaNutri\config.json` (`config.example.json` in the repo, real file never committed).
- Supabase project URL: `https://gcwxfaihhanxpltnigjl.supabase.co`. Data tables live in schema `eucanutri` (PostgREST header `Accept-Profile: eucanutri` / `Content-Profile: eucanutri`); context RPCs live in `public`.
- Geometries are EPSG:3763. Points written by the app: `fotos_visitas.geom` Point 3763, sent as EWKT `SRID=3763;POINT(x y)` (convert from WGS84 with pyproj). Polygons read: `parcelas_talhoes.geom` MultiPolygon 3763 (hex EWKB from PostgREST).
- Visit id format, same as QField: `visita_carencia_{<uuid4>}`. Photo id: `foto_visita_{<uuid4>}`. Generated on the laptop.
- Nutrients in scope for the diagnosis: N, P, K, B. Deficient classes: `Baixa`, `Muito baixa`. Class vocabulary: `Muito baixa`, `Baixa`, `Média`, `Alta`, `Muito alta`.
- Image model: EfficientNet-B0 (`torchvision.models.efficientnet_b0`, `classifier[1] = Linear(1280, 6)`), weights `models/pesos-treino/pesos-treino-1/efficientnet_eucalipto.pth`, classes in this exact order `['B', 'K', 'N', 'P', 'normal', 'não nutricional']`, input 224×224, ImageNet normalisation mean `[0.485, 0.456, 0.406]` std `[0.229, 0.224, 0.225]`. CPU only.
- The dichotomous key is **not computed** in v1: `ramo_chave`, `padrao_n/p/k/b`, `resultado_chave`, `fundamentacao_chave` upload as null; the report shows exactly `Resultado da chave: pendente (regras ainda não integradas)`.
- Every report ends with exactly: `Este relatório apresenta hipóteses para confirmação pelo técnico. Não constitui um diagnóstico.`
- When context is missing the app shows `dados insuficientes`, never a guessed value.
- Local data in `%LOCALAPPDATA%\EucaNutri\` (`eucanutri.db`, `fotos\`). Refresh token in Windows Credential Manager via `keyring`, service name `EucaNutri`.

## Review Focus

1. **Network drops mid-upload** (visit inserted, photo upload fails): the visit must stay `pendente`, nothing duplicated on retry. → test `test_upload_retry_after_photo_failure_is_idempotent` in Task 5.
2. **Expired or revoked session while offline, then online**: app must open offline with cached data and ask for login only when a network call returns 401, keeping pending visits. → test `test_401_marks_session_expired_and_keeps_queue` in Task 5.
3. **Stand with no analyses / no context / no photos**: cards and report say `sem dados` / `dados insuficientes` instead of crashing. → test `test_resumo_talhao_sem_analises` in Task 6 and `test_relatorio_sem_dados` in Task 9.
4. **Photo without GPS EXIF or in HEIC/PNG**: classification still runs; `geom` null; unsupported formats rejected with a message. → test `test_foto_sem_gps_tem_geom_nulo` in Task 11 and `test_classificar_png` in Task 7.
5. **App closed in the middle of a visit**: the draft is saved at every wizard step and reopens. → test `test_rascunho_guardado_em_cada_passo` in Task 11.

---

### Task 1: Project shell, theme and main window

**Files:**
- Create: `desktop_app/requirements.txt`, `desktop_app/requirements-dev.txt`, `desktop_app/pytest.ini`, `desktop_app/config.example.json`
- Create: `desktop_app/eucanutri_app/__init__.py`, `__main__.py`, `config.py`, `ui/__init__.py`, `ui/tema.qss`, `ui/tema.py`, `ui/janela_principal.py`
- Test: `desktop_app/tests/test_janela_principal.py`, `desktop_app/tests/test_config.py`

**Interfaces:**
- Produces: `Config(supabase_url: str, chave_publica: str)`; `carregar_config(caminho: Path | None = None) -> Config` (raises `ConfigEmFalta` if file missing); `pasta_dados() -> Path` (`%LOCALAPPDATA%\EucaNutri`, created if absent); `aplicar_tema(app: QApplication, escuro: bool = False) -> None`; `JanelaPrincipal(QMainWindow)` with `adicionar_ecra(nome: str, widget: QWidget) -> None`, `mostrar_ecra(nome: str) -> None`, `definir_estado(online: bool, pendentes: int) -> None`.

- [ ] **Step 1: Write failing tests**
  - `test_carregar_config_le_url_e_chave` (tmp json → fields match), `test_config_em_falta` (missing file → `ConfigEmFalta`).
  - `test_navegacao_tem_quatro_entradas(qtbot)`: after `adicionar_ecra` for `Talhões`, `Nova visita`, `Visitas`, `Sincronização`, the nav list has those 4 labels in that order; `mostrar_ecra("Visitas")` makes that widget current.
  - `test_estado_mostra_offline_e_pendentes(qtbot)`: `definir_estado(False, 2)` → status label text `Offline · 2 por enviar`.
- [ ] **Step 2: Run** `pytest tests/test_config.py tests/test_janela_principal.py -v` → FAIL (module not found).
- [ ] **Step 3: Implement.** `requirements.txt`: PySide6, httpx, keyring, pyproj, shapely, Pillow, reportlab, torch, torchvision (CPU index noted in README). Dev: pytest, pytest-qt, respx. `pytest.ini` sets `qt_api = pyside6` and env `QT_QPA_PLATFORM=offscreen`. Theme: light background `#F6F7F5`, cards white with 10px radius, accent green `#2E6B3F`, nav on the left; dark variant swaps backgrounds. `__main__.py` builds the app, applies theme, shows the window.
- [ ] **Step 4: Run tests** → PASS. Also `python -m eucanutri_app` opens an empty window.
- [ ] **Step 5: Commit** `feat(desktop): project shell, theme and main window`

### Task 2: Local store

**Files:**
- Create: `desktop_app/eucanutri_app/dados/__init__.py`, `dados/armazenamento.py`
- Test: `desktop_app/tests/test_armazenamento.py`

**Interfaces:**
- Produces `Armazenamento(caminho: Path)` with:
  - `substituir_tabela(tabela: str, linhas: list[dict], chave: str) -> None` (replaces the whole snapshot of that table atomically)
  - `linhas(tabela: str, **filtros) -> list[dict]` (equality filters on JSON fields)
  - `guardar_visita(visita: dict, estado: str) -> None` (estado ∈ `rascunho`, `pendente`, `enviada`; upsert by `id_visita_verif_carencia`, stores `atualizado_em`)
  - `visita(id_visita: str) -> dict | None`, `visitas(estado: str | None = None) -> list[dict]` (each dict has the visit fields plus `_estado`)
  - `guardar_foto(foto: dict, caminho_ficheiro: Path, estado: str) -> None`, `fotos_da_visita(id_visita: str) -> list[dict]` (with `_caminho`, `_estado`)
  - `marcar_foto(id_foto: str, estado: str) -> None`
  - `meta(chave: str) -> str | None`, `definir_meta(chave: str, valor: str) -> None`
- Schema (SQLite): `snapshot(tabela, chave, dados JSON, PRIMARY KEY(tabela, chave))`, `visitas(id TEXT PK, estado, dados JSON, atualizado_em)`, `fotos(id TEXT PK, id_visita, caminho, estado, dados JSON)`, `meta(chave PK, valor)`.

- [ ] **Step 1: Failing tests:** `test_substituir_tabela_remove_linhas_antigas`, `test_linhas_filtra_por_campo` (`linhas("analises_folhas", id_parcela="X")` returns only X), `test_visita_upsert_mantem_um_registo`, `test_visitas_por_estado`, `test_fotos_da_visita`, `test_meta`.
- [ ] **Step 2: Run** `pytest tests/test_armazenamento.py -v` → FAIL.
- [ ] **Step 3: Implement** with `sqlite3`, WAL mode, one transaction per `substituir_tabela`.
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(desktop): local SQLite store`

### Task 3: Supabase client and session

**Files:**
- Create: `desktop_app/eucanutri_app/sync/__init__.py`, `sync/cliente.py`, `sync/sessao.py`
- Test: `desktop_app/tests/test_cliente.py`, `desktop_app/tests/test_sessao.py`

**Interfaces:**
- Consumes: `Config` (Task 1).
- Produces:
  - `Sessao(access_token: str, refresh_token: str, user_id: str, nome: str, expira_em: int)`
  - `SessaoExpirada(Exception)`, `SemRede(Exception)`
  - `ClienteSupabase(config: Config, http: httpx.Client | None = None)` with `entrar(email: str, senha: str) -> Sessao`, `renovar(refresh_token: str) -> Sessao`, `selecionar(tabela: str, sessao: Sessao, esquema: str = "eucanutri", colunas: str = "*") -> list[dict]` (follows `Range` pagination in pages of 1000), `inserir_ou_atualizar(tabela: str, linhas: list[dict], sessao: Sessao, chave: str) -> None` (POST with `Prefer: resolution=merge-duplicates`, `on_conflict=<chave>`), `rpc(funcao: str, args: dict, sessao: Sessao, esquema: str = "public") -> list[dict] | None`, `enviar_ficheiro(bucket: str, caminho: str, dados: bytes, tipo: str, sessao: Sessao) -> None` (`x-upsert: true`), `baixar_ficheiro(bucket: str, caminho: str, sessao: Sessao) -> bytes`.
  - Errors: HTTP 401 → `SessaoExpirada`; `httpx.ConnectError`/timeout → `SemRede`. `nome` from `user_metadata.full_name`, fallback to email.
  - `GuardaSessao` with `guardar(sessao: Sessao) -> None`, `carregar() -> Sessao | None`, `apagar() -> None` (refresh token in `keyring` service `EucaNutri`; non-secret fields in `meta` of the store is not used here — keep all in keyring as JSON).

- [ ] **Step 1: Failing tests (respx):** `test_entrar_devolve_sessao_com_nome`, `test_selecionar_pagina_e_envia_accept_profile` (two pages of 1000 + 3 rows → 2003), `test_inserir_usa_merge_duplicates_e_content_profile`, `test_401_vira_sessao_expirada`, `test_erro_de_ligacao_vira_sem_rede`, `test_enviar_ficheiro_usa_upsert`; `test_guarda_sessao_ida_e_volta` (keyring with an in-memory backend fixture).
- [ ] **Step 2: Run** → FAIL.
- [ ] **Step 3: Implement** on `httpx` (timeout 20 s). Auth: `POST /auth/v1/token?grant_type=password|refresh_token` with `apikey` header. REST: `/rest/v1/<tabela>`. RPC: `/rest/v1/rpc/<funcao>`. Storage: `/storage/v1/object/<bucket>/<caminho>`.
- [ ] **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(desktop): Supabase client and session storage`

### Task 4: Download snapshot

**Files:**
- Create: `desktop_app/eucanutri_app/sync/descarregar.py`
- Test: `desktop_app/tests/test_descarregar.py`

**Interfaces:**
- Consumes: `ClienteSupabase`, `Sessao` (Task 3); `Armazenamento` (Task 2).
- Produces: `TABELAS_LEITURA: dict[str, str]` = `{"parcelas_talhoes": "id_parcela", "analises_folhas": "id_amostra_folha", "analises_solo": "id_amostra_solo", "diagnose_visual": "id_diagnose", "referencia_classes": "id_referencia", "sintomas_nutrientes": "id_sintoma", "fotografias": "id_foto", "visitas_verif_carencia": "id_visita_verif_carencia"}`; `descarregar_tudo(cliente, sessao, armazenamento, ao_progresso: Callable[[str], None] | None = None) -> dict[str, int]` (rows per table; sets meta `ultima_atualizacao` ISO timestamp). Remote visits go to snapshot table `visitas_verif_carencia` (read-only list); they never overwrite local drafts.
- Context cache: `atualizar_contexto(cliente, sessao, armazenamento, id_parcela: str, data: date) -> list[dict]` calls `contexto_parcela(id_parcela, data_observacao)` and stores it in snapshot table `contexto` with key `<id_parcela>|<data>`; `contexto_em_cache(armazenamento, id_parcela) -> list[dict] | None` returns the most recent one.

- [ ] **Step 1: Failing tests** with a fake client: `test_descarregar_tudo_preenche_todas_as_tabelas`, `test_descarregar_nao_apaga_rascunhos_locais`, `test_falha_numa_tabela_nao_corrompe_snapshot_anterior` (exception mid-way → previous rows intact), `test_contexto_fica_em_cache`.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(desktop): download snapshot and context cache`

### Task 5: Upload queue

**Files:**
- Create: `desktop_app/eucanutri_app/sync/enviar.py`
- Test: `desktop_app/tests/test_enviar.py`

**Interfaces:**
- Consumes: Tasks 2–4.
- Produces: `ResultadoEnvio(enviadas: int, falhadas: list[tuple[str, str]], sessao_expirada: bool)`; `enviar_pendentes(cliente, sessao, armazenamento) -> ResultadoEnvio`.
- Order per visit: (1) upsert visit row (all columns of `visitas_verif_carencia` present in the local dict, local-only keys starting with `_` removed) → (2) for each photo not `enviada`: upload file to `fotos` at `visitas/<user_id>/<id_foto><ext>`, then upsert `fotos_visitas` row with `photo_path` set to that path, mark photo `enviada` → (3) `rpc("ce_guardar_contexto_visita", {"p_visita": id})` → (4) mark visit `enviada`. Any failure stops that visit, leaves it `pendente`, continues with the next. `SessaoExpirada` stops everything and sets `sessao_expirada=True`.

- [ ] **Step 1: Failing tests:** `test_envia_visita_fotos_e_contexto_por_ordem`, `test_upload_retry_after_photo_failure_is_idempotent` (photo upload raises once → visit stays `pendente`; second run sends visit again via upsert, sends only the failed photo, ends `enviada`), `test_401_marks_session_expired_and_keeps_queue`, `test_campos_locais_nao_sao_enviados` (no key starting with `_` in the payload), `test_rascunhos_nao_sao_enviados`.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(desktop): idempotent upload of visits and photos`

### Task 6: Stand summary

**Files:**
- Create: `desktop_app/eucanutri_app/dominio/__init__.py`, `dominio/talhao.py`
- Test: `desktop_app/tests/test_talhao.py`

**Interfaces:**
- Consumes: `Armazenamento` (Task 2), `contexto_em_cache` (Task 4).
- Produces:
  - `NUTRIENTES_FOLHA = {"N": ("n_pct", "n_classe", "%"), "P": ("p_pct", "p_classe", "%"), "K": ("k_pct", "k_classe", "%"), "B": ("b_mg_kg", "b_classe", "mg/kg")}`; `NUTRIENTES_SOLO = {"pH": ("ph_h2o", "ph_h2o_classe", ""), "P": ("p_mg_kg", "p_classe", "mg/kg"), "K": ("k_cmolc_kg", "k_classe", "cmolc/kg"), "B": ("b_mg_kg", "b_classe", "mg/kg")}`
  - `Medicao(nutriente: str, valor: float | None, classe: str | None, unidade: str, data: date | None)`
  - `ResumoTalhao(parcela: dict, folha: list[Medicao], solo: list[Medicao], historico_folha: dict[str, list[Medicao]], carencias_folha: list[str], diagnoses: list[dict], fotos: list[dict], contexto: list[dict] | None, visitas: list[dict])`
  - `resumo_talhao(armazenamento, id_parcela: str) -> ResumoTalhao`: latest sample by `dt_recolha` / `dt_colheita` (nulls last); `carencias_folha` = nutrients of N, P, K, B whose latest class is `Baixa` or `Muito baixa`; `historico_folha` ordered by date; `visitas` = remote + local for the stand.
  - `procurar_talhoes(armazenamento, texto: str) -> list[dict]` (matches `dcr_ext_14`, `cod_talhao`, `regiao`, case/accent-insensitive)
  - `talhao_mais_proximo(armazenamento, lat: float, lon: float) -> dict | None` (point-in-polygon in 3763 via shapely/pyproj; else nearest centroid)

- [ ] **Step 1: Failing tests:** `test_resumo_usa_amostra_mais_recente`, `test_carencias_folha_baixa_e_muito_baixa`, `test_resumo_talhao_sem_analises` (empty lists, `contexto is None`, no exception), `test_procurar_ignora_acentos` (`"agua"` finds `AGUA DE PRATA`), `test_talhao_mais_proximo_dentro_do_poligono`.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement** (parse hex EWKB with `shapely.wkb.loads(bytes.fromhex(...))`). **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(desktop): stand summary and search`

### Task 7: Image classifier

**Files:**
- Create: `desktop_app/eucanutri_app/classificador/__init__.py`, `classificador/modelo.py`
- Test: `desktop_app/tests/test_classificador.py`

**Interfaces:**
- Produces: `CLASSES = ['B', 'K', 'N', 'P', 'normal', 'não nutricional']`; `Classificador(caminho_pesos: Path)` (lazy load on first use, `torch.set_num_threads(4)`); `classificar(caminho_imagem: Path) -> dict[str, float]` (softmax, sums to 1, keys = `CLASSES`); `FormatoNaoSuportado(Exception)` for files Pillow cannot open.
- Weights path resolved by `caminho_pesos_padrao() -> Path`: next to the executable in `modelos/efficientnet_eucalipto.pth` when frozen, else the repo path in Global Constraints.

- [ ] **Step 1: Failing tests:** `test_probabilidades_somam_um_e_tem_seis_classes` (real weights, a generated 300×200 RGB image), `test_classificar_png` (RGBA PNG → converted to RGB, works), `test_ficheiro_invalido_da_formato_nao_suportado`. Mark the module `@pytest.mark.modelo` (skipped if torch missing).
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement** with `torchvision.models.efficientnet_b0(weights=None)`, replace `classifier[1]` with `Linear(1280, 6)`, `load_state_dict(torch.load(..., map_location="cpu", weights_only=True))`, `eval()`, transforms from Global Constraints. **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(desktop): offline EfficientNet leaf classifier`

### Task 8: Key engine interface

**Files:**
- Create: `desktop_app/eucanutri_app/chave/__init__.py`, `chave/motor.py`, `chave/campos.py`
- Test: `desktop_app/tests/test_chave.py`

**Interfaces:**
- Produces:
  - `ResultadoChave(disponivel: bool, ramo: str | None, padroes: dict[str, str | None], resultado: str | None, fundamentacao: str | None, versao: str | None)`
  - `MotorChave` (Protocol) with `avaliar(visita: dict) -> ResultadoChave`
  - `MotorIndisponivel` → always `disponivel=False`, all others None, `padroes={"N": None, "P": None, "K": None, "B": None}`
  - `motor_atual() -> MotorChave` (returns `MotorIndisponivel()`; single place to swap in the real rules)
  - `campos.py`: `SECOES: list[Secao]` where `Secao(titulo: str, campos: list[Campo])` and `Campo(coluna: str, rotulo: str, tipo: str, opcoes: list[str] | None)`, `tipo ∈ {"sim_nao", "escolha", "texto", "data"}`. Sections and columns: **Contexto e despiste** (`evid_seca`, `evid_encharcamento`, `evid_geada`, `evid_herbicida`, `evid_pragas`, `praga_suspeita`, `evid_doencas`, `doenca_suspeita`, `evid_danos_mecanicos`, `evid_problema_radicular`, `evid_outro_factor`, `outro_factor_desc`, `descricao_factores`, `fertilizacao_recente`, `dt_ultima_fertilizacao`, `fertilizacao_descricao`, `herbicida_recente`, `dt_ultima_herbicida`, `contexto_obervacoes`); **Sintomas** (`sintomas_visiveis`, `abrangencia`, `inicio_conhecido`, `fonte_inicio`, `inicio_tecidos`, `distrib_actual`, `clorose_uniform`, `manchas_roxas`, `arroxeamento_geral`, `pontuacoes_vermelhas`, `alteracao_marginal`, `cor_marginal`, `padrao_v_invertido`, `necrose_margem`, `necrose_ponta`, `necrose_internerval`, `necrose_outro`, `necrose_outro_descricao`, `deformacao_jovens`, `nervuras_salientes`, `folhas_espessas`, `folhas_menores`, `morte_gomo_apical`, `perda_dominancia`, `rebentacao_excessiva`, `entrenos_curtos`, `queda_precoce`, `referencia_comparacao`, `observacoes`); **Conclusão do técnico** (`hipotese_tecnico`, `conclusao_tecnica`, `acao_seguinte`). `sim_nao` options `["Sim", "Não"]`; `inicio_tecidos` options `["Velhos", "Jovens", "Todos"]`; `abrangencia` options `["Generalizada", "Localizada"]`. A module comment states these lists must be aligned with the QField form when found.

- [ ] **Step 1: Failing tests:** `test_motor_atual_indisponivel`, `test_todas_as_colunas_existem_na_tabela` (every `Campo.coluna` is in a `COLUNAS_VISITA` tuple copied from the database column list in the spec §8), `test_colunas_da_chave_nao_estao_no_formulario` (`ramo_chave`, `padrao_*`, `resultado_chave`, `fundamentacao_chave` not in any section).
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(desktop): key engine interface and visit form fields`

### Task 9: Report

**Files:**
- Create: `desktop_app/eucanutri_app/relatorio/__init__.py`, `relatorio/montar.py`, `relatorio/pdf.py`
- Test: `desktop_app/tests/test_relatorio.py`

**Interfaces:**
- Consumes: `ResumoTalhao` (Task 6), `ResultadoChave` (Task 8), classifier output `dict[str, float]` (Task 7).
- Produces:
  - `Evidencia(nutriente: str, a_favor: list[str], contra: list[str])`
  - `Relatorio(titulo: str, talhao: dict, data_visita: date, tecnico: str, chave: ResultadoChave, imagem: dict[str, float] | None, laboratorio: ResumoTalhao, contexto: list[dict] | None, contexto_origem: str, causas_alternativas: list[str], evidencias: list[Evidencia], hipotese_tecnico: str | None, aviso_final: str)`
  - `montar_relatorio(visita: dict, resumo: ResumoTalhao, chave: ResultadoChave, imagem: dict[str, float] | None, contexto_origem: str) -> Relatorio`
  - `exportar_pdf(relatorio: Relatorio, destino: Path) -> Path`
- Rules for `evidencias` (N, P, K, B, in this order): **a favor** — latest foliar class `Baixa`/`Muito baixa` (`"Análise foliar <data>: <classe>"`), image probability of that class ≥ 0.40 and the highest (`"Imagem: <p>% <classe>"`), key pattern `Compatível` when available; **contra** — latest foliar class `Média`/`Alta`/`Muito alta`, image top class `normal` or `não nutricional`. `causas_alternativas`: one line per `evid_*` = `Sim` (label from `campos.py`) plus each context row whose `estado` is not `dados_insuficientes`/`ausente`. Context rows with `dados_insuficientes` are listed as such. `contexto_origem` ∈ `"em cache"`, `"recalculado no envio"`. Key text when unavailable and `aviso_final` exactly as in Global Constraints.

- [ ] **Step 1: Failing tests:** `test_evidencia_a_favor_de_p_com_analise_e_imagem`, `test_evidencia_contra_quando_imagem_normal`, `test_causas_alternativas_vem_dos_evid_sim`, `test_chave_pendente_tem_texto_fixo`, `test_relatorio_sem_dados` (no analyses, no image, no context → builds; PDF exports), `test_pdf_contem_aviso_final` (extract text with pypdf in test deps).
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement** PDF with reportlab Platypus, A4, sections in the order of the `Relatorio` fields, nutrient table coloured by class. **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(desktop): diagnostic report and PDF export`

### Task 10: Login and stands screen

**Files:**
- Create: `desktop_app/eucanutri_app/ui/login.py`, `ui/ecra_talhoes.py`, `ui/cartoes.py`, `ui/mapa.py`, `ui/mapa.html` (Leaflet 1.9.4 from the bundled copy `ui/leaflet/`)
- Modify: `desktop_app/eucanutri_app/__main__.py` (login flow, wiring)
- Test: `desktop_app/tests/test_ecra_talhoes.py`, `desktop_app/tests/test_mapa.py`

**Interfaces:**
- Consumes: Tasks 1–6.
- Produces: `DialogoLogin(QDialog)` emitting `sessao_obtida(Sessao)`; `EcraTalhoes(armazenamento, ao_nova_visita: Callable[[str], None])` with `selecionar(id_parcela: str) -> None`; `geojson_talhao(parcela: dict, fotos: list[dict]) -> dict` (WGS84 FeatureCollection); `MapaTalhao(QWebEngineView)` with `mostrar(geojson: dict, online: bool) -> None`.
- Startup: cached session → open offline directly; none → `DialogoLogin`; first successful login triggers `descarregar_tudo` with a progress dialog.

- [ ] **Step 1: Failing tests:** `test_lista_filtra_ao_escrever(qtbot)`, `test_cartao_folha_mostra_sem_dados(qtbot)`, `test_botao_nova_visita_chama_callback(qtbot)`, `test_geojson_em_wgs84` (coordinates within Portugal bounds lon −9.6…−6.1, lat 36.9…42.2).
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement** cards: Folha (latest N, P, K, B with class chips), Solo (pH, P, K, B), Contexto (CE01–CE04 states), Diagnoses visuais, Fotos (thumbnails when the file exists, else `foto não disponível`), Visitas. **Step 4: Run** → PASS; manual: login, list, select a stand, map shows the polygon.
- [ ] **Step 5: Commit** `feat(desktop): login and stands screen`

### Task 11: New visit wizard

**Files:**
- Create: `desktop_app/eucanutri_app/ui/ecra_visita.py`, `desktop_app/eucanutri_app/dominio/fotos.py`
- Test: `desktop_app/tests/test_ecra_visita.py`, `desktop_app/tests/test_fotos.py`

**Interfaces:**
- Consumes: Tasks 2, 6, 7, 8.
- Produces: `nova_visita(id_parcela: str, parcela: dict, tecnico: str) -> dict` (id format from Global Constraints, `dt_visita` now, `clone`/`idade` from the stand, `responsavel_registo` = tecnico, `chave_versao` None); `EcraVisita(armazenamento, classificador, motor: MotorChave)` with `abrir(id_visita: str) -> None`, signal `concluida(str)`; `importar_foto(ficheiro: Path, id_visita: str, pasta_fotos: Path) -> tuple[dict, Path]` (copies into `pasta_fotos`, reads EXIF GPS/altitude/direction/timestamp, builds the `fotos_visitas` row with `geom` EWKT 3763 or None, `latitude`/`longitude` as strings).
- Steps: 1 Identificação · 2 Contexto e despiste · 3 Sintomas (with `sintomas_nutrientes` help text per nutrient in a side panel) · 4 Fotos e classificação (classify each photo in a worker thread; show probabilities as bars) · 5 Resultado (key result, technician fields, buttons `Guardar rascunho` / `Concluir`). Each step change saves via `guardar_visita(..., "rascunho")`; `Concluir` saves as `pendente` and emits `concluida`.

- [ ] **Step 1: Failing tests:** `test_nova_visita_id_no_formato_qfield`, `test_foto_com_gps_tem_geom_3763`, `test_foto_sem_gps_tem_geom_nulo`, `test_rascunho_guardado_em_cada_passo(qtbot)`, `test_concluir_marca_pendente(qtbot)` (fake classifier returning fixed probabilities).
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS.
- [ ] **Step 5: Commit** `feat(desktop): new visit wizard with photos and classification`

### Task 12: Visits/report screen and sync screen

**Files:**
- Create: `desktop_app/eucanutri_app/ui/ecra_visitas.py`, `ui/ecra_sincronizacao.py`, `ui/vista_relatorio.py`
- Modify: `desktop_app/eucanutri_app/__main__.py` (wire screens, periodic connectivity check every 60 s updating `definir_estado`)
- Test: `desktop_app/tests/test_ecra_visitas.py`, `desktop_app/tests/test_ecra_sincronizacao.py`

**Interfaces:**
- Consumes: Tasks 4, 5, 9, 11.
- Produces: `EcraVisitas(armazenamento, ...)` listing local visits (with `_estado` chip) and remote QField visits (read-only, label `QField`); opening one shows `VistaRelatorio` (renders `Relatorio` as rich text) with `Exportar PDF` and, for own visits not `enviada`, `Editar`. `EcraSincronizacao` shows last refresh, pending count, errors from `ResultadoEnvio.falhadas`, button `Sincronizar agora` (runs `enviar_pendentes` then `descarregar_tudo` in a worker thread); on `sessao_expirada` opens `DialogoLogin` and keeps the queue.

- [ ] **Step 1: Failing tests:** `test_visitas_qfield_sao_so_leitura(qtbot)`, `test_exportar_pdf_cria_ficheiro(qtbot, tmp_path)`, `test_sincronizar_mostra_falhas(qtbot)` (fake functions), `test_sessao_expirada_abre_login(qtbot)`.
- [ ] **Step 2: Run** → FAIL. **Step 3: Implement.** **Step 4: Run** → PASS; manual end-to-end: offline visit → reconnect → sync → visit appears in Supabase.
- [ ] **Step 5: Commit** `feat(desktop): visits, report view and sync screen`

### Task 13: Database permissions migration, packaging and docs

**Files:**
- Create: `supabase/migrations/18_desktop_app_access.sql`
- Create: `desktop_app/eucanutri.spec` (PyInstaller), `desktop_app/README.md`
- Test: manual checklist in README

**Interfaces:**
- Migration (written, **not applied** without team approval): add `created_by uuid default auth.uid()` to `eucanutri.visitas_verif_carencia` and `eucanutri.fotos_visitas`; grant `usage` on schema `eucanutri` and SELECT on the §8 tables to `authenticated`; INSERT on both visit tables `with check (created_by = auth.uid())`; UPDATE `using (created_by = auth.uid())`; Storage policies on bucket `fotos` for INSERT/UPDATE/SELECT where `(storage.foldername(name))[1] = 'visitas' and (storage.foldername(name))[2] = auth.uid()::text`; EXECUTE on `public.contexto_parcela(varchar, date)` and `public.ce_guardar_contexto_visita(varchar)` to `authenticated`.
- README: setup (Python 3.12, CPU torch install line), config file, **exposing schema `eucanutri` in Supabase → Settings → API → Exposed schemas**, creating technician users with `full_name` metadata, running tests, building with `pyinstaller eucanutri.spec` (one-folder build, weights copied to `modelos/`), known limitations (key pending, BitLocker assumption, historical photos have no `photo_path` yet).

- [ ] **Step 1:** Write the migration; validate syntax on a Supabase **branch** or local stack only (never production) — Expected: applies without error.
- [ ] **Step 2:** Write `eucanutri.spec`; run `pyinstaller eucanutri.spec` → `dist/EucaNutri/EucaNutri.exe` starts and shows the login dialog.
- [ ] **Step 3:** Write README.
- [ ] **Step 4:** Run full suite `pytest -v` → all PASS.
- [ ] **Step 5: Commit** `feat(desktop): access migration, packaging and docs`
