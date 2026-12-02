# EucaNutri Desktop — design

Date: 2026-12-02 · Status: draft for approval

## 1. Intent

RAIZ field technicians need one tool to **analyse a eucalyptus stand (talhão), see which nutrient is probably in deficiency, and get a report on the likely cause**, combining:

- **internal data**: the stand's foliar and soil analyses with their Fabres classes, historical visual diagnoses, photos, and what the technician observes today (symptoms via the dichotomous key, a leaf photo classified by the image model);
- **external data**: climate and external conditions (CE01 water deficit, CE02 waterlogging, CE03 frost, CE04 soil pH), which also serve to rule out non-nutritional causes.

Today these pieces live apart: QField forms for the key, a Streamlit image classifier online, SQL/views in Supabase for history and context, a static HTML map. The desktop app brings them together on the technician's laptop, **in the field and in the office**.

The output is a **hypothesis for the technician to confirm**, never a closed diagnosis (consistent with the repository README's limitations).

## 2. Users

- RAIZ field technicians, on **Windows laptops** (my assumption, to confirm).
- Secondary: the project team (to review visits).

## 3. Goals

1. Choose a stand (list, search, or nearest by GPS) and see its history: foliar and soil analyses with classes, visual diagnoses, photos, plot on a map, external context.
2. Record a **diagnostic visit** with the dichotomous key (same fields as `eucanutri.visitas_verif_carencia`) and photos (same fields as `eucanutri.fotos_visitas`).
3. Classify a leaf photo **offline** with the existing image model.
4. Produce a **report** (on screen + PDF) for the visit: key result, image result, laboratory history, external context, what argues for / against each nutrient (N, P, K, B), alternative causes to rule out, limitations.
5. **Work offline**: the app keeps a local copy of the data it needs; visits created offline are queued and uploaded when online.
6. **Each technician has their own login**; their name fills `responsavel_registo`.

## 4. Non-goals

- Replacing QField. Both can write visits; the app uses the same tables and vocabulary so they coexist.
- Training or retraining models.
- Editing historical laboratory data, plots or reference classes.
- Validating diagnostic rules (that stays with domain experts).
- Mobile / tablet versions.

## 5. Anti-goals (failure even if it "works")

- The report reads as a definitive diagnosis or hides that the climate rules / key are not yet validated.
- A technician loses a visit recorded offline.
- Confidential data (coordinates, lab results, photos, credentials) leaks: shipped inside the installer, left unencrypted where it shouldn't be, or a secret/service key embedded in the app.
- The app invents data when context is missing (must say "dados insuficientes").

## 6. Approaches considered

| Approach | Trade-offs | Decision |
|---|---|---|
| **Python + Qt Widgets (PySide6), custom theme** | Same language as the whole project (cleaning scripts, notebooks, Streamlit); runs the PyTorch weights directly; robust for long forms and tables. Heavy installer (~0.5–1 GB with PyTorch). | **Chosen.** |
| Python + Qt Quick (QML) | More fluid / "mobile" look; harder for ~50-field forms and big tables; a second UI language for the team. | Rejected. |
| Tauri/Electron (TypeScript) | Modern look, small installer; model must be converted to ONNX; key, classes and context logic rewritten outside Python; nobody on the team uses TS. | Rejected. |
| Streamlit packaged as desktop | Not built for offline or a sync queue. | Rejected. |

The user asked for a modern look: Qt Widgets with our own stylesheet (light background, cards with rounded corners, project green, simple icons, dark mode).

## 7. Decisions taken with the user

- Used in **field and office** → offline-first with sync.
- The app **writes visits to the database** (option A), into `visitas_verif_carencia` and `fotos_visitas`, with per-technician login.
- **Python + Qt Widgets + custom theme.**

## 8. What exists today (facts the build depends on)

Supabase project `gcwxfaihhanxpltnigjl`, PostgreSQL 17 + PostGIS. EPSG:3763 geometries.

**Schema `eucanutri`**

| Table | Rows | Use in app |
|---|---:|---|
| `parcelas_talhoes` | 169 | stand list, map (geom MultiPolygon 3763), age, clone, region, regime |
| `analises_folhas` | 190 | foliar history, `*_pct`/`*_mg_kg` + `*_classe`, by `id_parcela`, `dt_recolha` |
| `analises_solo` | 144 | soil history, pH, P, K, Ca, Mg, B… + classes |
| `referencia_classes` | 145 | Fabres limits (tipo, idade, variavel, classe, minimo_incl, maximo_excl) |
| `diagnose_visual` | 154 | historical RAIZ visual diagnoses by `id_parcela` |
| `fotografias` | 41 | historical photos by `id_parcela`; `photo_path` |
| `sintomas_nutrientes` | 19 | symptom text per nutrient (RAIZ guide 2019) — shown as help in the key |
| `visitas_verif_carencia` | 4 | **visits written by the app** (≈80 columns: identification, context/despiste `evid_*`, symptoms, key outputs `padrao_n/p/k/b`, `resultado_chave`, `fundamentacao_chave`, technician validation) |
| `fotos_visitas` | 0 | **photos written by the app**, linked by `id_visita_verif_carencia` |

**Schema `public` (external context)**

- `public.contexto_parcela(id_parcela varchar, data_observacao date)` → rows `(codigo, condicao, estado, evidencia jsonb)` for CE01–CE04. Today every state is `dados_insuficientes` because climate rules are not yet validated — the app must show this honestly.
- `public.ce_guardar_contexto_visita(p_visita varchar)` — `p_visita` is `id_visita_verif_carencia`; stores the context of that visit in `ce_contextos_visita (id_visita_verif_carencia, id_parcela, data_observacao, guardado_em, resultados jsonb)`. These functions are not in `supabase/migrations/` (created in the SQL editor); the builder reads their definitions with `pg_get_functiondef`.
- `public.matriz_decisao_imagem` (view over `clima_historico.matriz_decisao_imagem`): columns `versao, regra_id, origem (chave|terreno|despiste), requer_todos text[], acao (ponderar|alertar|rever), classe_alvo, multiplicador, justificacao, ativa`. Example: `CH_N` requires `CH_FOLHAS_VELHAS` + `CH_AMARELECIMENTO_UNIFORME` → weight N ×1.5. All rules have `ativa = false` today.
- Visits reach the database today by **batch import** from the QField GeoPackage (migration 09), not by live writes from QField.
- Climate tables/views (`clima_*`, `v_clima_historico`, `clima_indicadores_anuais`…).

**Storage**: private bucket `fotos`.

**Auth**: **no Supabase Auth users exist**; RLS on `eucanutri` only grants access to `eucanutri_migration` and `joao_faia`. The app needs new roles/policies (see §11).

**Image model**: EfficientNet-B0, `models/pesos-treino/pesos-treino-1/efficientnet_eucalipto.pth` (16 MB, in the repo). Classes in order `['B', 'K', 'N', 'P', 'normal', 'não nutricional']` (sorted), input 224×224, ImageNet normalisation. ResNet50 weights are on a private Hugging Face repo (not local).

**Dichotomous key v0.1**: the computation of `ramo_chave`, `padrao_*`, `resultado_chave`, `fundamentacao_chave` happens today in the QField form expressions (not in the database). Example outputs exist in the 4 visits (e.g. "Velhos" branch; N: "Compatível — clorose uniforme nos tecidos mais velhos").

## 9. Design

### 9.1 Architecture

```
desktop_app/
  eucanutri_app/
    ui/          screens, widgets, theme (QSS), icons
    data/        local store (SQLite), models of tables
    sync/        Supabase client (auth, download snapshot, upload queue)
    key/         dichotomous key engine v0.1 (pure Python, testable)
    classifier/  image model loading + inference
    context/     external context (online call, cached result)
    report/      report assembly + PDF export
  tests/
```

- **UI**: PySide6 Qt Widgets, one main window with a left navigation (Talhões · Nova visita · Visitas/Relatórios · Sincronização) and a status indicator (online/offline, pending uploads).
- **Local store**: SQLite file in the user's app-data folder holding a snapshot of the read tables, the user's own visits (draft / pending / synced), and photo files. 
- **Sync**: Supabase REST (PostgREST) + Storage + Auth over HTTPS with the **technician's session token**, never a service key. Download = refresh the snapshot. Upload = queued visits → insert visit → upload photos to `fotos` → insert `fotos_visitas` rows → call `ce_guardar_contexto_visita`. Each step idempotent (client-generated UUID for the visit) so a retry never duplicates.
- **Map**: QWebEngineView + Leaflet with the stand polygon(s) and photo points; satellite tiles when online, polygons only when offline.

### 9.2 Screens

1. **Login** — email + password (Supabase Auth). Session kept so the app opens offline afterwards.
2. **Talhões** — searchable list (property, talhão code, region); "nearest to me" when GPS/location is available; detail panel with cards: foliar (latest + trend), soil, visual diagnoses, photos, external context, map. Button **Nova visita**.
3. **Nova visita** — step-by-step:
   1. Identification (stand pre-filled, date, clone, age).
   2. Context / ruling out (`evid_seca`, `evid_encharcamento`, `evid_geada`, `evid_herbicida`, pests, diseases, fertilisation, herbicide history…).
   3. Symptoms (first affected tissues, colour patterns, necrosis, deformation…) with the `sintomas_nutrientes` text as help.
   4. Photos + image classification (probabilities per class).
   5. Result: key output per nutrient, image result, technician hypothesis, next action. Save as draft or finish.
4. **Relatório** — on-screen report and **Export PDF**.
5. **Sincronização** — last refresh, pending items, errors, "sync now".

### 9.3 Report content

For one visit: stand identification and map; key result per nutrient (compatible / not / insufficient data) with justification; image classification with probabilities and a warning on model limits; laboratory history (latest foliar/soil with Fabres classes, highlighting N, P, K, B in "Baixa"/"Muito baixa"); external context CE01–CE04 with state and evidence; **alternative causes to rule out** (from `evid_*` fields and context); synthesis "evidence for / against" each of N, P, K, B; limitations and "hypothesis to confirm".

The synthesis **does not compute a single score**; it lists concordant and discordant evidence per nutrient. Weighting via `matriz_decisao_imagem` is applied only for rules with `ativa = true` (none today).

## 10. Constraints

- Confidentiality (RAIZ/Navigator): no data inside the installer or the repo; local data only after login; no secret keys in the app.
- Must run on a laptop without GPU; inference on CPU in a few seconds.
- Database changes go through migrations in `supabase/migrations/` and need team approval.

## 11. Changes needed outside the app

- Supabase Auth users for technicians (created by the project owner). Display name = Auth user metadata `full_name`, written into `responsavel_registo`.
- Migration (needs team approval): add `created_by uuid default auth.uid()` to `visitas_verif_carencia` and `fotos_visitas`; role `authenticated` gets SELECT on the §8 tables, INSERT on both visit tables, UPDATE only where `created_by = auth.uid()`; Storage policy for `fotos/visitas/<created_by>/…`; EXECUTE on `contexto_parcela` and `ce_guardar_contexto_visita`.

## 12. Calls made by the designer (reviewable)

- **Offline cache scope**: all 169 stands with their analyses, classes, visual diagnoses, symptom texts and the 41 historical photos (small; region filtering not needed in v1). No offline map tiles.
- **IDs**: the app generates a UUID for `id_visita_verif_carencia` and `id_foto` on the laptop; this makes uploads idempotent and avoids clashes with QField imports.
- **QField visits**: shown read-only in the app after each refresh; never edited by the app.
- **Editing and validation**: a technician can edit their own visit, before and after sync; the latest version wins (single author, so no merge). The technician fills `hipotese_tecnico`, `conclusao_tecnica`, `acao_seguinte`. `estado_validacao` / `validado_por` / `dt_validacao` stay empty in v1 (reviewer role is a later step).
- **External context for offline visits**: shown from the cached last result while offline; recomputed online with `contexto_parcela` at upload time, then saved with `ce_guardar_contexto_visita`. The report states which one it used.
- **Offline login**: after a first online login, the app opens offline with the cached session; the refresh token is stored in Windows Credential Manager.
- **Image model**: EfficientNet-B0 only in v1 (weights in the repo); ResNet50 later if Hugging Face access is given.
- **Packaging**: per-user Windows install (no admin), CPU-only PyTorch; no auto-update in v1 (new installer per version).

- **Dichotomous key in v1 (decided with the user)**: the QField rules are still being located. v1 records all symptom and context fields of the key, but does **not compute** `ramo_chave`, `padrao_*`, `resultado_chave`, `fundamentacao_chave`: they are uploaded empty and the report shows "Resultado da chave: pendente (regras ainda não integradas)". The `key/` module exposes one interface (`avaliar(visita) -> ResultadoChave`) with a "not available" implementation, so the real rules plug in later without touching the UI, sync or report.
- **Data protection on laptops**: assumed RAIZ laptops are managed and disk-encrypted (BitLocker); v1 stores the local SQLite and photos in the user's profile without extra encryption. To confirm with RAIZ; if not true, add file encryption before field use.

## 13. Open questions (for the team)

- Where are the QField form expressions of the dichotomous key v0.1 (to plug into `key/`)?
- Confirm the BitLocker assumption with RAIZ IT.

## 14. Left to the builder

Package layout details, theme specifics, SQLite schema, sync conflict handling beyond "visits are only edited by their author", installer tooling (e.g. PyInstaller), PDF library, test strategy.
