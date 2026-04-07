# Documentation Index

This file is the **Single Source of Truth** for all mapping between documents, code, and update triggers.
`parse_doc_index.py` parses the trigger map table to drive hook notifications and the `sync-docs` skill.

## Document Inventory

| ID | File | Standard | Primary Reader |
|----|------|----------|----------------|
| D1 | [requirements.md](requirements.md) | IEEE 830 (lightweight) | PM, fork users |
| D2 | [architecture.md](architecture.md) | IEEE 1016 (lightweight) | Developers, infra |
| D3 | [api-spec.md](api-spec.md) | OpenAPI 3.1 (Markdown) | API consumers |
| D4 | [data-schema.md](data-schema.md) | JSON Schema | Data managers |
| D5 | [security.md](security.md) | ISO 27001 Annex A | Security audit |
| D6 | [operations.md](operations.md) | ITIL (lightweight) | Ops, on-call |

---

## Document Cross-Reference Matrix

`-->` = references, `<--` = is referenced by

| | requirements | architecture | api-spec | data-schema | security | operations |
|---|:---:|:---:|:---:|:---:|:---:|:---:|
| **requirements** | — | --> | --> | --> | --> | |
| **architecture** | <-- | — | --> | | --> | --> |
| **api-spec** | <-- | <-- | — | --> | | |
| **data-schema** | <-- | | <-- | — | | |
| **security** | <-- | <-- | | | — | --> |
| **operations** | | <-- | | | <-- | — |

---

## Code-to-Document Map

<!-- TRIGGER_MAP_START -->
| Code File Pattern | Documents to Update |
|-------------------|---------------------|
| app/routers/ | api-spec, requirements |
| app/services/ | api-spec, requirements |
| app/main.py | api-spec, architecture |
| app/data/metadata.json | data-schema |
| app/templates/ | requirements |
| app/static/ | requirements |
| infra/security.tf | security, operations |
| infra/compute.tf | architecture, security |
| infra/networking.tf | architecture, operations |
| infra/storage.tf | security, data-schema |
| Makefile | operations |
| .github/workflows/ | operations |
<!-- TRIGGER_MAP_END -->

---

## Update Triggers

| Event | Documents to Update |
|-------|---------------------|
| API endpoint added or changed | api-spec, requirements |
| metadata.json schema changed | data-schema |
| Cloud Armor rule changed | security |
| Terraform resource added/removed | architecture, operations |
| New services/ function added | architecture, api-spec |
| Infra config changed (LB, CDN) | architecture, operations |
| Security incident response | security, operations |
| New dataset format supported | data-schema, requirements |
