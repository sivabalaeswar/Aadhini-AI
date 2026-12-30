# Aadhini AI

Aadhini AI is the shared intelligence platform behind the Aadhini OS ecosystem. This repository contains platform architecture, Gateway/Core engineering, API and memory contracts, security workstreams, and project coordination records.

## Read this first

- [Master Project State & New-Chat Handoff](docs/coordination/CURRENT_STATUS.md) — first-read recovery point for every new Aadhini / NiRa work session.
- [Canonical Repository & WRK Registry](docs/coordination/WRK_REGISTRY_v0.1.json) — authoritative repo roles, workstream status, dependencies and next actions.
- [Organizer Charter](docs/coordination/WRK-00_ORGANIZER_CHARTER_v0.1.md) — coordination authority, work ownership and verification rules.

Do not create another master handoff, organizer repository or duplicate decision register. Refresh the live GitHub branches, commits, pull requests, issues and CI runs before continuing work.

## Product boundaries

- **Aadhini-OS:** master Android app and modular Agents.
- **NiRa:** independent Android companion app with its own 3D realtime avatar experience.
- **Aadhini Core:** shared intelligence, canonical Universal Memory, identity, permission/policy authority, model routing, task/approval lifecycle and audit services.
- **BIK-E:** separate subsystem/connector with bounded capabilities and safety contracts.

Aadhini-OS and NiRa are separate clients of the same authenticated Gateway/Core. They must not become competing AI brains or own separate canonical memory stores.

## Engineering principles

- Preserve existing architecture and repository history; recover before restart.
- Models represent knowledge; engines transform knowledge; adapters translate.
- Decision decides WHAT; execution decides HOW.
- Core owns authoritative policy/data; Gateway adapts protocols and routes requests.
- Human approval remains required for consequential actions.
- Treat plans, source code, CI success, device tests and production readiness as separate evidence levels.
- Never commit API keys, tokens, private memory, chat archives, database contents or other secrets.

## Current state

See [CURRENT_STATUS.md](docs/coordination/CURRENT_STATUS.md) and the [WRK registry](docs/coordination/WRK_REGISTRY_v0.1.json) for live status. The detailed WRK-05/WRK-06 security checkpoint remains in `docs/coordination/AADHINI_CHECKPOINT_2026-12-28.md` on its dedicated coordination branch. Do not assume a scoped checkpoint is the overall project handoff.
