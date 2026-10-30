# Changelog 0.2

## [0.2.1](https://github.com/project-cdim/layout-design/compare/v0.2.0...v0.2.1) - 2026-10-30

The changes from v0.2.0 are as follows:

### Breaking Changes

- Added support for colocate groups in design requests to control which service instances must, may, or must not be placed together.
- Added an API to list available design engines: `GET /layout-designs/design-engines` on the server and `get-design-engines` on the CLI. Both return the default design engine and the name/description of every registered engine.
- Added a dedicated "body" log output for request and response payloads, separate from the main application log. This reduces the verbosity of the main application log: detailed request/response payloads are now written to the new body log instead, while the main log keeps concise.
