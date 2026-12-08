# data-cicd

A **central CI/CD** for a fleet of data repos. This repo owns the *real* pipeline code;
every other repo inherits the right pipeline automatically from its **type**, encoded in
its name. Nobody copy-pastes CI/CD, and a fix here rolls out to the whole fleet at once.

Companion to the write-up:
**[One central CI/CD for a fleet of repos](https://mithy45.github.io/qguyot-personal-site/blog/central-cicd-multi-repo/)**.

## The idea

- A repo's **type is its name suffix**: every ingestion repo is `*-ingestion`.
- Each type maps to one **reusable workflow** here (`.github/workflows/<type>.yml`).
- A leaf repo carries no pipeline logic — just a one-liner that calls the central one.
  See the example consumer: **[qguyot-customers-ingestion](https://github.com/mithy45/qguyot-customers-ingestion)**.

```yaml
# <something>-ingestion/.github/workflows/pipeline.yml — the whole CI/CD of a leaf repo
name: pipeline
on: [push]
jobs:
  run:
    uses: mithy45/qguyot-data-cicd/.github/workflows/ingestion.yml@main
    secrets: inherit
```

A new leaf repo gets that file from a **repo template** per type, or a small **bootstrap**
that reads the name suffix on creation and writes the matching `uses:`. The developer never
writes CI/CD — the type decides it.

## What's here

One **folder per type** under `types/`, each owning its own `ci/` and `cd/` scripts (as
many `.sh`/`.py` as that type needs — nothing shared, nothing mixed). The reusable
workflow YAML has to live in `.github/workflows/` (GitHub only discovers workflows there),
and it calls into its type's folder.

```
.github/workflows/
└── ingestion.yml                       # reusable pipeline for the "ingestion" type
types/
└── ingestion/
    ├── ci/
    │   └── validate_flow.py            # validate via the library's IngestionConfig
    └── cd/
        ├── dag_template.py             # the generic DAG, provided by the platform
        └── deploy_to_composer.sh       # generate the DAG file, then sync to Composer
```

Adding a type = a new `types/<type>/` folder (its own `ci/` + `cd/`) and a matching
`.github/workflows/<type>.yml`.

## How the DAG .py is generated

The leaf repo contains **no Python** — only `flow.json` and `transform.sql`. The DAG file
is created by the **CD**: `deploy_to_composer.sh` copies the generic template
(`types/ingestion/cd/dag_template.py`) into the flow folder as **`<flow name>_ingestion.py`**
(the DAG name suffixed by the pattern), then ships the folder to `dags/<flow>/`. That
template is identical for every ingestion flow: at parse time it reads *its own folder's*
`flow.json` and `transform.sql` and builds `load_raw → transform` (load the globbed files
into a date-sharded raw table, then run the flow's `INSERT INTO` the target). One template,
every flow — and the developer never writes or sees it.

- **CI** — validate the flow by **building its config through the shared library**
  (`IngestionConfig.validate` — the single source of truth, no rules duplicated here), and
  run unit tests if the repo ships any.
- **CD** — on `main`, deploy the flow folder to `gs://composer-<env>-bucket/dags/<flow>/`,
  promoting `dev → staging → prod`. (The shared builder library that turns the config into
  a DAG lives in `plugins/`, synced separately — see
  [qguyot-airflow-dag-builders](https://github.com/mithy45/qguyot-airflow-dag-builders).)

## Versioning

Leaf repos pin the pipeline with a ref: `@main` here for simplicity, `@v1` (a tag) in
production, so a central change is rolled out deliberately.

> Example code, written from scratch to illustrate the approach — not production code.
