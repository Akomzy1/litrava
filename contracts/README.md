# Starting schemas

The two JSON Schema 2020-12 files cover the fictional hotel test data and the proposed assistant response. Use negative tests for extra properties and out-of-range amounts. Expectations are test output only. Do not accept them from clients. Use docs/API.md for other interfaces. Generate the complete OpenAPI specification from implemented routes and keep generated client types aligned with it. An accepted schema does not establish user authority or commercial eligibility.

GET and POST /api/v1/coverage use the generated Catalogue, Search and Comparison schemas. Only the synthetic comparison accepts a location. Neither endpoint writes a business record. Run npm run schema and npm run schema:check after changes.
