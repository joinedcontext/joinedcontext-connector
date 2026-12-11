# Joinedcontext Open Data

A plugin that lets Claude search and read the open data that Slovak and other European cities and regions publish on the joinedcontext platform: air quality, public transport, schools, points of interest, sensor history, and charts of those values. It covers Banská Bystrica, the Banská Bystrica Self-Governing Region, Žilina, Prague and Helsinki.

The plugin bundles the joinedcontext MCP server (19 tools, all read-only) and a short skill on how to use them. It needs no account. Every tool returns only data its publishers released as open data.

## Example prompts

Each one exercises a different tool.

1. "Which air-quality datasets do you have for Banská Bystrica? Show me the latest readings." (`search`, then `query_entities`)
2. "List the data endpoints you can read and what types each one holds." (`list_endpoints`, `get_endpoint`)
3. "Which public transport stops lie within 500 m of Václavské náměstí in Prague?" (`area_overview`)
4. "How did PM10 in Banská Bystrica change over the last week?" (`query_temporal`)
5. "Which public transport stops are within 500 m of Hlavné námestie in Bratislava?" (`query_entities` with a geo filter)

## Tools

All tools are read-only (`readOnlyHint: true`, `destructiveHint: false`).

| Tool | What it does |
|---|---|
| `search` | Ranks datasets for a question by title, description (sk, en), type, domain, place and publisher |
| `list_endpoints`, `get_endpoint` | The readable data endpoints, and one endpoint whole |
| `query_entities`, `get_entity` | Reads current values, with type, attribute, text and geo filters |
| `area_overview` | Counts every type in an area and lists the nearest entities |
| `query_temporal`, `retrieve_temporal` | Reads history |
| `render_chart` | Draws one read as a PNG chart |
| `list_types`, `get_type`, `list_type_details`, `list_attributes`, `get_attribute`, `list_attribute_details`, `get_attribute_value` | Describe the data model |
| `summarize`, `describe_access`, `describe_schema` | Summaries, access rules and schemas of an endpoint |

## Privacy

The server sets no cookie and keeps no profile. It receives each tool call's arguments and the caller's IP. The edge counts calls per IP in memory to limit their rate; the services write requests to container logs, which the server rotates and nobody archives or sends to analytics. What a person types stays with their assistant. The plugin's homepage links the full privacy policy, terms and support contact.
