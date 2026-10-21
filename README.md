# EucaNutri Diagnostics 🌿

**Sistema de apoio ao diagnóstico nutricional de eucaliptos — Green Data Science Hackathon 2026 | RAIZ**

## Sobre o projeto

O EucaNutri Diagnostics pretende ajudar técnicos no campo a identificar potenciais deficiências nutricionais em eucaliptos, combinando fotografias, uma chave dicotómica, análises foliares e de solo e dados ambientais.

O objetivo é reunir esta informação numa interface simples, permitindo registar observações, explorar possíveis causas e gerar um relatório com a fotografia e os resultados da análise.

> **Estado:** em desenvolvimento. As funcionalidades descritas constituem o plano de trabalho do protótipo.

## O problema

Os sintomas de deficiências nutricionais podem ser confundidos com efeitos de seca, geada, pragas, doenças, encharcamento ou danos provocados por herbicidas.

Além disso, a informação de campo e de laboratório encontra-se dispersa em diferentes ficheiros, o que dificulta a análise integrada e a atualização dos dados.

O projeto procura organizar essa informação e apoiar a identificação de potenciais deficiências de:

- **Azoto (N)**
- **Fósforo (P)**
- **Potássio (K)**
- **Boro (B)**

## Equipa

| Membro | Funções |
| --- | --- |
| Dandara | Rapporteur |
| Fernanda | Data Engineer |
| João Lopes | Model Developer |
| Catarina | Data Scientist |
| João Faia | Domain Expert |
| Lourenço | Project Manager |

## Plano de trabalho

### 1. Preparação do dataset e treino do modelo

Organizar os dados e as imagens disponíveis para desenvolver um modelo experimental de deteção de sintomas de deficiências nutricionais.

**Principais tarefas:**

- Avaliar a qualidade, quantidade e classificação das imagens.
- Definir as classes de análise de acordo com os dados disponíveis.
- Harmonizar identificadores, unidades e metadados.
- Preparar conjuntos de treino, validação e teste.
- Treinar e avaliar o modelo.
- Documentar resultados, erros e limitações.

**Resultado esperado:** dataset documentado e modelo inicial com avaliação reproduzível.

### 2. Interface de chave dicotómica para utilização no campo

Criar uma sequência de perguntas que ajude os técnicos a interpretar os sintomas observados.

**Principais tarefas:**

- Estruturar perguntas sobre localização dos sintomas, idade das folhas, coloração, necrose e deformações.
- Validar os percursos de decisão com o especialista de domínio.
- Desenvolver uma interface simples para utilização no campo.
- Registar respostas e apresentar possíveis diagnósticos, incluindo resultados inconclusivos.

**Resultado esperado:** chave dicotómica interativa com percurso de decisão consultável.

### 3. Integração das condições externas

Adicionar dados que permitam contextualizar os sintomas e explorar possíveis influências sobre o estado nutricional dos eucaliptos.

**Principais tarefas:**

- Integrar registos de campo e análises foliares e de solo.
- Associar informação ambiental e espacial às parcelas.
- Explorar variáveis como precipitação, temperatura e humidade do solo, conforme a disponibilidade.
- Analisar fatores que possam provocar sintomas semelhantes aos de deficiências nutricionais.
- Avaliar o contributo destes dados para a interpretação e para os modelos.

**Resultado esperado:** dados integrados e análise das possíveis influências externas.

### 4. Interface final e relatório com fotografia

Reunir os componentes anteriores num único fluxo de utilização.

**Principais tarefas:**

- Permitir tirar ou carregar uma fotografia.
- Associar a imagem a uma observação e, quando possível, a uma parcela.
- Integrar os resultados do modelo, da chave dicotómica e dos dados de contexto.
- Gerar um relatório com a fotografia, hipóteses de diagnóstico, evidência utilizada e limitações.
- Permitir consultar e exportar resultados.
- Prever a importação de novos registos anuais.

**Resultado esperado:** protótipo integrado com relatório consultável e exportável.

## Fluxo de utilização previsto

1. O técnico cria uma observação e associa a parcela e a data.
2. Tira ou carrega uma fotografia.
3. Responde às perguntas da chave dicotómica.
4. A aplicação combina os resultados do modelo com as respostas e os dados disponíveis.
5. O técnico consulta e exporta o relatório.

## Dados disponíveis

O enunciado do desafio prevê dados de aproximadamente **140–160 parcelas amostradas desde 2019**, com uma recolha por parcela, maioritariamente em Excel.

| Fonte | Informação |
| --- | --- |
| Registos de campo | Sintomas observados e identificadores das parcelas |
| Análises foliares | Concentrações de nutrientes e classificações nutricionais |
| Análises de solo | Resultados analíticos das parcelas |
| Imagens e guia visual | Fotografias de sintomas e orientações de interpretação |
| Contexto espacial | Localização das parcelas e possível enriquecimento com dados externos |

Não existe um dataset de treino previamente preparado. As classes e a abordagem de modelação serão ajustadas à qualidade e cobertura dos dados disponíveis.

O enriquecimento com fontes como IPMA, DGT, IFN ou LiDAR será avaliado durante o desenvolvimento.

## Entregáveis

- Base de dados integrada e dicionário de dados.
- Dataset de imagens com classes e metadados.
- Código de preparação, análise, treino e validação.
- Modelo experimental de deteção de sintomas.
- Chave dicotómica interativa.
- Interface com exploração de dados, mapas e resultados.
- Relatório por observação, incluindo a fotografia.
- Importação de registos anuais e exportação de informação.
- Demonstração final e documentação das limitações e próximos passos.

## Validação e limitações

O desempenho do modelo será avaliado por classe, com análise da matriz de confusão e dos erros de classificação. Os percursos da chave dicotómica e as hipóteses de diagnóstico serão revistos pelo especialista de domínio.

A divisão dos dados deverá evitar que imagens da mesma parcela ou observação apareçam simultaneamente nos conjuntos de treino e de avaliação.

**Os resultados constituem apoio à decisão. A confirmação de uma deficiência nutricional requer avaliação especializada e, quando aplicável, análises foliares e de solo.**

## Confidencialidade

- Respeitar o acordo de confidencialidade e as condições de utilização dos dados.
- Anonimizar ou generalizar as localizações das parcelas nos materiais partilhados.
- Manter dados confidenciais, credenciais e ficheiros sensíveis fora do repositório.
- Documentar a origem dos dados e as transformações realizadas.

## Instalação e execução

A stack tecnológica, as dependências e os comandos de execução serão documentados após a implementação inicial.

## Referência do desafio

Projeto desenvolvido a partir do desafio **EucaNutri Diagnostics — Smart decision-support system for eucalyptus nutritional diagnosis using field, laboratory and spatial data**, apresentado por **Ana Quintela e Jonas Salvador**, no Green Data Science Hackathon, em outubro de 2026.

## Licença

A licença do código será definida pela equipa. A disponibilização do código não implica autorização para divulgar ou reutilizar os dados fornecidos no âmbito do desafio.

## EucaNutri Dashboard integration — starter

This is a **starter template** for a single private GitHub repository, not validated project data.

- `dashboard/`: static Cloudflare Pages output, including the original interface with four new live indicator cards.
- `image_dataset/metadata.csv`: **fictional sample data**. Replace with reviewed metadata before claiming real progress.
- `scripts/generate_indicators.py`: standard-library-only Python build script. Fails on missing/invalid metadata.
- Other folders contain placeholder README files for later work.

Cloudflare Pages build settings (for Git-connected Pages projects):
- Root directory: repository root (default)
- Build command: `python3 scripts/generate_indicators.py`
- Build output directory: `dashboard`
- Production branch: `main` (if your primary branch is named `main`)

## Local test

From repository root:

```sh
python3 scripts/generate_indicators.py
python3 -m http.server 8000 --directory dashboard
```

Open http://localhost:8000; verify the indicator cards show 5, 2, 3, 3.

## Privacy and accuracy

Do not add plot coordinates, personal data, tokens, confidential lab records or image files to `dashboard/`. Only publish approved aggregates. Ensure Cloudflare Access protects production and preview URLs. A private GitHub repository does not make the Pages website private. Avoid checking demo values into a real report without explicitly labelling them demonstrative.

If you already have an established dashboard/ directory, merge carefully instead of overwriting files.
