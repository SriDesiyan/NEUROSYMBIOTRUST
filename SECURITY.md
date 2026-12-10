# Security policy

Do not deploy the demonstration API with enterprise credentials. APP_MODE=demo never reads
private journal data or exposes policy writes or MCP forwarding. The private API requires an
operator token for evidence and mutations. Bind private services to trusted networks.

Report a vulnerability privately through GitHub's repository security reporting when enabled.
Do not put live keys, sensitive logs or enterprise data in public issues. Supported development
release: 0.2.x. This software is not a claim of production certification.
