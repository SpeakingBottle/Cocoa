# Changelog

All notable changes to Mousse are documented here. The user-facing release notes live in `frontend/src/config/releaseNotes.ts`; this file is the engineering changelog.

## [Unreleased]

### Added

- Initial `v0.1.0` template foundation on the `mousse` branch with its own history; `main` remains unchanged.
- Backend multi-module Maven root `backend/` (internal RuoYi module names preserved) with all business-specific packages, controllers, services, mappers and assets removed.
- Independent `backend/ruoyi-demo` module implementing `/demo/ticket` list, detail, submit, edit, cancel, accept, reject and complete; SQL-enforced role data scope and CAS state transitions; field-level validation; separate business error codes.
- Idempotent database scripts `ry_20260417.sql`, `quartz.sql` and `mousse_v0.1.0.sql`: native baseline with `sys_notice_read`, demo ticket tables, four dictionaries, three demo roles, fixed menu IDs 2000–2008 and role grants without any demo accounts or weak passwords.
- Vue 3 frontend under `frontend/` with account-only login, optional registration, original Mousse brand artwork, five skins in light/dark pairs, three-state appearance mode, circular view-transition reveal and local persistence.
- Original SVG application icon / favicon / flavor marks, eight light/dark background artworks, layered-wave login background, Mousse swirl loading directive and empty dessert-cup state.
- Generic shell cleanup: welcome home with permission-filtered shortcuts, announcement bell with read state, skin drawer, lock screen, fullscreen, copyright/changelog and native administration/monitor pages without inherited business hooks.
- Demo ticket frontend: filters, table actions with "more" overflow, create/edit dialog, detail drawer with timeline, confirmation/remark dialogs, conflict refresh and permission/ownership-aware buttons.
- Minimal Docker Compose deployment for MySQL 8, Redis 7, backend and frontend Nginx built from source, with external config, non-root backend runtime and public attachment restrictions.
- Project docs: data dictionary, page/business/permission design, implementation guide, README, AGENTS, development guide, testing strategy, tech-debt register, MIT LICENSE, NOTICE, CI workflow and hygiene configuration.

### Changed

- Backend native classes restored to generic behavior: upload no longer writes business ownership, operation logs use the native business-type enum, SSO/WeCom login and endpoints removed, pinyin/role-filtered user search removed, department abbreviation removed, default credentials replaced by environment placeholders.
- Brand metadata and version aligned to Mousse `0.1.0` / SpeakingBottle across Maven, npm, settings and release notes.
- Frontend lint warning ratchet tightened to the measured template baseline; TypeScript debt ratchet lowered from the inherited count to the measured post-cleanup count.

### Security

- No real secrets, production endpoints, customer data, internal skills or CLAUDE.md are included.
- Public `/profile/**` direct links are limited by Nginx to read-only avatars; other attachment direct paths return 403.

[Unreleased]: local working tree (no remote or release published)
